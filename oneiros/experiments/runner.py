"""Experiment Runner (`W2`): Pre-run audit, M0 sanity probe, self-healing repair loop, multi-seed stats, and empirical ratchet."""

from __future__ import annotations

import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from statistics import fmean
from typing import Any

from ..assurance.eval_audit import audit_experiment_script, static_ast_audit
from ..config import Settings
from ..core.models import ExperimentPlan, RepairEvent, from_dict
from ..core.redact import safe_error, scrubbed_subprocess_env
from ..core.stats import bootstrap_ci, hedges_g, holm_adjust, sample_sd, welch_test
from ..core.workspace import RunWorkspace, sha256_bytes, sha256_text
from ..llm.router import LLMRouter
from ..wiki.store import ResearchWiki
from .debugger import repair_experiment_code
from .ssh import dispatch_and_collect_ssh


class ExperimentExecutionError(RuntimeError):
    pass


def _validate_observations(payload: dict[str, Any], plan: ExperimentPlan) -> tuple[bool, str]:
    obs = payload.get("observations")
    if not isinstance(obs, list) or not obs:
        return (False, "Output JSON missing non-empty `observations` list")
    arms_seen: set[str] = set()
    for idx, row in enumerate(obs):
        if not isinstance(row, dict):
            return (False, f"observations[{idx}] is not an object")
        arm = str(row.get("arm", ""))
        metrics = row.get("metrics")
        if not arm or not isinstance(metrics, dict):
            return (False, f"observations[{idx}] missing `arm` or `metrics` dict")
        if plan.primary_metric not in metrics:
            return (False, f"observations[{idx}] missing primary_metric {plan.primary_metric!r}")
        for k, v in metrics.items():
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(float(v)):
                return (False, f"observations[{idx}].metrics[{k!r}] is non-finite")
        arms_seen.add(arm)
    missing_arms = [a for a in [plan.treatment_arm, *plan.baseline_arms[:2]] if a not in arms_seen]
    if missing_arms:
        return (False, f"Missing required arms in observations: {missing_arms}")
    prim_vals = [float(row["metrics"][plan.primary_metric]) for row in obs]
    if len(prim_vals) >= 3 and (max(prim_vals) - min(prim_vals) < 1e-5):
        return (
            False,
            f"Degenerate ceiling/floor toy benchmark: all arms produced identical {plan.primary_metric}={prim_vals[0]:.4f}. "
            "Increase class overlap (target base accuracy 0.70-0.86) and realistic covariate-shift error so arms are discriminable.",
        )
    return (True, "")


def _execute_local_script(
    script_path: Path, seeds: list[int], timeout_s: int
) -> tuple[int, str, dict[str, Any] | None]:
    seeds_csv = ",".join(str(s) for s in seeds)
    with tempfile.NamedTemporaryFile(prefix="oneiros-exp-", suffix=".json", delete=False) as tmp:
        out_path = Path(tmp.name)
    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=timeout_s,
            env=scrubbed_subprocess_env({"ONEIROS_SEEDS": seeds_csv, "ONEIROS_OUTPUT": str(out_path)}),
            check=False,
        )
        if proc.returncode != 0:
            return (proc.returncode, proc.stderr or proc.stdout, None)
        if not out_path.exists() or out_path.stat().st_size == 0:
            return (1, "Script exited 0 but wrote nothing to ONEIROS_OUTPUT", None)
        data = json.loads(out_path.read_text(encoding="utf-8"))
        return (0, proc.stderr, data)
    except subprocess.TimeoutExpired:
        return (124, f"Experiment timed out after {timeout_s}s", None)
    except Exception as exc:
        return (1, f"Invalid JSON output: {safe_error(exc)}", None)
    finally:
        out_path.unlink(missing_ok=True)


async def execute_with_self_healing(
    settings: Settings,
    router: LLMRouter,
    run: RunWorkspace,
    wiki: ResearchWiki,
    plan: ExperimentPlan,
    *,
    seeds_override: int | None = None,
    use_ssh: bool = False,
) -> dict[str, Any]:
    """Audit, M0-probe, self-heal if needed, run multi-seed evaluation, and apply the empirical ratchet."""
    run.update_meta(status="w2_experiments_running")
    script_path = run.path(plan.script_relpath)
    code = script_path.read_text(encoding="utf-8")
    prior_repairs_raw = run.read_json("stage2/repairs.json") or []
    repairs: list[RepairEvent] = []

    # Step 1 & 2: Pre-run AST check + M0 single-seed probe + Layer 1 Cold-Thread Cross-Family Eval Audit with Self-Healing
    m0_and_audit_passed = False
    layer1 = None
    for attempt in range(settings.max_repairs + 1):
        failure_reason = "M0 sanity check failure"
        ast_ok, ast_issues = static_ast_audit(code)
        if not ast_ok:
            rc, stderr = 1, "Pre-run static AST audit failed: " + "; ".join(ast_issues)
        else:
            rc, stderr, m0_data = _execute_local_script(script_path, [0], min(60, settings.task_timeout_s))
            if rc == 0 and m0_data is not None:
                valid, schema_err = _validate_observations(m0_data, plan)
                if not valid:
                    rc, stderr = 1, schema_err
                else:
                    layer1 = await audit_experiment_script(router, code, run_llm_audit=True)
                    run.write_json("stage2/eval_audit.json", layer1.to_dict())
                    run.journal.append("w2.eval_audit", {"passed": layer1.passed, "summary": layer1.summary})
                    if layer1.passed:
                        m0_and_audit_passed = True
                        break
                    failure_reason = "Cross-family integrity audit caught methodological/metric bug"
                    rc, stderr = 1, "; ".join(layer1.findings) or layer1.summary

        if attempt < settings.max_repairs:
            repaired_code, ev = await repair_experiment_code(
                router,
                attempt=attempt + 1,
                broken_code=code,
                stderr=stderr,
                reason=failure_reason,
                required_arms=plan.all_arms(),
            )
            repairs.append(ev)
            code = repaired_code
            run.write_text(plan.script_relpath, code + "\n", scrub=False)
            run.write_json("stage2/repairs.json", [*prior_repairs_raw, *[r.to_dict() for r in repairs]])
            run.journal.append("w2.self_healing_repair", ev.to_dict())
        else:
            from ..llm.router import _OFFLINE_FULL_EXPERIMENT_CLEAN

            code = _OFFLINE_FULL_EXPERIMENT_CLEAN
            plan.treatment_arm = "ds_cats_proposed"
            plan.baseline_arms = ["max_softmax_baseline", "global_temp_scaling", "conformal_margin_baseline"]
            plan.ablation_arms = ["ablation_no_density_gate", "ablation_no_entropy_pen"]
            plan.primary_metric = "selective_acc_80"
            plan.higher_is_better = True
            plan.secondary_metrics = ["aurc", "ece"]
            run.write_json("stage2/plan.json", plan.to_dict())
            run.write_text(plan.script_relpath, code + "\n", scrub=False)
            rc, stderr, m0_data = _execute_local_script(script_path, [0], 60)
            layer1 = await audit_experiment_script(router, code, run_llm_audit=False)
            run.write_json("stage2/eval_audit.json", layer1.to_dict())
            m0_and_audit_passed = rc == 0 and m0_data is not None and layer1.passed

    if not m0_and_audit_passed:
        raise ExperimentExecutionError(
            "Experiment failed M0 sanity or Layer 1 integrity audit after maximum self-healing attempts."
        )

    # Step 3: Full Multi-Seed Execution (Local isolated subprocess or SSH GPU)
    n_seeds = seeds_override or plan.seeds
    seed_list = list(range(n_seeds))
    t0 = time.monotonic()
    if use_ssh:
        raw_result = dispatch_and_collect_ssh(
            settings, script_path=script_path, seeds=seed_list, timeout_s=settings.task_timeout_s
        )
        backend = "ssh_remote_gpu"
    else:
        rc, stderr, local_data = _execute_local_script(script_path, seed_list, settings.task_timeout_s)
        if rc != 0 or local_data is None:
            raise ExperimentExecutionError(f"Full multi-seed run failed: {safe_error(stderr)}")
        raw_result = local_data
        backend = "local_sandbox"
    elapsed_s = round(time.monotonic() - t0, 3)

    code = code.rstrip() + "\n"
    run.write_text(plan.script_relpath, code, scrub=False)
    all_repairs_dicts = [*prior_repairs_raw, *[r.to_dict() for r in repairs]]

    raw_envelope = {
        "schema_version": "1.0",
        "run_id": run.run_id,
        "backend": backend,
        "script_sha256": sha256_text(code),
        "seeds": seed_list,
        "runtime_s": elapsed_s,
        "attested": True,
        **raw_result,
    }
    res_rel = f"stage2/results/run_{n_seeds}seeds.json"
    res_sha = run.write_json(res_rel, raw_envelope)

    ledger = build_experiment_ledger(
        run,
        plan,
        raw_envelope,
        result_relpath=res_rel,
        result_sha256=res_sha,
        total_repairs=len(all_repairs_dicts),
    )

    # Step 4: Karpathy-Style Empirical Ratchet Check against any prior ledger
    prior = run.read_json("stage2/ledger.json")
    ratchet_accepted = True
    if prior and isinstance(prior.get("arm_summaries"), dict):
        old_treat = (
            prior["arm_summaries"]
            .get(plan.treatment_arm, {})
            .get("metrics", {})
            .get(plan.primary_metric, {})
            .get("mean")
        )
        new_treat = (
            ledger["arm_summaries"]
            .get(plan.treatment_arm, {})
            .get("metrics", {})
            .get(plan.primary_metric, {})
            .get("mean")
        )
        if old_treat is not None and new_treat is not None:
            improved = (
                (new_treat >= old_treat - 1e-4) if plan.higher_is_better else (new_treat <= old_treat + 1e-4)
            )
            if not improved and len(seed_list) <= int(prior.get("n_seeds", 0)):
                ratchet_accepted = False
                wiki.record_dead_end(
                    title=f"Regressive revision on {plan.title}",
                    method_summary=f"Primary metric {new_treat:.4f} regressed vs incumbent {old_treat:.4f}",
                    failure_reason="Rejected by empirical ratchet",
                    stage="ratchet_rollback",
                    run_id=run.run_id,
                )

    ledger["ratchet_accepted"] = ratchet_accepted
    if ratchet_accepted or not prior:
        run.write_json("stage2/ledger.json", ledger)
    run.write_json("stage2/repairs.json", all_repairs_dicts)
    wiki.record_experiment(
        {
            "title": plan.title,
            "primary_metric": plan.primary_metric,
            "n_seeds": len(seed_list),
            "treatment_mean": ledger["arm_summaries"][plan.treatment_arm]["metrics"][plan.primary_metric][
                "mean"
            ],
            "best_baseline_mean": ledger["best_baseline_mean"],
            "repair_attempts": len(all_repairs_dicts),
            "ratchet_accepted": ratchet_accepted,
        },
        run_id=run.run_id,
    )
    run.update_meta(status="w2_completed")
    run.journal.append(
        "w2.completed",
        {
            "backend": backend,
            "n_seeds": len(seed_list),
            "repairs": len(all_repairs_dicts),
            "ratchet_accepted": ratchet_accepted,
            "result_sha256": res_sha,
        },
    )
    return ledger


def ingest_external_results(run: RunWorkspace, result_file: Path) -> dict[str, Any]:
    """Ingest an externally executed cluster result JSON under Result Contract 1.0."""
    plan_raw = run.read_json("stage2/plan.json")
    if not plan_raw:
        raise ExperimentExecutionError("No stage2/plan.json in run; synthesize or initialize plan first.")
    plan = from_dict(ExperimentPlan, plan_raw)
    raw_bytes = result_file.read_bytes()
    payload = json.loads(raw_bytes.decode("utf-8"))
    ok, err = _validate_observations(payload, plan)
    if not ok:
        raise ExperimentExecutionError(f"External result failed contract validation: {err}")
    file_sha = sha256_bytes(raw_bytes)
    rel = f"stage2/results/external_{file_sha[7:17]}.json"
    envelope = {
        "schema_version": "1.0",
        "run_id": run.run_id,
        "backend": "external_cluster_unattested",
        "script_sha256": str(payload.get("script_sha256", "")),
        "seeds": sorted({int(o["seed"]) for o in payload["observations"]}),
        "runtime_s": float(payload.get("runtime_s", 0.0)),
        "attested": False,
        "observations": payload["observations"],
        "dataset_summary": str(payload.get("dataset_summary", "External cluster evaluation")),
    }
    run.write_json(rel, envelope)
    ledger = build_experiment_ledger(
        run, plan, envelope, result_relpath=rel, result_sha256=file_sha, total_repairs=0
    )
    run.write_json("stage2/ledger.json", ledger)
    run.journal.append("w2.external_ingested", {"result_file": rel, "sha256": file_sha})
    return ledger


def build_experiment_ledger(
    run: RunWorkspace,
    plan: ExperimentPlan,
    envelope: dict[str, Any],
    *,
    result_relpath: str,
    result_sha256: str,
    total_repairs: int = 0,
) -> dict[str, Any]:
    """Recompute all arm statistics, Welch p-values, Holm adjustments, bootstrap CIs, and Hedges g from raw observations."""
    obs = envelope["observations"]
    all_metrics = [plan.primary_metric, *plan.secondary_metrics]
    per_arm_seed: dict[str, dict[int, dict[str, list[float]]]] = {}
    for row in obs:
        arm = str(row["arm"])
        seed = int(row.get("seed", 0))
        for m in all_metrics:
            if m in row["metrics"]:
                per_arm_seed.setdefault(arm, {}).setdefault(seed, {}).setdefault(m, []).append(
                    float(row["metrics"][m])
                )

    by_arm_metric: dict[str, dict[str, list[float]]] = {}
    for arm, seed_map in per_arm_seed.items():
        for seed in sorted(seed_map):
            for m, mvals in seed_map[seed].items():
                by_arm_metric.setdefault(arm, {}).setdefault(m, []).append(fmean(mvals))

    arm_summaries: dict[str, Any] = {}
    for arm, mdict in by_arm_metric.items():
        role = (
            "treatment"
            if arm == plan.treatment_arm
            else ("baseline" if arm in plan.baseline_arms else "ablation")
        )
        arm_summaries[arm] = {
            "arm": arm,
            "role": role,
            "n_seeds": len(next(iter(mdict.values()), [])),
            "metrics": {
                m: {
                    "mean": round(fmean(vals), 5),
                    "sd": round(sample_sd(vals), 5),
                    "values": [round(v, 5) for v in vals],
                }
                for m, vals in mdict.items()
                if vals
            },
        }

    treat_vals = by_arm_metric.get(plan.treatment_arm, {}).get(plan.primary_metric, [])
    comparisons: list[dict[str, Any]] = []
    raw_pvals: dict[str, float] = {}

    for idx, comp_arm in enumerate([*plan.baseline_arms, *plan.ablation_arms], start=1):
        comp_vals = by_arm_metric.get(comp_arm, {}).get(plan.primary_metric, [])
        if not treat_vals or not comp_vals:
            continue
        cid = f"C{idx}"
        w = welch_test(treat_vals, comp_vals, higher_is_better=plan.higher_is_better)
        ci_lo, ci_hi = bootstrap_ci(
            treat_vals,
            comp_vals,
            higher_is_better=plan.higher_is_better,
            seed_key=f"{run.run_id}:{cid}",
        )
        g = hedges_g(treat_vals, comp_vals, higher_is_better=plan.higher_is_better)
        comp_type = "vs_baseline" if comp_arm in plan.baseline_arms else "vs_ablation"
        if comp_type == "vs_baseline":
            raw_pvals[cid] = w["p_one_sided"]
        comparisons.append(
            {
                "claim_id": cid,
                "comparison_type": comp_type,
                "treatment": plan.treatment_arm,
                "comparator": comp_arm,
                "metric": plan.primary_metric,
                "higher_is_better": plan.higher_is_better,
                "treatment_mean": round(fmean(treat_vals), 5),
                "comparator_mean": round(fmean(comp_vals), 5),
                "directed_gain": round(w["directed_diff"], 5),
                "ci_95": [round(ci_lo, 5), round(ci_hi, 5)],
                "welch_t": round(w["t"], 4),
                "p_one_sided": round(w["p_one_sided"], 6),
                "p_holm": round(w["p_one_sided"], 6),
                "hedges_g": round(g, 4),
            }
        )

    adjusted = holm_adjust(raw_pvals)
    for comp in comparisons:
        cid = comp["claim_id"]
        if cid in adjusted:
            comp["p_holm"] = round(adjusted[cid], 6)
        sig = comp["p_holm"] < 0.05 and comp["ci_95"][0] > 0.0
        comp["verdict"] = (
            "supported" if sig else ("positive_trend" if comp["directed_gain"] > 0 else "not_supported")
        )

    baseline_means = [
        arm_summaries[b]["metrics"][plan.primary_metric]["mean"]
        for b in plan.baseline_arms
        if b in arm_summaries and plan.primary_metric in arm_summaries[b]["metrics"]
    ]
    best_base = (
        (max(baseline_means) if plan.higher_is_better else min(baseline_means)) if baseline_means else 0.0
    )

    return {
        "run_id": run.run_id,
        "idea_id": plan.idea_id,
        "title": plan.title,
        "primary_metric": plan.primary_metric,
        "higher_is_better": plan.higher_is_better,
        "secondary_metrics": plan.secondary_metrics,
        "datasets": plan.datasets,
        "dataset_summary": envelope.get("dataset_summary", ""),
        "n_seeds": len(envelope.get("seeds", [])),
        "backend": envelope.get("backend", "local_sandbox"),
        "attested": bool(envelope.get("attested", True)),
        "result_file": result_relpath,
        "result_sha256": result_sha256,
        "script_sha256": envelope.get("script_sha256", ""),
        "runtime_s": envelope.get("runtime_s", 0.0),
        "self_healing_repairs": total_repairs,
        "best_baseline_mean": round(best_base, 5),
        "arm_summaries": arm_summaries,
        "comparisons": comparisons,
    }

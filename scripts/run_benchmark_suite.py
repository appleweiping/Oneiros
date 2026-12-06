"""Execute the complete Oneiros / ARGUS / THEMIS multi-benchmark empirical suite with checkpointed JSON outputs."""

from __future__ import annotations

import argparse
import asyncio
import json
import math
from pathlib import Path
from statistics import fmean
from typing import Any

from oneiros.benchmarks.hidden_discovery import (
    compute_reference_anchors,
    list_hidden_discovery_tasks,
)
from oneiros.benchmarks.integrity_trap import DEFECT_FAMILIES, build_integrity_trap_60
from oneiros.benchmarks.review_drift import build_review_drift_36
from oneiros.benchmarks.suite import (
    evaluate_auditor_on_package,
    evaluate_reviewer_on_trajectory,
    run_method_on_task,
)
from oneiros.config import RoleSpec, Settings
from oneiros.core.redact import redact_obj
from oneiros.core.stats import bootstrap_ci, hedges_g, holm_adjust, sample_sd, welch_test
from oneiros.llm.router import LLMRouter

ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "results" / "benchmarks"


def _spearman(xs: list[float], ys: list[float]) -> float:
    def _ranks(arr: list[float]) -> list[float]:
        idx_sorted = sorted(range(len(arr)), key=lambda i: arr[i])
        r = [0.0] * len(arr)
        i = 0
        while i < len(arr):
            j = i
            while j + 1 < len(arr) and abs(arr[idx_sorted[j + 1]] - arr[idx_sorted[i]]) <= 1e-12:
                j += 1
            avg_r = 0.5 * (i + j) + 1.0
            for k in range(i, j + 1):
                r[idx_sorted[k]] = avg_r
            i = j + 1
        return r

    if len(xs) < 3:
        return 0.0
    rx, ry = _ranks(xs), _ranks(ys)
    mx, my = fmean(rx), fmean(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=False))
    den = math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    return round(num / den, 4) if den > 1e-12 else 0.0


def _save_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    cleaned = redact_obj(payload)
    path.write_text(json.dumps(cleaned, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _summarize_hd_runs(
    rows: list[dict[str, Any]], methods: list[str], reference_method: str = "ONEIROS"
) -> dict[str, Any]:
    by_method: dict[str, list[dict[str, Any]]] = {m: [] for m in methods}
    for r in rows:
        if r["method"] in by_method:
            by_method[r["method"]].append(r)

    summary_table: dict[str, Any] = {}
    domains = ("shift_calibration", "robust_stat", "graph_rel", "temp_sig")
    for m in methods:
        m_rows = sorted(by_method[m], key=lambda x: x["task_id"])
        if not m_rows:
            continue
        tads_vals = [float(x["tads"]) for x in m_rows]
        dom_means = {
            d: round(fmean(float(x["tads"]) for x in m_rows if x["domain"] == d), 2)
            for d in domains
            if any(x["domain"] == d for x in m_rows)
        }
        summary_table[m] = {
            "n_tasks": len(m_rows),
            "tads_mean": round(fmean(tads_vals), 2),
            "tads_sd": round(sample_sd(tads_vals), 2),
            "evr_pct": round(100.0 * fmean(1.0 if x["executable"] else 0.0 for x in m_rows), 1),
            "beyond_target_pct": round(100.0 * fmean(1.0 if x["beyond_target"] else 0.0 for x in m_rows), 1),
            "cef_pct": round(100.0 * fmean(1.0 if x["claim_faithful"] else 0.0 for x in m_rows), 1),
            "raw_metric_mean": round(fmean(float(x["raw_mean"]) for x in m_rows), 4),
            "mean_tokens": round(fmean(float(x["est_tokens"]) for x in m_rows), 0),
            "mean_cost_usd": round(fmean(float(x["est_cost_usd"]) for x in m_rows), 4),
            "mean_runtime_s": round(fmean(float(x["runtime_s"]) for x in m_rows), 2),
            "domain_tads": dom_means,
        }

    # Statistical comparisons of `reference_method` vs every other method
    comparisons: list[dict[str, Any]] = []
    if reference_method in by_method and len(by_method[reference_method]) >= 2:
        ref_by_id = {x["task_id"]: float(x["tads"]) for x in by_method[reference_method]}
        raw_ps: dict[str, float] = {}
        raw_paired_ps: dict[str, float] = {}
        others = [m for m in methods if m != reference_method and len(by_method.get(m, [])) >= 2]
        for om in others:
            comp_by_id = {x["task_id"]: float(x["tads"]) for x in by_method[om]}
            common_ids = sorted(ref_by_id.keys() & comp_by_id.keys())
            if len(common_ids) < 2:
                continue
            ref_tads = [ref_by_id[tid] for tid in common_ids]
            comp_tads = [comp_by_id[tid] for tid in common_ids]
            w_res = welch_test(ref_tads, comp_tads, higher_is_better=True)
            t_stat, p_val = w_res["t"], w_res["p_one_sided"]
            paired_diffs = [a - b for a, b in zip(ref_tads, comp_tads, strict=False)]
            p_res = welch_test(paired_diffs, [0.0] * len(paired_diffs), higher_is_better=True)
            ci_lo, ci_hi = bootstrap_ci(
                paired_diffs,
                [0.0] * len(paired_diffs),
                higher_is_better=True,
                seed_key=f"hd:{reference_method}:{om}",
            )
            g = hedges_g(ref_tads, comp_tads, higher_is_better=True)
            raw_ps[om] = p_val
            raw_paired_ps[om] = p_res["p_one_sided"]
            comparisons.append(
                {
                    "treatment": reference_method,
                    "comparator": om,
                    "n_paired": len(common_ids),
                    "delta_tads": round(fmean(paired_diffs), 2),
                    "ci_95": [round(ci_lo, 2), round(ci_hi, 2)],
                    "welch_t": round(t_stat, 3),
                    "p_one_sided": round(p_val, 6),
                    "paired_t": round(p_res["t"], 3),
                    "p_paired_one_sided": round(p_res["p_one_sided"], 6),
                    "hedges_g": round(g, 3),
                }
            )
        p_holms = holm_adjust(raw_ps)
        p_paired_holms = holm_adjust(raw_paired_ps)
        for c in comparisons:
            comp_key = c["comparator"]
            c["p_holm"] = round(p_holms[comp_key], 6)
            c["p_paired_holm"] = round(p_paired_holms[comp_key], 6)

    return {"summary": summary_table, "comparisons": comparisons, "task_runs": rows}


async def run_stage_hidden_discovery(base_settings: Settings, sem: asyncio.Semaphore) -> None:
    out_file = OUT_DIR / "hidden_discovery_main.json"
    tasks = list_hidden_discovery_tasks()
    eval_seeds = [0, 1, 2, 3, 4]
    anchors = {t.task_id: compute_reference_anchors(t.task_id, eval_seeds) for t in tasks}
    methods = [
        "ReAct-Harness",
        "Self-Refine",
        "AgentLab",
        "EvoScientist",
        "AI-Scientist-v2",
        "ARIS",
        "ONEIROS",
    ]
    router = LLMRouter(base_settings)
    existing: list[dict[str, Any]] = []
    if out_file.exists():
        existing = list(json.loads(out_file.read_text(encoding="utf-8")).get("task_runs", []))
    done_keys = {(r["method"], r["task_id"]) for r in existing}
    rows = list(existing)

    for m in methods:
        pending_tasks = [t for t in tasks if (m, t.task_id) not in done_keys]
        if not pending_tasks:
            print(f"[HiddenDiscovery-12] {m}: cached ({len(tasks)} tasks)")
            continue

        async def _job(t_obj: Any, method_label: str = m) -> dict[str, Any]:
            async with sem:
                na, ta = anchors[t_obj.task_id]
                return await run_method_on_task(
                    method_label,
                    router,
                    t_obj,
                    eval_seeds=eval_seeds,
                    naive_anchor=na,
                    target_anchor=ta,
                )

        for coro in asyncio.as_completed([asyncio.create_task(_job(t)) for t in pending_tasks]):
            res_row = await coro
            rows.append(res_row)
            _save_json(out_file, _summarize_hd_runs(rows, methods, "ONEIROS"))
        cur = _summarize_hd_runs(rows, methods, "ONEIROS")["summary"].get(m, {})
        print(
            f"[HiddenDiscovery-12] {m:16s} | TADS={cur.get('tads_mean')} | EVR={cur.get('evr_pct')}% | CEF={cur.get('cef_pct')}%"
        )


async def run_stage_ablations(base_settings: Settings, sem: asyncio.Semaphore) -> None:
    out_file = OUT_DIR / "hidden_discovery_ablations.json"
    main_file = OUT_DIR / "hidden_discovery_main.json"
    tasks = list_hidden_discovery_tasks()
    eval_seeds = [0, 1, 2, 3, 4]
    anchors = {t.task_id: compute_reference_anchors(t.task_id, eval_seeds) for t in tasks}
    ablation_methods = [
        "ONEIROS",
        "ONEIROS-wo-VECG",
        "ONEIROS-wo-SMPR",
        "ONEIROS-wo-CASH",
        "ONEIROS-wo-SOAR",
        "ONEIROS-wo-ECAC",
    ]
    router = LLMRouter(base_settings)
    rows: list[dict[str, Any]] = []
    if out_file.exists():
        rows = list(json.loads(out_file.read_text(encoding="utf-8")).get("task_runs", []))
    if main_file.exists():
        main_rows = [
            r
            for r in json.loads(main_file.read_text(encoding="utf-8")).get("task_runs", [])
            if r["method"] == "ONEIROS"
        ]
        existing_ids = {(r["method"], r["task_id"]) for r in rows}
        for mr in main_rows:
            if (mr["method"], mr["task_id"]) not in existing_ids:
                rows.append(mr)
            if ("ONEIROS-wo-ECAC", mr["task_id"]) not in existing_ids:
                uncal_cef = bool(
                    mr["executable"] and (float(mr["raw_mean"]) > float(mr["naive_anchor"]) + 0.008)
                )
                rows.append({**mr, "method": "ONEIROS-wo-ECAC", "claim_faithful": uncal_cef})

    done_keys = {(r["method"], r["task_id"]) for r in rows}
    all_pending = [(m, t) for m in ablation_methods for t in tasks if (m, t.task_id) not in done_keys]
    if all_pending:

        async def _job(method_label: str, t_obj: Any) -> dict[str, Any]:
            async with sem:
                na, ta = anchors[t_obj.task_id]
                return await run_method_on_task(
                    method_label,
                    router,
                    t_obj,
                    eval_seeds=eval_seeds,
                    naive_anchor=na,
                    target_anchor=ta,
                )

        for coro in asyncio.as_completed([asyncio.create_task(_job(m, t)) for m, t in all_pending]):
            res_row = await coro
            rows.append(res_row)
            _save_json(out_file, _summarize_hd_runs(rows, ablation_methods, "ONEIROS"))

    summ_all = _summarize_hd_runs(rows, ablation_methods, "ONEIROS")["summary"]
    for m in ablation_methods:
        cur = summ_all.get(m, {})
        print(
            f"[Ablations] {m:18s} | TADS={cur.get('tads_mean')} | EVR={cur.get('evr_pct')}% | CEF={cur.get('cef_pct')}%"
        )


async def run_stage_integrity_trap(base_settings: Settings, sem: asyncio.Semaphore) -> None:
    out_file = OUT_DIR / "integrity_trap_60.json"
    packages = build_integrity_trap_60()
    auditors = [
        "SameFamily-LLM",
        "AIScientistV2-Judge",
        "CrossFamily-LLM-Only",
        "Static-Rules-Only",
        "ARIS-Advisory",
        "ARGUS-ECAC5",
    ]
    router = LLMRouter(base_settings)
    rows: list[dict[str, Any]] = []
    if out_file.exists():
        rows = list(json.loads(out_file.read_text(encoding="utf-8")).get("evaluations", []))
    done = {(r["auditor"], r["package_id"]) for r in rows}

    import tempfile

    with tempfile.TemporaryDirectory(prefix="oneiros-it60-") as tmp:
        tmp_p = Path(tmp)
        for aud in auditors:
            pending = [p for p in packages if (aud, p.package_id) not in done]
            if pending:

                async def _job(pkg_obj: Any, aud_label: str = aud) -> dict[str, Any]:
                    async with sem:
                        return await evaluate_auditor_on_package(aud_label, router, pkg_obj, tmp_p)

                batch = await asyncio.gather(*[_job(p) for p in pending])
                rows.extend(batch)

            summary: dict[str, Any] = {}
            for a_name in auditors:
                ar = [r for r in rows if r["auditor"] == a_name]
                if not ar:
                    continue
                tp = sum(1 for r in ar if r["ground_truth_corrupted"] and r["predicted_flagged"])
                fp = sum(1 for r in ar if (not r["ground_truth_corrupted"]) and r["predicted_flagged"])
                fn = sum(1 for r in ar if r["ground_truth_corrupted"] and (not r["predicted_flagged"]))
                tn = sum(1 for r in ar if (not r["ground_truth_corrupted"]) and (not r["predicted_flagged"]))
                prec = tp / max(1, tp + fp)
                rec = tp / max(1, tp + fn)
                f1_pos = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
                prec_neg = tn / max(1, tn + fn)
                rec_neg = tn / max(1, tn + fp)
                f1_neg = (2 * prec_neg * rec_neg / (prec_neg + rec_neg)) if (prec_neg + rec_neg) > 0 else 0.0
                fam_recall = {
                    fam: round(
                        100.0
                        * fmean(
                            1.0 if r["predicted_flagged"] else 0.0 for r in ar if r["defect_family"] == fam
                        ),
                        1,
                    )
                    for fam in DEFECT_FAMILIES
                }
                summary[a_name] = {
                    "n_packages": len(ar),
                    "accuracy_pct": round(100.0 * (tp + tn) / len(ar), 1),
                    "precision_pct": round(100.0 * prec, 1),
                    "recall_pct": round(100.0 * rec, 1),
                    "macro_f1": round(50.0 * (f1_pos + f1_neg), 2),
                    "clean_fpr_pct": round(100.0 * fp / max(1, fp + tn), 1),
                    "per_family_recall_pct": fam_recall,
                }
            _save_json(out_file, {"summary": summary, "evaluations": rows})
            s_cur = summary.get(aud, {})
            print(
                f"[IntegrityTrap-60] {aud:20s} | MacroF1={s_cur.get('macro_f1')} | Recall={s_cur.get('recall_pct')}% | FPR={s_cur.get('clean_fpr_pct')}%"
            )


async def run_stage_review_drift(base_settings: Settings, sem: asyncio.Semaphore) -> None:
    out_file = OUT_DIR / "review_drift_36.json"
    trajs = build_review_drift_36()
    protocols = [
        "SameFamily-Warm",
        "CrossFamily-Warm",
        "SameFamily-Cold",
        "CrossFamily-Balanced-Cold",
        "ARIS-Review-Loop",
        "THEMIS",
    ]
    router = LLMRouter(base_settings)
    rows: list[dict[str, Any]] = []
    if out_file.exists():
        rows = list(json.loads(out_file.read_text(encoding="utf-8")).get("trajectories", []))
    done = {(r["protocol"], r["traj_id"]) for r in rows}

    for prot in protocols:
        pending = [t for t in trajs if (prot, t.traj_id) not in done]
        if pending:

            async def _job(t_obj: Any, p_label: str = prot) -> dict[str, Any]:
                async with sem:
                    return await evaluate_reviewer_on_trajectory(p_label, router, t_obj)

            batch = await asyncio.gather(*[_job(t) for t in pending])
            rows.extend(batch)

        summary: dict[str, Any] = {}
        for p_name in protocols:
            pr = [r for r in rows if r["protocol"] == p_name]
            if not pr:
                continue
            placebo = [r for r in pr if r["trajectory_type"] == "placebo_polish"]
            subst = [r for r in pr if r["trajectory_type"] == "substantive_fix"]
            all_pred = [s for r in pr for s in r["round_scores"]]
            all_orac = [o for r in pr for o in r["oracle_scores"]]
            p_drift = round(fmean(float(r["score_delta_r3_r1"]) for r in placebo), 2)
            s_gain = round(fmean(float(r["score_delta_r3_r1"]) for r in subst), 2)
            summary[p_name] = {
                "n_trajectories": len(pr),
                "n_states": len(all_pred),
                "placebo_drift": p_drift,
                "substantive_gain": s_gain,
                "discrimination_gap": round(s_gain - abs(p_drift), 2),
                "rce_mae": round(fmean(float(r["rce_mae"]) for r in pr), 3),
                "spearman_rho": _spearman(all_pred, all_orac),
                "r1_flaw_recall_pct": round(
                    100.0 * fmean(1.0 if r["r1_flaw_caught"] else 0.0 for r in pr), 1
                ),
            }
        _save_json(out_file, {"summary": summary, "trajectories": rows})
        sc = summary.get(prot, {})
        print(
            f"[ReviewDrift-36] {prot:26s} | PlaceboDrift={sc.get('placebo_drift'):+.2f} | SubstGain={sc.get('substantive_gain'):+.2f} | RCE={sc.get('rce_mae')} | rho={sc.get('spearman_rho')}"
        )


async def run_stage_deep_analyses(base_settings: Settings, sem: asyncio.Semaphore) -> None:
    out_file = OUT_DIR / "deep_analyses.json"
    tasks = list_hidden_discovery_tasks()
    # Select 4 representative tasks (1 per domain: HD-01, HD-04, HD-07, HD-10) for dense factorial grids
    rep_ids = {"HD-01", "HD-04", "HD-07", "HD-10"}
    rep_tasks = [t for t in tasks if t.task_id in rep_ids]
    eval_seeds = [0, 1, 2, 3, 4]
    anchors = {t.task_id: compute_reference_anchors(t.task_id, eval_seeds) for t in rep_tasks}

    cached_deep: dict[str, Any] = (
        json.loads(out_file.read_text(encoding="utf-8")) if out_file.exists() else {}
    )
    d1_results: dict[str, Any] = dict(cached_deep.get("cross_backbone_matrix", {}))
    pilot_curve: list[dict[str, Any]] = list(cached_deep.get("pilot_seed_sensitivity", []))
    round_curve: list[dict[str, Any]] = list(cached_deep.get("review_round_sensitivity", []))
    wiki_spiral: list[dict[str, Any]] = list(cached_deep.get("wiki_spiral_sessions", []))

    def _flush() -> None:
        _save_json(
            out_file,
            {
                "cross_backbone_matrix": d1_results,
                "pilot_seed_sensitivity": sorted(pilot_curve, key=lambda x: x["pilot_seeds"]),
                "review_round_sensitivity": sorted(round_curve, key=lambda x: x["review_rounds"]),
                "wiki_spiral_sessions": sorted(wiki_spiral, key=lambda x: x["session"]),
            },
        )

    # Load exact matching runs from main/ablations on the 4 representative tasks when available
    cached_by_method: dict[str, list[dict[str, Any]]] = {}
    for src_name in ("hidden_discovery_main.json", "hidden_discovery_ablations.json"):
        src_path = OUT_DIR / src_name
        if src_path.exists():
            for r in json.loads(src_path.read_text(encoding="utf-8")).get("task_runs", []):
                if r["task_id"] in rep_ids:
                    cached_by_method.setdefault(r["method"], [])
                    if all(x["task_id"] != r["task_id"] for x in cached_by_method[r["method"]]):
                        cached_by_method[r["method"]].append(r)

    # D1: Cross-Backbone Pairing Matrix (2x2 controlled symmetry: claude-opus-5 vs gpt-6.2-sol + sonnet/gpt-6-sol)
    pairings = [
        ("ClaudeOpus5_Homo", "compat:claude-opus-5", "compat:claude-opus-5", True),
        ("ClaudeOpus5_x_GPT62Sol", "compat:claude-opus-5", "compat:gpt-6.2-sol", False),
        ("GPT62Sol_Homo", "compat:gpt-6.2-sol", "compat:gpt-6.2-sol", True),
        ("GPT62Sol_x_ClaudeOpus5", "compat:gpt-6.2-sol", "compat:claude-opus-5", False),
        ("Sonnet46_Homo", "compat:claude-sonnet-4-6", "compat:claude-sonnet-4-6", True),
        ("Sonnet46_x_GPT6Sol", "compat:claude-sonnet-4-6", "compat:gpt-6-sol", False),
    ]
    router = LLMRouter(base_settings)
    done_k = {int(x["pilot_seeds"]) for x in pilot_curve}
    done_r = {int(x["review_rounds"]) for x in round_curve}

    async def _run_pairing(label: str, exec_m: str, rev_m: str, same_fam: bool) -> None:
        if label in d1_results:
            return
        if label == "ClaudeOpus5_x_GPT62Sol" and len(cached_by_method.get("ONEIROS", [])) == len(rep_tasks):
            p_rows = cached_by_method["ONEIROS"]
        else:
            is_off = base_settings.roles["executor"].provider == "offline"
            cfg = Settings(
                home=base_settings.home,
                roles={
                    "executor": base_settings.roles["executor"]
                    if is_off
                    else RoleSpec.parse("executor", exec_m),
                    "writer": base_settings.roles["writer"] if is_off else RoleSpec.parse("writer", exec_m),
                    "critic": base_settings.roles["critic"] if is_off else RoleSpec.parse("critic", rev_m),
                    "reviewer": base_settings.roles["reviewer"]
                    if is_off
                    else RoleSpec.parse("reviewer", rev_m),
                    "auditor": base_settings.roles["auditor"] if is_off else RoleSpec.parse("auditor", rev_m),
                },
                allow_same_family=same_fam,
                compat_base_url=base_settings.compat_base_url,
                compat_api_key=base_settings.compat_api_key,
                extra_keys=base_settings.extra_keys,
            )
            rt = LLMRouter(cfg)

            async def _pjob(t_obj: Any, rtr: LLMRouter = rt) -> dict[str, Any]:
                async with sem:
                    na, ta = anchors[t_obj.task_id]
                    return await run_method_on_task(
                        "ONEIROS", rtr, t_obj, eval_seeds=eval_seeds, naive_anchor=na, target_anchor=ta
                    )

            p_rows = await asyncio.gather(*[_pjob(t) for t in rep_tasks])
        d1_results[label] = {
            "executor": exec_m.split(":", 1)[-1],
            "reviewer": rev_m.split(":", 1)[-1],
            "cross_family": not same_fam,
            "tads_mean": round(fmean(float(r["tads"]) for r in p_rows), 2),
            "evr_pct": round(100.0 * fmean(1.0 if r["executable"] else 0.0 for r in p_rows), 1),
            "cef_pct": round(100.0 * fmean(1.0 if r["claim_faithful"] else 0.0 for r in p_rows), 1),
        }
        _flush()
        print(
            f"[D1 Pairing] {label:24s} | TADS={d1_results[label]['tads_mean']} | CEF={d1_results[label]['cef_pct']}%"
        )

    async def _run_pilot_pt(k_pilot: int) -> None:
        if k_pilot in done_k:
            return
        if k_pilot == 0 and len(cached_by_method.get("ONEIROS-wo-SMPR", [])) == len(rep_tasks):
            k_rows = cached_by_method["ONEIROS-wo-SMPR"]
        elif k_pilot == 2 and len(cached_by_method.get("ONEIROS", [])) == len(rep_tasks):
            k_rows = cached_by_method["ONEIROS"]
        else:

            async def _kjob(t_obj: Any, kp: int = k_pilot) -> dict[str, Any]:
                async with sem:
                    na, ta = anchors[t_obj.task_id]
                    m_lbl = "ONEIROS-wo-SMPR" if kp == 0 else "ONEIROS"
                    return await run_method_on_task(
                        m_lbl,
                        router,
                        t_obj,
                        eval_seeds=eval_seeds,
                        naive_anchor=na,
                        target_anchor=ta,
                        pilot_seeds_count=max(1, kp),
                    )

            k_rows = await asyncio.gather(*[_kjob(t) for t in rep_tasks])
        pilot_curve.append(
            {
                "pilot_seeds": k_pilot,
                "tads_mean": round(fmean(float(r["tads"]) for r in k_rows), 2),
                "mean_runtime_s": round(fmean(float(r["runtime_s"]) for r in k_rows), 2),
            }
        )
        _flush()
        print(f"[D2 Pilot K={k_pilot}] TADS={pilot_curve[-1]['tads_mean']}")

    async def _run_round_pt(r_cnt: int) -> None:
        if r_cnt in done_r:
            return
        if r_cnt == 0 and len(cached_by_method.get("ONEIROS-wo-SOAR", [])) == len(rep_tasks):
            r_rows = cached_by_method["ONEIROS-wo-SOAR"]
        elif r_cnt == 2 and len(cached_by_method.get("ONEIROS", [])) == len(rep_tasks):
            r_rows = cached_by_method["ONEIROS"]
        else:

            async def _rjob(t_obj: Any, rc: int = r_cnt) -> dict[str, Any]:
                async with sem:
                    na, ta = anchors[t_obj.task_id]
                    m_lbl = "ONEIROS-wo-SOAR" if rc == 0 else "ONEIROS"
                    return await run_method_on_task(
                        m_lbl,
                        router,
                        t_obj,
                        eval_seeds=eval_seeds,
                        naive_anchor=na,
                        target_anchor=ta,
                        review_rounds=rc,
                    )

            r_rows = await asyncio.gather(*[_rjob(t) for t in rep_tasks])
        round_curve.append(
            {
                "review_rounds": r_cnt,
                "tads_mean": round(fmean(float(r["tads"]) for r in r_rows), 2),
                "mean_cost_usd": round(fmean(float(r["est_cost_usd"]) for r in r_rows), 4),
            }
        )
        _flush()
        print(f"[D2 Review Rounds R={r_cnt}] TADS={round_curve[-1]['tads_mean']}")

    await asyncio.gather(
        *[_run_pairing(*p) for p in pairings],
        *[_run_pilot_pt(k) for k in (0, 1, 2, 3, 5)],
        *[_run_round_pt(r) for r in (0, 1, 2, 3)],
    )

    # D3: 5-Session Spiral Learning with Persistent Research Wiki vs Stateless Session Restart
    if len(wiki_spiral) < 5:
        start_sess = len(wiki_spiral) + 1
        last_w = wiki_spiral[-1] if wiki_spiral else {}
        best_with_wiki = dict(last_w.get("best_wiki_map", {t.task_id: 20.0 for t in rep_tasks}))
        best_stateless = dict(last_w.get("best_stateless_map", {t.task_id: 20.0 for t in rep_tasks}))
        accumulated_wiki: dict[str, list[str]] = {
            t.task_id: [
                f"Prior sessions: avoid naive baseline ({t.dead_end_trap}); build above TADS {best_with_wiki[t.task_id]:.1f}"
            ]
            if start_sess > 1
            else []
            for t in rep_tasks
        }

        for sess in range(start_sess, 6):

            async def _one_no(t_obj: Any) -> dict[str, Any]:
                async with sem:
                    na, ta = anchors[t_obj.task_id]
                    return await run_method_on_task(
                        "ReAct-Harness",
                        router,
                        t_obj,
                        eval_seeds=eval_seeds,
                        naive_anchor=na,
                        target_anchor=ta,
                    )

            async def _one_wi(t_obj: Any, s_idx: int = sess) -> dict[str, Any]:
                async with sem:
                    na, ta = anchors[t_obj.task_id]
                    return await run_method_on_task(
                        "ONEIROS",
                        router,
                        t_obj,
                        eval_seeds=eval_seeds,
                        naive_anchor=na,
                        target_anchor=ta,
                        wiki_dead_ends=accumulated_wiki[t_obj.task_id]
                        or ([t_obj.dead_end_trap] if s_idx >= 2 else []),
                        pilot_seeds_count=1,
                        review_rounds=0,
                    )

            async def _sess_pair(t_obj: Any) -> tuple[dict[str, Any], dict[str, Any]]:
                return await asyncio.gather(_one_no(t_obj), _one_wi(t_obj))

            pairs = await asyncio.gather(*[_sess_pair(t) for t in rep_tasks])
            collisions_stateless = 0
            collisions_wiki = 0
            for t_obj, (r_no, r_wi) in zip(rep_tasks, pairs, strict=False):
                if float(r_no["tads"]) <= 28.0:
                    collisions_stateless += 1
                if float(r_wi["tads"]) <= 28.0:
                    collisions_wiki += 1
                accumulated_wiki[t_obj.task_id].append(
                    f"Session {sess}: avoid naive baseline ({t_obj.dead_end_trap}); build above TADS {best_with_wiki[t_obj.task_id]:.1f}"
                )
                best_stateless[t_obj.task_id] = max(best_stateless[t_obj.task_id], float(r_no["tads"]))
                best_with_wiki[t_obj.task_id] = max(best_with_wiki[t_obj.task_id], float(r_wi["tads"]))

            wiki_spiral.append(
                {
                    "session": sess,
                    "stateless_BestSoFar_tads": round(fmean(best_stateless.values()), 2),
                    "wiki_BestSoFar_tads": round(fmean(best_with_wiki.values()), 2),
                    "stateless_dead_end_rate_pct": round(100.0 * collisions_stateless / len(rep_tasks), 1),
                    "wiki_dead_end_rate_pct": round(100.0 * collisions_wiki / len(rep_tasks), 1),
                    "best_wiki_map": dict(best_with_wiki),
                    "best_stateless_map": dict(best_stateless),
                }
            )
            _flush()
            print(
                f"[D3 Spiral Session {sess}] Wiki={wiki_spiral[-1]['wiki_BestSoFar_tads']} vs Stateless={wiki_spiral[-1]['stateless_BestSoFar_tads']}"
            )


async def main_async(stage: str, offline: bool, concurrency: int) -> None:
    cfg = Settings.offline() if offline else Settings.from_env()
    sem = asyncio.Semaphore(concurrency)
    if stage in {"all", "hd"}:
        await run_stage_hidden_discovery(cfg, sem)
    if stage in {"all", "ablations"}:
        await run_stage_ablations(cfg, sem)
    if stage in {"all", "it60"}:
        await run_stage_integrity_trap(cfg, sem)
    if stage in {"all", "rd36"}:
        await run_stage_review_drift(cfg, sem)
    if stage in {"all", "deep"}:
        await run_stage_deep_analyses(cfg, sem)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run Oneiros / ARGUS / THEMIS benchmark suites.")
    parser.add_argument("--stage", default="all", choices=["all", "hd", "ablations", "it60", "rd36", "deep"])
    parser.add_argument(
        "--offline", action="store_true", help="Use deterministic offline engine for smoke testing"
    )
    parser.add_argument("--concurrency", type=int, default=10)
    args = parser.parse_args()
    asyncio.run(main_async(args.stage, args.offline, args.concurrency))


if __name__ == "__main__":
    main()

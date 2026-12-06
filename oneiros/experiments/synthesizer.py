"""Experiment Bridge Synthesizer (`W2`): translates winning hypothesis into runnable multi-arm & ablation code."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from ..config import Settings
from ..core.models import ExperimentPlan, HypothesisIdea
from ..core.workspace import RunWorkspace
from ..llm.prompts import EXPERIMENT_SYNTH_SYSTEM
from ..llm.router import LLMRouter


def _slug_arm(text: str, fallback: str) -> str:
    cleaned = re.sub(r"[^a-z0-9_]+", "_", text.lower().split("(")[0].strip()).strip("_")
    return cleaned[:34] or fallback


def scan_mounted_repo(repo_dir: Path | None) -> dict[str, Any]:
    if repo_dir is None or not repo_dir.is_dir():
        return {}
    py_files = sorted(
        p.relative_to(repo_dir).as_posix()
        for p in repo_dir.rglob("*.py")
        if ".venv" not in p.parts and "node_modules" not in p.parts and "__pycache__" not in p.parts
    )[:30]
    return {"file_count": len(py_files), "sample_files": py_files}


async def synthesize_experiment_suite(
    settings: Settings,
    router: LLMRouter,
    run: RunWorkspace,
    idea: HypothesisIdea,
    *,
    mount_repo: Path | None = None,
) -> tuple[ExperimentPlan, str]:
    """Synthesize `stage2/plan.json` and `stage2/workspace/run_experiment.py`."""
    treatment_arm = _slug_arm(
        idea.title.split("(")[-1].rstrip(")") if "(" in idea.title else "proposed_method", "proposed_method"
    )
    if len(treatment_arm) < 4:
        treatment_arm = "ds_cats_proposed"
    baseline_arms = ["max_softmax_baseline", "global_temp_scaling", "conformal_margin_baseline"]
    ablation_arms = [
        _slug_arm(ab, f"ablation_{idx}") for idx, ab in enumerate(idea.ablation_plan[:2], start=1)
    ]
    if len(ablation_arms) < 2:
        ablation_arms = ["ablation_no_density_gate", "ablation_no_entropy_pen"]

    repo_context = scan_mounted_repo(mount_repo)
    prompt_payload = {
        "hypothesis": {
            "id": idea.id,
            "title": idea.title,
            "mechanism": idea.mechanism,
            "method_design": idea.method_design,
            "key_equations": idea.key_equations,
            "falsification_test": idea.falsification_test,
        },
        "arms": {
            "treatment": treatment_arm,
            "baselines": baseline_arms,
            "ablations": ablation_arms,
        },
        "mounted_repo_context": repo_context,
    }
    res = await router.complete_json(
        "executor",
        system=EXPERIMENT_SYNTH_SYSTEM,
        user=f"Synthesize the complete multi-arm + ablation Python experiment script:\n{json.dumps(prompt_payload, ensure_ascii=False, indent=2)}",
        temperature=0.2,
        max_tokens=6000,
    )
    code = str(res.data.get("script_code") or "").strip()
    primary = str(res.data.get("primary_metric") or "selective_acc_80").strip()
    higher = bool(res.data.get("higher_is_better", True))
    secondary = [str(m) for m in (res.data.get("secondary_metrics") or ["aurc", "ece"])]
    datasets = [
        str(d) for d in (res.data.get("datasets") or ["mild_covariate_shift", "severe_subpopulation_shift"])
    ]

    # Harmonize treatment arm name if the generated script emitted ds_cats_proposed vs custom slug
    if '"ds_cats_proposed"' in code and f'"{treatment_arm}"' not in code:
        treatment_arm = "ds_cats_proposed"
    for idx, fallback_ab in enumerate(["ablation_no_density_gate", "ablation_no_entropy_pen"]):
        if idx < len(ablation_arms) and f'"{fallback_ab}"' in code and f'"{ablation_arms[idx]}"' not in code:
            ablation_arms[idx] = fallback_ab

    plan = ExperimentPlan(
        idea_id=idea.id,
        title=idea.title,
        primary_metric=primary,
        higher_is_better=higher,
        secondary_metrics=secondary,
        treatment_arm=treatment_arm,
        baseline_arms=baseline_arms,
        ablation_arms=ablation_arms,
        datasets=datasets,
        seeds=settings.seeds,
        min_improvement=0.005,
        script_relpath="stage2/workspace/run_experiment.py",
        mounted_repo=repo_context.get("sample_files", [""])[0] if repo_context.get("sample_files") else "",
    )
    run.write_json("stage2/plan.json", plan.to_dict())
    run.write_text(plan.script_relpath, code + "\n", scrub=False)
    run.journal.append(
        "w2.experiment_synthesized",
        {
            "idea_id": idea.id,
            "treatment_arm": plan.treatment_arm,
            "baselines": plan.baseline_arms,
            "ablations": plan.ablation_arms,
            "seeds": plan.seeds,
        },
    )
    return plan, code

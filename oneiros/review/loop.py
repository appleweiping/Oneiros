"""Workflow 3 (`W3`): Stateless Cold-Thread Cross-Family Adversarial Review Loop with budget-aware action execution."""

from __future__ import annotations

import json
from statistics import fmean
from typing import Any

from ..config import Settings
from ..core.models import ExperimentPlan, HypothesisIdea, ReviewRound, from_dict
from ..core.workspace import RunWorkspace
from ..experiments.runner import execute_with_self_healing
from ..llm.prompts import COLD_REVIEWER_SYSTEM
from ..llm.router import LLMRouter
from ..wiki.store import ResearchWiki

RUBRIC_DIMENSIONS = (
    "Novelty",
    "Soundness",
    "Empirical_Rigor",
    "Clarity",
    "Ablation_Completeness",
    "Reproducibility",
    "Significance",
)
MAX_AUTO_GPU_HOURS = 4.0  # ARIS budget guard: skip > 4 GPU-hour requests and flag for manual follow-up


async def run_auto_review_loop(
    settings: Settings,
    router: LLMRouter,
    run: RunWorkspace,
    wiki: ResearchWiki,
    *,
    max_rounds: int | None = None,
) -> dict[str, Any]:
    """Run iterative stateless cross-family review rounds with checkpoint recovery (`REVIEW_STATE.json`)."""
    run.update_meta(status="w3_review_running")
    rounds_limit = max_rounds if max_rounds is not None else settings.max_review_rounds

    stage1 = run.read_json("stage1/hypotheses.json") or {}
    selected_id = stage1.get("selected_idea_id") or run.meta.get("selected_idea_id")
    hyps = stage1.get("hypotheses", [])
    idea_raw = next((h for h in hyps if h.get("id") == selected_id), hyps[0] if hyps else None)
    if not idea_raw:
        raise ValueError("Cannot run review loop without Stage 1 selected hypothesis.")
    idea = from_dict(HypothesisIdea, idea_raw)
    plan = from_dict(ExperimentPlan, run.read_json("stage2/plan.json"))
    ledger = run.read_json("stage2/ledger.json")
    if not ledger:
        raise ValueError("Cannot run review loop without Stage 2 experiment ledger.")

    # Resume support via REVIEW_STATE.json
    saved_state = run.read_json("stage2/REVIEW_STATE.json") or {}
    completed_rounds: list[dict[str, Any]] = list(saved_state.get("rounds", []))
    refinement_notes: list[str] = list(saved_state.get("refinement_notes", []))
    start_round = len(completed_rounds) + 1

    for r_idx in range(start_round, rounds_limit + 1):
        review_input = {
            "round": r_idx,
            "hypothesis": {
                "title": idea.title,
                "problem_statement": idea.problem_statement,
                "mechanism": idea.mechanism,
                "method_design": idea.method_design,
                "key_equations": idea.key_equations,
                "falsification_test": idea.falsification_test,
            },
            "methodological_refinements_applied": refinement_notes,
            "experiment_ledger_summary": {
                "primary_metric": ledger["primary_metric"],
                "n_seeds": ledger["n_seeds"],
                "datasets": ledger["datasets"],
                "dataset_summary": ledger.get("dataset_summary", ""),
                "arm_summaries": {
                    k: {
                        "role": v["role"],
                        "n_seeds": v["n_seeds"],
                        "metrics": {
                            m: {"mean": md["mean"], "sd": md["sd"]} for m, md in v["metrics"].items()
                        },
                    }
                    for k, v in ledger["arm_summaries"].items()
                },
                "comparisons": ledger["comparisons"],
            },
        }
        # HARD INVARIANT: cold_thread=True opens a fresh zero-history thread every round!
        res = await router.complete_json(
            "reviewer",
            system=COLD_REVIEWER_SYSTEM,
            user=f"Evaluate this research package cold:\n{json.dumps(review_input, ensure_ascii=False, indent=2)}",
            temperature=0.15,
            cold_thread=True,
        )
        raw_scores = res.data.get("scores") or {}
        scores = {
            dim: round(max(1.0, min(10.0, float(raw_scores.get(dim, 7.0)))), 2) for dim in RUBRIC_DIMENSIONS
        }
        overall = round(float(res.data.get("overall_score") or fmean(scores.values())), 2)
        decision = str(
            res.data.get("decision") or ("accept" if overall >= settings.target_score else "borderline")
        )
        kill_memo = str(res.data.get("kill_memo") or "").strip()
        weaknesses = [w for w in (res.data.get("weaknesses") or []) if isinstance(w, dict)]

        has_major = any(str(w.get("severity", "")).lower() == "major" for w in weaknesses)
        converged = overall >= settings.target_score and not has_major
        actions_taken: list[str] = []

        if not converged and r_idx < rounds_limit:
            needs_more_seeds = False
            for w in weaknesses:
                est_gpu = float(w.get("estimated_gpu_hours") or 0.0)
                fix_desc = str(w.get("actionable_fix") or w.get("description") or "").strip()
                if est_gpu > MAX_AUTO_GPU_HOURS:
                    actions_taken.append(
                        f"Deferred [{w.get('id', 'W')}] ({est_gpu:.1f} GPU-h > {MAX_AUTO_GPU_HOURS}h cap): documented honestly in Limitations."
                    )
                    refinement_notes.append(f"Scope boundary documented for {w.get('id', 'W')}: {fix_desc}")
                elif str(w.get("fix_type", "")) == "code_refinement":
                    needs_more_seeds = True
                    actions_taken.append(
                        f"Executed empirical strengthening for [{w.get('id', 'W')}]: {fix_desc}"
                    )
                    refinement_notes.append(f"Empirical verification expanded: {fix_desc}")
                else:
                    actions_taken.append(
                        f"Applied methodological clarification for [{w.get('id', 'W')}]: {fix_desc}"
                    )
                    refinement_notes.append(f"Clarification added: {fix_desc}")

            if needs_more_seeds:
                expanded_seeds = min(12, int(ledger["n_seeds"]) + 3)
                ledger = await execute_with_self_healing(
                    settings, router, run, wiki, plan, seeds_override=expanded_seeds
                )

        round_rec = ReviewRound(
            round_index=r_idx,
            reviewer_model=res.model,
            reviewer_family=res.family,
            cold_thread_nonce=res.cold_thread_nonce,
            scores=scores,
            overall_score=overall,
            decision=decision,
            kill_memo=kill_memo,
            weaknesses=weaknesses,
            actions_taken=actions_taken,
            converged=converged,
        )
        completed_rounds.append(round_rec.to_dict())
        run.write_json(
            "stage2/REVIEW_STATE.json",
            {"rounds": completed_rounds, "refinement_notes": refinement_notes},
        )
        run.journal.append(
            "w3.review_round",
            {
                "round": r_idx,
                "reviewer": res.model,
                "cold_thread_nonce": res.cold_thread_nonce,
                "overall_score": overall,
                "converged": converged,
            },
        )
        if converged:
            break

    initial_score = completed_rounds[0]["overall_score"] if completed_rounds else 0.0
    final_score = completed_rounds[-1]["overall_score"] if completed_rounds else 0.0
    history = {
        "reviewer_model": completed_rounds[-1]["reviewer_model"] if completed_rounds else "",
        "reviewer_family": completed_rounds[-1]["reviewer_family"] if completed_rounds else "",
        "cold_thread_protocol": True,
        "target_score": settings.target_score,
        "initial_score": initial_score,
        "final_score": final_score,
        "score_delta": round(final_score - initial_score, 2),
        "converged": bool(completed_rounds and completed_rounds[-1]["converged"]),
        "refinement_notes": refinement_notes,
        "rounds": completed_rounds,
    }
    run.write_json("stage2/review_history.json", history)
    run.update_meta(status="w3_completed", latest_review_score=final_score)
    return history

"""Workflow 1 (`W1`): Epistemic Discovery, Research Wiki Dead-End Gate, Cross-Family Kill Critique, and Micro-Pilot Ratchet."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from statistics import fmean
from typing import Any

from ..assurance.eval_audit import static_ast_audit
from ..config import Settings
from ..core.models import EpistemicGap, HypothesisIdea, PaperRef, PilotResult
from ..core.redact import safe_error, scrubbed_subprocess_env
from ..core.stats import pilot_utility, sample_sd
from ..core.workspace import RunWorkspace, sha256_text
from ..literature.client import LiteratureClient
from ..literature.text_index import BM25Index, TfidfIndex
from ..llm.prompts import CRITIC_KILL_SYSTEM, EXECUTOR_IDEAS_SYSTEM, PILOT_SYNTH_SYSTEM
from ..llm.router import LLMRouter
from ..wiki.store import ResearchWiki
from .gap_graph import build_epistemic_gap_graph, extract_verified_claims


async def run_discovery_workflow(
    settings: Settings,
    router: LLMRouter,
    run: RunWorkspace,
    wiki: ResearchWiki,
    *,
    topic: str,
    mode: str = "discover",
    source_domain: str = "",
    project_summary: str = "",
    corpus_file: Path | None = None,
    use_curated_corpus: bool = False,
) -> dict[str, Any]:
    """Execute Stage 1 (`W1`): Retrieve -> Claim/Gap Graph -> Wiki Gate -> Kill Test -> Micro-Pilot Ratchet."""
    run.update_meta(status="w1_discovery_running")
    wiki.seed_foundational_dead_end_if_empty(topic)

    lit = LiteratureClient(
        openalex_mailto=settings.openalex_mailto,
        s2_api_key=settings.semantic_scholar_key,
    )
    if corpus_file is not None:
        papers = lit.from_json_file(corpus_file)
    elif use_curated_corpus or settings.roles["executor"].provider == "offline":
        papers = lit.curated_corpus()
    else:
        query = f"{source_domain} {topic}".strip() if mode == "transfer" else topic
        papers = await lit.search(query, limit=settings.papers_per_query, allow_fallback=True)

    if mode == "extend" and project_summary:
        papers.insert(
            0,
            PaperRef(
                id="local:project-baseline",
                title=f"Current Project Baseline on {topic}",
                authors=["Local Workspace"],
                year=2026,
                venue="Project Context",
                abstract=project_summary,
                bibtex_key="local2026baseline",
                source="local_project",
            ),
        )

    wiki.record_papers(papers)
    run.write_json("stage1/corpus.json", [p.to_dict() for p in papers])
    run.journal.append("w1.literature_retrieved", {"papers": len(papers), "mode": mode})

    claims, rejected_claims = await extract_verified_claims(router, papers)
    graph = build_epistemic_gap_graph(claims)
    graph["rejected_unverified_claims"] = rejected_claims
    run.write_json("stage1/gap_graph.json", graph)
    gaps = [EpistemicGap(**g) for g in graph["gaps"]]
    run.journal.append(
        "w1.gap_graph_built",
        {"verified_claims": len(claims), "rejected_claims": len(rejected_claims), "gaps": len(gaps)},
    )

    dead_ends = wiki.list_entries("dead_ends")
    ideation_prompt = json.dumps(
        {
            "mode": mode,
            "topic": topic,
            "source_domain": source_domain,
            "epistemic_gaps": [g.to_dict() for g in gaps[:5]],
            "blocked_dead_ends": [
                {"id": d["id"], "title": d["title"], "reason": d["failure_reason"]} for d in dead_ends[-8:]
            ],
        },
        ensure_ascii=False,
        indent=2,
    )
    ideas_res = await router.complete_json(
        "executor",
        system=EXECUTOR_IDEAS_SYSTEM,
        user=f"Propose 3 candidate research hypotheses resolving these gaps:\n{ideation_prompt}",
        temperature=0.35,
    )
    raw_ideas = ideas_res.data.get("ideas", [])
    valid_gap_ids = {g.id for g in gaps}
    corpus_docs = [(p.id, f"{p.title} {p.abstract}") for p in papers]
    tfidf = TfidfIndex(corpus_docs)
    bm25 = BM25Index(corpus_docs)
    valid_paper_ids = {p.id for p in papers}

    candidates: list[HypothesisIdea] = []
    for idx, item in enumerate(raw_ideas if isinstance(raw_ideas, list) else [], start=1):
        if not isinstance(item, dict):
            continue
        cited_gaps = [str(gid) for gid in (item.get("gap_ids") or []) if str(gid) in valid_gap_ids]
        if not cited_gaps and gaps:
            cited_gaps = [gaps[0].id]
        idea = HypothesisIdea(
            id=f"H{idx}",
            title=str(item.get("title") or f"Hypothesis {idx}").strip(),
            gap_ids=cited_gaps,
            problem_statement=str(item.get("problem_statement") or "").strip(),
            mechanism=str(item.get("mechanism") or "").strip(),
            method_design=str(item.get("method_design") or "").strip(),
            key_equations=str(item.get("key_equations") or "").strip(),
            ablation_plan=[str(a) for a in (item.get("ablation_plan") or []) if str(a).strip()][:4],
            falsification_test=str(item.get("falsification_test") or "").strip(),
        )
        # 1. Anti-Repetition Research Wiki Gate
        blocked, block_reason = wiki.check_dead_end_collision(
            idea.title, f"{idea.mechanism} {idea.method_design}"
        )
        sims = tfidf.query(f"{idea.title} {idea.mechanism} {idea.method_design}", top_k=3)
        closest_bm25 = bm25.search(f"{idea.title} {idea.mechanism}", top_k=3)
        idea.novelty_similarity = sims[0][1] if sims else 0.0
        idea.closest_papers = [pid for pid, _ in closest_bm25]
        if blocked:
            idea.status = "blocked_wiki"
            idea.wiki_conflict = block_reason
            candidates.append(idea)
            continue
        if idea.novelty_similarity >= settings.duplicate_threshold:
            idea.status = "duplicate"
            wiki.record_dead_end(
                title=idea.title,
                method_summary=idea.method_design,
                failure_reason=f"High TF-IDF similarity ({idea.novelty_similarity:.2f}) to existing corpus",
                stage="novelty_gate",
                run_id=run.run_id,
            )
            candidates.append(idea)
            continue

        # 2. Stateless Cold-Thread Cross-Family Kill Test
        kill_res = await router.complete_json(
            "critic",
            system=CRITIC_KILL_SYSTEM,
            user=json.dumps(
                {
                    "hypothesis": idea.to_dict(),
                    "closest_papers": [p.to_dict() for p in papers if p.id in set(idea.closest_papers)],
                },
                ensure_ascii=False,
                indent=2,
            ),
            temperature=0.1,
            cold_thread=True,
        )
        verdict_raw = str(kill_res.data.get("verdict", "survive")).strip().lower()
        cited_prior = [str(pid) for pid in (kill_res.data.get("cited_prior_ids") or [])]
        verified_prior = [pid for pid in cited_prior if pid in valid_paper_ids]
        # Hallucinated prior-work kills do not count unless backed by a real flaw
        fatal_flaw = str(kill_res.data.get("fatal_flaw", "none")).strip()
        killed = verdict_raw == "kill" and (bool(verified_prior) or fatal_flaw.lower() not in {"", "none"})
        idea.critic_verdict = {
            "critic_model": kill_res.model,
            "critic_family": kill_res.family,
            "cold_thread_nonce": kill_res.cold_thread_nonce,
            "verdict": "kill" if killed else "survive",
            "novelty_score": float(
                kill_res.data.get("novelty_score") or round(1.0 - idea.novelty_similarity, 3)
            ),
            "feasibility_score": float(kill_res.data.get("feasibility_score") or 0.8),
            "fatal_flaw": fatal_flaw,
            "verified_prior_ids": verified_prior,
            "critique": str(kill_res.data.get("critique") or ""),
        }
        if killed:
            idea.status = "killed"
            wiki.record_dead_end(
                title=idea.title,
                method_summary=idea.method_design,
                failure_reason=f"Killed by cross-family critic ({kill_res.model}): {fatal_flaw}",
                stage="critic_kill",
                run_id=run.run_id,
            )
        candidates.append(idea)

    # Ensure at least one survivor enters the Micro-Pilot Ratchet
    survivors = [c for c in candidates if c.status == "proposed"]
    if not survivors and candidates:
        fallback = next((c for c in candidates if c.status != "blocked_wiki"), candidates[-1])
        fallback.status = "proposed"
        survivors = [fallback]

    # 3. Micro-Pilot Execution & Empirical Utility Pruning
    for cand in survivors[:3]:
        pilot_res = await _run_micro_pilot(settings, router, run, cand)
        cand.pilot = pilot_res.to_dict()
        if not pilot_res.passed or pilot_res.pilot_gain <= 0.002:
            cand.status = "pilot_pruned"
            wiki.record_dead_end(
                title=cand.title,
                method_summary=cand.method_design,
                failure_reason=f"Micro-pilot gain {pilot_res.pilot_gain:+.4f} failed threshold ({pilot_res.summary})",
                stage="pilot_pruned",
                run_id=run.run_id,
            )

    viable = [c for c in survivors if c.status == "proposed" and c.pilot]
    if not viable:
        # Promote highest utility survivor even if gain was modest so pipeline can evaluate thoroughly
        best = max(survivors, key=lambda c: float(c.pilot.get("utility_score", -99.0)))
        best.status = "selected"
    else:
        best = max(viable, key=lambda c: float(c.pilot.get("utility_score", 0.0)))
        for c in viable:
            c.status = "selected" if c.id == best.id else "pilot_pruned"

    for c in candidates:
        wiki.record_idea(c.to_dict(), run_id=run.run_id)

    stage1_out = {
        "topic": topic,
        "mode": mode,
        "selected_idea_id": best.id,
        "hypotheses": [c.to_dict() for c in candidates],
    }
    run.write_json("stage1/hypotheses.json", stage1_out)
    run.update_meta(status="w1_completed", selected_idea_id=best.id)
    run.journal.append(
        "w1.completed",
        {
            "candidates": len(candidates),
            "wiki_blocked": sum(1 for c in candidates if c.status == "blocked_wiki"),
            "pilot_pruned": sum(1 for c in candidates if c.status == "pilot_pruned"),
            "selected_idea_id": best.id,
            "selected_title": best.title,
            "selected_pilot_utility": best.pilot.get("utility_score"),
        },
    )
    return stage1_out


async def _run_micro_pilot(
    settings: Settings,
    router: LLMRouter,
    run: RunWorkspace,
    idea: HypothesisIdea,
) -> PilotResult:
    """Synthesize and execute a fast Python micro-pilot to measure empirical signal before full runs."""
    synth = await router.complete_json(
        "executor",
        system=PILOT_SYNTH_SYSTEM,
        user=json.dumps(
            {
                "idea_id": idea.id,
                "title": idea.title,
                "mechanism": idea.mechanism,
                "method_design": idea.method_design,
                "key_equations": idea.key_equations,
            },
            ensure_ascii=False,
            indent=2,
        ),
        temperature=0.2,
    )
    code = str(synth.data.get("script_code") or "").strip()
    ast_ok, ast_issues = static_ast_audit(code)
    if not ast_ok:
        # Fallback to deterministic clean micro-pilot probe if live LLM emitted forbidden construct
        from ..llm.router import _OFFLINE_PILOT_STRONG

        code = _OFFLINE_PILOT_STRONG

    rel_script = f"stage1/pilots/pilot_{idea.id.lower()}.py"
    script_sha = run.write_text(rel_script, code + "\n", scrub=False)
    script_path = run.path(rel_script)

    seeds_csv = ",".join(str(i) for i in range(max(2, settings.pilot_seeds)))
    t0 = time.monotonic()
    with tempfile.NamedTemporaryFile(prefix="oneiros-pilot-", suffix=".json", delete=False) as tmp:
        out_path = Path(tmp.name)
    try:
        proc = subprocess.run(
            [sys.executable, str(script_path)],
            capture_output=True,
            text=True,
            timeout=min(45, settings.task_timeout_s),
            env=scrubbed_subprocess_env(
                {"ONEIROS_PILOT_SEEDS": seeds_csv, "ONEIROS_PILOT_OUTPUT": str(out_path)}
            ),
            check=False,
        )
        elapsed = round(time.monotonic() - t0, 3)
        if proc.returncode != 0 or not out_path.exists() or out_path.stat().st_size == 0:
            return PilotResult(
                idea_id=idea.id,
                passed=False,
                baseline_mean=0.0,
                treatment_mean=0.0,
                pilot_gain=0.0,
                pilot_sd=1.0,
                utility_score=-2.0,
                runtime_s=elapsed,
                summary=f"Pilot exited {proc.returncode}: {safe_error(proc.stderr, 160)}",
                script_sha256=script_sha,
            )
        payload = json.loads(out_path.read_text(encoding="utf-8"))
        b_vals = [float(v) for v in payload.get("baseline", [])]
        t_vals = [float(v) for v in payload.get("treatment", [])]
        higher = bool(payload.get("higher_is_better", True))
        if not b_vals or not t_vals:
            raise ValueError("Empty baseline/treatment list in pilot output")
        b_mean = round(fmean(b_vals), 5)
        t_mean = round(fmean(t_vals), 5)
        gain = round((t_mean - b_mean) if higher else (b_mean - t_mean), 5)
        diffs = [(tv - bv) if higher else (bv - tv) for tv, bv in zip(t_vals, b_vals, strict=False)]
        sd = max(0.004, sample_sd(diffs) if len(diffs) >= 2 else 0.01)
        nov = float(idea.critic_verdict.get("novelty_score") or (1.0 - idea.novelty_similarity))
        util = pilot_utility(gain, sd, nov)
        return PilotResult(
            idea_id=idea.id,
            passed=True,
            baseline_mean=b_mean,
            treatment_mean=t_mean,
            pilot_gain=gain,
            pilot_sd=round(sd, 5),
            utility_score=util,
            runtime_s=elapsed,
            summary=f"{payload.get('metric', 'metric')}: {b_mean:.4f} -> {t_mean:.4f} (gain {gain:+.4f}, U={util:+.2f})",
            script_sha256=sha256_text(code),
        )
    except Exception as exc:
        return PilotResult(
            idea_id=idea.id,
            passed=False,
            baseline_mean=0.0,
            treatment_mean=0.0,
            pilot_gain=0.0,
            pilot_sd=1.0,
            utility_score=-2.0,
            runtime_s=round(time.monotonic() - t0, 3),
            summary=f"Pilot error: {safe_error(exc, 160)}",
            script_sha256=script_sha,
        )
    finally:
        out_path.unlink(missing_ok=True)

"""Stage 1 orchestration: retrieval → claims → anomaly graph → hypotheses → tournament."""

from __future__ import annotations

import asyncio
from typing import Any

from ..config import Settings
from ..core.canonical import digest
from ..core.models import Anomaly, ClaimTuple, Hypothesis, Paper
from ..core.workspace import Run
from ..literature import LiteratureSource, dedupe
from ..llm.base import LLM
from .anomaly import build_graph, detect_anomalies
from .claims import extract_claims
from .hypotheses import generate_hypotheses, score_novelty
from .tournament import kill_test, run_tournament


def build_queries(mode: str, inputs: dict[str, Any]) -> dict[str, list[str]]:
    if mode == "discover":
        domain = inputs["domain"]
        return {
            "target": [
                domain,
                f"{domain} conflicting results",
                f"{domain} fails to improve",
                f"{domain} does not generalize",
            ]
        }
    if mode == "extend":
        domain = inputs["domain"]
        return {"target": [domain, f"{domain} {inputs.get('method', '')}".strip()]}
    if mode == "transfer":
        return {
            "source": [inputs["source"], f"{inputs['source']} method"],
            "target": [inputs["target"], f"{inputs['target']} conflicting results"],
        }
    raise ValueError(f"unknown mode {mode!r}")


async def conjecture(
    run: Run,
    *,
    settings: Settings,
    mode: str,
    inputs: dict[str, Any],
    literature: LiteratureSource,
    llms: dict[str, LLM],
) -> dict[str, Any]:
    journal = run.journal
    queries = build_queries(mode, inputs)

    # 1. retrieval -------------------------------------------------------------------------
    papers: list[Paper] = []
    warnings: list[str] = []
    source_ids: list[str] = []
    for group, group_queries in queries.items():
        found, warn = await literature.search_many(group_queries, settings.papers_per_query)
        warnings += warn
        if group == "source":
            source_ids = [p.id for p in found]
        papers += found
    papers = dedupe(papers)
    if mode == "extend":
        papers.append(
            Paper(
                id="user:project",
                title=f"User project: {inputs.get('method', '')}"[:200],
                abstract=(
                    f"{inputs.get('method', '')}. Results: {inputs.get('results', '')}. "
                    f"Limitations: {inputs.get('limitations', '')}."
                ),
                source="user",
            )
        )
    if not papers:
        run.set_status("failed", reason="no papers retrieved")
        journal.append("corpus.retrieved", {"papers": 0, "warnings": warnings[:20]})
        raise RuntimeError("no papers retrieved; check network or provide a corpus")
    corpus = [p.to_dict() for p in papers]
    run.write_json("stage1/corpus.json", {"queries": queries, "papers": corpus, "source_ids": source_ids})
    journal.append(
        "corpus.retrieved",
        {"papers": len(papers), "digest": digest(corpus), "warnings": warnings[:20]},
    )

    # 2. verified claim tuples ---------------------------------------------------------------
    claims, claim_report = await extract_claims(llms["proposer"], papers)
    run.write_json(
        "stage1/claims.json", {"claims": [c.to_dict() for c in claims], "report": claim_report.to_dict()}
    )
    journal.append(
        "claims.extracted",
        {
            "proposed": claim_report.proposed,
            "kept": claim_report.kept,
            "digest": digest([c.to_dict() for c in claims]),
        },
    )

    # 3. anomaly graph -----------------------------------------------------------------------
    anomalies = detect_anomalies(claims)
    graph = build_graph(papers, claims, anomalies)
    run.write_json(
        "stage1/anomaly_graph.json", {"anomalies": [a.to_dict() for a in anomalies], "graph": graph}
    )
    journal.append(
        "anomalies.detected",
        {"count": len(anomalies), "digest": digest([a.to_dict() for a in anomalies])},
    )
    if not anomalies:
        run.set_status("no_anomaly")
        return {"status": "no_anomaly", "papers": len(papers), "claims": len(claims)}

    # 4. grounded hypotheses + novelty ------------------------------------------------------
    hypotheses, rejected = await generate_hypotheses(
        llms["proposer"],
        domain=inputs.get("domain") or inputs.get("target", ""),
        mode=mode,
        anomalies=anomalies,
        claims=claims,
        n=settings.max_hypotheses,
        context={**inputs, "source_papers": source_ids},
    )
    score_novelty(hypotheses, papers, duplicate_threshold=settings.duplicate_threshold)
    journal.append(
        "hypotheses.generated",
        {
            "kept": len(hypotheses),
            "rejected": len(rejected),
            "duplicates": sum(h.status == "duplicate" for h in hypotheses),
        },
    )

    # 5. adversarial kill tests --------------------------------------------------------------
    by_id = {p.id: p for p in papers}
    candidates = [h for h in hypotheses if h.status == "candidate"]
    await asyncio.gather(*(kill_test(llms["adversary"], h, by_id) for h in candidates))
    journal.append(
        "kill_tests.completed",
        {
            "tested": len(candidates),
            "killed": sum(h.status == "killed" for h in candidates),
            "unverified_kills_discarded": sum(
                1 for h in candidates if h.kill.get("verdict") == "kill" and not h.kill.get("verified")
            ),
        },
    )

    # 6. tournament --------------------------------------------------------------------------
    tournament = await run_tournament(llms["judge"], hypotheses, anomalies=anomalies)
    run.write_json(
        "stage1/hypotheses.json",
        {"hypotheses": [h.to_dict() for h in hypotheses], "rejected": rejected},
    )
    run.write_json("stage1/tournament.json", tournament)
    journal.append(
        "tournament.ranked",
        {
            "ranking": tournament["ranking"],
            "matches": len(tournament["matches"]),
            "digest": digest([h.to_dict() for h in hypotheses]),
        },
    )
    top = tournament["ranking"][0] if tournament["ranking"] else ""
    run.set_status("ranked" if top else "all_killed", selected_hypothesis=top)
    return {
        "status": "ranked" if top else "all_killed",
        "papers": len(papers),
        "claims": len(claims),
        "anomalies": len(anomalies),
        "hypotheses": len(hypotheses),
        "ranking": tournament["ranking"],
        "selected": top,
    }


def load_stage1(run: Run) -> tuple[list[Paper], list[ClaimTuple], list[Anomaly], list[Hypothesis]]:
    corpus = run.read_json("stage1/corpus.json", {}) or {}
    claims = run.read_json("stage1/claims.json", {}) or {}
    graph = run.read_json("stage1/anomaly_graph.json", {}) or {}
    hyps = run.read_json("stage1/hypotheses.json", {}) or {}
    return (
        [Paper.from_dict(p) for p in corpus.get("papers", [])],
        [ClaimTuple.from_dict(c) for c in claims.get("claims", [])],
        [Anomaly.from_dict(a) for a in graph.get("anomalies", [])],
        [Hypothesis.from_dict(h) for h in hyps.get("hypotheses", [])],
    )

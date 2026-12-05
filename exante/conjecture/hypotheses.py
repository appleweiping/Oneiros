"""Hypothesis generation (LLM) with deterministic grounding and novelty checks."""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from ..core.models import Anomaly, ClaimTuple, Hypothesis, Paper
from ..llm.base import LLM
from ..textutil import BM25Index, TfidfIndex


def validate_hypotheses(
    raw: Sequence[Any],
    anomalies: Sequence[Anomaly],
    claims: Sequence[ClaimTuple],
    *,
    require_source_claims: bool = False,
) -> tuple[list[Hypothesis], list[dict[str, Any]]]:
    """Keep only hypotheses that cite existing anomalies (and source claims in transfer mode)."""

    anomaly_ids = {a.id for a in anomalies}
    claim_ids = {c.id for c in claims}
    kept: list[Hypothesis] = []
    rejected: list[dict[str, Any]] = []
    for item in raw:
        if not isinstance(item, dict):
            rejected.append({"reason": "not an object"})
            continue
        title = " ".join(str(item.get("title", "")).split())[:200]
        cited = [str(x) for x in item.get("anomaly_ids", []) if isinstance(x, (str, int))]
        sources = [str(x) for x in item.get("source_claim_ids", []) if isinstance(x, (str, int))]
        statement = " ".join(str(item.get("statement", "")).split())
        reason = ""
        if not title or not statement:
            reason = "missing title or statement"
        elif not cited:
            reason = "cites no anomaly (ungrounded conjecture)"
        elif any(a not in anomaly_ids for a in cited):
            reason = f"cites unknown anomaly ids {sorted(set(cited) - anomaly_ids)}"
        elif require_source_claims and not sources:
            reason = "transfer hypothesis cites no source-domain claim"
        elif any(s not in claim_ids for s in sources):
            reason = f"cites unknown claim ids {sorted(set(sources) - claim_ids)}"
        if reason:
            rejected.append({"title": title[:80], "reason": reason})
            continue
        kept.append(
            Hypothesis(
                id=f"h{len(kept) + 1}",
                title=title,
                anomaly_ids=sorted(set(cited)),
                mechanism=" ".join(str(item.get("mechanism", "")).split()),
                statement=statement,
                method_sketch=" ".join(str(item.get("method_sketch", "")).split()),
                predicted_observation=" ".join(str(item.get("predicted_observation", "")).split()),
                source_claim_ids=sorted(set(sources)),
            )
        )
    return kept, rejected


async def generate_hypotheses(
    llm: LLM,
    *,
    domain: str,
    mode: str,
    anomalies: Sequence[Anomaly],
    claims: Sequence[ClaimTuple],
    n: int,
    context: dict[str, Any] | None = None,
) -> tuple[list[Hypothesis], list[dict[str, Any]]]:
    claim_by_id = {c.id: c for c in claims}
    payload = {
        "domain": domain,
        "mode": mode,
        "n": n,
        "anomalies": [
            {
                **a.to_dict(),
                "evidence": [
                    {
                        "claim": cid,
                        "paper": claim_by_id[cid].paper_id,
                        "setting": claim_by_id[cid].setting,
                        "direction": claim_by_id[cid].direction,
                        "span": claim_by_id[cid].evidence_span[:300],
                    }
                    for cid in a.pro_claims + a.con_claims
                    if cid in claim_by_id
                ],
            }
            for a in anomalies[:12]
        ],
        "context": context or {},
    }
    if mode == "transfer":
        payload["source_claims"] = [
            c.to_dict() for c in claims if c.paper_id in set((context or {}).get("source_papers", []))
        ][:40]
    response = await llm.complete_json("generate_hypotheses", payload)
    raw = response.get("hypotheses", [])
    return validate_hypotheses(
        raw if isinstance(raw, list) else [],
        anomalies,
        claims,
        require_source_claims=(mode == "transfer"),
    )


def score_novelty(
    hypotheses: Sequence[Hypothesis], papers: Sequence[Paper], *, duplicate_threshold: float, k: int = 5
) -> None:
    """Annotate each hypothesis with TF-IDF max similarity and BM25 closest prior work."""

    docs = [(p.id, p.text()) for p in papers]
    if not docs:
        for h in hypotheses:
            h.novelty = {"max_similarity": 0.0, "closest": [], "duplicate": False}
        return
    tfidf = TfidfIndex(docs)
    bm25 = BM25Index(docs)
    for h in hypotheses:
        sims = tfidf.similarities(h.text())
        closest = bm25.search(h.text(), k=k)
        max_sim = sims[0][1] if sims else 0.0
        h.novelty = {
            "max_similarity": max_sim,
            "most_similar": sims[0][0] if sims else "",
            "closest": [doc_id for doc_id, _ in closest],
            "duplicate": max_sim >= duplicate_threshold,
            "threshold": duplicate_threshold,
        }
        if h.novelty["duplicate"]:
            h.status = "duplicate"

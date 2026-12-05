"""Claim-tuple extraction with verbatim-evidence verification.

The LLM proposes ``(method, setting, metric, direction)`` tuples; a tuple is kept only if its
``evidence_span`` is an exact (whitespace/case-normalised) substring of the cited paper's text
and the cited paper exists in the retrieved corpus. This blocks fabricated findings from ever
reaching the anomaly graph.
"""

from __future__ import annotations

from collections.abc import Sequence
from dataclasses import dataclass, field
from typing import Any

from ..core.models import ClaimTuple, Direction, Paper
from ..llm.base import LLM
from ..textutil import normalize_span

DIRECTIONS = {d.value for d in Direction}


@dataclass
class ClaimReport:
    proposed: int = 0
    kept: int = 0
    rejected: list[dict[str, Any]] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {"proposed": self.proposed, "kept": self.kept, "rejected": self.rejected}


def verify_claims(
    raw_claims: Sequence[dict[str, Any]], papers: dict[str, Paper], *, start_index: int = 0
) -> tuple[list[ClaimTuple], ClaimReport]:
    report = ClaimReport(proposed=len(raw_claims))
    kept: list[ClaimTuple] = []
    seen: set[tuple[str, str, str, str, str]] = set()
    for item in raw_claims:
        if not isinstance(item, dict):
            report.rejected.append({"reason": "not an object"})
            continue
        paper_id = str(item.get("paper_id", "")).strip()
        method = " ".join(str(item.get("method", "")).split())
        setting = " ".join(str(item.get("setting", "")).split())
        metric = " ".join(str(item.get("metric", "")).split())
        direction = str(item.get("direction", "")).strip().lower()
        span = str(item.get("evidence_span", ""))
        reason = ""
        paper = papers.get(paper_id)
        if paper is None:
            reason = "paper_id not in retrieved corpus"
        elif not method or not metric:
            reason = "empty method or metric"
        elif direction not in DIRECTIONS:
            reason = f"invalid direction {direction!r}"
        elif len(normalize_span(span)) < 12:
            reason = "evidence span too short"
        elif normalize_span(span) not in normalize_span(paper.text()):
            reason = "evidence span is not verbatim in the paper text"
        key = (paper_id, method.lower(), setting.lower(), metric.lower(), direction)
        if not reason and key in seen:
            reason = "duplicate claim"
        if reason:
            report.rejected.append({"paper_id": paper_id, "method": method[:80], "reason": reason})
            continue
        seen.add(key)
        kept.append(
            ClaimTuple(
                id=f"c{start_index + len(kept) + 1}",
                paper_id=paper_id,
                method=method,
                setting=setting,
                metric=metric,
                direction=direction,
                evidence_span=" ".join(span.split()),
                verified=True,
            )
        )
    report.kept = len(kept)
    return kept, report


async def extract_claims(
    llm: LLM, papers: Sequence[Paper], *, batch_size: int = 8
) -> tuple[list[ClaimTuple], ClaimReport]:
    by_id = {p.id: p for p in papers}
    total = ClaimReport()
    claims: list[ClaimTuple] = []
    for start in range(0, len(papers), batch_size):
        batch = papers[start : start + batch_size]
        payload = {"papers": [{"id": p.id, "title": p.title, "abstract": p.abstract[:2500]} for p in batch]}
        response = await llm.complete_json("extract_claims", payload)
        raw = response.get("claims", [])
        kept, report = verify_claims(raw if isinstance(raw, list) else [], by_id, start_index=len(claims))
        claims.extend(kept)
        total.proposed += report.proposed
        total.rejected.extend(report.rejected)
    total.kept = len(claims)
    return claims, total

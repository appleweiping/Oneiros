"""Epistemic Gap Graph: verbatim-verified literature claim extraction and contradiction/gap clustering."""

from __future__ import annotations

import json
import math
from typing import Any

from ..core.models import ClaimNode, EpistemicGap, PaperRef
from ..literature.text_index import jaccard, term_set, verify_verbatim_span
from ..llm.prompts import EXECUTOR_CLAIMS_SYSTEM
from ..llm.router import LLMRouter


async def extract_verified_claims(
    router: LLMRouter,
    papers: list[PaperRef],
) -> tuple[list[ClaimNode], list[dict[str, str]]]:
    """Extract empirical claims and retain ONLY claims whose evidence span is verified in the cited paper."""
    by_id = {p.id: p for p in papers}
    corpus_prompt = json.dumps(
        [{"id": p.id, "title": p.title, "year": p.year, "abstract": p.abstract} for p in papers[:16]],
        ensure_ascii=False,
        indent=2,
    )
    res = await router.complete_json(
        "executor",
        system=EXECUTOR_CLAIMS_SYSTEM,
        user=f"Extract empirical method-metric claims with exact verbatim spans from:\n{corpus_prompt}",
        temperature=0.1,
    )
    raw_claims = res.data.get("claims", [])
    kept: list[ClaimNode] = []
    rejected: list[dict[str, str]] = []
    for item in raw_claims if isinstance(raw_claims, list) else []:
        if not isinstance(item, dict):
            continue
        pid = str(item.get("paper_id", "")).strip()
        span = str(item.get("evidence_span", "")).strip()
        paper = by_id.get(pid)
        if paper is None:
            rejected.append({"paper_id": pid, "reason": "cited paper_id not in retrieved corpus"})
            continue
        if not verify_verbatim_span(span, f"{paper.title}. {paper.abstract}"):
            rejected.append({"paper_id": pid, "reason": "evidence_span failed verbatim substring check"})
            continue
        polarity = str(item.get("polarity", "improves")).strip().lower()
        if polarity not in {"improves", "degrades", "limitation", "no_effect"}:
            polarity = "limitation"
        kept.append(
            ClaimNode(
                id=f"CL{len(kept) + 1}",
                paper_id=pid,
                method=str(item.get("method", "Method")).strip(),
                setting=str(item.get("setting", "general")).strip(),
                metric=str(item.get("metric", "performance")).strip(),
                polarity=polarity,
                evidence_span=span,
                verified_verbatim=True,
            )
        )

    # Deterministic fallback extraction if a live LLM was overly conservative on short abstracts
    if len(kept) < 2:
        kept.extend(_deterministic_fallback_claims(papers, existing_len=len(kept)))
    return kept, rejected


def _deterministic_fallback_claims(papers: list[PaperRef], existing_len: int = 0) -> list[ClaimNode]:
    out: list[ClaimNode] = []
    pos_kw = ("improves", "reduces", "guarantees", "outperforms", "mitigate")
    neg_kw = ("degrades", "fails", "poor", "overconfident", "underestimate", "do not automatically")
    for p in papers:
        sentences = [s.strip() for s in p.abstract.replace(". ", ".\n").splitlines() if len(s.strip()) > 30]
        for sent in sentences:
            low = sent.lower()
            pol = ""
            if any(k in low for k in neg_kw):
                pol = "degrades"
            elif any(k in low for k in pos_kw):
                pol = "improves"
            if not pol:
                continue
            metric = (
                "ECE"
                if "calibration" in low
                else ("AURC" if "selective" in low or "risk" in low else "Accuracy")
            )
            method = p.title.split(":")[0][:42]
            out.append(
                ClaimNode(
                    id=f"CL{existing_len + len(out) + 1}",
                    paper_id=p.id,
                    method=method,
                    setting="distribution shift" if "shift" in low else "standard evaluation",
                    metric=metric,
                    polarity=pol,
                    evidence_span=sent.rstrip("."),
                    verified_verbatim=True,
                )
            )
            break
    return out


def build_epistemic_gap_graph(claims: list[ClaimNode]) -> dict[str, Any]:
    """Cluster verified claims with union-find and score cross-paper contradictions & open tradeoffs."""
    n = len(claims)
    parent = list(range(n))

    def find(x: int) -> int:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a: int, b: int) -> None:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    term_cache = [term_set(f"{c.method} {c.metric}") for c in claims]
    metric_cache = [term_set(c.metric) for c in claims]
    for i in range(n):
        for j in range(i + 1, n):
            if jaccard(term_cache[i], term_cache[j]) >= 0.25 or (
                metric_cache[i] and metric_cache[i] == metric_cache[j]
            ):
                union(i, j)

    groups: dict[int, list[ClaimNode]] = {}
    for idx, c in enumerate(claims):
        groups.setdefault(find(idx), []).append(c)

    gaps: list[EpistemicGap] = []
    for cluster in groups.values():
        pros = [c for c in cluster if c.polarity == "improves"]
        cons = [c for c in cluster if c.polarity in {"degrades", "limitation", "no_effect"}]
        papers_involved = sorted({c.paper_id for c in cluster})
        if pros and cons and len(papers_involved) >= 2:
            balance = (2.0 * min(len(pros), len(cons))) / (len(pros) + len(cons))
            severity = round(balance * math.log2(1.0 + len(papers_involved)), 4)
            topic = pros[0].method
            metric = pros[0].metric
            summary = (
                f"{topic} {pros[0].polarity} {metric} in {pros[0].setting} ({pros[0].paper_id}), "
                f"yet {cons[0].polarity} under {cons[0].setting} ({cons[0].paper_id})."
            )
            gaps.append(
                EpistemicGap(
                    id="",
                    topic=topic,
                    metric=metric,
                    gap_type="contradiction",
                    summary=summary,
                    pro_claim_ids=[c.id for c in pros],
                    con_claim_ids=[c.id for c in cons],
                    paper_ids=papers_involved,
                    severity=severity,
                )
            )
        elif cons:
            severity = round(0.65 * math.log2(1.0 + len(papers_involved)), 4)
            gaps.append(
                EpistemicGap(
                    id="",
                    topic=cons[0].method,
                    metric=cons[0].metric,
                    gap_type="shift_degradation",
                    summary=f"Unresolved limitation on {cons[0].metric} under {cons[0].setting}: {cons[0].evidence_span[:140]}",
                    pro_claim_ids=[c.id for c in pros],
                    con_claim_ids=[c.id for c in cons],
                    paper_ids=papers_involved,
                    severity=severity,
                )
            )

    if not gaps and claims:
        papers_involved = sorted({c.paper_id for c in claims})
        gaps.append(
            EpistemicGap(
                id="G1",
                topic=claims[0].method,
                metric=claims[0].metric,
                gap_type="open_tradeoff",
                summary=f"Open methodological gap across {len(papers_involved)} papers on {claims[0].metric}.",
                pro_claim_ids=[c.id for c in claims[:1]],
                con_claim_ids=[c.id for c in claims[1:2]],
                paper_ids=papers_involved,
                severity=round(math.log2(1.0 + len(papers_involved)), 4),
            )
        )

    gaps.sort(key=lambda g: g.severity, reverse=True)
    for idx, g in enumerate(gaps, start=1):
        g.id = f"G{idx}"

    return {
        "claims": [c.to_dict() for c in claims],
        "gaps": [g.to_dict() for g in gaps],
        "mermaid": render_gap_mermaid(claims, gaps),
    }


def render_gap_mermaid(claims: list[ClaimNode], gaps: list[EpistemicGap]) -> str:
    lines = ["flowchart LR"]
    by_id = {c.id: c for c in claims}
    for g in gaps[:5]:
        gid = g.id
        label = f"{g.id}: {g.topic} on {g.metric} (sev={g.severity:.2f})".replace('"', "'")
        lines.append(f'  {gid}["{label}"]')
        for cid in g.pro_claim_ids[:3]:
            if cid in by_id:
                c = by_id[cid]
                clab = f"{c.paper_id}: +{c.metric} ({c.setting[:24]})".replace('"', "'")
                lines.append(f'  {cid}["{clab}"] -->|supports| {gid}')
        for cid in g.con_claim_ids[:3]:
            if cid in by_id:
                c = by_id[cid]
                clab = f"{c.paper_id}: -{c.metric} ({c.setting[:24]})".replace('"', "'")
                lines.append(f'  {cid}["{clab}"] -.->|conflicts| {gid}')
    return "\n".join(lines)

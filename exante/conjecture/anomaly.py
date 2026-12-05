"""Deterministic anomaly graph.

Verified claims are grouped by (method, metric) similarity with union-find. A group becomes an
*anomaly* when it contains at least one ``improves`` claim and at least one ``degrades`` /
``no_effect`` claim coming from different papers. Severity rewards balanced, well-supported
conflicts:

    severity = (2 * min(|P|, |C|) / (|P| + |C|)) * log2(1 + #papers)
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from typing import Any

from ..core.models import Anomaly, ClaimTuple, Paper
from ..textutil import jaccard, term_set

METHOD_SIM = 0.5
METRIC_SIM = 0.5


class _UnionFind:
    def __init__(self, n: int):
        self.parent = list(range(n))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def _same_topic(a: ClaimTuple, b: ClaimTuple) -> bool:
    return (
        jaccard(term_set(a.method), term_set(b.method)) >= METHOD_SIM
        and jaccard(term_set(a.metric), term_set(b.metric)) >= METRIC_SIM
    )


def detect_anomalies(claims: Sequence[ClaimTuple]) -> list[Anomaly]:
    verified = [c for c in claims if c.verified]
    uf = _UnionFind(len(verified))
    for i in range(len(verified)):
        for j in range(i + 1, len(verified)):
            if _same_topic(verified[i], verified[j]):
                uf.union(i, j)
    groups: dict[int, list[ClaimTuple]] = {}
    for index, claim in enumerate(verified):
        groups.setdefault(uf.find(index), []).append(claim)

    anomalies: list[Anomaly] = []
    for members in groups.values():
        pro = [c for c in members if c.direction == "improves"]
        con = [c for c in members if c.direction in {"degrades", "no_effect"}]
        if not pro or not con:
            continue
        papers = sorted({c.paper_id for c in members})
        if len({c.paper_id for c in pro} | {c.paper_id for c in con}) < 2:
            continue  # a single paper reporting mixed results is not a cross-study anomaly
        balance = 2 * min(len(pro), len(con)) / (len(pro) + len(con))
        severity = round(balance * math.log2(1 + len(papers)), 4)
        method = max(members, key=lambda c: (len(c.method), c.method)).method
        metric = max(members, key=lambda c: (len(c.metric), c.metric)).metric
        pro_settings = sorted({c.setting for c in pro if c.setting})
        con_settings = sorted({c.setting for c in con if c.setting})
        summary = (
            f"'{method}' is reported to improve {metric}"
            + (f" in {', '.join(pro_settings)}" if pro_settings else "")
            + " but to degrade it or have no effect"
            + (f" in {', '.join(con_settings)}" if con_settings else "")
            + "."
        )
        anomalies.append(
            Anomaly(
                id="",
                method=method,
                metric=metric,
                settings=sorted(set(pro_settings) | set(con_settings)),
                pro_claims=[c.id for c in pro],
                con_claims=[c.id for c in con],
                papers=papers,
                severity=severity,
                summary=summary,
            )
        )
    anomalies.sort(key=lambda a: (-a.severity, a.method, a.metric))
    for index, anomaly in enumerate(anomalies, start=1):
        anomaly.id = f"a{index}"
    return anomalies


def build_graph(
    papers: Sequence[Paper], claims: Sequence[ClaimTuple], anomalies: Sequence[Anomaly]
) -> dict[str, Any]:
    """Node/edge view (papers → claims → anomalies) for the API, UI and Mermaid export."""

    claim_ids = {c.id for c in claims}
    used_papers = {c.paper_id for c in claims}
    nodes = [{"id": p.id, "type": "paper", "label": p.title[:90]} for p in papers if p.id in used_papers]
    nodes += [
        {"id": c.id, "type": "claim", "label": f"{c.method} → {c.metric} ({c.direction})"} for c in claims
    ]
    nodes += [
        {"id": a.id, "type": "anomaly", "label": a.summary[:140], "severity": a.severity} for a in anomalies
    ]
    edges = [{"source": c.paper_id, "target": c.id, "type": "reports"} for c in claims]
    for a in anomalies:
        edges += [
            {"source": cid, "target": a.id, "type": "supports"} for cid in a.pro_claims if cid in claim_ids
        ]
        edges += [
            {"source": cid, "target": a.id, "type": "contradicts"} for cid in a.con_claims if cid in claim_ids
        ]
    return {"nodes": nodes, "edges": edges}


def graph_to_mermaid(graph: dict[str, Any]) -> str:
    def node_id(raw: str) -> str:
        return "n_" + "".join(ch if ch.isalnum() else "_" for ch in raw)

    def label(text: str) -> str:
        return text.replace('"', "'")[:60]

    lines = ["flowchart LR"]
    for node in graph["nodes"]:
        shape = {"paper": ('["', '"]'), "claim": ('("', '")'), "anomaly": ('{{"', '"}}')}[node["type"]]
        lines.append(f"  {node_id(node['id'])}{shape[0]}{label(node['label'])}{shape[1]}")
    for edge in graph["edges"]:
        arrow = {"reports": "-->", "supports": "-- supports -->", "contradicts": "-. contradicts .->"}[
            edge["type"]
        ]
        lines.append(f"  {node_id(edge['source'])} {arrow} {node_id(edge['target'])}")
    return "\n".join(lines)

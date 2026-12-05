"""Adversarial kill tests and a Bradley–Terry hypothesis tournament.

* Kill test: a *different-family* adversary tries to kill each hypothesis. A ``prior_work``
  kill only counts if every cited ID exists in the retrieved corpus; otherwise the kill is
  recorded as ``unverified`` and discarded (hallucinated citations cannot kill ideas).
* Tournament: survivors are compared pairwise by the judge, each pair in BOTH presentation
  orders. Inconsistent verdicts count as a tie (position-bias guard). Strengths are fitted with
  the Bradley–Terry MM algorithm (Hunter, 2004) with one virtual tie against a unit-strength
  phantom player as a prior, so undefeated players keep finite strength.
"""

from __future__ import annotations

import itertools
import random
from collections.abc import Sequence
from typing import Any

from ..core.models import Anomaly, Hypothesis, Paper
from ..llm.base import LLM

KILL_FLAWS = {"prior_work", "unfalsifiable", "confounded", "infeasible", "none"}


async def kill_test(adversary: LLM, h: Hypothesis, papers: dict[str, Paper]) -> dict[str, Any]:
    prior = [papers[pid] for pid in h.novelty.get("closest", []) if pid in papers]
    payload = {
        "hypothesis": {
            "title": h.title,
            "statement": h.statement,
            "mechanism": h.mechanism,
            "method_sketch": h.method_sketch,
            "predicted_observation": h.predicted_observation,
        },
        "prior_work": [{"id": p.id, "title": p.title, "abstract": p.abstract[:1200]} for p in prior],
    }
    response = await adversary.complete_json("kill_test", payload)
    verdict = str(response.get("verdict", "")).lower()
    flaw = str(response.get("flaw_type", "none")).lower()
    cited = [str(x) for x in response.get("closest_prior_ids", []) if isinstance(x, (str, int))]
    argument = " ".join(str(response.get("argument", "")).split())[:2000]
    record: dict[str, Any] = {
        "verdict": verdict if verdict in {"kill", "survive"} else "survive",
        "flaw_type": flaw if flaw in KILL_FLAWS else "none",
        "argument": argument,
        "cited_ids": cited,
        "verified": True,
        "adversary": f"{adversary.spec.provider}:{adversary.spec.model}",
    }
    if record["verdict"] == "kill":
        unknown = [c for c in cited if c not in papers]
        if record["flaw_type"] == "prior_work" and (not cited or unknown):
            record.update(verified=False, discarded_reason=f"unverifiable citations {unknown or '[]'}")
        elif not argument:
            record.update(verified=False, discarded_reason="kill without an argument")
    accepted_kill = record["verdict"] == "kill" and record["verified"]
    h.kill = record
    h.status = "killed" if accepted_kill else "survived"
    return record


def schedule_pairs(ids: Sequence[str], *, max_round_robin: int = 8, k: int = 4, seed: int = 0):
    ids = list(ids)
    if len(ids) <= max_round_robin:
        return list(itertools.combinations(ids, 2))
    rng = random.Random(seed)
    pairs: set[tuple[str, str]] = set()
    for hid in ids:
        others = [o for o in ids if o != hid]
        for other in rng.sample(others, min(k, len(others))):
            pairs.add(tuple(sorted((hid, other))))  # type: ignore[arg-type]
    return sorted(pairs)


def bradley_terry(
    ids: Sequence[str], results: Sequence[tuple[str, str, float]], *, iters: int = 500
) -> dict[str, float]:
    """Fit BT strengths. ``results`` items are ``(a, b, score_a)`` with score_a ∈ {0, .5, 1}."""

    wins = {i: 0.5 for i in ids}  # prior: one virtual tie vs phantom (strength 1)
    games: dict[tuple[str, str], float] = {}
    for a, b, score in results:
        wins[a] += score
        wins[b] += 1.0 - score
        key = tuple(sorted((a, b)))
        games[key] = games.get(key, 0.0) + 1.0  # type: ignore[index]
    strength = {i: 1.0 for i in ids}
    for _ in range(iters):
        new = {}
        for i in ids:
            denom = 1.0 / (strength[i] + 1.0)  # phantom game
            for (a, b), n in games.items():
                if i in (a, b):
                    denom += n / (strength[a] + strength[b])
            new[i] = wins[i] / denom
        # The phantom player (strength fixed at 1) anchors the scale; no re-normalisation.
        delta = max(abs(new[i] - strength[i]) for i in ids) if ids else 0.0
        strength = new
        if delta < 1e-10:
            break
    return {i: round(v, 6) for i, v in strength.items()}


async def run_tournament(
    judge: LLM,
    hypotheses: Sequence[Hypothesis],
    *,
    anomalies: Sequence[Anomaly] = (),
    seed: int = 0,
) -> dict[str, Any]:
    alive = [h for h in hypotheses if h.status == "survived"]
    by_id = {h.id: h for h in alive}
    anomaly_by_id = {a.id: a for a in anomalies}

    def view(h: Hypothesis) -> dict[str, Any]:
        return {
            "title": h.title,
            "statement": h.statement,
            "mechanism": h.mechanism,
            "anomaly_ids": h.anomaly_ids,
            "anomalies": [
                {"id": a, "summary": anomaly_by_id[a].summary, "severity": anomaly_by_id[a].severity}
                for a in h.anomaly_ids
                if a in anomaly_by_id
            ],
            "novelty_max_similarity": h.novelty.get("max_similarity"),
            "predicted_observation": h.predicted_observation,
        }

    matches = []
    results: list[tuple[str, str, float]] = []
    for a, b in schedule_pairs(list(by_id), seed=seed):
        first = await judge.complete_json("judge_pair", {"A": view(by_id[a]), "B": view(by_id[b])})
        second = await judge.complete_json("judge_pair", {"A": view(by_id[b]), "B": view(by_id[a])})
        w1 = {"A": a, "B": b}.get(str(first.get("winner", "")).upper(), "tie")
        w2 = {"A": b, "B": a}.get(str(second.get("winner", "")).upper(), "tie")
        if w1 == w2 and w1 != "tie":
            score = 1.0 if w1 == a else 0.0
            outcome = w1
        else:
            score, outcome = 0.5, "tie"
        results.append((a, b, score))
        matches.append(
            {
                "a": a,
                "b": b,
                "order_ab": w1,
                "order_ba": w2,
                "outcome": outcome,
                "position_consistent": w1 == w2,
                "reasons": [str(first.get("reason", ""))[:400], str(second.get("reason", ""))[:400]],
            }
        )
    strengths = bradley_terry(list(by_id), results)
    ranking = sorted(by_id, key=lambda i: (-strengths.get(i, 0.0), i))
    for rank, hid in enumerate(ranking, start=1):
        by_id[hid].strength = strengths[hid]
        by_id[hid].rank = rank
    return {
        "matches": matches,
        "strengths": strengths,
        "ranking": ranking,
        "judge": f"{judge.spec.provider}:{judge.spec.model}",
        "position_consistency": (
            round(sum(m["position_consistent"] for m in matches) / len(matches), 4) if matches else None
        ),
    }

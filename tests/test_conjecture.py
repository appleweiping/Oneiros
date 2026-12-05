from __future__ import annotations

from exante.config import RoleSpec
from exante.conjecture.anomaly import detect_anomalies
from exante.conjecture.claims import verify_claims
from exante.conjecture.hypotheses import score_novelty, validate_hypotheses
from exante.conjecture.tournament import bradley_terry, kill_test, run_tournament
from exante.core.models import Anomaly, ClaimTuple, Hypothesis, Paper
from exante.llm.base import LLM
from exante.textutil import BM25Index, TfidfIndex

PAPERS = {
    "p1": Paper("p1", "Reranking helps", "Reranking improves accuracy on short contexts."),
    "p2": Paper("p2", "Reranking hurts", "Reranking degrades accuracy on long contexts."),
}


class FakeLLM(LLM):
    """Returns canned responses per task (in call order)."""

    def __init__(self, responses):
        super().__init__(RoleSpec("adversary", "scripted", "fake"))
        self.responses = responses

    async def complete_json(self, task, payload):
        self.calls += 1
        value = self.responses[task]
        return value(payload) if callable(value) else value

    async def _complete(self, system, user):  # pragma: no cover
        raise NotImplementedError


def claim(cid, paper, direction, setting):
    return ClaimTuple(cid, paper, "Reranking", setting, "accuracy", direction, "span", verified=True)


def test_verify_claims_requires_verbatim_span():
    raw = [
        {
            "paper_id": "p1",
            "method": "Reranking",
            "setting": "short",
            "metric": "accuracy",
            "direction": "improves",
            "evidence_span": "Reranking improves accuracy on short contexts.",
        },
        {
            "paper_id": "p1",
            "method": "Reranking",
            "setting": "all",
            "metric": "accuracy",
            "direction": "improves",
            "evidence_span": "Reranking improves accuracy everywhere always.",
        },
        {
            "paper_id": "ghost",
            "method": "X",
            "setting": "",
            "metric": "y",
            "direction": "improves",
            "evidence_span": "a fabricated finding sentence",
        },
    ]
    kept, report = verify_claims(raw, PAPERS)
    assert [c.setting for c in kept] == ["short"]
    reasons = {r["reason"] for r in report.rejected}
    assert "evidence span is not verbatim in the paper text" in reasons
    assert "paper_id not in retrieved corpus" in reasons


def test_anomaly_needs_conflict_across_papers():
    anomalies = detect_anomalies(
        [claim("c1", "p1", "improves", "short"), claim("c2", "p2", "degrades", "long")]
    )
    assert len(anomalies) == 1 and anomalies[0].id == "a1"
    assert anomalies[0].pro_claims == ["c1"] and anomalies[0].con_claims == ["c2"]
    same_paper = detect_anomalies([claim("c1", "p1", "improves", "s"), claim("c2", "p1", "degrades", "l")])
    assert same_paper == []
    agreement = detect_anomalies([claim("c1", "p1", "improves", "s"), claim("c2", "p2", "improves", "l")])
    assert agreement == []


def test_validate_hypotheses_rejects_ungrounded():
    anomaly = Anomaly("a1", "m", "x", [], ["c1"], ["c2"], ["p1", "p2"], 1.0)
    raw = [
        {"title": "grounded", "statement": "s", "anomaly_ids": ["a1"]},
        {"title": "ungrounded", "statement": "s", "anomaly_ids": []},
        {"title": "invented", "statement": "s", "anomaly_ids": ["a7"]},
    ]
    kept, rejected = validate_hypotheses(raw, [anomaly], [])
    assert [h.title for h in kept] == ["grounded"]
    assert len(rejected) == 2


def test_text_indexes_rank_relevant_documents():
    docs = [("d1", "cross encoder reranking for retrieval"), ("d2", "protein folding with diffusion")]
    assert TfidfIndex(docs).similarities("reranking retrieval")[0][0] == "d1"
    assert BM25Index(docs).search("protein diffusion", k=1)[0][0] == "d2"


def test_novelty_marks_duplicates():
    h = Hypothesis(
        "h1", "Reranking helps", ["a1"], "", "Reranking improves accuracy on short contexts.", "", ""
    )
    score_novelty([h], list(PAPERS.values()), duplicate_threshold=0.3)
    assert h.status == "duplicate" and h.novelty["most_similar"] == "p1"


async def test_kill_with_unverifiable_citation_is_discarded():
    h = Hypothesis("h1", "t", ["a1"], "m", "s", "", "", novelty={"closest": ["p1"]})
    adversary = FakeLLM(
        {
            "kill_test": {
                "verdict": "kill",
                "flaw_type": "prior_work",
                "argument": "done",
                "closest_prior_ids": ["p99"],
            }
        }
    )
    record = await kill_test(adversary, h, PAPERS)
    assert record["verified"] is False and h.status == "survived"

    adversary.responses["kill_test"]["closest_prior_ids"] = ["p1"]
    await kill_test(adversary, h, PAPERS)
    assert h.status == "killed"


def test_bradley_terry_orders_winners():
    strengths = bradley_terry(["a", "b", "c"], [("a", "b", 1.0), ("a", "c", 1.0), ("b", "c", 1.0)])
    assert strengths["a"] > strengths["b"] > strengths["c"]


async def test_position_inconsistent_judgement_is_a_tie():
    hs = [Hypothesis(f"h{i}", f"t{i}", ["a1"], "m", "s", "", "", status="survived") for i in (1, 2)]
    judge = FakeLLM({"judge_pair": {"winner": "A", "reason": "always picks first"}})
    result = await run_tournament(judge, hs)
    assert result["matches"][0]["outcome"] == "tie"
    assert result["position_consistency"] == 0.0

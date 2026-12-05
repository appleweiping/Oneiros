"""``exante demo``: the full three-stage loop, offline, on clearly-labelled synthetic data.

Every paper is a synthetic stand-in (ids ``demo:S#``, titles tagged ``[synthetic]``), every
LLM role is the deterministic :class:`~exante.llm.scripted.ScriptedLLM`, and the experiment is
a toy script with fixed Gaussian outcomes. The run is flagged ``synthetic_demo`` from creation,
which caps every ledger entry at L1 and stamps the report with a SYNTHETIC banner.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Any

from .. import service
from ..config import Settings
from ..core.models import Paper
from ..literature import StaticLiterature

_PAPERS = [
    (
        "S1",
        "Passage reranking for short-context readers",
        "Cross-encoder reranking improves answer accuracy on short-context readers.",
    ),
    (
        "S2",
        "Reranking for single-hop question answering",
        "Cross-encoder reranking improves answer accuracy on single-hop factoid questions.",
    ),
    (
        "S3",
        "When reranking hurts long-context readers",
        "Cross-encoder reranking degrades answer accuracy on long-context readers.",
    ),
    (
        "S4",
        "Reranking under very long reader windows",
        "Cross-encoder reranking does not change answer accuracy on 32k-token reader windows.",
    ),
    (
        "S5",
        "Query rewriting for conversational search",
        "Query rewriting improves retrieval recall on conversational queries.",
    ),
    (
        "S6",
        "Query rewriting and keyword search",
        "Query rewriting degrades retrieval recall on keyword queries.",
    ),
    (
        "S7",
        "Dense retrieval for open-domain QA",
        "Dense retrieval improves answer accuracy on open-domain benchmarks.",
    ),
    (
        "S8",
        "Hybrid retrieval for rare entities",
        "Hybrid sparse-dense retrieval improves retrieval recall on long-tail entities.",
    ),
]

DEMO_PAPERS = [
    Paper(
        id=f"demo:{pid}",
        title=f"{title} [synthetic]",
        abstract=f"This synthetic abstract stands in for a published study. {claim}",
        year=2025,
        venue="synthetic",
        source="demo",
    )
    for pid, title, claim in _PAPERS
]

DEMO_DESIGN: dict[str, Any] = {
    "rationale": (
        "Synthetic papers disagree on whether cross-encoder reranking helps answer accuracy; the "
        "moderator account predicts that reranking adaptively beats both never and always reranking."
    ),
    "treatment": "rerank_adaptive",
    "baselines": ["no_rerank", "rerank_fixed"],
    "metrics": ["accuracy", "latency_ms"],
    "datasets": ["synthetic-rag-v1"],
    "predictions": [
        {
            "id": "P1",
            "statement": "rerank_adaptive has higher accuracy than no_rerank by at least 0.01",
            "metric": "accuracy",
            "treatment": "rerank_adaptive",
            "comparator": "no_rerank",
            "direction": "greater",
            "min_effect": 0.01,
            "expected_sd": 0.02,
            "confirmatory": True,
        },
        {
            "id": "P2",
            "statement": "rerank_adaptive has higher accuracy than rerank_fixed by at least 0.03",
            "metric": "accuracy",
            "treatment": "rerank_adaptive",
            "comparator": "rerank_fixed",
            "direction": "greater",
            "min_effect": 0.03,
            "expected_sd": 0.02,
            "confirmatory": True,
        },
        {
            "id": "P3",
            "statement": "rerank_adaptive has lower latency_ms than rerank_fixed by at least 5",
            "metric": "latency_ms",
            "treatment": "rerank_adaptive",
            "comparator": "rerank_fixed",
            "direction": "less",
            "min_effect": 5.0,
            "expected_sd": 8.0,
            "confirmatory": False,
        },
    ],
    "kill_criteria": [
        {
            "id": "K1",
            "description": "the moderator account is falsified if adaptive reranking cannot beat fixed reranking by the registered margin",
            "prediction_id": "P2",
        },
        {
            "id": "K2",
            "description": "adaptive reranking is unusable if its mean accuracy falls below 0.60",
            "arm": "rerank_adaptive",
            "metric": "accuracy",
            "op": "<",
            "value": 0.60,
        },
    ],
    "commands": [{"id": "toy", "argv": ["python", "toy_experiment.py"], "timeout_s": 600}],
}


async def run_demo(settings: Settings | None = None, *, home: Path | str | None = None) -> dict[str, Any]:
    settings = settings or Settings.scripted(home or "exante_runs")
    llms = service.build_llms(settings)
    run, stage1 = await service.start_conjecture(
        settings,
        "discover",
        {"domain": "reranking in retrieval-augmented generation"},
        title="Synthetic demo: reranking in RAG",
        literature=StaticLiterature(DEMO_PAPERS),
        llms=llms,
        synthetic_demo=True,
    )
    if stage1.get("status") != "ranked":
        raise service.ServiceError(f"demo Stage 1 ended with status {stage1.get('status')}")
    await service.preregister(settings, run, context={"scripted_design": DEMO_DESIGN}, llm=llms["proposer"])
    locked = service.lock(settings, run)
    with tempfile.TemporaryDirectory(prefix="exante-demo-") as project:
        shutil.copy(Path(__file__).with_name("toy_experiment.py"), Path(project) / "toy_experiment.py")
        executions = service.run_experiments(run, project)
    ledger = service.score(settings, run)
    report = await service.report(settings, run, llm=llms["writer"])
    verification = service.verify(run)
    return {
        "run_id": run.run_id,
        "run_dir": str(run.root),
        "stage1": stage1,
        "prereg_digest": locked["versions"][-1]["digest"],
        "executions": executions,
        "outcome": ledger["outcome"],
        "entries": [
            {"id": e["prediction_id"], "verdict": e["verdict"], "level": e["level"]}
            for e in ledger["entries"]
        ],
        "kill_criteria": ledger["kill_criteria"],
        "report": report,
        "verify": verification,
    }

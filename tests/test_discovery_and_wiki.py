"""Tests for Stage 1 (W1): Verbatim claim verification, Epistemic Gap Graph, Wiki dead-end gate, and Micro-Pilot Ratchet."""

from __future__ import annotations

from oneiros.core.models import ClaimNode
from oneiros.discovery.gap_graph import build_epistemic_gap_graph
from oneiros.literature.client import LiteratureClient
from oneiros.literature.text_index import verify_verbatim_span
from oneiros.service import OneirosService


def test_verbatim_span_verification_rejects_hallucinations() -> None:
    abstract = (
        "Temperature scaling improves expected calibration error on in-distribution "
        "test benchmarks without changing top-1 accuracy."
    )
    assert verify_verbatim_span(
        "improves expected calibration error on in-distribution test benchmarks", abstract
    )
    assert not verify_verbatim_span(
        "quantum transformer routing eliminates all out-of-distribution failure modes", abstract
    )


def test_epistemic_gap_clustering_and_mermaid() -> None:
    claims = [
        ClaimNode(
            "CL1",
            "arxiv:1706.04599",
            "Temperature Scaling",
            "in-distribution",
            "ECE",
            "improves",
            "improves expected calibration error",
        ),
        ClaimNode(
            "CL2",
            "arxiv:1906.02530",
            "Temperature Scaling",
            "covariate shift",
            "ECE",
            "degrades",
            "degrades under covariate shift",
        ),
    ]
    graph = build_epistemic_gap_graph(claims)
    assert len(graph["gaps"]) == 1
    assert graph["gaps"][0]["gap_type"] == "contradiction"
    assert graph["gaps"][0]["severity"] > 1.0
    assert "flowchart LR" in graph["mermaid"]


async def test_w1_discovery_blocks_wiki_dead_ends_and_prunes_weak_pilots(service: OneirosService) -> None:
    run, out = await service.start_discovery(
        topic="Selective classification and calibration under covariate shift",
        mode="discover",
        use_curated_corpus=True,
    )
    statuses = {h["id"]: h["status"] for h in out["hypotheses"]}
    assert "blocked_wiki" in statuses.values()
    assert "pilot_pruned" in statuses.values()
    assert statuses[out["selected_idea_id"]] == "selected"

    # Confirm Research Wiki persisted papers, ideas, and the newly pruned pilot dead end
    snap = service.wiki.snapshot()
    assert snap["counts"]["papers"] == len(LiteratureClient.curated_corpus())
    assert snap["counts"]["dead_ends"] >= 2


async def test_w1_extend_and_transfer_modes(service: OneirosService) -> None:
    run_ext, out_ext = await service.start_discovery(
        topic="Selective prediction",
        mode="extend",
        project_summary="Current method uses max-softmax thresholding and fails under subpopulation shift.",
        use_curated_corpus=True,
    )
    corpus = run_ext.read_json("stage1/corpus.json")
    assert any(p["id"] == "local:project-baseline" for p in corpus)
    assert out_ext["selected_idea_id"]

    _, out_tr = await service.start_discovery(
        topic="Selective classification",
        mode="transfer",
        source_domain="Energy-based OOD detection",
        use_curated_corpus=True,
    )
    assert out_tr["selected_idea_id"]

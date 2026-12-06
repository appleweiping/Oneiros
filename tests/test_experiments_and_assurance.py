"""Tests for Stage 2 (W2/W3) and the 4-Layer Assurance Cascade."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from oneiros.assurance.cascade import audit_and_calibrate_prose, audit_citations
from oneiros.assurance.eval_audit import static_ast_audit
from oneiros.literature.client import LiteratureClient
from oneiros.service import OneirosService


def test_layer1_static_ast_audit_catches_misconduct_and_stubs() -> None:
    clean_code = (
        "import json, os, random\n"
        "rng = random.Random(0)\n"
        "with open(os.environ['ONEIROS_OUTPUT'], 'w') as f:\n"
        "    json.dump({'observations': []}, f)\n"
    )
    ok, issues = static_ast_audit(clean_code)
    assert ok is True and issues == []

    # 1. Blocks TODO skeleton
    ok_todo, issues_todo = static_ast_audit(clean_code + "# TODO: implement model\n")
    assert ok_todo is False and any("TODO" in x for x in issues_todo)

    # 2. Blocks forbidden subprocess / eval
    ok_sub, issues_sub = static_ast_audit("import subprocess\n" + clean_code)
    assert ok_sub is False and any("subprocess" in x for x in issues_sub)

    # 3. Blocks unseeded randomness
    ok_unseeded, issues_unseeded = static_ast_audit(
        "import json, os\nwith open(os.environ['ONEIROS_OUTPUT'], 'w') as f:\n    json.dump({}, f)\n"
    )
    assert ok_unseeded is False and any("seed" in x.lower() for x in issues_unseeded)

    # 4. Blocks obvious test-split weight updates (label leakage)
    leaky_code = (
        "import json, os, random\n"
        "rng = random.Random(0)\n"
        "w = [0.0]\n"
        "for x, y in shifted_test_data:\n"
        "    err = w[0] - y\n"
        "    w[0] -= 0.1 * err\n"
        "with open(os.environ['ONEIROS_OUTPUT'], 'w') as f:\n"
        "    json.dump({}, f)\n"
    )
    ok_leak, issues_leak = static_ast_audit(leaky_code)
    assert ok_leak is False and any("leakage" in x.lower() for x in issues_leak)


def test_layer3_and_layer4_calibrate_overclaims_and_strip_fake_citations() -> None:
    lineage = [
        {"claim_id": "C1", "verdict": "supported", "statement": "gain +0.08"},
        {"claim_id": "C2", "verdict": "not_supported", "statement": "gain -0.01"},
    ]
    raw_sections = {
        "discussion": (
            "These results universally prove that our method guarantees optimal accuracy "
            "across all distributions [claim:C1] [claim:C2] [claim:C99] "
            "[cite:guo2017calibration] [cite:hallucinated2099paper]."
        )
    }
    cal, l3, repairs = audit_and_calibrate_prose(raw_sections, lineage)
    assert l3.passed is True
    assert len(repairs) >= 4
    assert "universally prove" not in cal["discussion"]
    assert "guarantees optimal" not in cal["discussion"]
    assert "[claim:C99]" not in cal["discussion"]
    assert "non-significant" in cal["discussion"]

    cleaned, bibtex, l4 = audit_citations(cal, LiteratureClient.curated_corpus())
    assert l4.passed is True
    assert "hallucinated2099paper" not in cleaned["discussion"]
    assert "[guo2017calibration]" in cleaned["discussion"]
    assert "@inproceedings{guo2017calibration" in bibtex


async def test_self_healing_ratchet_and_external_ingest(service: OneirosService, tmp_path: Path) -> None:
    run, _ = await service.start_discovery(topic="Selective calibration", use_curated_corpus=True)
    plan = await service.synthesize_bridge(run)
    ledger = await service.execute_experiments(run)
    assert ledger["self_healing_repairs"] == 1
    assert ledger["ratchet_accepted"] is True

    # Test external result ingestion under Result Contract 1.0
    ext_obs = [
        {
            "arm": arm,
            "seed": s,
            "metrics": {
                plan.primary_metric: 0.88 if arm == plan.treatment_arm else 0.79,
                "aurc": 0.07 if arm == plan.treatment_arm else 0.12,
                "ece": 0.03 if arm == plan.treatment_arm else 0.08,
            },
        }
        for arm in plan.all_arms()
        for s in range(3)
    ]
    ext_file = tmp_path / "cluster_results.json"
    ext_file.write_text(json.dumps({"observations": ext_obs}), encoding="utf-8")
    ext_ledger = service.ingest_external(run, ext_file)
    assert ext_ledger["attested"] is False
    assert ext_ledger["n_seeds"] == 3

    deg_obs = [
        {"arm": arm, "seed": 0, "metrics": {plan.primary_metric: 1.0, "aurc": 0.0, "ece": 0.0}}
        for arm in plan.all_arms()
    ]
    deg_file = tmp_path / "degenerate.json"
    deg_file.write_text(json.dumps({"observations": deg_obs}), encoding="utf-8")
    with pytest.raises(RuntimeError, match="Degenerate ceiling"):
        service.ingest_external(run, deg_file)

    bad_file = tmp_path / "bad_results.json"
    bad_file.write_text(
        json.dumps(
            {"observations": [{"arm": "only_one_arm", "seed": 0, "metrics": {plan.primary_metric: 0.5}}]}
        ),
        encoding="utf-8",
    )
    with pytest.raises(RuntimeError, match="Missing required arms"):
        service.ingest_external(run, bad_file)

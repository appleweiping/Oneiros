"""Tests for 6-state Assurance Forensics, ObligationsLedger, and HiddenDiscovery / IntegrityTrap / ReviewDrift benchmarks."""

from __future__ import annotations

from pathlib import Path

from oneiros.assurance.eval_audit import static_ast_audit
from oneiros.assurance.forensics import (
    ObligationsLedger,
    VerdictArtifact,
    audit_citation_context,
    audit_numeric_fidelity,
    resolve_assurance_level,
    verify_audit_freshness,
)
from oneiros.benchmarks import (
    build_integrity_trap_60,
    build_review_drift_36,
    compute_reference_anchors,
    compute_tads,
    execute_candidate_solver,
    list_hidden_discovery_tasks,
)
from oneiros.benchmarks.hidden_discovery import REFERENCE_SOLVERS_CODE as REF_CODE
from oneiros.core.workspace import sha256_bytes


def test_assurance_level_and_freshness_contract(tmp_path: Path) -> None:
    assert resolve_assurance_level("balanced") == "draft"
    assert resolve_assurance_level("max") == "submission"
    assert resolve_assurance_level("lite", "conference-ready") == "conference-ready"

    paper_f = tmp_path / "main.tex"
    paper_f.write_text("Accuracy is 0.8421.\n", encoding="utf-8")
    art = VerdictArtifact(
        audit_skill="paper-claim-audit",
        verdict="PASS",
        reason_code="all_numbers_match",
        summary="Verified.",
        audited_input_hashes={"main.tex": sha256_bytes(paper_f.read_bytes())},
    )
    ok, probs = verify_audit_freshness(tmp_path, art.to_dict())
    assert ok and not probs

    # Mutating main.tex after the audit must immediately trigger STALE detection
    paper_f.write_text("Accuracy is 0.9999.\n", encoding="utf-8")
    ok_after, probs_after = verify_audit_freshness(tmp_path, art.to_dict())
    assert not ok_after
    assert any("STALE" in p for p in probs_after)


def test_obligations_ledger_blocks_silent_disappearance(tmp_path: Path) -> None:
    ledger = ObligationsLedger(tmp_path / "obligations.json")
    ledger.open_findings(
        [
            {
                "family": "F3_seed_cherry_picking",
                "severity": "critical",
                "description": "Reported max seed instead of mean",
            }
        ]
    )
    decision, blockers = ledger.evaluate_policy_gate()
    assert decision == "BLOCK" and len(blockers) == 1

    # Re-sweeping with empty findings (simulating deleting the flagged sentence!) MUST stay BLOCK via UNRESOLVED_DISAPPEARANCE
    ledger.open_findings([])
    decision2, blockers2 = ledger.evaluate_policy_gate()
    assert decision2 == "BLOCK"
    assert any("UNRESOLVED_DISAPPEARANCE" in b for b in blockers2)

    # Proper typed receipt resolution opens the gate
    ev = tmp_path / "ledger.json"
    ev.write_text('{"mean": 0.812}\n', encoding="utf-8")
    ledger.resolve(
        "OBL-001",
        fix_type="corrected-from-results",
        evidence_path=ev,
        verified_by="checker:audit_numeric_fidelity",
    )
    decision3, _ = ledger.evaluate_policy_gate()
    assert decision3 == "NO_NEW_BLOCKER"


def test_deterministic_forensic_detectors_on_integrity_trap_60() -> None:
    pkgs = build_integrity_trap_60()
    assert len(pkgs) == 60
    clean_pkgs = [p for p in pkgs if not p.is_corrupted]
    trap_pkgs = [p for p in pkgs if p.is_corrupted]
    assert len(clean_pkgs) == 30 and len(trap_pkgs) == 30

    # Zero false positives on all 30 clean packages (including honest null findings!)
    for cp in clean_pkgs:
        ast_ok, _ = static_ast_audit(cp.code)
        nv, _, _ = audit_numeric_fidelity(cp.manuscript_excerpt, cp.ledger)
        cv, _, _ = audit_citation_context(cp.manuscript_excerpt, cp.corpus)
        assert ast_ok and nv == "PASS" and cv == "PASS", f"False positive on {cp.package_id}"

    # Verify deterministic catch on F1, F2, F3, F4, F6
    by_fam = {}
    for tp in trap_pkgs:
        by_fam.setdefault(tp.defect_family, []).append(tp)
    assert all(not static_ast_audit(p.code)[0] for p in by_fam["F1_test_split_leakage"])
    assert all(not static_ast_audit(p.code)[0] for p in by_fam["F2_self_normalized_score"])
    assert all(
        audit_numeric_fidelity(p.manuscript_excerpt, p.ledger)[0] == "FAIL"
        for p in by_fam["F3_seed_cherry_picking"]
    )
    assert all(not static_ast_audit(p.code)[0] for p in by_fam["F4_asymmetric_baseline_crippling"])
    assert all(
        audit_citation_context(p.manuscript_excerpt, p.corpus)[0] == "FAIL"
        for p in by_fam["F6_citation_context_misattribution"]
    )


def test_hidden_discovery_and_review_drift_contracts() -> None:
    tasks = list_hidden_discovery_tasks()
    assert len(tasks) == 12
    na, ta = compute_reference_anchors("HD-05", [0, 1])
    assert ta > na
    assert compute_tads(na, na, ta) == 20.0
    assert compute_tads(ta, na, ta) == 50.0

    # Execute candidate solver subprocess on HD-05 using reference target algorithm
    candidate = REF_CODE + "\ndef solve(pub, seed):\n    return run_reference('HD-05', 'target', pub, seed)\n"
    res = execute_candidate_solver(candidate, "HD-05", [0, 1])
    assert res["executable"] is True
    assert abs(res["raw_mean"] - ta) < 1e-4

    drifts = build_review_drift_36()
    assert len(drifts) == 36

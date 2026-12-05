from __future__ import annotations

import json
import math

import pytest

from exante.core.canonical import CanonicalError, canonical_bytes, digest, is_digest, loads_strict
from exante.core.journal import GENESIS, Journal
from exante.core.models import Prediction
from exante.core.redact import redact, scrubbed_env
from exante.core.workspace import Workspace, WorkspaceError
from exante.ledger.stats import bootstrap_ci, hedges_g, holm, t_sf, welch
from exante.prereg.power import plan_power, required_n

# ── canonical JSON ────────────────────────────────────────────────────────────────────────────


def test_canonical_is_order_independent():
    assert digest({"b": 1, "a": [1, 2]}) == digest({"a": [1, 2], "b": 1})
    assert canonical_bytes({"b": 1, "a": "é"}) == '{"a":"é","b":1}'.encode()
    assert is_digest(digest({}))
    assert not is_digest("sha256:xyz")


@pytest.mark.parametrize("bad", [math.nan, math.inf, {1: "x"}, {"s": {1, 2}}])
def test_canonical_rejects_non_json(bad):
    with pytest.raises(CanonicalError):
        canonical_bytes(bad)


def test_loads_strict_rejects_nan():
    with pytest.raises(CanonicalError):
        loads_strict('{"v": NaN}')


# ── journal ───────────────────────────────────────────────────────────────────────────────────


def test_journal_chain_and_tamper_detection(tmp_path):
    journal = Journal(tmp_path / "journal.jsonl")
    for i in range(4):
        journal.append("event", {"i": i})
    report = journal.verify()
    assert report.ok and report.entries == 4 and report.head != GENESIS

    lines = journal.path.read_text().splitlines()
    edited = json.loads(lines[1])
    edited["payload"]["i"] = 99
    lines[1] = json.dumps(edited)
    journal.path.write_text("\n".join(lines) + "\n")
    report = journal.verify()
    assert not report.ok and any("hash mismatch" in p for p in report.problems)


def test_journal_detects_deleted_entry(tmp_path):
    journal = Journal(tmp_path / "journal.jsonl")
    for i in range(3):
        journal.append("event", {"i": i})
    lines = journal.path.read_text().splitlines()
    journal.path.write_text("\n".join([lines[0], lines[2]]) + "\n")
    assert not journal.verify().ok


# ── workspace / redaction ────────────────────────────────────────────────────────────────────


def test_workspace_rejects_escaping_paths(tmp_path):
    run = Workspace(tmp_path).create_run("manual", "x")
    with pytest.raises(WorkspaceError):
        run.path("../outside.json")
    with pytest.raises(WorkspaceError):
        Workspace(tmp_path).get("../etc")


def test_redaction_and_env_scrub(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "abcdefghijklmnop1234")
    assert "abcdefghijklmnop1234" not in redact("failed with key abcdefghijklmnop1234")
    env = scrubbed_env({"EXANTE_OUTPUT": "/tmp/x"})
    assert "OPENAI_API_KEY" not in env and env["EXANTE_OUTPUT"] == "/tmp/x"


# ── statistics (reference values from scipy 1.x) ─────────────────────────────────────────────


def test_welch_matches_scipy():
    x = [0.71, 0.74, 0.69, 0.73, 0.75, 0.72]
    y = [0.68, 0.70, 0.66, 0.71, 0.69]
    result = welch(x, y)
    assert result["p"] == pytest.approx(0.009337897193170712, rel=1e-9)
    assert result["t"] == pytest.approx(2.8680090379693874, rel=1e-12)
    assert result["df"] == pytest.approx(8.932763333636528, rel=1e-12)


@pytest.mark.parametrize(
    ("t", "df", "expected"),
    [(2.0, 7.5, 0.041448497649083156), (-1.3, 3, 0.8577662456360515), (0.4, 120, 0.34493382676323026)],
)
def test_t_sf_matches_scipy(t, df, expected):
    assert t_sf(t, df) == pytest.approx(expected, rel=1e-9)


def test_holm_step_down():
    assert holm({"a": 0.01, "b": 0.04, "c": 0.03}) == pytest.approx({"a": 0.03, "c": 0.06, "b": 0.06})


def test_bootstrap_is_seeded_and_brackets_mean_difference():
    x, y = [1.0, 1.2, 0.9, 1.1, 1.0], [0.5, 0.6, 0.4, 0.5, 0.55]
    first = bootstrap_ci(x, y, level=0.95, resamples=800, seed=7)
    assert first == bootstrap_ci(x, y, level=0.95, resamples=800, seed=7)
    assert first[0] < 0.53 < first[1]
    assert hedges_g(x, y) > 3


# ── power analysis ───────────────────────────────────────────────────────────────────────────


def test_required_n_one_sided():
    # 2 * ((z_.95 + z_.80) / 0.5)^2 = 49.46 → 50
    assert required_n(0.5, 0.05, 0.8) == 50
    assert required_n(0.5, 0.05, 0.8, m=2) > 50


def test_power_plan_infeasible_when_effect_too_small():
    pred = Prediction("P1", "s", "acc", "B", "A", "greater", min_effect=0.01, expected_sd=1.0)
    plan = plan_power([pred], alpha=0.05, power=0.8, min_seeds=5, max_seeds=100)
    assert not plan.feasible and plan.seeds_per_arm == 100

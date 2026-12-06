"""Unit tests for credential/endpoint redaction, statistical recomputation, and hash-chained journals."""

from __future__ import annotations

from pathlib import Path

import pytest

from oneiros.config import RoleSpec, Settings, infer_model_family
from oneiros.core.redact import redact_obj, redact_text, scrubbed_subprocess_env
from oneiros.core.stats import bootstrap_ci, hedges_g, holm_adjust, pilot_utility, t_sf, welch_test
from oneiros.core.workspace import WorkspaceStore


def test_redact_text_scrubs_keys_and_private_gateways(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_key = "".join(["sk", "-", "secretvalue1234567890abcdef"])
    fake_gw = "".join(["https://", "private-gateway.internal.org", "/v1"])
    monkeypatch.setenv("ONEIROS_COMPAT_API_KEY", fake_key)
    monkeypatch.setenv("ONEIROS_COMPAT_BASE_URL", fake_gw)
    sample = f"Calling {fake_gw}/chat/completions with Bearer {fake_key} and https://arxiv.org/abs/1706.04599"
    cleaned = redact_text(sample)
    assert "secretvalue123456" not in cleaned
    assert "private-gateway.internal.org" not in cleaned
    assert "https://arxiv.org/abs/1706.04599" in cleaned


def test_redact_obj_and_subprocess_env(monkeypatch: pytest.MonkeyPatch) -> None:
    fake_key = "".join(["sk", "-", "testkey9876543210987654"])
    fake_proxy = "".join(["https://", "custom-proxy.xyz", "/v1"])
    monkeypatch.setenv("OPENAI_API_KEY", fake_key)
    monkeypatch.setenv("ONEIROS_COMPAT_BASE_URL", fake_proxy)
    nested = {
        "api_key": fake_key,
        "base_url": fake_proxy,
        "notes": [f"error from {fake_proxy}/models"],
    }
    out = redact_obj(nested)
    assert out["api_key"] == "<redacted>"
    assert "custom-proxy.xyz" not in out["base_url"]
    assert "custom-proxy.xyz" not in out["notes"][0]

    sub_env = scrubbed_subprocess_env({"ONEIROS_SEEDS": "0,1"})
    assert "OPENAI_API_KEY" not in sub_env
    assert "ONEIROS_COMPAT_BASE_URL" not in sub_env
    assert sub_env["ONEIROS_SEEDS"] == "0,1"


def test_model_family_and_reviewer_independence(tmp_path: Path) -> None:
    assert infer_model_family("compat", "claude-sonnet-4-6") == "anthropic"
    assert infer_model_family("compat", "gpt-6-astra") == "openai"
    assert infer_model_family("openrouter", "deepseek/deepseek-r1") == "deepseek"

    bad = Settings(
        home=tmp_path,
        roles={
            "executor": RoleSpec("executor", "anthropic", "claude-sonnet-4-6"),
            "critic": RoleSpec("critic", "anthropic", "claude-opus-4-7"),
            "reviewer": RoleSpec("reviewer", "openai", "gpt-5"),
            "auditor": RoleSpec("auditor", "deepseek", "deepseek-chat"),
            "writer": RoleSpec("writer", "anthropic", "claude-sonnet-4-6"),
        },
        allow_same_family=False,
    )
    with pytest.raises(ValueError, match="Reviewer Independence violation"):
        bad.validate_independence()

    bad.allow_same_family = True
    bad.validate_independence()


def test_statistical_engine_matches_reference_values() -> None:
    # Closed-form identity for df=2: P(T >= t) = 0.5 * (1 - t / sqrt(2 + t^2))
    import math

    t_val = 2.0
    exact_df2 = 0.5 * (1.0 - t_val / math.sqrt(2.0 + t_val * t_val))
    assert t_sf(t_val, 2.0) == pytest.approx(exact_df2, rel=1e-11)
    assert t_sf(2.5, 10.0) == pytest.approx(0.015723422118304416, rel=1e-11)

    treat = [0.88, 0.90, 0.89, 0.91, 0.87, 0.90]
    base = [0.76, 0.78, 0.75, 0.77, 0.76, 0.77]
    w = welch_test(treat, base, higher_is_better=True)
    assert w["directed_diff"] == pytest.approx(0.1266667, abs=1e-4)
    assert w["p_one_sided"] < 1e-6
    assert hedges_g(treat, base) > 5.0

    ci_lo, ci_hi = bootstrap_ci(treat, base, seed_key="test-seed")
    assert 0.10 < ci_lo < ci_hi < 0.15

    adj = holm_adjust({"C1": 0.01, "C2": 0.04, "C3": 0.03})
    assert adj == pytest.approx({"C1": 0.03, "C3": 0.06, "C2": 0.06})

    u_strong = pilot_utility(0.06, 0.015, novelty_score=0.8)
    u_weak = pilot_utility(0.001, 0.02, novelty_score=0.3)
    assert u_strong > u_weak


def test_hash_journal_detects_tampering(tmp_path: Path) -> None:
    store = WorkspaceStore(tmp_path)
    run = store.create_run("Tamper Check Run")
    run.journal.append("step.one", {"val": 1})
    run.journal.append("step.two", {"val": 2})
    assert run.journal.verify().ok is True

    j_path = run.path("events.jsonl")
    raw = j_path.read_text(encoding="utf-8")
    j_path.write_text(raw.replace('"val": 2', '"val": 999'), encoding="utf-8")
    rep = run.journal.verify()
    assert rep.ok is False
    assert rep.problems

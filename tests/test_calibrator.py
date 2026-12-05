from __future__ import annotations

import pytest

from exante.ledger.calibrator import check_sentence, license_level, lint_text, template_sentence


def make_entry(pid="P1", verdict="corroborated", level=3):
    return {
        "prediction_id": pid,
        "treatment": "B",
        "comparator": "A",
        "metric": "acc",
        "direction": "greater",
        "verdict": verdict,
        "level": level,
        "stats": {
            "directed_diff": 0.4,
            "ci": [0.1, 0.7],
            "ci_level": 0.95,
            "p_adjusted": 0.003,
            "min_effect": 0.2,
        },
    }


def test_license_levels():
    base = dict(confirmatory=True, synthetic_demo=False, underpowered=False, provenance_complete=True)
    assert license_level(verdict="corroborated", attested=True, **base)[0] == 4
    assert license_level(verdict="corroborated", attested=False, **base)[0] == 3
    assert license_level(verdict="refuted", attested=True, **base)[0] == 0
    assert license_level(verdict="corroborated", attested=True, **{**base, "underpowered": True})[0] == 2
    assert license_level(verdict="corroborated", attested=True, **{**base, "confirmatory": False})[0] == 1
    level, reasons = license_level(verdict="corroborated", attested=True, **{**base, "synthetic_demo": True})
    assert level == 1 and any("synthetic" in r for r in reasons)


@pytest.mark.parametrize(
    ("sentence", "fragment"),
    [
        ("This proves that B works [[P1]].", "forbidden"),
        ("B clearly improves accuracy.", "untagged"),
        ("B establishes a new standard [[P1]].", "needs L4"),
        ("B improves accuracy [[P9]].", "unknown"),
        ("B outperforms A significantly [[P2]].", "needs L4"),
    ],
)
def test_linter_flags_overclaims(sentence, fragment):
    assert fragment in check_sentence(sentence, {"P1": 3, "P2": 0})


@pytest.mark.parametrize(
    "sentence",
    [
        "B improves accuracy over A [[P1]].",
        "The evidence suggests a gain [[P1]].",
        "We found no evidence that B improves accuracy [[P2]].",
        "Prediction P2 was refuted [[P2]].",
        "This report was compiled from locked artifacts.",
    ],
)
def test_linter_accepts_licensed_sentences(sentence):
    assert check_sentence(sentence, {"P1": 3, "P2": 0}) == ""


@pytest.mark.parametrize("verdict", ["corroborated", "refuted", "inconclusive", "missing"])
@pytest.mark.parametrize("level", [0, 1, 2, 3, 4])
def test_templates_are_lint_clean(verdict, level):
    level = level if verdict == "corroborated" else 0
    entry = make_entry(verdict=verdict, level=max(level, 1) if verdict == "corroborated" else 0)
    sentence = template_sentence(entry)
    assert check_sentence(sentence, {"P1": entry["level"]}) == "", sentence


def test_lint_text_repairs_violations():
    entries = [make_entry(level=1)]
    text = "We ran the study. These results demonstrate a state-of-the-art method [[P1]]."
    repaired, violations = lint_text("discussion", text, entries)
    assert len(violations) == 1
    assert "state-of-the-art" not in repaired
    assert "exploratory" in repaired

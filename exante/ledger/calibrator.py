"""Claim calibration: evidence level → allowed language, enforced by a deterministic linter.

Levels (higher = stronger):

====  ==========================  ============================================
L4    establishes                 confirmatory, corroborated, attested, powered,
                                  complete provenance
L3    indicates                   as L4 but from unattested (external) results
L2    suggests                    underpowered or incomplete provenance
L1    exploratory                 exploratory prediction or synthetic demo
L0    no positive claim allowed   refuted / inconclusive / missing
====  ==========================  ============================================

The writer LLM must tag every empirical sentence with ``[[P#]]``. A sentence whose strongest
phrase needs a higher level than its weakest tagged entry licenses — or an untagged sentence
that makes a claim at L2 or above, or any sentence using an always-forbidden word — is a
violation and is replaced by a deterministic template sentence generated from the ledger.
"""

from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from typing import Any

from ..core.models import Verdict

LEVEL_NAMES = {
    0: "L0 · no claim",
    1: "L1 · exploratory",
    2: "L2 · suggests",
    3: "L3 · indicates",
    4: "L4 · establishes",
}

LEXICON: dict[int, tuple[str, ...]] = {
    4: (
        "establishes",
        "establish",
        "demonstrates",
        "demonstrate",
        "confirms",
        "outperforms",
        "outperform",
        "significantly",
        "state-of-the-art",
        "sota",
        "conclusively",
        "decisively",
    ),
    3: ("indicates", "indicate", "shows", "show", "improves", "reduces", "increases", "yields", "achieves"),
    2: ("suggests", "suggest", "consistent with", "preliminary evidence", "tentatively"),
    1: ("exploratory", "we observe", "pilot", "anecdotal", "hypothesis-generating"),
}
FORBIDDEN = ("prove", "proves", "proven", "guarantee", "guarantees", "guaranteed")
ALLOWED_VERBS = {
    4: ["establishes", "demonstrates", "indicates", "suggests"],
    3: ["indicates", "shows", "suggests"],
    2: ["suggests", "is consistent with"],
    1: ["in this exploratory analysis we observe"],
    0: ["was refuted", "was inconclusive", "could not be evaluated"],
}
_NEGATORS = {"not", "no", "never", "neither", "nor", "without", "fails", "failed", "fail", "cannot"}
_TAG = re.compile(r"\[\[([A-Za-z][A-Za-z0-9_\-]{0,31})\]\]")
_SENTENCE = re.compile(r"(?<=[.!?])\s+(?=[A-Z\[(\"'])")
_WORD = re.compile(r"[a-z][a-z'\-]*")


def license_level(
    *,
    verdict: str,
    confirmatory: bool,
    synthetic_demo: bool,
    underpowered: bool,
    provenance_complete: bool,
    attested: bool,
) -> tuple[int, list[str]]:
    """Maximum claim level a ledger entry licenses, with the reasons for every cap."""

    if verdict != Verdict.CORROBORATED.value:
        return 0, [f"verdict is {verdict}: no positive claim may be made"]
    level, reasons = 4, []

    def cap(limit: int, why: str) -> None:
        nonlocal level
        if level > limit:
            level = limit
        reasons.append(why)

    if not attested:
        cap(3, "results were ingested from an external producer (unattested)")
    if underpowered:
        cap(2, "fewer observations than the pre-registered seeds per arm")
    if not provenance_complete:
        cap(2, "provenance incomplete (code revision, clean tree, config digest, dataset version)")
    if not confirmatory:
        cap(1, "exploratory prediction (added or changed after results, or declared exploratory)")
    if synthetic_demo:
        cap(1, "synthetic demo data: illustrates the pipeline, not a scientific finding")
    if not reasons:
        reasons.append("confirmatory, corroborated, attested, powered, complete provenance")
    return level, reasons


@dataclass
class Violation:
    section: str
    sentence: str
    reason: str
    replacement: str

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


def split_sentences(text: str) -> list[str]:
    text = " ".join(text.split())
    return [s for s in _SENTENCE.split(text) if s.strip()] if text else []


def _phrase_hits(sentence: str) -> list[tuple[str, int]]:
    lowered = sentence.lower()
    words = _WORD.findall(_TAG.sub(" ", lowered))
    hits: list[tuple[str, int]] = []
    for level, phrases in LEXICON.items():
        for phrase in phrases:
            parts = phrase.split()
            n = len(parts)
            for i in range(len(words) - n + 1):
                if words[i : i + n] == parts:
                    window = words[max(0, i - 4) : i]
                    if any(w in _NEGATORS or w.endswith("n't") for w in window):
                        continue
                    hits.append((phrase, level))
                    break
    return hits


def check_sentence(sentence: str, levels: dict[str, int]) -> str:
    """Return a violation reason, or ``""`` when the sentence is within its license."""

    words = set(_WORD.findall(_TAG.sub(" ", sentence.lower())))
    banned = sorted(words & set(FORBIDDEN))
    if banned:
        return f"always-forbidden wording: {', '.join(banned)}"
    tags = _TAG.findall(sentence)
    unknown = sorted({t for t in tags if t not in levels})
    if unknown:
        return f"cites unknown ledger ids: {', '.join(unknown)}"
    hits = _phrase_hits(sentence)
    if not hits:
        return ""
    phrase, required = max(hits, key=lambda h: h[1])
    if not tags:
        return f"untagged claim using '{phrase}' (needs L{required})" if required >= 2 else ""
    allowed = min(levels[t] for t in tags)
    if required >= 2 and required > allowed:
        return f"'{phrase}' needs L{required} but the cited evidence licenses L{allowed}"
    return ""


def _fmt(x: Any) -> str:
    return f"{x:.4g}" if isinstance(x, float) else str(x)


def template_sentence(entry: dict[str, Any]) -> str:
    """Deterministic, lint-clean sentence for one ledger entry."""

    pid = entry["prediction_id"]
    s = entry.get("stats") or {}
    rel = "higher" if entry["direction"] == "greater" else "lower"
    core = f"{entry['treatment']} has {rel} {entry['metric']} than {entry['comparator']}"
    if entry["verdict"] == Verdict.MISSING.value:
        return (
            f"Prediction {pid} could not be evaluated because fewer than two observations per "
            f"arm were available [[{pid}]]."
        )
    ci = s.get("ci", [0.0, 0.0])
    detail = (
        f"directed difference {_fmt(s.get('directed_diff'))}, {int(round(s.get('ci_level', 0.95) * 100))}% "
        f"CI [{_fmt(ci[0])}, {_fmt(ci[1])}], adjusted p = {_fmt(s.get('p_adjusted'))}"
    )
    if entry["verdict"] == Verdict.REFUTED.value:
        return (
            f"Prediction {pid} was refuted: the interval for the claim that {core} excludes the "
            f"pre-registered minimum effect of {_fmt(s.get('min_effect'))} ({detail}) [[{pid}]]."
        )
    if entry["verdict"] == Verdict.INCONCLUSIVE.value:
        return (
            f"Prediction {pid} was inconclusive: the data neither corroborate nor exclude the claim "
            f"that {core} ({detail}) [[{pid}]]."
        )
    level = int(entry["level"])
    lead = {
        4: f"The ledger establishes that {core}",
        3: f"The ledger indicates that {core}",
        2: f"The evidence suggests that {core}",
        1: f"In this exploratory analysis we observe that {core}",
    }[max(1, level)]
    return f"{lead} ({detail}) [[{pid}]]."


def lint_text(section: str, text: str, entries: list[dict[str, Any]]) -> tuple[str, list[Violation]]:
    """Lint ``text`` and replace violating sentences with template sentences."""

    levels = {e["prediction_id"]: int(e["level"]) for e in entries}
    by_id = {e["prediction_id"]: e for e in entries}
    kept: list[str] = []
    violations: list[Violation] = []
    for sentence in split_sentences(text):
        reason = check_sentence(sentence, levels)
        if not reason:
            kept.append(sentence)
            continue
        valid = [t for t in dict.fromkeys(_TAG.findall(sentence)) if t in by_id]
        replacement = " ".join(template_sentence(by_id[t]) for t in valid)
        violations.append(Violation(section, sentence, reason, replacement))
        if replacement:
            kept.append(replacement)
    return " ".join(kept), violations

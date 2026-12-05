"""Deterministic offline stand-in for every LLM role (tests and ``exante demo``).

It is *not* a research model: it extracts claims with a regular expression, generates
hypotheses from anomaly templates, kills hypotheses whose statement is already contained in a
prior-work abstract, judges by cited anomaly severity, and writes a templated narrative that
deliberately contains one over-strong sentence so the demo exercises the claim linter.
Everything it emits still goes through the same deterministic validators as a real model.
"""

from __future__ import annotations

import copy
import re
from typing import Any

from ..textutil import term_set
from .base import LLM, LLMError
from .prompts import TASKS

_CLAIM = re.compile(
    r"^(?P<method>[A-Z][^.]*?) (?P<verb>improves|degrades|does not change) "
    r"(?P<metric>[a-z][a-z0-9\- ]*?) (?:on|in|under|for) (?P<setting>[^.]+)\.$"
)
_DIRECTION = {"improves": "improves", "degrades": "degrades", "does not change": "no_effect"}
_SENTENCES = re.compile(r"(?<=\.)\s+")


def _containment(statement: str, document: str) -> float:
    terms = term_set(statement)
    return len(terms & term_set(document)) / len(terms) if terms else 0.0


class ScriptedLLM(LLM):
    async def complete_json(self, task: str, payload: dict[str, Any]) -> dict[str, Any]:
        if task not in TASKS:
            raise LLMError(f"unknown task {task!r}")
        self.calls += 1
        return getattr(self, f"_{task}")(payload)

    async def _complete(self, system: str, user: str) -> str:  # pragma: no cover - unused
        raise LLMError("ScriptedLLM answers tasks directly")

    # -- Stage 1 ---------------------------------------------------------------------------
    def _extract_claims(self, payload: dict[str, Any]) -> dict[str, Any]:
        claims = []
        for paper in payload.get("papers", []):
            for sentence in _SENTENCES.split(paper.get("abstract", "")):
                match = _CLAIM.match(sentence.strip())
                if not match:
                    continue
                claims.append(
                    {
                        "paper_id": paper["id"],
                        "method": match["method"],
                        "setting": match["setting"],
                        "metric": match["metric"],
                        "direction": _DIRECTION[match["verb"]],
                        "evidence_span": sentence.strip(),
                    }
                )
        return {"claims": claims}

    def _generate_hypotheses(self, payload: dict[str, Any]) -> dict[str, Any]:
        out = []
        source = [c["id"] for c in payload.get("source_claims", [])][:1]
        for anomaly in payload.get("anomalies", [])[: max(1, payload.get("n", 4) // 2)]:
            method, metric = anomaly["method"], anomaly["metric"]
            pro = sorted({e["setting"] for e in anomaly["evidence"] if e["direction"] == "improves"})
            con = sorted({e["setting"] for e in anomaly["evidence"] if e["direction"] != "improves"})
            pro_s, con_s = " and ".join(pro) or "some settings", " and ".join(con) or "others"
            out.append(
                {
                    "title": f"A setting moderator explains the conflicting effect of {method} on {metric}",
                    "anomaly_ids": [anomaly["id"]],
                    "mechanism": (
                        f"The conflict in {anomaly['id']} is produced by an unmeasured moderator: the "
                        f"gain of {method} in {pro_s} is offset by a setting-specific cost in {con_s}."
                    ),
                    "statement": (
                        f"Applying {method} adaptively, only where the moderator predicts a gain, yields "
                        f"higher {metric} than never applying it and than applying it uniformly."
                    ),
                    "method_sketch": (
                        f"Three arms (adaptive, never, uniform {method}) evaluated over power-planned seeds."
                    ),
                    "predicted_observation": (
                        f"Adaptive beats both baselines on {metric}; failing to beat the uniform policy by "
                        "the registered margin refutes the moderator account."
                    ),
                    "source_claim_ids": source,
                }
            )
            out.append(
                {
                    "title": f"{method} improves {metric} everywhere",
                    "anomaly_ids": [anomaly["id"]],
                    "mechanism": "Better relevance estimates help regardless of setting.",
                    "statement": f"{method} improves {metric} on {pro[0] if pro else 'all settings'}.",
                    "method_sketch": f"Apply {method} in every setting.",
                    "predicted_observation": f"{metric} rises in every setting.",
                    "source_claim_ids": source,
                }
            )
        return {"hypotheses": out}

    def _kill_test(self, payload: dict[str, Any]) -> dict[str, Any]:
        statement = payload["hypothesis"]["statement"]
        best_id, best = "", 0.0
        for paper in payload.get("prior_work", []):
            score = _containment(statement, f"{paper['title']}. {paper['abstract']}")
            if score > best:
                best_id, best = paper["id"], score
        if best >= 0.7:
            return {
                "verdict": "kill",
                "flaw_type": "prior_work",
                "argument": f"{best:.0%} of the hypothesis' content terms already appear in {best_id}.",
                "closest_prior_ids": [best_id],
            }
        return {
            "verdict": "survive",
            "flaw_type": "none",
            "argument": "No listed prior work states this claim, and a refuting observation is named.",
            "closest_prior_ids": [],
        }

    @staticmethod
    def _merit(view: dict[str, Any]) -> float:
        severity = sum(float(a.get("severity", 0.0)) for a in view.get("anomalies", []))
        similarity = float(view.get("novelty_max_similarity") or 0.0)
        return round(severity - similarity, 9)

    def _judge_pair(self, payload: dict[str, Any]) -> dict[str, Any]:
        a, b = self._merit(payload["A"]), self._merit(payload["B"])
        if a == b:
            return {"winner": "tie", "reason": "equal anomaly severity and novelty"}
        return {
            "winner": "A" if a > b else "B",
            "reason": "explains a more severe anomaly with less overlap to prior work",
        }

    # -- Stage 2 ---------------------------------------------------------------------------
    def _draft_prereg(self, payload: dict[str, Any]) -> dict[str, Any]:
        design = (payload.get("context") or {}).get("scripted_design")
        if design:
            return copy.deepcopy(design)
        return {
            "rationale": "Generic scripted design: adaptive policy versus never/uniform baselines.",
            "treatment": "adaptive",
            "baselines": ["never", "uniform"],
            "metrics": ["primary_metric"],
            "datasets": ["unspecified"],
            "predictions": [
                {
                    "id": "P1",
                    "statement": "adaptive beats never on primary_metric",
                    "metric": "primary_metric",
                    "treatment": "adaptive",
                    "comparator": "never",
                    "direction": "greater",
                    "min_effect": 0.05,
                    "expected_sd": 0.05,
                }
            ],
            "kill_criteria": [{"id": "K1", "description": "P1 is refuted", "prediction_id": "P1"}],
        }

    # -- Stage 3 ---------------------------------------------------------------------------
    def _write_narrative(self, payload: dict[str, Any]) -> dict[str, Any]:
        parts = []
        for e in payload.get("entries", []):
            pid = e["id"]
            if e["verdict"] == "corroborated":
                verb = {4: "establishes", 3: "indicates", 2: "suggests"}.get(int(e["level"]), "")
                lead = f"The ledger {verb} that" if verb else "In this exploratory analysis we observe that"
                parts.append(f"{lead} {e['statement']} [[{pid}]].")
            else:
                parts.append(f"Prediction {pid} was {e['verdict']} [[{pid}]].")
        corroborated = [e["id"] for e in payload.get("entries", []) if e["verdict"] == "corroborated"]
        overclaim = (
            f" Together these results demonstrate a state-of-the-art method [[{corroborated[0]}]]."
            if corroborated
            else ""
        )
        demo = " The data are synthetic." if payload.get("synthetic_demo") else ""
        return {
            "abstract": f"We tested a hypothesis that was locked before any data existed.{demo} "
            + " ".join(parts),
            "introduction": (
                "Conflicting published findings motivated the hypothesis; the pre-registration fixed "
                "the predictions, the analysis and the kill criteria in advance."
            ),
            "discussion": " ".join(parts) + overclaim,
        }

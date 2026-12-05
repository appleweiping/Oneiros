"""Typed research artifacts shared by all three stages.

All models are plain dataclasses that round-trip through JSON via ``to_dict`` / ``from_dict``.
Nothing here calls an LLM; models are the contract between stages.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from enum import Enum, StrEnum
from typing import Any, TypeVar

T = TypeVar("T")


def _from_dict(cls: type[T], data: dict[str, Any]) -> T:
    names = {f.name for f in fields(cls)}  # type: ignore[arg-type]
    return cls(**{k: v for k, v in data.items() if k in names})


class Direction(StrEnum):
    IMPROVES = "improves"
    DEGRADES = "degrades"
    NO_EFFECT = "no_effect"


class Verdict(StrEnum):
    CORROBORATED = "corroborated"
    REFUTED = "refuted"
    INCONCLUSIVE = "inconclusive"
    MISSING = "missing"


class ClaimLevel(int, Enum):
    """Maximum claim strength a ledger entry licenses (higher = stronger)."""

    L0_FORBIDDEN = 0
    L1_EXPLORATORY = 1
    L2_SUGGESTS = 2
    L3_INDICATES = 3
    L4_ESTABLISHES = 4


# ── Stage 1 ──────────────────────────────────────────────────────────────────────────────────


@dataclass
class Paper:
    id: str
    title: str
    abstract: str = ""
    year: int = 0
    venue: str = ""
    url: str = ""
    source: str = ""

    def text(self) -> str:
        return f"{self.title}. {self.abstract}".strip()

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Paper:
        return _from_dict(cls, data)


@dataclass
class ClaimTuple:
    id: str
    paper_id: str
    method: str
    setting: str
    metric: str
    direction: str
    evidence_span: str
    verified: bool = False

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ClaimTuple:
        return _from_dict(cls, data)


@dataclass
class Anomaly:
    id: str
    method: str
    metric: str
    settings: list[str]
    pro_claims: list[str]
    con_claims: list[str]
    papers: list[str]
    severity: float
    summary: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Anomaly:
        return _from_dict(cls, data)


@dataclass
class Hypothesis:
    id: str
    title: str
    anomaly_ids: list[str]
    mechanism: str
    statement: str
    method_sketch: str
    predicted_observation: str
    source_claim_ids: list[str] = field(default_factory=list)
    novelty: dict[str, Any] = field(default_factory=dict)
    kill: dict[str, Any] = field(default_factory=dict)
    status: str = "candidate"  # candidate | duplicate | killed | survived
    strength: float = 0.0
    rank: int = 0

    def text(self) -> str:
        return f"{self.title}. {self.statement} {self.mechanism} {self.method_sketch}"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Hypothesis:
        return _from_dict(cls, data)


# ── Stage 2 ──────────────────────────────────────────────────────────────────────────────────


@dataclass
class Prediction:
    id: str
    statement: str
    metric: str
    treatment: str
    comparator: str
    direction: str  # "greater" | "less"
    min_effect: float  # smallest effect of interest, in metric units
    expected_sd: float  # anticipated per-seed standard deviation
    confirmatory: bool = True
    added_in_version: int = 1

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Prediction:
        return _from_dict(cls, data)


@dataclass
class KillCriterion:
    id: str
    description: str
    prediction_id: str = ""  # trips when that prediction is REFUTED
    arm: str = ""  # or: trips when mean(arm, metric) <op> value
    metric: str = ""
    op: str = ""
    value: float | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> KillCriterion:
        return _from_dict(cls, data)


@dataclass
class Command:
    id: str
    argv: list[str]
    timeout_s: int = 3600
    config_file: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Command:
        return _from_dict(cls, data)


@dataclass
class Preregistration:
    run_id: str
    version: int
    hypothesis_id: str
    hypothesis: str
    rationale: str
    treatment: str
    baselines: list[str]
    metrics: list[str]
    datasets: list[str]
    predictions: list[Prediction]
    kill_criteria: list[KillCriterion]
    alpha: float
    power: float
    seeds_per_arm: int
    power_analysis: dict[str, Any] = field(default_factory=dict)
    commands: list[Command] = field(default_factory=list)
    synthetic_demo: bool = False
    parent_digest: str = ""  # digest of the version this amends (empty for v1)

    @property
    def arms(self) -> list[str]:
        return [self.treatment, *self.baselines]

    def prediction(self, pid: str) -> Prediction | None:
        return next((p for p in self.predictions if p.id == pid), None)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        return data

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Preregistration:
        payload = dict(data)
        payload["predictions"] = [Prediction.from_dict(p) for p in data.get("predictions", [])]
        payload["kill_criteria"] = [KillCriterion.from_dict(k) for k in data.get("kill_criteria", [])]
        payload["commands"] = [Command.from_dict(c) for c in data.get("commands", [])]
        return _from_dict(cls, payload)


# ── Stage 3 ──────────────────────────────────────────────────────────────────────────────────


@dataclass
class Observation:
    arm: str
    metric: str
    seed: int
    value: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class LedgerEntry:
    prediction_id: str
    statement: str
    metric: str
    treatment: str
    comparator: str
    direction: str
    verdict: str
    level: int
    level_reasons: list[str]
    confirmatory: bool
    attested: bool
    planned_n: int
    observed_n: dict[str, int]
    stats: dict[str, Any]
    sources: list[str]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> LedgerEntry:
        return _from_dict(cls, data)

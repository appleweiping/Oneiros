"""Typed data models shared across Oneiros workflows W1–W7, assurance cascade, and Research Wiki."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field, fields
from typing import Any, TypeVar

T = TypeVar("T")


def from_dict(cls: type[T], raw: dict[str, Any]) -> T:
    allowed = {f.name for f in fields(cls)}  # type: ignore[arg-type]
    return cls(**{k: v for k, v in raw.items() if k in allowed})


@dataclass
class PaperRef:
    id: str
    title: str
    authors: list[str]
    year: int
    venue: str
    abstract: str
    url: str = ""
    doi: str = ""
    bibtex_key: str = ""
    source: str = "corpus"

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

    def to_bibtex(self) -> str:
        key = self.bibtex_key or self.id.replace(":", "_").replace("/", "_").replace(".", "_")
        author_str = " and ".join(self.authors) if self.authors else "Unknown"
        lines = [
            f"@inproceedings{{{key},",
            f"  title = {{{self.title}}},",
            f"  author = {{{author_str}}},",
            f"  booktitle = {{{self.venue or 'arXiv preprint'}}},",
            f"  year = {{{self.year}}},",
        ]
        if self.url:
            lines.append(f"  url = {{{self.url}}},")
        lines.append("}")
        return "\n".join(lines)


@dataclass
class ClaimNode:
    id: str
    paper_id: str
    method: str
    setting: str
    metric: str
    polarity: str  # "improves" | "degrades" | "no_effect" | "limitation"
    evidence_span: str
    verified_verbatim: bool = True

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class EpistemicGap:
    id: str
    topic: str
    metric: str
    gap_type: str  # "contradiction" | "shift_degradation" | "open_tradeoff"
    summary: str
    pro_claim_ids: list[str]
    con_claim_ids: list[str]
    paper_ids: list[str]
    severity: float

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class PilotResult:
    idea_id: str
    passed: bool
    baseline_mean: float
    treatment_mean: float
    pilot_gain: float
    pilot_sd: float
    utility_score: float
    runtime_s: float
    summary: str
    script_sha256: str = ""

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class HypothesisIdea:
    id: str
    title: str
    gap_ids: list[str]
    problem_statement: str
    mechanism: str
    method_design: str
    key_equations: str
    ablation_plan: list[str]
    falsification_test: str
    status: str = "proposed"  # proposed | blocked_wiki | duplicate | killed | pilot_pruned | selected
    novelty_similarity: float = 0.0
    closest_papers: list[str] = field(default_factory=list)
    wiki_conflict: str = ""
    critic_verdict: dict[str, Any] = field(default_factory=dict)
    pilot: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ExperimentPlan:
    idea_id: str
    title: str
    primary_metric: str
    higher_is_better: bool
    secondary_metrics: list[str]
    treatment_arm: str
    baseline_arms: list[str]
    ablation_arms: list[str]
    datasets: list[str]
    seeds: int
    min_improvement: float
    script_relpath: str = "stage2/workspace/run_experiment.py"
    mounted_repo: str = ""

    def all_arms(self) -> list[str]:
        seen: list[str] = []
        for arm in [self.treatment_arm, *self.baseline_arms, *self.ablation_arms]:
            if arm and arm not in seen:
                seen.append(arm)
        return seen

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class RepairEvent:
    attempt: int
    error_class: str
    error_excerpt: str
    fix_summary: str
    repaired_sha256: str
    succeeded: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class ReviewRound:
    round_index: int
    reviewer_model: str
    reviewer_family: str
    cold_thread_nonce: str
    scores: dict[str, float]
    overall_score: float
    decision: str
    kill_memo: str
    weaknesses: list[dict[str, Any]]
    actions_taken: list[str]
    converged: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


@dataclass
class AuditLayerResult:
    layer: int
    name: str
    passed: bool
    summary: str
    checked_count: int
    repaired_count: int = 0
    findings: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

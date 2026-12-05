"""A-priori power analysis for directional two-arm comparisons.

For each confirmatory prediction with smallest effect of interest ``δ`` and anticipated
per-seed standard deviation ``σ`` the standardised effect is ``d = δ / σ``. With ``m``
confirmatory predictions the family-wise error is planned with Bonferroni (``α/m``, which is
conservative relative to the Holm procedure used at analysis time), and the per-arm sample
size of a one-sided two-sample test is

    n = ⌈ 2 · ((z_{1−α/m} + z_{1−β}) / d)² ⌉

The registration uses ``max(n_k, min_seeds)`` seeds per arm and is rejected as infeasible if
any ``n_k`` exceeds ``max_seeds`` (the fix is a larger, honest ``δ`` — not fewer seeds).
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass
from statistics import NormalDist
from typing import Any

from ..core.models import Prediction


@dataclass
class PowerPlan:
    seeds_per_arm: int
    per_prediction: dict[str, dict[str, Any]]
    feasible: bool
    problems: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "seeds_per_arm": self.seeds_per_arm,
            "per_prediction": self.per_prediction,
            "feasible": self.feasible,
            "problems": self.problems,
            "formula": "n = ceil(2 * ((z_{1-alpha/m} + z_{1-beta}) / d)^2), d = min_effect / expected_sd",
        }


def required_n(d: float, alpha: float, power: float, m: int = 1) -> int:
    if d <= 0:
        raise ValueError("standardised effect must be positive")
    z_alpha = NormalDist().inv_cdf(1 - alpha / max(1, m))
    z_beta = NormalDist().inv_cdf(power)
    return math.ceil(2 * ((z_alpha + z_beta) / d) ** 2)


def plan_power(
    predictions: Sequence[Prediction], *, alpha: float, power: float, min_seeds: int, max_seeds: int
) -> PowerPlan:
    confirmatory = [p for p in predictions if p.confirmatory]
    m = max(1, len(confirmatory))
    per: dict[str, dict[str, Any]] = {}
    problems: list[str] = []
    needed = [min_seeds]
    for p in confirmatory:
        d = p.min_effect / p.expected_sd
        n = required_n(d, alpha, power, m)
        per[p.id] = {"d": round(d, 6), "alpha_per_test": round(alpha / m, 6), "n": n}
        if n > max_seeds:
            problems.append(
                f"{p.id}: needs n={n} seeds per arm (d={d:.3f}) > max_seeds={max_seeds}; "
                "raise min_effect honestly or lower expected_sd only with evidence"
            )
        needed.append(n)
    return PowerPlan(
        seeds_per_arm=min(max(needed), max_seeds),
        per_prediction=per,
        feasible=not problems,
        problems=problems,
    )

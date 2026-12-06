"""Pure-stdlib statistical engine: Welch t-test, percentile bootstrap CI, Hedges g, Holm correction, and pilot utility."""

from __future__ import annotations

import hashlib
import math
import random
from collections.abc import Sequence
from statistics import fmean


def sample_var(xs: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    mu = fmean(xs)
    return sum((x - mu) ** 2 for x in xs) / (n - 1)


def sample_sd(xs: Sequence[float]) -> float:
    return math.sqrt(sample_var(xs))


def _betacf(a: float, b: float, x: float) -> float:
    max_iter = 200
    eps = 3.0e-14
    fpmin = 1.0e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def reg_inc_beta(a: float, b: float, x: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    lbeta = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
    front = math.exp(a * math.log(x) + b * math.log(1.0 - x) + lbeta)
    if x < (a + 1.0) / (a + b + 2.0):
        return front * _betacf(a, b, x) / a
    return 1.0 - front * _betacf(b, a, 1.0 - x) / b


def t_sf(t_val: float, df: float) -> float:
    """Upper-tail survival P(T >= t_val) for Student's t with df > 0."""
    if df <= 0 or math.isnan(t_val):
        return 1.0
    if t_val == 0.0:
        return 0.5
    x = df / (df + t_val * t_val)
    half = 0.5 * reg_inc_beta(0.5 * df, 0.5, x)
    return half if t_val > 0 else 1.0 - half


def welch_test(
    treatment: Sequence[float],
    baseline: Sequence[float],
    *,
    higher_is_better: bool = True,
) -> dict[str, float]:
    """Directed one-sided Welch's t-test where positive directed_diff means improvement."""
    nx, ny = len(treatment), len(baseline)
    if nx < 2 or ny < 2:
        return {"directed_diff": 0.0, "t": 0.0, "df": 0.0, "p_one_sided": 1.0, "p_two_sided": 1.0}
    sign = 1.0 if higher_is_better else -1.0
    x = [sign * v for v in treatment]
    y = [sign * v for v in baseline]
    mx, my = fmean(x), fmean(y)
    vx, vy = sample_var(x), sample_var(y)
    diff = mx - my
    se2 = vx / nx + vy / ny
    if se2 <= 1e-18:
        p1 = 0.0 if diff > 0 else (1.0 if diff < 0 else 0.5)
        return {
            "directed_diff": diff,
            "t": math.copysign(1e6, diff) if diff else 0.0,
            "df": float(nx + ny - 2),
            "p_one_sided": p1,
            "p_two_sided": min(1.0, 2 * min(p1, 1 - p1)),
        }
    t_stat = diff / math.sqrt(se2)
    denom = ((vx / nx) ** 2) / (nx - 1) + ((vy / ny) ** 2) / (ny - 1)
    df = (se2 * se2) / denom if denom > 0 else float(nx + ny - 2)
    p1 = t_sf(t_stat, df)
    p2 = min(1.0, 2.0 * t_sf(abs(t_stat), df))
    return {"directed_diff": diff, "t": t_stat, "df": df, "p_one_sided": p1, "p_two_sided": p2}


def bootstrap_ci(
    treatment: Sequence[float],
    baseline: Sequence[float],
    *,
    higher_is_better: bool = True,
    ci_level: float = 0.95,
    resamples: int = 2000,
    seed_key: str = "oneiros",
) -> tuple[float, float]:
    nx, ny = len(treatment), len(baseline)
    if nx == 0 or ny == 0:
        return (0.0, 0.0)
    sign = 1.0 if higher_is_better else -1.0
    x = [sign * v for v in treatment]
    y = [sign * v for v in baseline]
    seed_int = int.from_bytes(hashlib.sha256(seed_key.encode("utf-8")).digest()[:8], "big")
    rng = random.Random(seed_int)
    diffs = []
    for _ in range(resamples):
        sx = sum(x[rng.randrange(nx)] for _ in range(nx)) / nx
        sy = sum(y[rng.randrange(ny)] for _ in range(ny)) / ny
        diffs.append(sx - sy)
    diffs.sort()
    alpha = 1.0 - ci_level
    lo_idx = max(0, min(resamples - 1, int(math.floor((alpha / 2.0) * resamples))))
    hi_idx = max(0, min(resamples - 1, int(math.ceil((1.0 - alpha / 2.0) * resamples)) - 1))
    return (diffs[lo_idx], diffs[hi_idx])


def hedges_g(
    treatment: Sequence[float],
    baseline: Sequence[float],
    *,
    higher_is_better: bool = True,
) -> float:
    nx, ny = len(treatment), len(baseline)
    if nx < 2 or ny < 2:
        return 0.0
    sign = 1.0 if higher_is_better else -1.0
    x = [sign * v for v in treatment]
    y = [sign * v for v in baseline]
    pooled = ((nx - 1) * sample_var(x) + (ny - 1) * sample_var(y)) / max(1, nx + ny - 2)
    if pooled <= 1e-18:
        return 0.0
    d = (fmean(x) - fmean(y)) / math.sqrt(pooled)
    corr = 1.0 - 3.0 / (4.0 * (nx + ny) - 9.0) if (nx + ny) > 3 else 1.0
    return d * corr


def holm_adjust(p_values: dict[str, float]) -> dict[str, float]:
    """Holm-Bonferroni step-down multiplicity adjustment."""
    m = len(p_values)
    if m == 0:
        return {}
    ordered = sorted(p_values.items(), key=lambda kv: kv[1])
    adjusted: dict[str, float] = {}
    running_max = 0.0
    for rank, (key, p) in enumerate(ordered):
        adj = min(1.0, (m - rank) * max(0.0, p))
        running_max = max(running_max, adj)
        adjusted[key] = running_max
    return adjusted


def pilot_utility(
    pilot_gain: float,
    pilot_sd: float,
    novelty_score: float,
    complexity_cost: float = 0.1,
    gamma: float = 0.6,
) -> float:
    """Composite micro-pilot acquisition utility U(h) = SNR_pilot + gamma * Novelty - Cost."""
    snr = pilot_gain / max(pilot_sd, 1e-3)
    snr_bounded = max(-3.0, min(5.0, snr))
    return round(snr_bounded + gamma * novelty_score - complexity_cost, 4)

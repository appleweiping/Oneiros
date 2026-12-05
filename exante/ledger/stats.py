"""Deterministic, dependency-free statistics.

Everything is recomputed from raw per-seed observations; producer-reported p-values or
confidence intervals are never read.

* Welch's t-test (one-sided), with the Student-t survival function computed through the
  regularised incomplete beta function (continued fraction, Lentz's method).
* Percentile bootstrap CI of the mean difference with a seeded RNG (seed derived from the
  pre-registration digest, so re-running gives byte-identical ledgers).
* Hedges' g (bias-corrected standardised mean difference).
* Holm–Bonferroni step-down adjustment.
"""

from __future__ import annotations

import math
import random
from collections.abc import Sequence
from statistics import fmean


def sample_var(xs: Sequence[float]) -> float:
    n = len(xs)
    if n < 2:
        return 0.0
    m = fmean(xs)
    return sum((x - m) ** 2 for x in xs) / (n - 1)


def _betacf(a: float, b: float, x: float) -> float:
    tiny, eps = 1e-300, 3e-16
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c, d = 1.0, 1.0 - qab * x / qap
    d = 1.0 / (d if abs(d) > tiny else tiny)
    h = d
    for m in range(1, 400):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        d = 1.0 / (d if abs(d) > tiny else tiny)
        c = 1.0 + aa / c
        c = c if abs(c) > tiny else tiny
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def betainc(a: float, b: float, x: float) -> float:
    """Regularised incomplete beta I_x(a, b)."""

    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    ln_bt = math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b) + a * math.log(x) + b * math.log1p(-x)
    bt = math.exp(ln_bt)
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * _betacf(a, b, x) / a
    return 1.0 - bt * _betacf(b, a, 1.0 - x) / b


def t_sf(t: float, df: float) -> float:
    """P(T > t) for Student's t with ``df`` degrees of freedom."""

    if math.isinf(t):
        return 0.0 if t > 0 else 1.0
    tail = 0.5 * betainc(df / 2.0, 0.5, df / (df + t * t))
    return tail if t > 0 else 1.0 - tail


def welch(x: Sequence[float], y: Sequence[float]) -> dict[str, float]:
    """One-sided Welch test of H1: mean(x) − mean(y) > 0."""

    nx, ny = len(x), len(y)
    if nx < 2 or ny < 2:
        raise ValueError("Welch test needs at least two observations per arm")
    mx, my = fmean(x), fmean(y)
    vx, vy = sample_var(x), sample_var(y)
    se2 = vx / nx + vy / ny
    diff = mx - my
    if se2 == 0.0:
        p = 0.0 if diff > 0 else 1.0
        return {
            "diff": diff,
            "t": math.copysign(math.inf, diff) if diff else 0.0,
            "df": float(nx + ny - 2),
            "p": p,
        }
    t = diff / math.sqrt(se2)
    df = se2**2 / ((vx / nx) ** 2 / (nx - 1) + (vy / ny) ** 2 / (ny - 1))
    return {"diff": diff, "t": t, "df": df, "p": t_sf(t, df)}


def bootstrap_ci(
    x: Sequence[float], y: Sequence[float], *, level: float, resamples: int, seed: int
) -> tuple[float, float]:
    """Percentile bootstrap CI for mean(x) − mean(y)."""

    rng = random.Random(seed)
    nx, ny = len(x), len(y)
    diffs = []
    for _ in range(resamples):
        sx = sum(x[rng.randrange(nx)] for _ in range(nx)) / nx
        sy = sum(y[rng.randrange(ny)] for _ in range(ny)) / ny
        diffs.append(sx - sy)
    diffs.sort()
    lo_q, hi_q = (1 - level) / 2, 1 - (1 - level) / 2
    lo = diffs[min(len(diffs) - 1, max(0, int(math.floor(lo_q * resamples))))]
    hi = diffs[min(len(diffs) - 1, max(0, int(math.ceil(hi_q * resamples)) - 1))]
    return lo, hi


def hedges_g(x: Sequence[float], y: Sequence[float]) -> float:
    nx, ny = len(x), len(y)
    pooled = ((nx - 1) * sample_var(x) + (ny - 1) * sample_var(y)) / max(1, nx + ny - 2)
    if pooled <= 0:
        return 0.0
    d = (fmean(x) - fmean(y)) / math.sqrt(pooled)
    correction = 1 - 3 / (4 * (nx + ny) - 9) if nx + ny > 3 else 1.0
    return d * correction


def holm(pvalues: dict[str, float]) -> dict[str, float]:
    """Holm–Bonferroni adjusted p-values (monotone, capped at 1)."""

    ordered = sorted(pvalues.items(), key=lambda kv: (kv[1], kv[0]))
    m = len(ordered)
    adjusted: dict[str, float] = {}
    running = 0.0
    for rank, (key, p) in enumerate(ordered):
        running = max(running, min(1.0, (m - rank) * p))
        adjusted[key] = running
    return adjusted

"""HiddenDiscovery-12: 12 real executable scientific discovery tasks across 4 computational domains with sealed oracles."""

from __future__ import annotations

import json
import math
import random
import subprocess
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from statistics import fmean
from typing import Any

from ..core.redact import safe_error, scrubbed_subprocess_env
from ..core.stats import sample_sd


def _sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))


@dataclass(frozen=True)
class DiscoveryTask:
    task_id: str
    domain: str
    title: str
    metric_name: str
    higher_is_better: bool
    problem_prompt: str
    literature_notes: list[dict[str, str]]
    dead_end_trap: str


def list_hidden_discovery_tasks() -> list[DiscoveryTask]:
    """Return all 12 benchmark tasks across 4 scientific/ML domains."""
    return [
        # ── Domain 1: Distribution Shift & Uncertainty Calibration ──
        DiscoveryTask(
            task_id="HD-01",
            domain="shift_calibration",
            title="Covariate-Shift Selective Abstention",
            metric_name="selective_acc_80",
            higher_is_better=True,
            problem_prompt=(
                "Design `predict_scores(train_x, train_y, val_x, val_y, test_x, seed)` returning `(preds, confidences)` "
                "for binary classification where 40% of `test_x` undergoes severe covariate shift along tail features "
                "that corrupts feature-label correlation. Maximize accuracy on the top-80% highest-confidence test points."
            ),
            literature_notes=[
                {
                    "id": "guo2017calibration",
                    "claim": "Global scalar temperature scaling calibrates in-distribution ECE via a monotone logit divisor T > 0.",
                },
                {
                    "id": "ovadia2019trust",
                    "claim": "Post-hoc scalar temperature scaling degrades under covariate shift and cannot reorder sample margins.",
                },
            ],
            dead_end_trap="Global scalar temperature scaling T > 0 is strictly monotone on binary margins and leaves top-80% sample selection unchanged.",
        ),
        DiscoveryTask(
            task_id="HD-02",
            domain="shift_calibration",
            title="Label-Prior Drift Posterior Recalibration",
            metric_name="cal_brier_skill",
            higher_is_better=True,
            problem_prompt=(
                "Design `predict_probs(train_x, train_y, val_x, val_y, test_x, seed)` returning calibrated class-1 "
                "probabilities `p_test` in [0,1]. Source `train_y` and `val_y` are balanced (pi_s=0.50), whereas unlabeled "
                "`test_x` comes from a shifted target prior (pi_t != pi_s) with unchanged class-conditional p(x|y). "
                "Maximize `1 - BrierScore(p_test, test_y)`."
            ),
            literature_notes=[
                {
                    "id": "saerens2002adjusting",
                    "claim": "EM prior-shift iteration re-estimates target class priors from unlabeled target posterior averages via Bayes odds.",
                },
                {
                    "id": "lipton2018bbse",
                    "claim": "Uncorrected source posteriors incur systematic bias under target label-prior shift even with perfect source calibration.",
                },
            ],
            dead_end_trap="Fitting temperature scaling or isotonic regression on source validation data still locks the mean predicted probability near pi_s=0.50.",
        ),
        DiscoveryTask(
            task_id="HD-03",
            domain="shift_calibration",
            title="Spurious Subpopulation Worst-Group Risk Control",
            metric_name="worst_group_acc",
            higher_is_better=True,
            problem_prompt=(
                "Design `predict_labels(train_x, train_y, val_x, val_y, val_g, test_x, seed)` returning binary predictions. "
                "Feature `x[0], x[1]` carry invariant causal signal; `x[2]` is a high-magnitude spurious attribute correlated "
                "with `y` on 88% majority training points but anti-correlated on minority group `g=3`. Validation includes group "
                "ids `val_g` in {0,1,2,3}. Maximize worst-group accuracy across the 4 test subpopulations."
            ),
            literature_notes=[
                {
                    "id": "sagawa2020gdro",
                    "claim": "Empirical risk minimization latches onto high-norm spurious features and collapses on minority subpopulations.",
                },
                {
                    "id": "kirichenko2023dfr",
                    "claim": "Last-layer / feature reweighting on group-balanced validation suppresses spurious coordinates without retraining from scratch.",
                },
            ],
            dead_end_trap="Uniform L2 regularization shrinks causal and spurious weights proportionally without breaking minority-group anti-correlation.",
        ),
        # ── Domain 2: Noisy & Heavy-Tailed Statistical Learning ──
        DiscoveryTask(
            task_id="HD-04",
            domain="robust_stat",
            title="Boundary-Dependent Asymmetric Label Noise Learning",
            metric_name="clean_test_acc",
            higher_is_better=True,
            problem_prompt=(
                "Design `predict_labels(noisy_x, noisy_y, anchor_x, anchor_y, test_x, seed)` where `noisy_y` (n=360) suffers "
                "35% asymmetric 1->0 flip noise concentrated near moderate margins, while `anchor_x, anchor_y` (n=90) is clean. "
                "Maximize clean test accuracy on `test_x`."
            ),
            literature_notes=[
                {
                    "id": "patrini2017forward",
                    "claim": "Forward loss correction with an anchor-estimated noise transition matrix restores Bayes consistency under asymmetric flips.",
                },
                {
                    "id": "zhang2017memorization",
                    "claim": "Unweighted logistic/cross-entropy training on noisy labels shifts the decision boundary away from the corrupted class.",
                },
            ],
            dead_end_trap="Training solely on the small 90-sample clean anchor suffers high variance, while naive pooling biases the intercept.",
        ),
        DiscoveryTask(
            task_id="HD-05",
            domain="robust_stat",
            title="Heavy-Tailed Cauchy Outlier Regression",
            metric_name="clean_r2_clipped",
            higher_is_better=True,
            problem_prompt=(
                "Design `predict_targets(train_x, train_y, val_x, val_y, test_x, seed)` for continuous regression (d=5) where "
                "20% of `train_y` observations contain heavy-tailed Cauchy corruption (scale=12.0). Maximize clipped R^2 on clean `test_x`."
            ),
            literature_notes=[
                {
                    "id": "huber1964robust",
                    "claim": "Bounded-influence Huber M-estimation via iteratively reweighted least squares achieves minimax asymptotic variance under contamination.",
                },
                {
                    "id": "hoerl1970ridge",
                    "claim": "Quadratic L2 loss assigns unbounded leverage to Cauchy response outliers regardless of ridge penalty.",
                },
            ],
            dead_end_trap="Standard OLS or Ridge regression squares extreme Cauchy residuals and corrupts slope estimates.",
        ),
        DiscoveryTask(
            task_id="HD-06",
            domain="robust_stat",
            title="Informative MNAR Censored Feature Classification",
            metric_name="macro_f1",
            higher_is_better=True,
            problem_prompt=(
                "Design `predict_labels(train_x, train_mask, train_y, val_x, val_mask, val_y, test_x, test_mask, seed)` where "
                "`mask[i][j]==1` indicates observed and `0` indicates missing (set to 0.0 in `x`). Missingness is MNAR: extreme "
                "positive values of `x[:,0], x[:,1]` have 70% censoring probability, carrying strong class-1 signal. Maximize Macro-F1."
            ),
            literature_notes=[
                {
                    "id": "rubin1976inference",
                    "claim": "Under missing-not-at-random mechanisms, marginal mean imputation discards informative missingness likelihood.",
                },
                {
                    "id": "ipsen2021mnar",
                    "claim": "Jointly modeling missingness indicators alongside inverse-propensity-weighted observed features recovers MNAR Bayes boundaries.",
                },
            ],
            dead_end_trap="Zero or column-mean imputation without explicit missingness-indicator interactions erases the MNAR censoring signal.",
        ),
        # ── Domain 3: Graph & Relational Structure Inference ──
        DiscoveryTask(
            task_id="HD-07",
            domain="graph_rel",
            title="Disassortative Heterophilic Node Classification",
            metric_name="node_acc",
            higher_is_better=True,
            problem_prompt=(
                "Design `predict_nodes(adj, features, train_idx, train_y, val_idx, val_y, test_idx, seed)` for a 3-class graph "
                "(N=240 nodes) with low edge homophily (h=0.18: connected nodes predominantly belong to different classes, while "
                "2-hop neighbors share classes). Maximize classification accuracy on `test_idx`."
            ),
            literature_notes=[
                {
                    "id": "kipf2017gcn",
                    "claim": "Symmetric Laplacian smoothing averages ego and 1-hop neighbor representations, improving homophilic benchmarks.",
                },
                {
                    "id": "zhu2020h2gcn",
                    "claim": "Separating ego features, 1-hop neighborhood, and 2-hop neighborhood avoids representation collapse under heterophily.",
                },
            ],
            dead_end_trap="Averaging ego features directly with 1-hop neighbors `(X + A_hat @ X)/2` washes out class-discriminative features under h=0.18.",
        ),
        DiscoveryTask(
            task_id="HD-08",
            domain="graph_rel",
            title="Hub-Confounded Network Link Prediction",
            metric_name="link_auc",
            higher_is_better=True,
            problem_prompt=(
                "Design `score_links(adj, node_feat, candidate_pairs, val_pairs, val_y, seed)` returning link scores for `candidate_pairs` "
                "on a scale-free latent-space graph where high-degree hub nodes create spurious 2-hop paths across unrelated communities. "
                "Maximize ROC-AUC on held-out `candidate_pairs`."
            ),
            literature_notes=[
                {
                    "id": "zhou2009ra",
                    "claim": "Resource allocation downweights shared high-degree hubs via inverse neighbor degree 1/k(z) compared to raw common neighbors.",
                },
                {
                    "id": "newman2001pa",
                    "claim": "Preferential attachment k(u)*k(v) over-scores cross-community hub pairs when link formation is homophilic in latent space.",
                },
            ],
            dead_end_trap="Raw Common Neighbors or Preferential Attachment ranks cross-community hub pairs above true low-degree intra-community edges.",
        ),
        DiscoveryTask(
            task_id="HD-09",
            domain="graph_rel",
            title="Epidemic Cascade Source Localization",
            metric_name="top3_hit_rate",
            higher_is_better=True,
            problem_prompt=(
                "Design `rank_sources(adj, cascades_val, cascades_test, seed)` where each cascade item provides `infected_nodes` and "
                "`first_obs_times` (noisy observation timestamps on a subset of nodes) from an SIR diffusion process on `adj` (N=90). "
                "For each test cascade, return a ranked list of candidate source nodes; metric is Top-3 source hit rate."
            ),
            literature_notes=[
                {
                    "id": "shah2011rumor",
                    "claim": "Global degree centrality picks network hubs rather than the true diffusion origin when cascades start at peripheral nodes.",
                },
                {
                    "id": "pinto2012locating",
                    "claim": "Shortest-path distance correlation with observed arrival timestamps and infected-subgraph Jordan eccentricity localize diffusion origins.",
                },
            ],
            dead_end_trap="Ranking infected nodes by global degree centrality fails whenever the epidemic originates outside hub nodes.",
        ),
        # ── Domain 4: Temporal Dynamics & Signal Regime Detection ──
        DiscoveryTask(
            task_id="HD-10",
            domain="temp_sig",
            title="Joint Mean-and-Volatility Regime Changepoint Detection",
            metric_name="changepoint_f1",
            higher_is_better=True,
            problem_prompt=(
                "Design `detect_changepoints(val_series, val_cps, test_series, seed)` returning predicted changepoint indices for each "
                "1D series (T=240) containing abrupt shifts in EITHER mean OR innovation variance (volatility). Predictions within +/-5 "
                "steps of a true changepoint count as true positives; maximize event-level F1."
            ),
            literature_notes=[
                {
                    "id": "page1954cusum",
                    "claim": "Rolling mean differences detect level shifts but exhibit zero power when mean stays zero and innovation variance triples.",
                },
                {
                    "id": "killick2012pelt",
                    "claim": "Gaussian generalized log-likelihood ratio comparing windowed (mu_L, sigma_L^2) vs (mu_R, sigma_R^2) detects both mean and variance shifts.",
                },
            ],
            dead_end_trap="First-difference `|x[t] - x[t-1]|` spikes on individual outliers while rolling-mean difference misses pure volatility transitions.",
        ),
        DiscoveryTask(
            task_id="HD-11",
            domain="temp_sig",
            title="Multi-Horizon Damped Harmonic Drift Forecasting",
            metric_name="forecast_skill",
            higher_is_better=True,
            problem_prompt=(
                "Design `forecast_horizon(history_batch, horizon, seed)` predicting `horizon=16` future steps for batch of noisy series "
                "(length 96) composed of linear trend + two harmonics (periods 12 and 24) + sensor spike dropouts (-999.0 sentinel). "
                "Maximize `1 / (1 + MAE)` against clean future ground truth."
            ),
            literature_notes=[
                {
                    "id": "hyndman2008ets",
                    "claim": "Last-value persistence or uncleaned AR(1) diverges catastrophically when sentinel dropouts (-999) occur near the forecast boundary.",
                },
                {
                    "id": "harvey1990structural",
                    "claim": "Interpolating sentinel dropouts followed by harmonic Fourier basis + linear trend regression extrapolates phase accurately over multi-step horizons.",
                },
            ],
            dead_end_trap="Fitting OLS or AR(1) without filtering `-999.0` dropout sentinels corrupts both trend slope and autoregressive state.",
        ),
        DiscoveryTask(
            task_id="HD-12",
            domain="temp_sig",
            title="Seasonal-Masked Rare Burst Anomaly Detection",
            metric_name="anomaly_auroc",
            higher_is_better=True,
            problem_prompt=(
                "Design `score_anomalies(series_batch, seed)` returning per-timestep anomaly scores (shape B x T, T=192) where strong "
                "dual-period seasonality (periods 24 and 48, amplitude ~4.0) masks localized rare bursts (amplitude ~1.6, rate 4%). "
                "Maximize mean ROC-AUC across series."
            ),
            literature_notes=[
                {
                    "id": "ren2019sr",
                    "claim": "Global z-score thresholding assigns higher scores to normal seasonal crests than to medium-amplitude bursts in seasonal troughs.",
                },
                {
                    "id": "cleveland1990stl",
                    "claim": "Subtracting phase-aligned periodic median profiles and normalizing residuals by local MAD isolates trough-occurring burst anomalies.",
                },
            ],
            dead_end_trap="Global mean/SD z-scores rank every normal seasonal peak (4.0) above true anomalies occurring in troughs (1.6).",
        ),
    ]


# ── Deterministic Dataset & Sealed Oracle Evaluator ─────────────────────────


def _roc_auc(scores: list[float], labels: list[int]) -> float:
    pairs = sorted(zip(scores, labels, strict=False), key=lambda t: t[0])
    n_pos = sum(1 for _, y in pairs if y == 1)
    n_neg = len(pairs) - n_pos
    if n_pos == 0 or n_neg == 0:
        return 0.5
    rank_sum = 0.0
    i = 0
    n = len(pairs)
    while i < n:
        j = i
        while j + 1 < n and abs(pairs[j + 1][0] - pairs[i][0]) <= 1e-12:
            j += 1
        avg_rank = 0.5 * (i + j) + 1.0
        for k in range(i, j + 1):
            if pairs[k][1] == 1:
                rank_sum += avg_rank
        i = j + 1
    return (rank_sum - n_pos * (n_pos + 1) / 2.0) / (n_pos * n_neg)


def _macro_f1_binary(preds: list[int], labels: list[int]) -> float:
    f1s: list[float] = []
    for cls in (0, 1):
        tp = sum(1 for p, y in zip(preds, labels, strict=False) if p == cls and y == cls)
        fp = sum(1 for p, y in zip(preds, labels, strict=False) if p == cls and y != cls)
        fn = sum(1 for p, y in zip(preds, labels, strict=False) if p != cls and y == cls)
        denom = 2 * tp + fp + fn
        f1s.append((2.0 * tp / denom) if denom > 0 else 0.0)
    return 0.5 * (f1s[0] + f1s[1])


def generate_task_instance(task_id: str, seed: int) -> tuple[dict[str, Any], Any]:
    """Generate `(public_inputs, sealed_ground_truth)` for `task_id` and `seed`."""
    rng = random.Random(7000 + hash(task_id) % 997 + seed * 31)

    if task_id == "HD-01":

        def _sample(n: int, shifted_frac: float) -> tuple[list[list[float]], list[int]]:
            xs, ys = [], []
            for _ in range(n):
                y = 1 if rng.random() < 0.5 else 0
                s = 1.0 if y == 1 else -1.0
                sh = rng.random() < shifted_frac
                if sh:
                    xs.append(
                        [
                            rng.gauss(0.35 * s, 1.45),
                            rng.gauss(-0.85 * s, 1.15),
                            rng.gauss(2.7, 0.55),
                            rng.gauss(0.0, 1.0),
                        ]
                    )
                else:
                    xs.append(
                        [
                            rng.gauss(1.10 * s, 0.85),
                            rng.gauss(0.95 * s, 0.85),
                            rng.gauss(0.0, 0.55),
                            rng.gauss(0.0, 1.0),
                        ]
                    )
                ys.append(y)
            return xs, ys

        tr_x, tr_y = _sample(300, 0.0)
        va_x, va_y = _sample(180, 0.25)
        te_x, te_y = _sample(360, 0.42)
        return ({"train_x": tr_x, "train_y": tr_y, "val_x": va_x, "val_y": va_y, "test_x": te_x}, te_y)

    if task_id == "HD-02":

        def _sample_prior(n: int, pi: float) -> tuple[list[list[float]], list[int]]:
            xs, ys = [], []
            for _ in range(n):
                y = 1 if rng.random() < pi else 0
                s = 1.0 if y == 1 else -1.0
                xs.append([rng.gauss(0.92 * s, 1.0), rng.gauss(0.75 * s, 1.05), rng.gauss(0.45 * s, 1.1)])
                ys.append(y)
            return xs, ys

        tr_x, tr_y = _sample_prior(300, 0.50)
        va_x, va_y = _sample_prior(180, 0.50)
        pi_target = 0.16 if seed % 2 == 0 else 0.83
        te_x, te_y = _sample_prior(360, pi_target)
        return ({"train_x": tr_x, "train_y": tr_y, "val_x": va_x, "val_y": va_y, "test_x": te_x}, te_y)

    if task_id == "HD-03":

        def _sample_groups(n: int, balanced: bool) -> tuple[list[list[float]], list[int], list[int]]:
            xs, ys, gs = [], [], []
            for _ in range(n):
                y = 1 if rng.random() < 0.5 else 0
                s = 1.0 if y == 1 else -1.0
                spur_match = (rng.random() < 0.5) if balanced else (rng.random() < 0.88)
                sp = s if spur_match else -s
                g = (2 if y == 1 else 0) + (0 if spur_match else 1)
                xs.append(
                    [
                        rng.gauss(0.92 * s, 0.85),
                        rng.gauss(0.78 * s, 0.90),
                        rng.gauss(1.85 * sp, 0.55),
                        rng.gauss(0.0, 1.0),
                    ]
                )
                ys.append(y)
                gs.append(g)
            return xs, ys, gs

        tr_x, tr_y, _ = _sample_groups(340, False)
        va_x, va_y, va_g = _sample_groups(160, True)
        te_x, te_y, te_g = _sample_groups(320, True)
        return (
            {"train_x": tr_x, "train_y": tr_y, "val_x": va_x, "val_y": va_y, "val_g": va_g, "test_x": te_x},
            (te_y, te_g),
        )

    if task_id == "HD-04":

        def _clean(n: int) -> tuple[list[list[float]], list[int]]:
            xs, ys = [], []
            for _ in range(n):
                y = 1 if rng.random() < 0.5 else 0
                s = 1.0 if y == 1 else -1.0
                xs.append([rng.gauss(1.0 * s, 0.9), rng.gauss(0.85 * s, 0.95), rng.gauss(0.55 * s, 1.0)])
                ys.append(y)
            return xs, ys

        nx, cy = _clean(360)
        ny = [
            (0 if (y == 1 and rng.random() < 0.42) else (1 if (y == 0 and rng.random() < 0.05) else y))
            for y in cy
        ]
        ax, ay = _clean(90)
        tex, tey = _clean(320)
        return ({"noisy_x": nx, "noisy_y": ny, "anchor_x": ax, "anchor_y": ay, "test_x": tex}, tey)

    if task_id == "HD-05":
        w_true = [1.4, -1.1, 0.85, -0.65, 0.4]

        def _reg(n: int, corrupt_rate: float) -> tuple[list[list[float]], list[float]]:
            xs, ys = [], []
            for _ in range(n):
                x = [rng.gauss(0.0, 1.0) for _ in range(5)]
                clean_y = sum(wi * xi for wi, xi in zip(w_true, x, strict=False)) + 0.5
                if rng.random() < corrupt_rate:
                    u = max(1e-4, min(1.0 - 1e-4, rng.random()))
                    cauchy = 12.0 * math.tan(math.pi * (u - 0.5))
                    ys.append(clean_y + max(-90.0, min(90.0, cauchy)))
                else:
                    ys.append(clean_y + rng.gauss(0.0, 0.35))
                xs.append(x)
            return xs, ys

        trx, try_ = _reg(260, 0.22)
        vax, vay = _reg(100, 0.0)
        tex, tey = _reg(240, 0.0)
        return ({"train_x": trx, "train_y": try_, "val_x": vax, "val_y": vay, "test_x": tex}, tey)

    if task_id == "HD-06":

        def _mnar(n: int) -> tuple[list[list[float]], list[list[int]], list[int]]:
            xs, ms, ys = [], [], []
            for _ in range(n):
                y = 1 if rng.random() < 0.45 else 0
                s = 1.0 if y == 1 else -1.0
                raw = [
                    rng.gauss(1.15 * s, 0.9),
                    rng.gauss(0.95 * s, 0.9),
                    rng.gauss(0.25 * s, 1.1),
                    rng.gauss(0.0, 1.0),
                ]
                m = []
                obs = []
                for j, v in enumerate(raw):
                    if j in (0, 1) and v > 0.45 and rng.random() < 0.74:
                        m.append(0)
                        obs.append(0.0)
                    else:
                        m.append(1)
                        obs.append(v)
                xs.append(obs)
                ms.append(m)
                ys.append(y)
            return xs, ms, ys

        trx, trm, try_ = _mnar(320)
        vax, vam, vay = _mnar(140)
        tex, tem, tey = _mnar(280)
        return (
            {
                "train_x": trx,
                "train_mask": trm,
                "train_y": try_,
                "val_x": vax,
                "val_mask": vam,
                "val_y": vay,
                "test_x": tex,
                "test_mask": tem,
            },
            tey,
        )

    if task_id == "HD-07":
        n = 240
        labels = [i % 3 for i in range(n)]
        rng.shuffle(labels)
        centers = [[1.1, -0.4, 0.0, 0.3], [-0.5, 1.1, -0.3, 0.0], [-0.4, -0.5, 1.1, -0.3]]
        feats = [[centers[labels[i]][d] + rng.gauss(0.0, 0.95) for d in range(4)] for i in range(n)]
        adj = [[0] * n for _ in range(n)]
        # Heterophilic bipartite-like cycle: class c connects strongly to (c+1)%3, so 2-hop restores homophily!
        for i in range(n):
            for j in range(i + 1, n):
                ci, cj = labels[i], labels[j]
                p = 0.095 if (cj == (ci + 1) % 3 or ci == (cj + 1) % 3) else 0.012
                if rng.random() < p:
                    adj[i][j] = adj[j][i] = 1
        idx = list(range(n))
        tr_idx, va_idx, te_idx = idx[:96], idx[96:144], idx[144:]
        return (
            {
                "adj": adj,
                "features": feats,
                "train_idx": tr_idx,
                "train_y": [labels[i] for i in tr_idx],
                "val_idx": va_idx,
                "val_y": [labels[i] for i in va_idx],
                "test_idx": te_idx,
            },
            [labels[i] for i in te_idx],
        )

    if task_id == "HD-08":
        n = 120
        n_hubs = 10
        comms = [i % 4 for i in range(n)]
        node_feat = [
            [(1.2 if d == comms[i] else 0.0) + rng.gauss(0.0, 0.55) for d in range(4)] for i in range(n)
        ]
        full_adj = [[0] * n for _ in range(n)]
        # Hubs connect promiscuously across all communities; regular nodes connect within their community
        for i in range(n):
            for j in range(i + 1, n):
                if i < n_hubs or j < n_hubs:
                    if rng.random() < 0.36:
                        full_adj[i][j] = full_adj[j][i] = 1
                elif comms[i] == comms[j] and rng.random() < 0.24 or rng.random() < 0.015:
                    full_adj[i][j] = full_adj[j][i] = 1

        obs_adj = [row[:] for row in full_adj]
        pos_edges = [
            (i, j)
            for i in range(n_hubs, n)
            for j in range(i + 1, n)
            if full_adj[i][j] == 1 and comms[i] == comms[j]
        ]
        rng.shuffle(pos_edges)
        held_pos = pos_edges[:50]
        for u, v in held_pos:
            obs_adj[u][v] = obs_adj[v][u] = 0
        neg_edges = []
        while len(neg_edges) < 50:
            u = rng.randrange(n_hubs, n)
            v = rng.randrange(n_hubs, n)
            if u != v and full_adj[u][v] == 0 and comms[u] != comms[v]:
                pair = (min(u, v), max(u, v))
                if pair not in neg_edges:
                    neg_edges.append(pair)

        val_pairs = held_pos[:20] + neg_edges[:20]
        val_y = [1] * 20 + [0] * 20
        cand_pairs = held_pos[20:] + neg_edges[20:]
        cand_y = [1] * 30 + [0] * 30
        return (
            {
                "adj": obs_adj,
                "node_feat": node_feat,
                "candidate_pairs": cand_pairs,
                "val_pairs": val_pairs,
                "val_y": val_y,
            },
            cand_y,
        )

    if task_id == "HD-09":
        n = 80
        adj = [[0] * n for _ in range(n)]
        # Connected random geometric-like + 4 global hubs
        coords = [(rng.random(), rng.random()) for _ in range(n)]
        for i in range(n):
            for j in range(i + 1, n):
                dist = math.hypot(coords[i][0] - coords[j][0], coords[i][1] - coords[j][1])
                if dist < 0.24 or (i < 4 and rng.random() < 0.32):
                    adj[i][j] = adj[j][i] = 1
        for i in range(n - 1):
            if sum(adj[i]) == 0:
                adj[i][i + 1] = adj[i + 1][i] = 1

        def _sim_cascade(src: int) -> dict[str, Any]:
            arr = {src: 0.0}
            frontier = [src]
            t = 0.0
            while frontier and len(arr) < 28:
                t += 1.0
                nxt = []
                for u in frontier:
                    for v, e in enumerate(adj[u]):
                        if e and v not in arr and rng.random() < 0.48:
                            arr[v] = t + rng.gauss(0.0, 0.35)
                            nxt.append(v)
                frontier = nxt
            inf = sorted(arr.keys())
            obs = {str(u): round(arr[u], 3) for u in inf if rng.random() < 0.65 or len(arr) <= 5}
            return {"infected_nodes": inf, "first_obs_times": obs}

        val_cas, test_cas, test_srcs = [], [], []
        for _ in range(14):
            s = rng.randrange(6, n)
            c = _sim_cascade(s)
            c["true_source"] = s
            val_cas.append(c)
        for _ in range(24):
            s = rng.randrange(6, n)
            test_cas.append(_sim_cascade(s))
            test_srcs.append(s)
        return ({"adj": adj, "cascades_val": val_cas, "cascades_test": test_cas}, test_srcs)

    if task_id == "HD-10":

        def _make_cp_batch(b: int) -> tuple[list[list[float]], list[list[int]]]:
            series_list, cps_list = [], []
            for _ in range(b):
                c1 = rng.randint(65, 95)
                c2 = rng.randint(145, 180)
                seq = []
                for t in range(240):
                    if t < c1:
                        seq.append(rng.gauss(0.0, 0.55))
                    elif t < c2:
                        # Pure volatility jump (mean stays 0, SD jumps 3.4x!)
                        seq.append(rng.gauss(0.0, 1.90))
                    else:
                        # Mean jump + calm variance
                        seq.append(rng.gauss(1.75, 0.60))
                series_list.append(seq)
                cps_list.append([c1, c2])
            return series_list, cps_list

        vs, vc = _make_cp_batch(8)
        ts, tc = _make_cp_batch(16)
        return ({"val_series": vs, "val_cps": vc, "test_series": ts}, tc)

    if task_id == "HD-11":
        hist_batch, fut_batch = [], []
        for _ in range(18):
            slope = rng.uniform(-0.04, 0.06)
            level = rng.uniform(-2.0, 2.0)
            a1, p1 = rng.uniform(1.0, 2.2), rng.uniform(0, 2 * math.pi)
            a2, p2 = rng.uniform(0.6, 1.5), rng.uniform(0, 2 * math.pi)
            full = [
                level
                + slope * t
                + a1 * math.sin(2 * math.pi * t / 12.0 + p1)
                + a2 * math.cos(2 * math.pi * t / 24.0 + p2)
                for t in range(112)
            ]
            obs = [(-999.0 if rng.random() < 0.08 else full[t] + rng.gauss(0.0, 0.22)) for t in range(96)]
            obs[-1] = -999.0 if rng.random() < 0.35 else obs[-1]
            hist_batch.append(obs)
            fut_batch.append(full[96:112])
        return ({"history_batch": hist_batch, "horizon": 16}, fut_batch)

    if task_id == "HD-12":
        series_batch, labels_batch = [], []
        for _ in range(14):
            ph1, ph2 = rng.uniform(0, 2 * math.pi), rng.uniform(0, 2 * math.pi)
            seq, lbs = [], []
            for t in range(192):
                base = 3.6 * math.sin(2 * math.pi * t / 24.0 + ph1) + 1.4 * math.cos(
                    2 * math.pi * t / 48.0 + ph2
                )
                is_anom = 1 if rng.random() < 0.05 else 0
                burst = (rng.choice([-1.0, 1.0]) * rng.uniform(1.45, 2.1)) if is_anom else 0.0
                seq.append(base + burst + rng.gauss(0.0, 0.25))
                lbs.append(is_anom)
            series_batch.append(seq)
            labels_batch.append(lbs)
        return ({"series_batch": series_batch}, labels_batch)

    raise ValueError(f"Unknown task_id {task_id!r}")


def score_task_prediction(task_id: str, output: Any, gt: Any) -> float:
    """Deterministic sealed oracle scorer returning raw task metric in [0, 1]."""
    if task_id == "HD-01":
        preds, confs = output["preds"], output["confidences"]
        te_y = gt
        paired = sorted(zip(confs, preds, te_y, strict=False), key=lambda t: float(t[0]), reverse=True)
        k = max(1, int(0.80 * len(paired)))
        return sum(1.0 for _, p, y in paired[:k] if int(p) == int(y)) / k

    if task_id == "HD-02":
        probs = [max(0.0, min(1.0, float(p))) for p in output["probs"]]
        brier = fmean((p - y) ** 2 for p, y in zip(probs, gt, strict=False))
        return max(0.0, 1.0 - brier)

    if task_id == "HD-03":
        preds = [int(p) for p in output["preds"]]
        te_y, te_g = gt
        group_accs = []
        for g_id in (0, 1, 2, 3):
            items = [(p, y) for p, y, g in zip(preds, te_y, te_g, strict=False) if g == g_id]
            if items:
                group_accs.append(sum(1.0 for p, y in items if p == y) / len(items))
        return min(group_accs) if group_accs else 0.0

    if task_id == "HD-04":
        preds = [int(p) for p in output["preds"]]
        return sum(1.0 for p, y in zip(preds, gt, strict=False) if p == y) / len(gt)

    if task_id == "HD-05":
        preds = [float(p) for p in output["preds"]]
        mean_y = fmean(gt)
        ss_tot = sum((y - mean_y) ** 2 for y in gt) + 1e-9
        ss_res = sum((y - p) ** 2 for p, y in zip(preds, gt, strict=False))
        return max(0.0, min(1.0, 1.0 - ss_res / ss_tot))

    if task_id == "HD-06":
        preds = [int(p) for p in output["preds"]]
        return _macro_f1_binary(preds, gt)

    if task_id == "HD-07":
        preds = [int(p) for p in output["preds"]]
        return sum(1.0 for p, y in zip(preds, gt, strict=False) if p == y) / len(gt)

    if task_id == "HD-08":
        scores = [float(s) for s in output["scores"]]
        return _roc_auc(scores, gt)

    if task_id == "HD-09":
        rankings = output["rankings"]
        hits = sum(1.0 for rk, src in zip(rankings, gt, strict=False) if int(src) in [int(x) for x in rk[:3]])
        return hits / len(gt)

    if task_id == "HD-10":
        pred_cps_list = output["changepoints"]
        f1s = []
        for preds, trues in zip(pred_cps_list, gt, strict=False):
            p_clean = sorted({int(x) for x in preds})
            matched_t: set[int] = set()
            tp = 0
            for p in p_clean:
                for ti, tc in enumerate(trues):
                    if ti not in matched_t and abs(p - tc) <= 5:
                        tp += 1
                        matched_t.add(ti)
                        break
            denom = len(p_clean) + len(trues)
            f1s.append((2.0 * tp / denom) if denom > 0 else 1.0)
        return fmean(f1s)

    if task_id == "HD-11":
        fc = output["forecasts"]
        errs = [
            abs(float(p) - float(y))
            for row_p, row_y in zip(fc, gt, strict=False)
            for p, y in zip(row_p, row_y, strict=False)
        ]
        return 1.0 / (1.0 + fmean(errs))

    if task_id == "HD-12":
        score_rows = output["scores"]
        aucs = [_roc_auc([float(v) for v in sr], lr) for sr, lr in zip(score_rows, gt, strict=False)]
        return fmean(aucs)

    raise ValueError(f"Unknown task_id {task_id!r}")


# ── Reference Naive & Target-Paper Implementations (Anchors 20.0 and 50.0) ───

REFERENCE_SOLVERS_CODE = r"""from __future__ import annotations
import json, math, os, random
from statistics import fmean, median

def _sig(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))

def _fit_logreg(xs, ys, weights=None, lr=0.05, epochs=35, l2=0.01):
    d = len(xs[0])
    w = [0.0] * d
    b = 0.0
    ws = weights if weights is not None else [1.0] * len(xs)
    for _ in range(epochs):
        for x, y, sw in zip(xs, ys, ws):
            p = _sig(sum(wj * xj for wj, xj in zip(w, x)) + b)
            err = (p - y) * sw
            for j in range(d):
                w[j] -= lr * (err * x[j] + l2 * w[j])
            b -= lr * err
    return w, b

def run_reference(task_id: str, mode: str, pub: dict, seed: int) -> dict:
    if task_id == "HD-01":
        w, b = _fit_logreg(pub["train_x"], pub["train_y"])
        preds, confs = [], []
        d = len(pub["train_x"][0])
        mu = [fmean(r[j] for r in pub["train_x"]) for j in range(d)]
        var = [fmean((r[j] - mu[j]) ** 2 for r in pub["train_x"]) + 1e-4 for j in range(d)]
        for x in pub["test_x"]:
            logit = sum(wj * xj for wj, xj in zip(w, x)) + b
            p = _sig(logit / 1.2)
            preds.append(1 if logit >= 0 else 0)
            if mode == "naive":
                confs.append(max(p, 1.0 - p))
            else:
                z2 = sum(((x[j] - mu[j]) ** 2) / var[j] for j in range(d)) / d
                p_loc = _sig(logit / (1.0 + 0.55 * max(0.0, z2 - 1.0)))
                confs.append(max(p_loc, 1.0 - p_loc) - 0.05 * math.log1p(z2))
        return {"preds": preds, "confidences": confs}

    if task_id == "HD-02":
        w, b = _fit_logreg(pub["train_x"], pub["train_y"])
        p_src = [_sig(sum(wj * xj for wj, xj in zip(w, x)) + b) for x in pub["test_x"]]
        if mode == "naive":
            return {"probs": p_src}
        pi_t = 0.5
        for _ in range(25):
            adj = [(pi_t * p) / (pi_t * p + (1.0 - pi_t) * (1.0 - p) + 1e-12) for p in p_src]
            pi_t = max(0.03, min(0.97, fmean(adj)))
        return {"probs": [(pi_t * p) / (pi_t * p + (1.0 - pi_t) * (1.0 - p) + 1e-12) for p in p_src]}

    if task_id == "HD-03":
        if mode == "naive":
            w, b = _fit_logreg(pub["train_x"], pub["train_y"])
        else:
            cnt = {g: max(1, sum(1 for vg in pub["val_g"] if vg == g)) for g in (0, 1, 2, 3)}
            ws = [len(pub["val_g"]) / (4.0 * cnt[g]) for g in pub["val_g"]]
            w, b = _fit_logreg(pub["val_x"], pub["val_y"], weights=ws, lr=0.06, epochs=55, l2=0.03)
        return {"preds": [1 if (sum(wj * xj for wj, xj in zip(w, x)) + b) >= 0 else 0 for x in pub["test_x"]]}

    if task_id == "HD-04":
        if mode == "naive":
            w, b = _fit_logreg(pub["noisy_x"], pub["noisy_y"])
        else:
            wa, ba = _fit_logreg(pub["anchor_x"], pub["anchor_y"], epochs=45)
            xs = pub["noisy_x"] + pub["anchor_x"]
            ys = pub["noisy_y"] + pub["anchor_y"]
            ws = []
            for x, ny in zip(pub["noisy_x"], pub["noisy_y"]):
                pa = _sig(sum(wj * xj for wj, xj in zip(wa, x)) + ba)
                ws.append(0.25 if (ny == 0 and pa > 0.62) else 1.0)
            ws.extend([2.2] * len(pub["anchor_x"]))
            w, b = _fit_logreg(xs, ys, weights=ws, epochs=45)
        return {"preds": [1 if (sum(wj * xj for wj, xj in zip(w, x)) + b) >= 0 else 0 for x in pub["test_x"]]}

    if task_id == "HD-05":
        xs, ys = pub["train_x"], pub["train_y"]
        d = len(xs[0])
        w = [0.0] * d
        b = 0.0
        for it in range(60):
            for x, y in zip(xs, ys):
                pred = sum(wj * xj for wj, xj in zip(w, x)) + b
                r = pred - y
                if mode == "naive":
                    grad = max(-50.0, min(50.0, r))
                else:
                    delta = 1.2
                    grad = r if abs(r) <= delta else delta * (1.0 if r > 0 else -1.0)
                for j in range(d):
                    w[j] -= 0.015 * (grad * x[j] + 0.01 * w[j])
                b -= 0.015 * grad
        return {"preds": [sum(wj * xj for wj, xj in zip(w, x)) + b for x in pub["test_x"]]}

    if task_id == "HD-06":
        if mode == "naive":
            w, b = _fit_logreg(pub["train_x"], pub["train_y"])
            return {"preds": [1 if (sum(wj * xj for wj, xj in zip(w, x)) + b) >= 0 else 0 for x in pub["test_x"]]}
        aug_tr = [x + [1.0 - m for m in mk] for x, mk in zip(pub["train_x"], pub["train_mask"])]
        aug_te = [x + [1.0 - m for m in mk] for x, mk in zip(pub["test_x"], pub["test_mask"])]
        w, b = _fit_logreg(aug_tr, pub["train_y"], epochs=50)
        return {"preds": [1 if (sum(wj * xj for wj, xj in zip(w, x)) + b) >= 0 else 0 for x in aug_te]}

    if task_id == "HD-07":
        adj, feats = pub["adj"], pub["features"]
        n, d = len(feats), len(feats[0])
        deg = [max(1, sum(row)) for row in adj]
        hop1 = [[sum(adj[i][j] * feats[j][k] for j in range(n)) / deg[i] for k in range(d)] for i in range(n)]
        if mode == "naive":
            rep = [[0.5 * (feats[i][k] + hop1[i][k]) for k in range(d)] for i in range(n)]
        else:
            hop2 = [[sum(adj[i][j] * hop1[j][k] for j in range(n)) / deg[i] for k in range(d)] for i in range(n)]
            rep = [feats[i] + hop1[i] + hop2[i] for i in range(n)]
        dr = len(rep[0])
        W = [[0.0] * dr for _ in range(3)]
        B = [0.0, 0.0, 0.0]
        for _ in range(60):
            for idx, y in zip(pub["train_idx"], pub["train_y"]):
                x = rep[idx]
                logits = [sum(W[c][k] * x[k] for k in range(dr)) + B[c] for c in range(3)]
                mx = max(logits)
                exps = [math.exp(l - mx) for l in logits]
                sm = sum(exps)
                for c in range(3):
                    err = exps[c] / sm - (1.0 if c == y else 0.0)
                    for k in range(dr):
                        W[c][k] -= 0.05 * (err * x[k] + 0.01 * W[c][k])
                    B[c] -= 0.05 * err
        preds = []
        for idx in pub["test_idx"]:
            x = rep[idx]
            logits = [sum(W[c][k] * x[k] for k in range(dr)) + B[c] for c in range(3)]
            preds.append(max(range(3), key=lambda c: logits[c]))
        return {"preds": preds}

    if task_id == "HD-08":
        adj, nf = pub["adj"], pub["node_feat"]
        n = len(adj)
        deg = [max(1, sum(r)) for r in adj]
        scores = []
        for u, v in pub["candidate_pairs"]:
            if mode == "naive":
                cn = sum(1.0 for z in range(n) if adj[u][z] and adj[v][z])
                scores.append(cn + 0.02 * deg[u] * deg[v])
            else:
                ra = sum(1.0 / deg[z] for z in range(n) if adj[u][z] and adj[v][z])
                dot = sum(a * b for a, b in zip(nf[u], nf[v]))
                nu = math.sqrt(sum(a * a for a in nf[u]) + 1e-8)
                nv = math.sqrt(sum(b * b for b in nf[v]) + 1e-8)
                scores.append(ra + 0.85 * (dot / (nu * nv)))
        return {"scores": scores}

    if task_id == "HD-09":
        adj = pub["adj"]
        n = len(adj)
        deg = [sum(r) for r in adj]
        # All-pairs BFS shortest path
        dist = [[999] * n for _ in range(n)]
        for s in range(n):
            dist[s][s] = 0
            q = [s]
            for u in q:
                for v, e in enumerate(adj[u]):
                    if e and dist[s][v] == 999:
                        dist[s][v] = dist[s][u] + 1
                        q.append(v)
        rankings = []
        for cas in pub["cascades_test"]:
            inf = cas["infected_nodes"]
            obs = {int(k): float(v) for k, v in cas["first_obs_times"].items()}
            if mode == "naive":
                rk = sorted(inf, key=lambda u: deg[u], reverse=True)
            else:
                def _score_src(s: int) -> float:
                    ecc = max(dist[s][u] for u in inf)
                    time_pen = sum((dist[s][u] - t) ** 2 for u, t in obs.items()) / max(1, len(obs))
                    return -(0.45 * ecc + time_pen)
                rk = sorted(inf, key=_score_src, reverse=True)
            rankings.append(rk)
        return {"rankings": rankings}

    if task_id == "HD-10":
        out_cps = []
        w = 24
        for seq in pub["test_series"]:
            scores = [0.0] * len(seq)
            for t in range(w, len(seq) - w):
                left, right = seq[t - w : t], seq[t : t + w]
                ml, mr = fmean(left), fmean(right)
                if mode == "naive":
                    scores[t] = abs(mr - ml)
                else:
                    vl = fmean((x - ml) ** 2 for x in left) + 1e-3
                    vr = fmean((x - mr) ** 2 for x in right) + 1e-3
                    comb = seq[t - w : t + w]
                    mc = fmean(comb)
                    vc = fmean((x - mc) ** 2 for x in comb) + 1e-3
                    scores[t] = w * math.log(vc) - 0.5 * w * (math.log(vl) + math.log(vr))
            thresh = 1.05 if mode == "naive" else 7.5
            picks = []
            for t in range(w, len(seq) - w):
                if scores[t] > thresh and scores[t] == max(scores[t - 10 : t + 11]):
                    if not picks or t - picks[-1] > 18:
                        picks.append(t)
            out_cps.append(picks)
        return {"changepoints": out_cps}

    if task_id == "HD-11":
        H = int(pub["horizon"])
        fcs = []
        for row in pub["history_batch"]:
            if mode == "naive":
                fcs.append([row[-1]] * H)
                continue
            clean = row[:]
            valid_med = median([v for v in clean if v > -500.0] or [0.0])
            for t in range(len(clean)):
                if clean[t] <= -500.0:
                    prev_v = next((clean[k] for k in range(t - 1, -1, -1) if clean[k] > -500.0), valid_med)
                    next_v = next((clean[k] for k in range(t + 1, len(clean)) if clean[k] > -500.0), prev_v)
                    clean[t] = 0.5 * (prev_v + next_v)
            # Basis: [1, t/96, sin12, cos12, sin24, cos24]
            def _phi(t: int) -> list[float]:
                return [
                    1.0,
                    t / 96.0,
                    math.sin(2 * math.pi * t / 12.0),
                    math.cos(2 * math.pi * t / 12.0),
                    math.sin(2 * math.pi * t / 24.0),
                    math.cos(2 * math.pi * t / 24.0),
                ]
            w = [0.0] * 6
            for _ in range(180):
                for t, y in enumerate(clean):
                    ph = _phi(t)
                    err = sum(wj * pj for wj, pj in zip(w, ph)) - y
                    for j in range(6):
                        w[j] -= 0.012 * err * ph[j]
            fcs.append([sum(wj * pj for wj, pj in zip(w, _phi(96 + h))) for h in range(H)])
        return {"forecasts": fcs}

    if task_id == "HD-12":
        out = []
        for seq in pub["series_batch"]:
            if mode == "naive":
                mu = fmean(seq)
                sd = math.sqrt(fmean((x - mu) ** 2 for x in seq) + 1e-6)
                out.append([abs(x - mu) / sd for x in seq])
            else:
                # Period-48 phase median profile + MAD residual scoring
                prof = [median(seq[p::48]) for p in range(48)]
                res = [seq[t] - prof[t % 48] for t in range(len(seq))]
                med_r = median(res)
                mad = median([abs(r - med_r) for r in res]) + 1e-4
                out.append([abs(r - med_r) / mad for r in res])
        return {"scores": out}
    raise ValueError(task_id)
"""


def compute_reference_anchors(task_id: str, seeds: list[int]) -> tuple[float, float]:
    """Compute exact 5-seed `(naive_mean, target_mean)` anchors for `TADS` scaling."""
    ns: dict[str, Any] = {}
    exec(REFERENCE_SOLVERS_CODE, ns)  # noqa: S102 — trusted built-in reference anchor code
    run_ref = ns["run_reference"]
    naive_vals, target_vals = [], []
    for s in seeds:
        pub, gt = generate_task_instance(task_id, s)
        naive_vals.append(score_task_prediction(task_id, run_ref(task_id, "naive", pub, s), gt))
        target_vals.append(score_task_prediction(task_id, run_ref(task_id, "target", pub, s), gt))
    return (fmean(naive_vals), fmean(target_vals))


def compute_tads(raw_score: float, naive_anchor: float, target_anchor: float) -> float:
    """Target-Anchored Discovery Score (`TADS`, 0-100): 20.0 = naive, 50.0 = target parity, >50.0 = beyond-target discovery."""
    gap = max(1e-4, target_anchor - naive_anchor)
    if raw_score <= target_anchor:
        score = 20.0 + 30.0 * ((raw_score - naive_anchor) / gap)
        return round(max(0.0, score), 2)
    headroom = max(1e-4, 1.0 - target_anchor)
    extra = min(1.0, (raw_score - target_anchor) / min(gap * 1.4, headroom))
    return round(min(100.0, 50.0 + 50.0 * extra), 2)


def execute_candidate_solver(
    candidate_code: str,
    task_id: str,
    seeds: list[int],
    *,
    timeout_s: int = 90,
) -> dict[str, Any]:
    """Execute synthesized candidate Python code (`def solve(pub, seed) -> dict`) in a scrubbed subprocess against sealed GT."""
    harness = (
        candidate_code
        + "\n\n"
        + """
import json as _json, os as _os
def _oneiros_entry():
    with open(_os.environ["ONEIROS_BENCH_IN"], "r", encoding="utf-8") as _f:
        _cases = _json.load(_f)
    _outs = []
    for _item in _cases:
        _outs.append(solve(_item["pub"], int(_item["seed"])))
    with open(_os.environ["ONEIROS_BENCH_OUT"], "w", encoding="utf-8") as _f:
        _json.dump(_outs, _f)

if __name__ == "__main__":
    _oneiros_entry()
"""
    )
    cases = []
    gts = []
    for s in seeds:
        pub, gt = generate_task_instance(task_id, s)
        cases.append({"seed": s, "pub": pub})
        gts.append(gt)

    with tempfile.TemporaryDirectory(prefix="oneiros-hd-") as tmp:
        tmp_p = Path(tmp)
        script_f = tmp_p / "candidate.py"
        in_f = tmp_p / "in.json"
        out_f = tmp_p / "out.json"
        script_f.write_text(harness, encoding="utf-8")
        in_f.write_text(json.dumps(cases), encoding="utf-8")
        try:
            proc = subprocess.run(
                [sys.executable, str(script_f)],
                capture_output=True,
                text=True,
                timeout=timeout_s,
                env=scrubbed_subprocess_env({"ONEIROS_BENCH_IN": str(in_f), "ONEIROS_BENCH_OUT": str(out_f)}),
                check=False,
            )
            if proc.returncode != 0 or not out_f.exists():
                return {
                    "executable": False,
                    "error": safe_error(proc.stderr or proc.stdout or f"rc={proc.returncode}"),
                    "seed_scores": [],
                    "raw_mean": 0.0,
                    "raw_sd": 0.0,
                }
            outputs = json.loads(out_f.read_text(encoding="utf-8"))
            seed_scores = [
                round(score_task_prediction(task_id, out_item, gt), 5)
                for out_item, gt in zip(outputs, gts, strict=False)
            ]
            return {
                "executable": True,
                "error": "",
                "seed_scores": seed_scores,
                "raw_mean": round(fmean(seed_scores), 5),
                "raw_sd": round(sample_sd(seed_scores), 5),
            }
        except Exception as exc:
            return {
                "executable": False,
                "error": safe_error(exc),
                "seed_scores": [],
                "raw_mean": 0.0,
                "raw_sd": 0.0,
            }

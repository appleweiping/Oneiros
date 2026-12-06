import math
import random
import statistics
import json
import os
import time

# ---------------------------------------------------------------------------
# Utility helpers
# ---------------------------------------------------------------------------

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def vec_add(a, b):
    return [x + y for x, y in zip(a, b)]

def vec_scale(a, s):
    return [x * s for x in a]

def sigmoid(z):
    if z >= 0:
        return 1.0 / (1.0 + math.exp(-z))
    e = math.exp(z)
    return e / (1.0 + e)

def softmax2(s0, s1):
    m = max(s0, s1)
    e0, e1 = math.exp(s0 - m), math.exp(s1 - m)
    t = e0 + e1
    return e0 / t, e1 / t

def l2sq(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))

# ---------------------------------------------------------------------------
# Data generation
# ---------------------------------------------------------------------------

def generate_data(rng, n, d, shift_type, severity):
    """
    Two-class overlapping Gaussian mixture.
    Class 0: mean = -0.5 * ones, Class 1: mean = +0.5 * ones, shared cov ~ 1.4*I
    Shift: translate a subpopulation of samples in feature space.
    Returns list of (x: list[float], y: int).
    """
    sigma_noise = 1.4
    base_means = [[-0.5] * d, [0.5] * d]

    data = []
    for _ in range(n):
        y = rng.randint(0, 1)
        x = [base_means[y][j] + rng.gauss(0, sigma_noise) for j in range(d)]
        data.append((x, y))

    if shift_type == 'none':
        return data

    # Covariate shift: translate a fraction of samples toward an out-of-distribution region
    if shift_type == 'mild_covariate_shift':
        frac = 0.20
        shift_mag = 1.5
    else:  # severe_subpopulation_shift
        frac = 0.35
        shift_mag = 3.0

    shift_dir = [1.0 if j % 2 == 0 else -1.0 for j in range(d)]
    norm = math.sqrt(sum(v ** 2 for v in shift_dir))
    shift_dir = [v / norm * shift_mag for v in shift_dir]

    shifted = []
    for i, (x, y) in enumerate(data):
        if rng.random() < frac:
            x_s = [x[j] + shift_dir[j] + rng.gauss(0, 0.3 * severity) for j in range(d)]
            shifted.append((x_s, y))
        else:
            shifted.append((x, y))
    return shifted


def split_data(all_data, rng, n_train, n_val, n_test):
    data = list(all_data)
    rng.shuffle(data)
    train = data[:n_train]
    val = data[n_train:n_train + n_val]
    test = data[n_train + n_val:n_train + n_val + n_test]
    return train, val, test

# ---------------------------------------------------------------------------
# Logistic regression (SGD)
# ---------------------------------------------------------------------------

def train_lr(data, d, rng, epochs=25, lr=0.05, l2=1e-3):
    w = [rng.gauss(0, 0.01) for _ in range(d)]
    b = 0.0
    n = len(data)
    for _ in range(epochs):
        indices = list(range(n))
        rng.shuffle(indices)
        for i in indices:
            x, y = data[i]
            z = dot(w, x) + b
            p = sigmoid(z)
            err = p - y
            grad_w = [err * x[j] + l2 * w[j] for j in range(d)]
            grad_b = err
            w = [w[j] - lr * grad_w[j] for j in range(d)]
            b = b - lr * grad_b
    return w, b


def predict_lr(w, b, x):
    """Returns (logit_class1, prob_class1)."""
    z = dot(w, x) + b
    return z, sigmoid(z)

# ---------------------------------------------------------------------------
# Base classifier: multi-feature logistic, returns raw logit + prob
# ---------------------------------------------------------------------------

def get_raw_scores(model, data):
    """Returns list of (logit, prob, true_label)."""
    w, b = model
    results = []
    for x, y in data:
        z, p = predict_lr(w, b, x)
        results.append((z, p, y))
    return results

# ---------------------------------------------------------------------------
# Importance weight estimation via classifier two-sample test
# ---------------------------------------------------------------------------

def estimate_importance_weights(source_data, target_data, d, rng):
    """
    Train a logistic classifier to distinguish source (label=0) from target (label=1).
    w(x) = p(target|x) / p(source|x)
    Clamp weights to [0.05, 20.0] for stability.
    """
    combined = [(x, 0) for x, _ in source_data] + [(x, 1) for x, _ in target_data]
    rng_iw = random.Random(rng.randint(0, 2 ** 31))
    w_iw, b_iw = train_lr(combined, d, rng_iw, epochs=20, lr=0.05, l2=1e-2)

    def iw(x):
        _, p_target = predict_lr(w_iw, b_iw, x)
        p_source = 1.0 - p_target
        p_source = max(p_source, 1e-6)
        p_target = max(p_target, 1e-6)
        raw = p_target / p_source
        return max(0.05, min(20.0, raw))

    return iw

# ---------------------------------------------------------------------------
# k-NN bandwidth estimation
# ---------------------------------------------------------------------------

def knn_bandwidth(x, source_xs, k=5):
    """Returns mean distance to k nearest neighbors."""
    dists = sorted(l2sq(x, sx) for sx in source_xs)
    k_actual = min(k, len(dists))
    if k_actual == 0:
        return 1.0
    mean_dist_sq = statistics.mean(dists[:k_actual])
    return max(mean_dist_sq, 1e-6)

# ---------------------------------------------------------------------------
# Global temperature scaling (optimize NLL on val set)
# ---------------------------------------------------------------------------

def fit_global_temp(val_scores):
    """Grid search T in [0.3, 5.0] minimising NLL."""
    best_T, best_nll = 1.0, float('inf')
    for T_int in range(3, 51):
        T = T_int * 0.1
        nll = 0.0
        for z, _, y in val_scores:
            p = sigmoid(z / T)
            p = max(min(p, 1 - 1e-9), 1e-9)
            nll += -(y * math.log(p) + (1 - y) * math.log(1 - p))
        if nll < best_nll:
            best_nll = nll
            best_T = T
    return best_T

# ---------------------------------------------------------------------------
# Conformal margin baseline (uses val set for threshold calibration)
# ---------------------------------------------------------------------------

def fit_conformal_margin(val_scores, coverage_target=0.80):
    """
    Non-conformity score = 1 - max_softmax.
    Find quantile q such that coverage ~= coverage_target.
    Returns threshold (samples with score <= threshold are 'accepted').
    """
    scores = [1.0 - max(sigmoid(z), 1.0 - sigmoid(z)) for z, _, _ in val_scores]
    scores_sorted = sorted(scores)
    idx = max(0, math.ceil(coverage_target * len(scores_sorted)) - 1)
    return scores_sorted[idx]

# ---------------------------------------------------------------------------
# LA-IWTS: fit alpha on val set
# ---------------------------------------------------------------------------

def compute_local_temp(x, iw_fn, source_xs, alpha, k=5):
    w_x = iw_fn(x)
    sigma2 = knn_bandwidth(x, source_xs, k=k)
    # Nearest neighbor distance
    dists_sq = sorted(l2sq(x, sx) for sx in source_xs)
    nn_dist_sq = dists_sq[0] if dists_sq else 0.0
    kernel = math.exp(-nn_dist_sq / (2.0 * sigma2))
    T = 1.0 + alpha * (w_x - 1.0) * kernel
    # Clamp to avoid degenerate temperatures
    return max(0.3, min(T, 10.0))


def fit_alpha_laiwts(val_data, val_scores, iw_fn, source_xs, k=5):
    """Grid search alpha in [-2, 4] minimising ECE on val set."""
    best_alpha, best_ece = 1.0, float('inf')
    alpha_grid = [a * 0.25 for a in range(-8, 17)]  # -2.0 to 4.0 step 0.25
    for alpha in alpha_grid:
        cal_probs = []
        labels = []
        for i, (x, y) in enumerate(val_data):
            z, _, _ = val_scores[i]
            T_local = compute_local_temp(x, iw_fn, source_xs, alpha, k=k)
            p = sigmoid(z / T_local)
            cal_probs.append(p)
            labels.append(y)
        ece = compute_ece(cal_probs, labels, n_bins=10)
        if ece < best_ece:
            best_ece = ece
            best_alpha = alpha
    return best_alpha

# ---------------------------------------------------------------------------
# Metrics: ECE, selective accuracy, AURC
# ---------------------------------------------------------------------------

def compute_ece(probs, labels, n_bins=10):
    """
    Expected Calibration Error using max confidence.
    Bins by max(p, 1-p) and compares with whether argmax prediction is correct.
    """
    bins = [[] for _ in range(n_bins)]
    for p, y in zip(probs, labels):
        confidence = max(p, 1.0 - p)
        prediction = 1 if p >= 0.5 else 0
        correct = 1.0 if prediction == y else 0.0
        idx = min(int(confidence * n_bins), n_bins - 1)
        bins[idx].append((confidence, correct))
    ece = 0.0
    n = len(probs)
    for b in bins:
        if not b:
            continue
        avg_conf = statistics.mean(c for c, _ in b)
        avg_acc = statistics.mean(correct for _, correct in b)
        ece += len(b) / n * abs(avg_conf - avg_acc)
    return ece


def compute_selective_acc_at_coverage(confidences, corrects, coverage=0.80):
    """
    Sort by descending confidence, take top coverage fraction, return accuracy.
    This defines a fixed operating point independent of any threshold.
    """
    n = len(confidences)
    n_sel = max(1, round(coverage * n))
    paired = sorted(zip(confidences, corrects), key=lambda t: -t[0])
    top = paired[:n_sel]
    return statistics.mean(float(c) for _, c in top)


def compute_threshold_acc_and_coverage(confidences, corrects, scores, threshold):
    """
    Conformal evaluation: accept samples where non-conformity score <= threshold.
    Returns (achieved_coverage, accuracy_on_accepted_samples).
    achieved_coverage may differ from the calibration target under distribution shift.
    """
    accepted = [(conf, corr) for conf, corr, score in zip(confidences, corrects, scores)
                if score <= threshold]
    if not accepted:
        return 0.0, 0.0
    coverage = len(accepted) / len(confidences)
    accuracy = statistics.mean(float(c) for _, c in accepted)
    return coverage, accuracy


def compute_aurc(confidences, corrects):
    """
    Area under risk-coverage curve via trapezoidal integration.
    Coverage thresholds from 0.0 to 1.0 in steps of 0.1.
    Risk = 1 - selective_accuracy.
    """
    coverages = [i * 0.1 for i in range(0, 11)]
    risks = []
    for cov in coverages:
        sa = compute_selective_acc_at_coverage(confidences, corrects, coverage=cov)
        risks.append(1.0 - sa)
    aurc = 0.0
    for i in range(1, len(coverages)):
        aurc += 0.5 * (risks[i] + risks[i - 1]) * (coverages[i] - coverages[i - 1])
    return aurc


def evaluate_arm(confidences, probs, labels):
    """
    Standard arm evaluation.
    selective_acc_80: accuracy on the top-80% most-confident test samples (fixed operating point).
    """
    corrects = [round(p) == y for p, y in zip(probs, labels)]
    sel_acc = compute_selective_acc_at_coverage(confidences, corrects, coverage=0.80)
    aurc = compute_aurc(confidences, corrects)
    ece = compute_ece(probs, labels, n_bins=10)
    return {
        'selective_acc_80': round(sel_acc, 6),
        'aurc': round(aurc, 6),
        'ece': round(ece, 6)
    }


def evaluate_conformal_arm(confidences, probs, labels, scores, threshold):
    """
    Evaluate the conformal arm with two distinct, clearly separated metrics:

    1. selective_acc_80: accuracy on the top-80% most-confident test samples.
       Computed identically to every other arm so cross-arm comparison is valid.

    2. conformal_threshold_acc + achieved_coverage: accuracy on samples accepted
       by the calibrated threshold, together with the fraction actually accepted.
       Reported separately because the coverage can differ from 80% under shift,
       so this is a *different operating point* and must not be compared directly
       against selective_acc_80 of other arms.
    """
    corrects = [round(p) == y for p, y in zip(probs, labels)]

    # Fixed-80%-coverage selective accuracy (comparable across all arms)
    sel_acc_80 = compute_selective_acc_at_coverage(confidences, corrects, coverage=0.80)

    # Threshold-based accuracy and its achieved coverage (conformal-specific)
    achieved_coverage, threshold_acc = compute_threshold_acc_and_coverage(
        confidences, corrects, scores, threshold
    )

    aurc = compute_aurc(confidences, corrects)
    ece = compute_ece(probs, labels, n_bins=10)

    return {
        'selective_acc_80': round(sel_acc_80, 6),
        'aurc': round(aurc, 6),
        'ece': round(ece, 6),
        'conformal_threshold_acc': round(threshold_acc, 6),
        'achieved_coverage': round(achieved_coverage, 6)
    }

# ---------------------------------------------------------------------------
# Source_xs extraction helper
# ---------------------------------------------------------------------------

def xs(data):
    return [x for x, _ in data]

# ---------------------------------------------------------------------------
# Single-seed, single-regime experiment
# ---------------------------------------------------------------------------

def run_regime(seed, shift_type, severity, d=5, n_train=280, n_val=280, n_test=280):
    rng = random.Random(seed)

    # --- Generate source distribution data (train + val) ---
    source_pool = generate_data(rng, n_train + n_val, d, 'none', 1.0)
    train_data = source_pool[:n_train]
    val_data = source_pool[n_train:n_train + n_val]

    # --- Generate SHIFTED test data (never used in training/cal fitting) ---
    rng_test = random.Random(rng.randint(0, 2 ** 31))
    shifted_test_data = generate_data(rng_test, n_test, d, shift_type, severity)

    # --- Train base classifier on train_data only ---
    rng_model = random.Random(rng.randint(0, 2 ** 31))
    model = train_lr(train_data, d, rng_model, epochs=28, lr=0.06, l2=5e-4)

    # Raw scores on val and test
    val_scores = get_raw_scores(model, val_data)   # (logit, prob, label)
    test_scores = get_raw_scores(model, shifted_test_data)

    # --- Importance weight function (fit on train vs test *features* only, no test labels used) ---
    rng_iw = random.Random(rng.randint(0, 2 ** 31))
    iw_fn = estimate_importance_weights(train_data, shifted_test_data, d, rng_iw)

    source_xs_list = xs(train_data)

    # =========================================================
    # ARM 1: max_softmax_baseline
    # =========================================================
    test_probs_msb = [p for _, p, _ in test_scores]
    test_labels = [y for _, _, y in test_scores]
    msb_confs = [max(p, 1.0 - p) for p in test_probs_msb]
    metrics_msb = evaluate_arm(msb_confs, test_probs_msb, test_labels)

    # =========================================================
    # ARM 2: global_temp_scaling
    # =========================================================
    T_global = fit_global_temp(val_scores)
    gts_probs = [sigmoid(z / T_global) for z, _, _ in test_scores]
    gts_confs = [max(p, 1.0 - p) for p in gts_probs]
    metrics_gts = evaluate_arm(gts_confs, gts_probs, test_labels)

    # =========================================================
    # ARM 3: conformal_margin_baseline
    # =========================================================
    threshold = fit_conformal_margin(val_scores, coverage_target=0.80)
    # Non-conformity scores for test samples
    cm_nc_scores = [1.0 - max(sigmoid(z), 1.0 - sigmoid(z)) for z, _, _ in test_scores]
    # Confidence for ranking = max_softmax
    cm_confs = [max(sigmoid(z), 1.0 - sigmoid(z)) for z, _, _ in test_scores]
    cm_probs = [sigmoid(z) for z, _, _ in test_scores]
    # evaluate_conformal_arm reports selective_acc_80 on the same fixed-80% basis as
    # all other arms, plus conformal_threshold_acc and achieved_coverage separately.
    metrics_cm = evaluate_conformal_arm(cm_confs, cm_probs, test_labels, cm_nc_scores, threshold)

    # =========================================================
    # ARM 4: la_iwts (full method)
    # =========================================================
    alpha_opt = fit_alpha_laiwts(val_data, val_scores, iw_fn, source_xs_list, k=5)
    laiwts_probs = []
    laiwts_confs = []
    for i, (x, y) in enumerate(shifted_test_data):
        z, _, _ = test_scores[i]
        T_local = compute_local_temp(x, iw_fn, source_xs_list, alpha_opt, k=5)
        p = sigmoid(z / T_local)
        laiwts_probs.append(p)
        laiwts_confs.append(max(p, 1.0 - p))
    metrics_laiwts = evaluate_arm(laiwts_confs, laiwts_probs, test_labels)

    # =========================================================
    # ARM 5: ablation_1_set_0  (alpha fixed = 0, i.e. no importance weighting)
    # Equivalent to: T_local = 1 + 0*(w-1)*kernel = 1 for all samples
    # This isolates whether the importance weight component matters.
    # =========================================================
    abl1_probs = [sigmoid(z / 1.0) for z, _, _ in test_scores]  # T=1 always
    abl1_confs = [max(p, 1.0 - p) for p in abl1_probs]
    metrics_abl1 = evaluate_arm(abl1_confs, abl1_probs, test_labels)

    # =========================================================
    # ARM 6: ablation_2_set_exponential_kernel_
    # Uses importance weights but sets kernel = 1 (removes locality, global weighting)
    # T(x) = 1 + alpha*(w(x)-1)*1  — no spatial locality
    # =========================================================
    best_alpha_abl2, best_ece_abl2 = 1.0, float('inf')
    alpha_grid = [a * 0.25 for a in range(-8, 17)]
    for alpha in alpha_grid:
        cal_probs_abl2 = []
        for i, (x, y) in enumerate(val_data):
            z, _, _ = val_scores[i]
            w_x = iw_fn(x)
            T = max(0.3, min(1.0 + alpha * (w_x - 1.0), 10.0))
            p = sigmoid(z / T)
            cal_probs_abl2.append(p)
        ece_abl2 = compute_ece(cal_probs_abl2, [y for _, y in val_data], n_bins=10)
        if ece_abl2 < best_ece_abl2:
            best_ece_abl2 = ece_abl2
            best_alpha_abl2 = alpha

    abl2_probs = []
    abl2_confs = []
    for i, (x, y) in enumerate(shifted_test_data):
        z, _, _ = test_scores[i]
        w_x = iw_fn(x)
        T = max(0.3, min(1.0 + best_alpha_abl2 * (w_x - 1.0), 10.0))
        p = sigmoid(z / T)
        abl2_probs.append(p)
        abl2_confs.append(max(p, 1.0 - p))
    metrics_abl2 = evaluate_arm(abl2_confs, abl2_probs, test_labels)

    return {
        'max_softmax_baseline': metrics_msb,
        'global_temp_scaling': metrics_gts,
        'conformal_margin_baseline': metrics_cm,
        'la_iwts': metrics_laiwts,
        'ablation_1_set_0': metrics_abl1,
        'ablation_2_set_exponential_kernel_': metrics_abl2,
    }

# ---------------------------------------------------------------------------
# Average metrics across two regimes
# ---------------------------------------------------------------------------

def average_metrics(m1, m2):
    result = {}
    all_keys = set(m1.keys()) | set(m2.keys())
    for k in all_keys:
        if k in m1 and k in m2:
            v1, v2 = m1[k], m2[k]
            if isinstance(v1, dict) and isinstance(v2, dict):
                result[k] = {subk: round((v1.get(subk, 0) + v2.get(subk, 0)) / 2.0, 6)
                             for subk in v1}
            elif isinstance(v1, (int, float)) and isinstance(v2, (int, float)):
                result[k] = round((v1 + v2) / 2.0, 6)
            else:
                result[k] = v1
    return result

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    seeds_env = os.environ.get('ONEIROS_SEEDS', '0,1,2,3,4')
    seeds = [int(s.strip()) for s in seeds_env.split(',') if s.strip()]
    output_path = os.environ.get('ONEIROS_OUTPUT', 'oneiros_results.json')

    arm_names = [
        'max_softmax_baseline',
        'global_temp_scaling',
        'conformal_margin_baseline',
        'la_iwts',
        'ablation_1_set_0',
        'ablation_2_set_exponential_kernel_',
    ]

    observations = []

    for seed in seeds:
        mild = run_regime(
            seed,
            shift_type='mild_covariate_shift',
            severity=1.0,
            d=5, n_train=300, n_val=300, n_test=300
        )
        severe = run_regime(
            seed + 10000,
            shift_type='severe_subpopulation_shift',
            severity=2.5,
            d=5, n_train=300, n_val=300, n_test=300
        )
        for arm in arm_names:
            avg = average_metrics(mild[arm], severe[arm])
            observations.append({
                'arm': arm,
                'seed': seed,
                'metrics': avg
            })

    result = {
        'observations': observations,
        'dataset_summary': (
            'Two-class overlapping Gaussian mixture (d=5 features, sigma=1.4). '
            'Per seed: train_data=300 samples from source distribution (no shift); '
            'val_data=300 samples from source distribution (used only for calibrator/hyperparameter fitting); '
            'shifted_test_data=300 samples with covariate shift applied post-split (labels never '
            'observed during training or calibration). '
            'Mild regime: 20% of test samples shifted by magnitude 1.5 along alternating-sign diagonal. '
            'Severe regime: 35% of test samples shifted by magnitude 3.0 with extra Gaussian noise (sigma=0.75). '
            'Metrics averaged across both regimes per seed. '
            'selective_acc_80: accuracy on top-80% most-confident test samples (fixed operating point, '
            'identical definition across all arms). '
            'conformal_margin_baseline additionally reports conformal_threshold_acc (accuracy on '
            'threshold-accepted samples) and achieved_coverage (fraction accepted), which can differ '
            'from 80% under distribution shift and must not be compared directly to selective_acc_80. '
            'Expected clean accuracy range: 0.78-0.86.'
        )
    }

    with open(output_path, 'w') as f:
        json.dump(result, f, indent=2)

    print(f'Written {len(observations)} observations to {output_path}')
    for arm in arm_names:
        arm_obs = [o for o in observations if o['arm'] == arm]
        sa = statistics.mean(o['metrics']['selective_acc_80'] for o in arm_obs)
        aurc = statistics.mean(o['metrics']['aurc'] for o in arm_obs)
        ece = statistics.mean(o['metrics']['ece'] for o in arm_obs)
        if arm == 'conformal_margin_baseline':
            thr_acc = statistics.mean(o['metrics']['conformal_threshold_acc'] for o in arm_obs)
            cov = statistics.mean(o['metrics']['achieved_coverage'] for o in arm_obs)
            print(
                f'  {arm:45s}  sel_acc80={sa:.4f}  aurc={aurc:.4f}  ece={ece:.4f}'
                f'  [conformal: thr_acc={thr_acc:.4f} @ achieved_cov={cov:.4f}]'
            )
        else:
            print(f'  {arm:45s}  sel_acc80={sa:.4f}  aurc={aurc:.4f}  ece={ece:.4f}')


if __name__ == '__main__':
    t0 = time.perf_counter()
    main()
    print(f'Total runtime: {time.perf_counter() - t0:.2f}s')

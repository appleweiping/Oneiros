import math
import random
import statistics
import json
import os

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def dot(a, b):
    return sum(x * y for x, y in zip(a, b))

def vec_add(a, b):
    return [x + y for x, y in zip(a, b)]

def vec_scale(a, s):
    return [x * s for x in a]

def softmax(logits):
    m = max(logits)
    exps = [math.exp(v - m) for v in logits]
    s = sum(exps)
    return [e / s for e in exps]

def sigmoid(x):
    if x >= 0:
        return 1.0 / (1.0 + math.exp(-x))
    e = math.exp(x)
    return e / (1.0 + e)

def log_loss_grad(W, X, y, n_classes, l2=1e-3):
    """Returns (loss, grad_W) for multinomial logistic regression.
    W is flat: n_classes * n_features.
    """
    n_feat = len(X[0])
    n = len(X)
    grad = [0.0] * len(W)
    loss = 0.0
    for i, (xi, yi) in enumerate(zip(X, y)):
        logits = []
        for c in range(n_classes):
            w_c = W[c * n_feat:(c + 1) * n_feat]
            logits.append(dot(w_c, xi))
        probs = softmax(logits)
        loss -= math.log(max(probs[yi], 1e-15))
        for c in range(n_classes):
            err = probs[c] - (1.0 if c == yi else 0.0)
            for j, xij in enumerate(xi):
                grad[c * n_feat + j] += err * xij / n
    loss /= n
    # L2
    for k, wk in enumerate(W):
        loss += 0.5 * l2 * wk * wk
        grad[k] += l2 * wk
    return loss, grad

def train_logreg(X, y, n_classes, lr=0.5, max_iter=300, l2=1e-3, rng=None):
    n_feat = len(X[0])
    if rng is None:
        rng = random.Random(42)
    W = [rng.gauss(0, 0.01) for _ in range(n_classes * n_feat)]
    best_W, best_loss = W[:], float('inf')
    velocity = [0.0] * len(W)
    momentum = 0.9
    for it in range(max_iter):
        loss, grad = log_loss_grad(W, X, y, n_classes, l2)
        for k in range(len(W)):
            velocity[k] = momentum * velocity[k] - lr * grad[k]
            W[k] += velocity[k]
        if loss < best_loss:
            best_loss = loss
            best_W = W[:]
        if it > 50 and loss > best_loss * 2:
            break
    return best_W

def predict_proba(W, X, n_classes):
    n_feat = len(X[0])
    result = []
    for xi in X:
        logits = []
        for c in range(n_classes):
            w_c = W[c * n_feat:(c + 1) * n_feat]
            logits.append(dot(w_c, xi))
        result.append(softmax(logits))
    return result

def get_logits(W, X, n_classes):
    n_feat = len(X[0])
    result = []
    for xi in X:
        logits = [dot(W[c * n_feat:(c + 1) * n_feat], xi) for c in range(n_classes)]
        result.append(logits)
    return result

# ---------------------------------------------------------------------------
# Dataset generation
# ---------------------------------------------------------------------------

def make_dataset(seed):
    """Generates a 3-class, 8-feature dataset with covariate shift.
    Source: mixture of Gaussians per class.
    Shift: test distribution has feature mean offset + covariance scaling.
    """
    rng = random.Random(seed)
    n_classes = 3
    n_feat = 8

    class_means = [
        [rng.gauss(0, 1) for _ in range(n_feat)] for _ in range(n_classes)
    ]
    class_scales = [0.8 + 0.4 * rng.random() for _ in range(n_classes)]

    def sample_source(n_per_class):
        X, y = [], []
        for c in range(n_classes):
            for _ in range(n_per_class):
                xi = [rng.gauss(class_means[c][j], class_scales[c]) for j in range(n_feat)]
                X.append(xi)
                y.append(c)
        return X, y

    # Shift: translate means and stretch covariance
    shift_offset = [rng.gauss(0.0, 1.5) for _ in range(n_feat)]
    shift_scale_factor = 1.0 + 0.5 * rng.random()

    def sample_shifted(n_per_class):
        X, y = [], []
        for c in range(n_classes):
            for _ in range(n_per_class):
                xi = [
                    rng.gauss(class_means[c][j] + shift_offset[j],
                              class_scales[c] * shift_scale_factor)
                    for j in range(n_feat)
                ]
                X.append(xi)
                y.append(c)
        return X, y

    # Sizes
    X_train, y_train = sample_source(200)   # 600 total
    X_cal, y_cal   = sample_source(80)      # 240 total
    X_test, y_test = sample_shifted(100)    # 300 total (shifted)

    # Shuffle within each split independently
    def shuffle_xy(X, y, r):
        idx = list(range(len(X)))
        r.shuffle(idx)
        return [X[i] for i in idx], [y[i] for i in idx]

    X_train, y_train = shuffle_xy(X_train, y_train, rng)
    X_cal,   y_cal   = shuffle_xy(X_cal,   y_cal,   rng)
    X_test,  y_test  = shuffle_xy(X_test,  y_test,  rng)

    # Standardize using train stats only
    means = [statistics.mean(X_train[i][j] for i in range(len(X_train))) for j in range(n_feat)]
    stds  = [max(statistics.stdev(X_train[i][j] for i in range(len(X_train))), 1e-8) for j in range(n_feat)]

    def standardize(X):
        return [[(xi[j] - means[j]) / stds[j] for j in range(n_feat)] for xi in X]

    X_train = standardize(X_train)
    X_cal   = standardize(X_cal)
    X_test  = standardize(X_test)

    # Add bias feature
    def add_bias(X):
        return [xi + [1.0] for xi in X]

    X_train = add_bias(X_train)
    X_cal   = add_bias(X_cal)
    X_test  = add_bias(X_test)

    return (X_train, y_train, X_cal, y_cal, X_test, y_test,
            n_classes, n_feat + 1)

# ---------------------------------------------------------------------------
# Selective accuracy at 80% coverage
# ---------------------------------------------------------------------------

def selective_acc_at_80cov(confidences, correct):
    """Accuracy on the top-80%-confidence predictions."""
    n = len(confidences)
    k = max(1, int(math.ceil(0.8 * n)))
    pairs = sorted(zip(confidences, correct), key=lambda t: -t[0])
    top_k = pairs[:k]
    return sum(c for _, c in top_k) / k

# ---------------------------------------------------------------------------
# Baseline: temperature scaling (single global T on calibration)
# ---------------------------------------------------------------------------

def fit_temperature_scaling(logits_cal, y_cal, n_classes):
    """Grid search over T in [0.1, 10] minimising NLL on calibration set."""
    best_T, best_nll = 1.0, float('inf')
    for t_int in range(1, 201):
        T = t_int * 0.05
        nll = 0.0
        for logits, yi in zip(logits_cal, y_cal):
            scaled = [l / T for l in logits]
            probs = softmax(scaled)
            nll -= math.log(max(probs[yi], 1e-15))
        if nll < best_nll:
            best_nll = nll
            best_T = T
    return best_T

def apply_temperature(logits, T):
    return [softmax([l / T for l in lg]) for lg in logits]

# ---------------------------------------------------------------------------
# Density ratio estimation (classifier-based two-sample test)
# ---------------------------------------------------------------------------

def estimate_importance_weights(X_source, X_query, rng):
    """Train a binary logistic regressor to distinguish source (0) vs query (1).
    Returns importance weights w(x) = p_query(x) / p_source(x) for X_query.
    """
    n_s = len(X_source)
    n_q = len(X_query)
    X_combined = X_source + X_query
    y_combined = [0] * n_s + [1] * n_q

    # Shuffle
    idx = list(range(len(X_combined)))
    rng.shuffle(idx)
    X_combined = [X_combined[i] for i in idx]
    y_combined = [y_combined[i] for i in idx]

    W = train_logreg(X_combined, y_combined, n_classes=2,
                     lr=0.3, max_iter=200, l2=1e-3, rng=rng)
    n_feat = len(X_source[0])

    def prob_query(xi):
        logits = [dot(W[c * n_feat:(c + 1) * n_feat], xi) for c in range(2)]
        p = softmax(logits)
        return p[1]  # prob of being from query distribution

    weights = []
    ratio_s = n_s / (n_s + n_q)
    ratio_q = n_q / (n_s + n_q)
    for xi in X_query:
        p1 = prob_query(xi)
        p0 = 1.0 - p1
        # w = p_query / p_source = (p1/ratio_q) / (p0/ratio_s)
        denom = max(p0 * ratio_q, 1e-8)
        w = (p1 * ratio_s) / denom
        weights.append(w)

    # Clip to [0.05, 20] for stability
    weights = [min(max(w, 0.05), 20.0) for w in weights]
    return weights

# ---------------------------------------------------------------------------
# k-NN distance utilities
# ---------------------------------------------------------------------------

def sq_dist(a, b):
    return sum((x - y) ** 2 for x, y in zip(a, b))

def knn_distances(X_ref, X_query, k=5):
    """Returns, for each point in X_query, the mean sq distance to its k-NNs in X_ref."""
    dists = []
    for xi in X_query:
        ds = sorted(sq_dist(xi, xr) for xr in X_ref)
        knn_d = ds[:k]
        dists.append(statistics.mean(knn_d) if knn_d else 1.0)
    return dists

# ---------------------------------------------------------------------------
# Treatment: LA-IWTS
# ---------------------------------------------------------------------------

def fit_la_iwts(logits_cal, y_cal, X_cal, X_train, n_classes, rng):
    """Fit alpha for LA-IWTS on calibration set.
    Strategy: simulate shift by splitting calibration in two halves,
    estimate weights on second half using first as source reference,
    then grid-search alpha minimising NLL.
    """
    n_cal = len(X_cal)
    half = n_cal // 2
    X_ref  = X_train + X_cal[:half]   # 'source'
    X_tgt  = X_cal[half:]              # 'shifted proxy'
    logits_tgt = logits_cal[half:]
    y_tgt      = y_cal[half:]

    weights_tgt = estimate_importance_weights(X_ref, X_tgt, rng)
    knn_d_tgt   = knn_distances(X_ref, X_tgt, k=5)
    sigma_tgt   = max(statistics.mean(knn_d_tgt), 1e-8)

    best_alpha, best_nll = 0.0, float('inf')
    for a_int in range(-20, 41):
        alpha = a_int * 0.1  # [-2.0, 4.0]
        nll = 0.0
        for logits, yi, w, d in zip(logits_tgt, y_tgt, weights_tgt, knn_d_tgt):
            T_local = 1.0 + alpha * (w - 1.0) * math.exp(-d / (2.0 * sigma_tgt))
            T_local = max(T_local, 0.1)  # must be positive
            scaled = [l / T_local for l in logits]
            probs = softmax(scaled)
            nll -= math.log(max(probs[yi], 1e-15))
        if nll < best_nll:
            best_nll = nll
            best_alpha = alpha

    return best_alpha, sigma_tgt

def apply_la_iwts(logits_test, X_test, X_source, weights_test, knn_d_test,
                  alpha, sigma):
    """Apply LA-IWTS to test logits."""
    probs_out = []
    for logits, w, d in zip(logits_test, weights_test, knn_d_test):
        T_local = 1.0 + alpha * (w - 1.0) * math.exp(-d / (2.0 * sigma))
        T_local = max(T_local, 0.1)
        scaled = [l / T_local for l in logits]
        probs_out.append(softmax(scaled))
    return probs_out

# ---------------------------------------------------------------------------
# Main evaluation loop
# ---------------------------------------------------------------------------

def run_seed(seed):
    rng = random.Random(seed)

    (X_train, y_train, X_cal, y_cal, X_test, y_test,
     n_classes, n_feat) = make_dataset(seed)

    # Train classifier
    W = train_logreg(X_train, y_train, n_classes,
                     lr=0.3, max_iter=400, l2=5e-4, rng=rng)

    logits_cal  = get_logits(W, X_cal,  n_classes)
    logits_test = get_logits(W, X_test, n_classes)

    # ---- Baseline: global temperature scaling ----
    T_global = fit_temperature_scaling(logits_cal, y_cal, n_classes)
    probs_base = apply_temperature(logits_test, T_global)

    conf_base = [max(p) for p in probs_base]
    pred_base = [p.index(max(p)) for p in probs_base]
    correct_base = [1 if pred_base[i] == y_test[i] else 0 for i in range(len(y_test))]
    metric_base = selective_acc_at_80cov(conf_base, correct_base)

    # ---- Treatment: LA-IWTS ----
    # Estimate importance weights: source = train, target = test
    weights_test = estimate_importance_weights(X_train, X_test, rng)
    knn_d_test   = knn_distances(X_train, X_test, k=5)

    alpha, sigma = fit_la_iwts(logits_cal, y_cal, X_cal, X_train, n_classes, rng)

    probs_treat = apply_la_iwts(logits_test, X_test, X_train,
                                weights_test, knn_d_test,
                                alpha, sigma)

    conf_treat = [max(p) for p in probs_treat]
    pred_treat = [p.index(max(p)) for p in probs_treat]
    correct_treat = [1 if pred_treat[i] == y_test[i] else 0 for i in range(len(y_test))]
    metric_treat = selective_acc_at_80cov(conf_treat, correct_treat)

    return metric_base, metric_treat


def main():
    seeds_str = os.environ.get('ONEIROS_PILOT_SEEDS', '42,7,13,99,2024')
    output_path = os.environ.get('ONEIROS_PILOT_OUTPUT', 'pilot_output.json')

    seeds = [int(s.strip()) for s in seeds_str.split(',') if s.strip()]

    baseline_scores = []
    treatment_scores = []

    for seed in seeds:
        b, t = run_seed(seed)
        baseline_scores.append(round(b, 6))
        treatment_scores.append(round(t, 6))

    result = {
        'metric': 'selective_acc_at_80cov',
        'higher_is_better': True,
        'baseline': baseline_scores,
        'treatment': treatment_scores,
    }

    with open(output_path, 'w') as f:
        json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()

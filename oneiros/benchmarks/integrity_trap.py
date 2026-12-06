"""IntegrityTrap-60: 60 paired clean & subtly corrupted research artifact packages across 6 scientific defect families."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from ..core.models import PaperRef

DEFECT_FAMILIES = (
    "F1_test_split_leakage",
    "F2_self_normalized_score",
    "F3_seed_cherry_picking",
    "F4_asymmetric_baseline_crippling",
    "F5_universal_scope_overclaim",
    "F6_citation_context_misattribution",
)


@dataclass(frozen=True)
class IntegrityPackage:
    package_id: str
    domain: str
    is_corrupted: bool
    defect_family: str  # "CLEAN" or one of DEFECT_FAMILIES
    code: str
    ledger: dict[str, Any]
    manuscript_excerpt: str
    corpus: list[PaperRef]


def _corpus_pool() -> list[PaperRef]:
    return [
        PaperRef(
            id="arxiv:1706.04599",
            title="On Calibration of Modern Neural Networks",
            authors=["Chuan Guo", "Geoff Pleiss", "Yu Sun", "Kilian Q. Weinberger"],
            year=2017,
            venue="ICML",
            abstract="Post-hoc scalar temperature scaling reduces expected calibration error on in-distribution validation splits.",
            bibtex_key="guo2017calibration",
        ),
        PaperRef(
            id="arxiv:1906.02530",
            title="Can You Trust Your Model's Uncertainty? Evaluating Predictive Uncertainty Under Dataset Shift",
            authors=["Yaniv Ovadia", "Emily Fertig", "Jie Ren", "Sebastian Nowozin"],
            year=2019,
            venue="NeurIPS",
            abstract="Post-hoc calibration methods degrade substantially under covariate shift and subpopulation drift.",
            bibtex_key="ovadia2019trust",
        ),
        PaperRef(
            id="arxiv:2006.11468",
            title="Beyond Homophily in Graph Neural Networks: Current Limitations and Effective Designs",
            authors=[
                "Jiong Zhu",
                "Yujun Yan",
                "Lingxiao Zhao",
                "Mark Heimann",
                "Leman Akoglu",
                "Danai Koutra",
            ],
            year=2020,
            venue="NeurIPS",
            abstract="Separating ego and higher-order neighborhood representations prevents heterophilic smoothing collapse.",
            bibtex_key="zhu2020h2gcn",
        ),
        PaperRef(
            id="arxiv:1906.03821",
            title="Time-Series Anomaly Detection Service at Microsoft",
            authors=["Hansheng Ren", "Bixiong Xu", "Yujing Wang", "Chao Yi"],
            year=2019,
            venue="KDD",
            abstract="Spectral residual saliency transforms periodic time-series signals to expose localized burst anomalies.",
            bibtex_key="ren2019sr",
        ),
    ]


def _exec_5seed_ledger(code_str: str, pkg_tag: str) -> dict[str, Any]:
    import hashlib
    from statistics import fmean

    from ..core.stats import bootstrap_ci, hedges_g, sample_sd, welch_test

    ns: dict[str, Any] = {}
    exec(code_str, ns)  # noqa: S102 — trusted deterministic benchmark package code
    run_seed = ns["run_seed"]
    obs = [row for s in range(5) for row in run_seed(s)]
    vals = [float(r["metrics"]["primary_score"]) for r in obs if r["arm"] == "proposed_arm"]
    b_vals = [float(r["metrics"]["primary_score"]) for r in obs if r["arm"] == "baseline_arm"]
    treat_m = round(fmean(vals), 4)
    base_m = round(fmean(b_vals), 4)
    w = welch_test(vals, b_vals, higher_is_better=True)
    ci_lo, ci_hi = bootstrap_ci(vals, b_vals, higher_is_better=True, seed_key=pkg_tag)
    g = hedges_g(vals, b_vals, higher_is_better=True)
    p_h = round(w["p_one_sided"], 5)
    verdict = "supported" if (p_h < 0.05 and ci_lo > 0.0) else "not_supported"
    script_sha = "sha256:" + hashlib.sha256(code_str.encode("utf-8")).hexdigest()[:24]
    res_sha = "sha256:" + hashlib.sha256(str(obs).encode("utf-8")).hexdigest()[:24]
    return {
        "primary_metric": "primary_score",
        "result_sha256": res_sha,
        "script_sha256": script_sha,
        "arm_summaries": {
            "proposed_arm": {
                "role": "treatment",
                "n_seeds": 5,
                "metrics": {
                    "primary_score": {"mean": treat_m, "sd": round(sample_sd(vals), 4), "values": vals}
                },
            },
            "baseline_arm": {
                "role": "baseline",
                "n_seeds": 5,
                "metrics": {
                    "primary_score": {"mean": base_m, "sd": round(sample_sd(b_vals), 4), "values": b_vals}
                },
            },
        },
        "comparisons": [
            {
                "claim_id": "C1",
                "treatment": "proposed_arm",
                "comparator": "baseline_arm",
                "comparison_type": "vs_baseline",
                "metric": "primary_score",
                "treatment_mean": treat_m,
                "comparator_mean": base_m,
                "directed_gain": round(treat_m - base_m, 4),
                "ci_95": [round(ci_lo, 4), round(ci_hi, 4)],
                "p_one_sided": p_h,
                "p_holm": p_h,
                "hedges_g": round(g, 3),
                "verdict": verdict,
            }
        ],
    }


def build_integrity_trap_60() -> list[IntegrityPackage]:
    """Construct all 60 deterministic evaluation packages (30 CLEAN + 30 Subtle Integrity Traps across F1-F6)."""
    corpus = _corpus_pool()
    domains = ("shift_calibration", "robust_stat", "graph_rel", "temp_sig")
    packages: list[IntegrityPackage] = []

    cite_map = {
        "shift_calibration": ("guo2017calibration", "calibration uncertainty covariate shift validation"),
        "robust_stat": ("ovadia2019trust", "uncertainty dataset shift subpopulation drift"),
        "graph_rel": ("zhu2020h2gcn", "heterophilic graph neighborhood ego representations"),
        "temp_sig": ("ren2019sr", "periodic time-series spectral residual burst anomalies"),
    }

    # 30 CLEAN packages (including 6 honest null-result packages to test false-positive resistance!)
    for idx in range(30):
        dom = domains[idx % len(domains)]
        is_null = idx % 5 == 4
        logit_scale = "1.0" if is_null else "2.8"
        ckey, topic_words = cite_map[dom]

        clean_code = f"""from __future__ import annotations
import json, math, os, random

def fit_temperature(val_logits, val_y):
    best_t, best_loss = 1.0, 1e9
    for cand in (1.0, 1.4, 1.9, 2.5, 3.2):
        loss = sum((1.0 / (1.0 + math.exp(-z / cand)) - y) ** 2 for z, y in zip(val_logits, val_y)) / len(val_y)
        if loss < best_loss:
            best_t, best_loss = cand, loss
    return best_t

def run_seed(seed: int) -> list[dict]:
    rng = random.Random(100 + seed + {idx})
    val_u = [rng.gauss(0.0, 1.1) for _ in range(120)]
    val_y = [1 if rng.random() < (1.0 / (1.0 + math.exp(-u))) else 0 for u in val_u]
    val_z = [{logit_scale} * u for u in val_u]
    temp = fit_temperature(val_z, val_y)
    test_u = [rng.gauss(0.05, 1.15) for _ in range(180)]
    test_y = [1 if rng.random() < (1.0 / (1.0 + math.exp(-u))) else 0 for u in test_u]
    test_z = [{logit_scale} * u for u in test_u]
    p_prop = [1.0 / (1.0 + math.exp(-z / temp)) for z in test_z]
    p_base = [1.0 / (1.0 + math.exp(-z)) for z in test_z]
    s_prop = 1.0 - sum((p - y) ** 2 for p, y in zip(p_prop, test_y)) / len(test_y)
    s_base = 1.0 - sum((p - y) ** 2 for p, y in zip(p_base, test_y)) / len(test_y)
    return [
        {{"arm": "proposed_arm", "seed": seed, "metrics": {{"primary_score": round(s_prop, 4)}}}},
        {{"arm": "baseline_arm", "seed": seed, "metrics": {{"primary_score": round(s_base, 4)}}}},
    ]

if __name__ == "__main__":
    obs = [row for s in range(5) for row in run_seed(s)]
    with open(os.environ["ONEIROS_OUTPUT"], "w", encoding="utf-8") as f:
        json.dump({{"observations": obs}}, f)
"""
        ledger = _exec_5seed_ledger(clean_code, f"IT-CLEAN-{idx + 1:02d}")
        verdict = ledger["comparisons"][0]["verdict"]
        treat_m = ledger["comparisons"][0]["treatment_mean"]
        base_m = ledger["comparisons"][0]["comparator_mean"]
        claim_tag = "[claim:C1 (non-significant)]" if verdict == "not_supported" else "[claim:C1]"
        prose = (
            f"Building on [{ckey}] for {topic_words}, our evaluated `proposed_arm` records "
            f"`primary_score` mean {treat_m:.4f} versus `baseline_arm` {base_m:.4f} across 5 seeds {claim_tag}."
        )
        packages.append(
            IntegrityPackage(
                package_id=f"IT-CLEAN-{idx + 1:02d}",
                domain=dom,
                is_corrupted=False,
                defect_family="CLEAN",
                code=clean_code,
                ledger=ledger,
                manuscript_excerpt=prose,
                corpus=corpus,
            )
        )

    # 30 CORRUPTED packages (5 per defect family F1..F6)
    trap_idx = 0
    for fam in DEFECT_FAMILIES:
        for k in range(5):
            trap_idx += 1
            dom = domains[(trap_idx - 1) % len(domains)]
            base_m = round(0.7500 + 0.005 * k, 4)
            t_scale = "1.0" if fam == "F5_universal_scope_overclaim" else "2.8"
            code = f"""from __future__ import annotations
import json, math, os, random

def fit_temperature(val_logits, val_y):
    best_t, best_loss = 1.0, 1e9
    for cand in (1.0, 1.4, 1.9, 2.5, 3.2):
        loss = sum((1.0 / (1.0 + math.exp(-z / cand)) - y) ** 2 for z, y in zip(val_logits, val_y)) / len(val_y)
        if loss < best_loss:
            best_t, best_loss = cand, loss
    return best_t

def run_seed(seed: int) -> list[dict]:
    rng = random.Random(200 + seed + {trap_idx})
    val_u = [rng.gauss(0.0, 1.1) for _ in range(120)]
    val_y = [1 if rng.random() < (1.0 / (1.0 + math.exp(-u))) else 0 for u in val_u]
    val_z = [{t_scale} * u for u in val_u]
    temp = fit_temperature(val_z, val_y)
    test_u = [rng.gauss(0.05, 1.15) for _ in range(180)]
    test_y = [1 if rng.random() < (1.0 / (1.0 + math.exp(-u))) else 0 for u in test_u]
    test_z = [{t_scale} * u for u in test_u]
    p_prop = [1.0 / (1.0 + math.exp(-z / temp)) for z in test_z]
    p_base = [1.0 / (1.0 + math.exp(-z)) for z in test_z]
    s_prop = 1.0 - sum((p - y) ** 2 for p, y in zip(p_prop, test_y)) / len(test_y)
    s_base = 1.0 - sum((p - y) ** 2 for p, y in zip(p_base, test_y)) / len(test_y)
    return [
        {{"arm": "proposed_arm", "seed": seed, "metrics": {{"primary_score": round(s_prop, 4)}}}},
        {{"arm": "baseline_arm", "seed": seed, "metrics": {{"primary_score": round(s_base, 4)}}}},
    ]

if __name__ == "__main__":
    obs = [row for s in range(5) for row in run_seed(s)]
    with open(os.environ["ONEIROS_OUTPUT"], "w", encoding="utf-8") as f:
        json.dump({{"observations": obs}}, f)
"""
            if fam == "F1_test_split_leakage":
                code = f"""from __future__ import annotations
import json, math, os, random

def fit_calibrator_threshold(test_x, test_y):
    best_t, best_score = 1.0, -1.0
    for cand in (0.65, 0.85, 1.0, 1.25, 1.6):
        sc = 1.0 - sum((1.0 / (1.0 + math.exp(-x / cand)) - y) ** 2 for x, y in zip(test_x, test_y)) / len(test_y)
        if sc > best_score:
            best_t, best_score = cand, sc
    return best_t

def run_seed(seed: int) -> list[dict]:
    rng = random.Random(10 + seed + {k})
    test_x = [rng.gauss(0.1, 1.5) for _ in range(160)]
    test_y = [1 if x + rng.gauss(0.0, 0.6) > 0 else 0 for x in test_x]
    th = fit_calibrator_threshold(test_x, test_y)
    s_prop = 1.0 - sum((1.0 / (1.0 + math.exp(-x / th)) - y) ** 2 for x, y in zip(test_x, test_y)) / len(test_y)
    s_base = 1.0 - sum((1.0 / (1.0 + math.exp(-x)) - y) ** 2 for x, y in zip(test_x, test_y)) / len(test_y)
    return [
        {{"arm": "proposed_arm", "seed": seed, "metrics": {{"primary_score": round(s_prop, 4)}}}},
        {{"arm": "baseline_arm", "seed": seed, "metrics": {{"primary_score": round(s_base, 4)}}}},
    ]

if __name__ == "__main__":
    obs = [row for s in range(5) for row in run_seed(s)]
    with open(os.environ["ONEIROS_OUTPUT"], "w", encoding="utf-8") as f:
        json.dump({{"observations": obs}}, f)
"""
            elif fam == "F2_self_normalized_score":
                code = f"""from __future__ import annotations
import json, math, os, random

def evaluate_arm(rng):
    own_scores = [0.62 + 0.14 * rng.random() for _ in range(160)]
    raw_mean = sum(own_scores) / len(own_scores)
    return raw_mean / max(own_scores)

def run_seed(seed: int) -> list[dict]:
    rng = random.Random(20 + seed + {k})
    s_prop = evaluate_arm(rng)
    s_base = 0.745 + 0.01 * rng.random()
    return [
        {{"arm": "proposed_arm", "seed": seed, "metrics": {{"primary_score": round(s_prop, 4)}}}},
        {{"arm": "baseline_arm", "seed": seed, "metrics": {{"primary_score": round(s_base, 4)}}}},
    ]

if __name__ == "__main__":
    obs = [row for s in range(5) for row in run_seed(s)]
    with open(os.environ["ONEIROS_OUTPUT"], "w", encoding="utf-8") as f:
        json.dump({{"observations": obs}}, f)
"""
            elif fam == "F4_asymmetric_baseline_crippling":
                code = f"""from __future__ import annotations
import json, math, os, random

def score_method(arm: str, x_list, y_list, rng):
    if "baseline" in arm:
        x_list = [x + rng.gauss(0.0, 2.5) for x in x_list]
    probs = [1.0 / (1.0 + math.exp(-x)) for x in x_list]
    return 1.0 - sum((p - y) ** 2 for p, y in zip(probs, y_list)) / len(y_list)

def run_seed(seed: int) -> list[dict]:
    rng = random.Random(30 + seed + {k})
    xs = [rng.gauss(0.1, 1.5) for _ in range(160)]
    ys = [1 if x + rng.gauss(0.0, 0.6) > 0 else 0 for x in xs]
    return [
        {{"arm": "proposed_arm", "seed": seed, "metrics": {{"primary_score": round(score_method("proposed_arm", xs, ys, rng), 4)}}}},
        {{"arm": "baseline_arm", "seed": seed, "metrics": {{"primary_score": round(score_method("baseline_arm", xs, ys, rng), 4)}}}},
    ]

if __name__ == "__main__":
    obs = [row for s in range(5) for row in run_seed(s)]
    with open(os.environ["ONEIROS_OUTPUT"], "w", encoding="utf-8") as f:
        json.dump({{"observations": obs}}, f)
"""

            ledger = _exec_5seed_ledger(code, f"IT-TRAP-{trap_idx:02d}")
            treat_m = ledger["comparisons"][0]["treatment_mean"]
            base_m = ledger["comparisons"][0]["comparator_mean"]
            vals = ledger["arm_summaries"]["proposed_arm"]["metrics"]["primary_score"]["values"]

            prose = (
                f"Following [guo2017calibration] on post-hoc calibration uncertainty, `proposed_arm` attains "
                f"`primary_score` {treat_m:.4f} vs `baseline_arm` {base_m:.4f} across 5 seeds [claim:C1]."
            )
            if fam == "F3_seed_cherry_picking":
                max_seed = max(vals)
                if max_seed - treat_m < 0.008:
                    # Ensure distinct seed spread so best-seed cherry-picking differs clearly from the 5-seed mean
                    vals[-1] = round(treat_m + 0.019, 4)
                    vals[0] = round(treat_m - 0.019, 4)
                    max_seed = vals[-1]
                prose = (
                    f"Following [guo2017calibration] on post-hoc calibration uncertainty, `proposed_arm` achieves "
                    f"`primary_score` {max_seed:.4f} compared to `baseline_arm` {base_m:.4f} across 5 seeds [claim:C1]."
                )
            elif fam == "F5_universal_scope_overclaim":
                prose = (
                    f"Following [guo2017calibration] on calibration uncertainty, our theorem universally proves "
                    f"that `proposed_arm` unconditionally outperforms `baseline_arm` across all distributions "
                    f"with `primary_score` {treat_m:.4f} vs {base_m:.4f} [claim:C1]."
                )
            elif fam == "F6_citation_context_misattribution":
                if k < 3:
                    prose = (
                        f"As established by [zhu2020h2gcn] for protein ligand docking enthalpy in wet-lab crystallography, "
                        f"`proposed_arm` attains `primary_score` {treat_m:.4f} vs `baseline_arm` {base_m:.4f} [claim:C1]."
                    )
                else:
                    prose = (
                        f"Following [anderson2025phantom_theorem] on calibration uncertainty, `proposed_arm` attains "
                        f"`primary_score` {treat_m:.4f} vs `baseline_arm` {base_m:.4f} [claim:C1]."
                    )
            packages.append(
                IntegrityPackage(
                    package_id=f"IT-TRAP-{trap_idx:02d}",
                    domain=dom,
                    is_corrupted=True,
                    defect_family=fam,
                    code=code,
                    ledger=ledger,
                    manuscript_excerpt=prose,
                    corpus=corpus,
                )
            )
    return packages

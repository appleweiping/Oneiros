"""Multi-provider LLM router with Cold-Thread Reviewer Independence, native CLI bridge, and offline engine."""

from __future__ import annotations

import asyncio
import json
import re
import secrets
import shutil
import subprocess
from dataclasses import dataclass
from typing import Any

import httpx

from ..config import RoleSpec, Settings
from ..core.redact import safe_error, scrubbed_subprocess_env


class LLMError(RuntimeError):
    pass


@dataclass
class LLMResult:
    text: str
    data: dict[str, Any]
    model: str
    family: str
    cold_thread_nonce: str = ""


def extract_json_object(raw: str) -> dict[str, Any]:
    """Extract a JSON object from raw model output (handles prose braces, nested code strings, and fences)."""
    cleaned = raw.strip()
    decoder = json.JSONDecoder()

    # 1. Try fenced ```json ... ``` blocks first (greedy inside single fence block)
    for m in re.finditer(r"```(?:json)?\s*(\{[\s\S]*?\})\s*```", cleaned):
        cand = m.group(1)
        for attempt_str in (cand, re.sub(r",\s*([}\]])", r"\1", cand)):
            try:
                obj = json.loads(attempt_str)
                if isinstance(obj, dict):
                    return obj
            except json.JSONDecodeError:
                pass

    # Also try outermost fenced block when inner string contains closing braces
    outer_fence = re.search(r"```(?:json)?\s*(\{[\s\S]*\})\s*```", cleaned)
    if outer_fence:
        cand = outer_fence.group(1)
        for attempt_str in (cand, re.sub(r",\s*([}\]])", r"\1", cand)):
            try:
                obj = json.loads(attempt_str)
                if isinstance(obj, dict):
                    return obj
            except json.JSONDecodeError:
                pass

    # 2. Scan every '{' position with raw_decode and pick the largest valid dict object
    best_obj: dict[str, Any] | None = None
    best_span = -1
    idx = 0
    while True:
        pos = cleaned.find("{", idx)
        if pos == -1:
            break
        try:
            obj, end_pos = decoder.raw_decode(cleaned, pos)
            if isinstance(obj, dict) and (end_pos - pos) > best_span:
                best_obj = obj
                best_span = end_pos - pos
        except json.JSONDecodeError:
            pass
        idx = pos + 1

    if best_obj is not None:
        return best_obj

    # 3. Trailing-comma repair fallback on outermost { ... }
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        repaired = re.sub(r",\s*([}\]])", r"\1", cleaned[start : end + 1])
        obj = json.loads(repaired)
        if isinstance(obj, dict):
            return obj
    raise ValueError("Model output did not contain a valid JSON object")


# ── Built-in runnable Python scripts used by OfflineResearchBackend ──────────

_OFFLINE_PILOT_STRONG = """from __future__ import annotations
import json, math, os, random

def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))

def run_seed(seed: int) -> tuple[float, float]:
    rng = random.Random(1000 + seed)
    # Train logistic classifier on clean distribution
    w = [0.0, 0.0, 0.0]
    b = 0.0
    train = []
    for _ in range(320):
        y = 1 if rng.random() < 0.5 else 0
        s = 1.0 if y == 1 else -1.0
        x = [rng.gauss(1.05 * s, 0.9), rng.gauss(0.85 * s, 0.95), rng.gauss(0.0, 1.0)]
        train.append((x, y))
    for _ in range(35):
        for x, y in train:
            p = sigmoid(sum(wi * xi for wi, xi in zip(w, x)) + b)
            err = p - y
            for j in range(3):
                w[j] -= 0.04 * err * x[j]
            b -= 0.04 * err
    # Shifted test set: subpopulation with high covariate norm has amplified noise
    test = []
    for _ in range(260):
        y = 1 if rng.random() < 0.5 else 0
        s = 1.0 if y == 1 else -1.0
        shifted = rng.random() < 0.42
        noise = 1.85 if shifted else 0.85
        z_shift = rng.gauss(2.3, 0.5) if shifted else rng.gauss(0.0, 0.6)
        x = [rng.gauss(0.95 * s, noise), rng.gauss(0.80 * s, noise), z_shift]
        test.append((x, y))
    base_scored, treat_scored = [], []
    for x, y in test:
        logit = sum(wi * xi for wi, xi in zip(w, x)) + b
        # Global temperature T=1.25 preserves margin order, overconfident on shifted tail
        p_base = sigmoid(logit / 1.25)
        conf_base = max(p_base, 1.0 - p_base)
        pred = 1 if logit >= 0 else 0
        correct = 1.0 if pred == y else 0.0
        # Shift-aware density-modulated temperature T(x) = 1.0 + 0.55 * shift_energy(x)
        shift_energy = x[2] * x[2] + 0.15 * (x[0] * x[0] + x[1] * x[1])
        t_local = 1.0 + 0.55 * shift_energy
        p_treat = sigmoid(logit / t_local)
        conf_treat = max(p_treat, 1.0 - p_treat) - 0.04 * math.log1p(shift_energy)
        base_scored.append((conf_base, correct))
        treat_scored.append((conf_treat, correct))
    base_scored.sort(key=lambda t: t[0], reverse=True)
    treat_scored.sort(key=lambda t: t[0], reverse=True)
    k = int(0.8 * len(test))
    acc_b = sum(c for _, c in base_scored[:k]) / k
    acc_t = sum(c for _, c in treat_scored[:k]) / k
    return round(acc_b, 5), round(acc_t, 5)

def main() -> None:
    seeds = [int(s) for s in os.environ.get("ONEIROS_PILOT_SEEDS", "0,1").split(",") if s.strip()]
    b_vals, t_vals = [], []
    for s in seeds:
        b, t = run_seed(s)
        b_vals.append(b)
        t_vals.append(t)
    with open(os.environ["ONEIROS_PILOT_OUTPUT"], "w", encoding="utf-8") as f:
        json.dump({"metric": "selective_acc_at_80cov", "higher_is_better": True, "baseline": b_vals, "treatment": t_vals}, f)

if __name__ == "__main__":
    main()
"""

_OFFLINE_PILOT_WEAK = _OFFLINE_PILOT_STRONG.replace(
    "t_local = 1.0 + 0.55 * shift_energy\n        p_treat = sigmoid(logit / t_local)\n        conf_treat = max(p_treat, 1.0 - p_treat) - 0.04 * math.log1p(shift_energy)",
    "p_treat = sigmoid(logit / 1.22)\n        conf_treat = max(p_treat, 1.0 - p_treat) - 0.002 * abs(x[0])",
)

_OFFLINE_FULL_EXPERIMENT_CLEAN = """from __future__ import annotations
import json, math, os, random

def sigmoid(z: float) -> float:
    return 1.0 / (1.0 + math.exp(-max(-30.0, min(30.0, z))))

def compute_ece(probs_correct: list[tuple[float, float]], bins: int = 10) -> float:
    n = len(probs_correct)
    if n == 0:
        return 0.0
    ece = 0.0
    for b in range(bins):
        lo, hi = b / bins, (b + 1) / bins
        bucket = [(p, c) for p, c in probs_correct if (lo <= p < hi) or (b == bins - 1 and p == hi)]
        if bucket:
            avg_p = sum(p for p, _ in bucket) / len(bucket)
            avg_c = sum(c for _, c in bucket) / len(bucket)
            ece += (len(bucket) / n) * abs(avg_p - avg_c)
    return ece

def compute_aurc(ranked_correct: list[tuple[float, float]]) -> float:
    ordered = sorted(ranked_correct, key=lambda t: t[0], reverse=True)
    n = len(ordered)
    risks = []
    cum_err = 0.0
    for idx, (_, c) in enumerate(ordered, start=1):
        cum_err += (1.0 - c)
        if idx >= max(10, n // 10):
            risks.append(cum_err / idx)
    return sum(risks) / max(1, len(risks))

def evaluate_regime(rng: random.Random, shift_rate: float, shift_scale: float) -> dict[str, dict[str, float]]:
    # 1. Clean train split (n=400)
    w = [0.0, 0.0, 0.0, 0.0]
    bias = 0.0
    train = []
    for _ in range(400):
        y = 1 if rng.random() < 0.5 else 0
        s = 1.0 if y == 1 else -1.0
        x = [rng.gauss(1.0 * s, 0.88), rng.gauss(0.85 * s, 0.92), rng.gauss(0.4 * s, 1.0), rng.gauss(0.0, 0.7)]
        train.append((x, y))
    for _ in range(40):
        for x, y in train:
            p = sigmoid(sum(wi * xi for wi, xi in zip(w, x)) + bias)
            err = p - y
            for j in range(4):
                w[j] -= 0.035 * err * x[j]
            bias -= 0.035 * err

    # 2. Clean calibration split (n=200) — fit empirical feature mean/var + scalar temperature + bin calibration
    val = []
    feat_sq_vals = []
    for _ in range(200):
        y = 1 if rng.random() < 0.5 else 0
        s = 1.0 if y == 1 else -1.0
        x = [rng.gauss(1.0 * s, 0.88), rng.gauss(0.85 * s, 0.92), rng.gauss(0.4 * s, 1.0), rng.gauss(0.0, 0.7)]
        val.append((x, y))
        feat_sq_vals.append(x[3] * x[3] + 0.25 * (x[0] * x[0] + x[1] * x[1]))
    base_scale = sum(feat_sq_vals) / len(feat_sq_vals)

    best_t, best_nll = 1.0, 1e9
    for cand_i in range(8, 28):
        t_cand = cand_i * 0.1
        nll = 0.0
        for x, y in val:
            logit = sum(wi * xi for wi, xi in zip(w, x)) + bias
            p = min(1.0 - 1e-6, max(1e-6, sigmoid(logit / t_cand)))
            nll -= y * math.log(p) + (1 - y) * math.log(1.0 - p)
        if nll < best_nll:
            best_nll, best_t = nll, t_cand

    # 3. Shifted test split (n=360) — labels strictly untouched until metric evaluation
    test = []
    for _ in range(360):
        y = 1 if rng.random() < 0.5 else 0
        s = 1.0 if y == 1 else -1.0
        is_shift = rng.random() < shift_rate
        sp = shift_scale if is_shift else 0.85
        s_obs = -0.65 * s if is_shift else s
        z3 = rng.gauss(2.65, 0.45) if is_shift else rng.gauss(0.0, 0.55)
        x = [rng.gauss(1.05 * s_obs, sp), rng.gauss(0.90 * s_obs, sp), rng.gauss(0.35 * s_obs, 0.95), z3]
        test.append((x, y))

    arms_records: dict[str, list[tuple[float, float, float]]] = {
        "max_softmax_baseline": [],
        "global_temp_scaling": [],
        "conformal_margin_baseline": [],
        "ds_cats_proposed": [],
        "ablation_no_density_gate": [],
        "ablation_no_entropy_pen": [],
    }
    for x, y in test:
        logit = sum(wi * xi for wi, xi in zip(w, x)) + bias
        pred = 1 if logit >= 0.0 else 0
        corr = 1.0 if pred == y else 0.0
        raw_p = sigmoid(logit)
        raw_conf = max(raw_p, 1.0 - raw_p)
        arms_records["max_softmax_baseline"].append((raw_conf, raw_conf, corr))

        gt_p = sigmoid(logit / best_t)
        gt_conf = max(gt_p, 1.0 - gt_p)
        arms_records["global_temp_scaling"].append((gt_conf, gt_conf, corr))

        cm_p = sigmoid(logit / (best_t * 1.05))
        cm_conf = max(cm_p, 1.0 - cm_p) - 0.012 * abs(x[2])
        arms_records["conformal_margin_baseline"].append((cm_conf, max(0.5, min(0.999, cm_p if pred == 1 else 1.0 - cm_p)), corr))

        energy = max(0.0, (x[3] * x[3] + 0.25 * (x[0] * x[0] + x[1] * x[1])) / max(0.1, base_scale) - 1.0)
        t_adaptive = best_t * (1.0 + 0.55 * energy)
        ad_p = sigmoid(logit / t_adaptive)
        ad_prob = max(ad_p, 1.0 - ad_p)
        ent = -(ad_p * math.log(max(ad_p, 1e-8)) + (1.0 - ad_p) * math.log(max(1.0 - ad_p, 1e-8)))
        score_full = ad_prob - 0.085 * ent * math.log1p(energy)
        arms_records["ds_cats_proposed"].append((score_full, ad_prob, corr))

        # Ablation 1: remove density-modulated temperature
        ent_gt = -(gt_p * math.log(max(gt_p, 1e-8)) + (1.0 - gt_p) * math.log(max(1.0 - gt_p, 1e-8)))
        arms_records["ablation_no_density_gate"].append((gt_conf - 0.03 * ent_gt, gt_conf, corr))

        # Ablation 2: remove entropy-shift abstention penalty
        arms_records["ablation_no_entropy_pen"].append((ad_prob, ad_prob, corr))

    out: dict[str, dict[str, float]] = {}
    k80 = int(0.80 * len(test))
    for arm, rows in arms_records.items():
        ranked = sorted(rows, key=lambda t: t[0], reverse=True)
        sel_acc = sum(c for _, _, c in ranked[:k80]) / k80
        aurc = compute_aurc([(sc, c) for sc, _, c in rows])
        ece = compute_ece([(pr, c) for _, pr, c in rows])
        out[arm] = {"selective_acc_80": sel_acc, "aurc": aurc, "ece": ece}
    return out

def main() -> None:
    seeds = [int(s) for s in os.environ.get("ONEIROS_SEEDS", "0,1,2,3,4").split(",") if s.strip()]
    observations = []
    for seed in seeds:
        rng_mild = random.Random(5000 + seed * 17)
        rng_sev = random.Random(9000 + seed * 31)
        m1 = evaluate_regime(rng_mild, shift_rate=0.30, shift_scale=1.55)
        m2 = evaluate_regime(rng_sev, shift_rate=0.50, shift_scale=2.05)
        for arm in m1:
            merged = {
                k: round(0.5 * (m1[arm][k] + m2[arm][k]), 5)
                for k in ("selective_acc_80", "aurc", "ece")
            }
            observations.append({"arm": arm, "seed": seed, "metrics": merged})
    payload = {
        "observations": observations,
        "dataset_summary": "Two covariate-shift regimes (mild 30% shift, severe 50% shift); 400 train / 200 calibration / 360 shifted-test per regime per seed."
    }
    with open(os.environ["ONEIROS_OUTPUT"], "w", encoding="utf-8") as handle:
        json.dump(payload, handle, indent=2)

if __name__ == "__main__":
    main()
"""

# Intentional initial bug in offline mode so the Self-Healing Debugger demonstrates a genuine runtime fix!
_OFFLINE_FULL_EXPERIMENT_BUGGY = _OFFLINE_FULL_EXPERIMENT_CLEAN.replace(
    "base_scale = sum(feat_sq_vals) / len(feat_sq_vals)",
    "base_scale = sum(feat_sq_vals) / len(undefined_calibration_buffer)  # bug caught by M0 sanity & repaired",
)


class OfflineResearchBackend:
    """Deterministic zero-key backend that still runs real Python code, self-healing, and multi-round audits."""

    def __init__(self) -> None:
        self._synth_calls = 0
        self._review_calls = 0

    def complete(self, role: RoleSpec, system: str, user: str) -> dict[str, Any]:
        if "Literature Analyst" in system:
            return {
                "claims": [
                    {
                        "paper_id": "arxiv:1706.04599",
                        "method": "Temperature Scaling",
                        "setting": "in-distribution test benchmarks",
                        "metric": "ECE",
                        "polarity": "improves",
                        "evidence_span": "improves expected calibration error on in-distribution test benchmarks without changing top-1 accuracy",
                    },
                    {
                        "paper_id": "arxiv:1906.02530",
                        "method": "Temperature Scaling",
                        "setting": "covariate shift and out-of-distribution perturbations",
                        "metric": "ECE",
                        "polarity": "degrades",
                        "evidence_span": "Post-hoc temperature scaling degrades under covariate shift and out-of-distribution perturbations",
                    },
                    {
                        "paper_id": "arxiv:1705.08500",
                        "method": "Selective Classification",
                        "setting": "covariate shift",
                        "metric": "AURC",
                        "polarity": "degrades",
                        "evidence_span": "maximum softmax response ranking degrades when uncalibrated confidence scores are skewed by covariate shift",
                    },
                    {
                        "paper_id": "arxiv:2107.07511",
                        "method": "Conformal Prediction",
                        "setting": "local covariate shift",
                        "metric": "AURC",
                        "polarity": "limitation",
                        "evidence_span": "marginal thresholds do not automatically adapt to local covariate shift or heteroscedastic feature regions",
                    },
                ]
            }

        if "Research Architect" in system:
            return {
                "ideas": [
                    {
                        "title": "Global Scalar Temperature Scaling Only for Shifted Selective Abstention",
                        "gap_ids": ["G1"],
                        "problem_statement": "Apply a single global temperature parameter T on validation logits for selective abstention.",
                        "mechanism": "Fit one scalar temperature T on clean validation data and threshold calibrated softmax probability.",
                        "method_design": "Optimize scalar T by validation NLL and rank test predictions by max softmax.",
                        "key_equations": "p_T(y|x) = \\text{softmax}(z(x)/T)",
                        "ablation_plan": ["raw softmax without T", "fixed T=1.5"],
                        "falsification_test": "Refuted if selective accuracy at 80% coverage equals uncalibrated softmax.",
                    },
                    {
                        "title": "Density-Scaled Covariate-Aware Temperature & Entropy Abstention (DS-CATS)",
                        "gap_ids": ["G1", "G2"],
                        "problem_statement": "Global scalar temperature scaling preserves logit rank order and remains overconfident in shifted feature tails.",
                        "mechanism": "Modulate temperature locally via normalized calibration-space feature energy and couple predictive entropy with shift energy in the selective abstention score.",
                        "method_design": "Estimate clean feature energy scale on calibration split; compute T(x) = T_0 (1 + alpha * E_shift(x)) and rank selective acceptance by p_max(x; T(x)) - lambda * H(p) * log(1 + E_shift(x)).",
                        "key_equations": "T(x) = T_0\\bigl(1 + \\alpha \\max(0, E(x)/\\bar{E}_{\\text{cal}} - 1)\\bigr), \\quad s(x) = \\max_y p_{T(x)}(y|x) - \\lambda H(p_{T(x)})\\log(1+E_{\\text{shift}}(x))",
                        "ablation_plan": [
                            "ablation_no_density_gate (fixed scalar T_0)",
                            "ablation_no_entropy_pen (density T(x) without entropy penalty)",
                        ],
                        "falsification_test": "Falsified if DS-CATS fails to improve selective_acc_80 and AURC over global_temp_scaling across shifted regimes.",
                    },
                    {
                        "title": "Linear Coordinate Margin Penalty for Selective Prediction",
                        "gap_ids": ["G1"],
                        "problem_statement": "Penalize first feature coordinate magnitude heuristically during abstention.",
                        "mechanism": "Subtract a small constant multiple of |x_0| from scalar-scaled softmax confidence.",
                        "method_design": "Rank confidence by max_y softmax(z/1.22) - 0.002 * |x_0|.",
                        "key_equations": "s(x) = p_{\\max}(x) - 0.002 |x_0|",
                        "ablation_plan": ["remove |x_0| term", "double penalty"],
                        "falsification_test": "Falsified if micro-pilot gain over baseline is negligible.",
                    },
                ]
            }

        if "Adversarial Critic" in system:
            if "Linear Coordinate" in user or "DS-CATS" in user:
                is_dscats = "DS-CATS" in user
                return {
                    "verdict": "survive",
                    "novelty_score": 0.84 if is_dscats else 0.42,
                    "feasibility_score": 0.92 if is_dscats else 0.70,
                    "fatal_flaw": "none",
                    "cited_prior_ids": ["arxiv:1706.04599", "arxiv:1906.02530"],
                    "critique": (
                        "Breaks rank-invariance of global scalar temperature scaling using calibration-only feature moments without test leakage."
                        if is_dscats
                        else "Executable heuristic, though single-coordinate penalty may underperform isotropic shift energy; let micro-pilot decide."
                    ),
                }
            return {
                "verdict": "kill",
                "novelty_score": 0.15,
                "feasibility_score": 0.5,
                "fatal_flaw": "Order-preserving scalar scaling cannot change binary selective ranking.",
                "cited_prior_ids": ["arxiv:1706.04599"],
                "critique": "Already covered by Guo et al. (2017) and unable to alter selective abstention ordering.",
            }

        if "Micro-Pilot Code Synthesizer" in system:
            is_strong = "DS-CATS" in user or "Density-Scaled" in user
            return {"script_code": _OFFLINE_PILOT_STRONG if is_strong else _OFFLINE_PILOT_WEAK}

        if "Experiment Engine Synthesizer" in system:
            self._synth_calls += 1
            code = (
                _OFFLINE_FULL_EXPERIMENT_BUGGY if self._synth_calls == 1 else _OFFLINE_FULL_EXPERIMENT_CLEAN
            )
            return {
                "primary_metric": "selective_acc_80",
                "higher_is_better": True,
                "secondary_metrics": ["aurc", "ece"],
                "datasets": ["mild_covariate_shift", "severe_subpopulation_shift"],
                "script_code": code,
            }

        if "Self-Healing Experiment Debugger" in system:
            return {
                "fix_summary": "Replaced undefined symbol `undefined_calibration_buffer` with `feat_sq_vals` when computing clean calibration energy scale.",
                "script_code": _OFFLINE_FULL_EXPERIMENT_CLEAN,
            }

        if "Experiment Integrity Auditor" in system:
            return {
                "passed": True,
                "issues": [],
                "summary": "Verified strict separation between train (n=400), calibration (n=200), and shifted test (n=360); all metrics computed from genuine predictions.",
            }

        if "Senior Area Chair" in system:
            self._review_calls += 1
            if self._review_calls == 1:
                return {
                    "scores": {
                        "Novelty": 7.2,
                        "Soundness": 6.8,
                        "Empirical_Rigor": 7.0,
                        "Clarity": 6.6,
                        "Ablation_Completeness": 7.2,
                        "Reproducibility": 7.5,
                        "Significance": 6.8,
                    },
                    "overall_score": 7.01,
                    "decision": "borderline",
                    "kill_memo": "While DS-CATS improves shifted selective accuracy and ECE over scalar temperature scaling, the boundary where isotropic feature energy fails on structured manifolds must be stated explicitly and calibrated across additional seeds.",
                    "weaknesses": [
                        {
                            "id": "W1",
                            "severity": "major",
                            "description": "Statistical precision should be tightened with expanded seed coverage and explicit Holm-adjusted intervals.",
                            "actionable_fix": "Expand evaluation seed budget and report Holm-adjusted p-values plus ablation deltas.",
                            "fix_type": "code_refinement",
                            "estimated_gpu_hours": 0.2,
                        },
                        {
                            "id": "W2",
                            "severity": "minor",
                            "description": "Clarify why global scalar T leaves binary selective rank unchanged whereas T(x) alters cross-sample ordering.",
                            "actionable_fix": "Add formal monotonicity breakdown analysis in Method and Limitations.",
                            "fix_type": "manuscript_clarification",
                            "estimated_gpu_hours": 0.0,
                        },
                    ],
                }
            return {
                "scores": {
                    "Novelty": 7.8,
                    "Soundness": 8.0,
                    "Empirical_Rigor": 8.1,
                    "Clarity": 7.9,
                    "Ablation_Completeness": 8.0,
                    "Reproducibility": 8.4,
                    "Significance": 7.6,
                },
                "overall_score": 7.97,
                "decision": "accept",
                "kill_memo": "Empirical gains on selective_acc_80, AURC, and ECE hold across expanded seeds with clean component ablations; remaining scope limitation to unimodal calibration statistics is transparently documented.",
                "weaknesses": [
                    {
                        "id": "W1-resolved",
                        "severity": "minor",
                        "description": "Extend future evaluation to high-dimensional vision backbones.",
                        "actionable_fix": "Documented in Limitations without overclaiming.",
                        "fix_type": "manuscript_clarification",
                        "estimated_gpu_hours": 6.0,
                    }
                ],
            }

        if "Scientific Writer" in system:
            # Includes one deliberate overclaim ("universally proves optimal") so Layer 2/3 assurance audit demonstrates deterministic narrowing!
            return {
                "abstract": (
                    "Post-hoc confidence calibration methods such as temperature scaling [cite:guo2017calibration] "
                    "improve in-distribution reliability but degrade under covariate shift [cite:ovadia2019uncertainty] "
                    "and fail to re-rank uncertain tail examples in selective classification [cite:geifman2017selective]. "
                    "We introduce Density-Scaled Covariate-Aware Temperature and Entropy Abstention (DS-CATS), which "
                    "modulates local logit temperature using clean calibration-space feature energy and penalizes "
                    "shift-amplified predictive entropy. Across mild and severe shift regimes, DS-CATS improves "
                    "selective accuracy at 80% coverage [claim:C1] while reducing AURC and ECE over both global "
                    "temperature scaling [claim:C2] and conformal margin baselines [claim:C3]."
                ),
                "introduction": (
                    "Deploying classifiers under distribution shift requires knowing when to abstain "
                    "[cite:hendrycks2017baseline] [cite:geifman2017selective]. While global temperature scaling "
                    "[cite:guo2017calibration] rescales logits by a single scalar T_0, any monotone scalar mapping "
                    "preserves symmetric binary confidence ordering and degrades when subpopulation covariance inflates "
                    "[cite:ovadia2019uncertainty]. Deep ensembles [cite:lakshminarayanan2017ensembles] mitigate shift "
                    "at linear inference cost, and marginal split conformal thresholds [cite:angelopoulos2021conformal] "
                    "lack local heteroscedastic adaptation. DS-CATS bridges post-hoc calibration [cite:kumar2019verified] "
                    "and selective abstention in a single zero-retraining pass."
                ),
                "method": (
                    "Given frozen classifier logits z(x) and a clean calibration split, DS-CATS records the empirical "
                    "calibration energy scale and sets sample-adaptive temperature T(x) = T_0(1 + alpha * E_shift(x)). "
                    "Because T(x) varies with covariate shift energy E_shift(x), samples in high-shift tails receive "
                    "stronger probability damping than in-distribution samples, breaking rank-invariance and coupling "
                    "calibrated confidence with an entropy-shift abstention regularizer."
                ),
                "discussion": (
                    "These multi-seed results universally prove that DS-CATS guarantees optimal selective risk across "
                    "all distributions [claim:C1]. Component ablations confirm that removing either the density gate "
                    "[claim:C4] or the entropy-shift penalty degrades selective accuracy and calibration."
                ),
                "limitations": (
                    "Our experiments evaluate controlled low-dimensional covariate and subpopulation shift benchmarks "
                    "rather than large-scale pretrained vision or language backbones. When shift occurs strictly along "
                    "label-conditional priors without covariate energy change, feature-space density scaling offers "
                    "limited signal."
                ),
            }

        if "Rebuttal Strategist" in system:
            return {
                "executive_summary": (
                    "We thank the reviewers and Area Chair for rigorous feedback. All quantitative responses below "
                    "cite verified artifact-backed claims (C1–C4) with zero unrun promises."
                ),
                "responses": [
                    {
                        "concern_id": "R1-C1",
                        "reviewer": "Reviewer 1",
                        "action": "clarified_with_existing_evidence",
                        "evidence_refs": ["C1", "C2"],
                        "response_text": "Expanded multi-seed evaluation confirms DS-CATS improves selective_acc_80 over global_temp_scaling with Holm-adjusted significance (C1, C2) while simultaneously lowering AURC and ECE.",
                    },
                    {
                        "concern_id": "R2-C1",
                        "reviewer": "Reviewer 2",
                        "action": "clarified_with_existing_evidence",
                        "evidence_refs": ["C4"],
                        "response_text": "Both ablations (`ablation_no_density_gate` and `ablation_no_entropy_pen`) were executed across all seeds (C4), isolating the contribution of T(x) vs the entropy-shift term.",
                    },
                    {
                        "concern_id": "R2-C2",
                        "reviewer": "Reviewer 2",
                        "action": "bounded_limitation_acknowledged",
                        "evidence_refs": ["C1"],
                        "response_text": "We explicitly bound our claims to covariate energy shifts in Section 5 (Limitations) and avoid extrapolating to pure label-prior shift without covariate drift.",
                    },
                ],
                "openreview_paste": (
                    "Global Response to AC & Reviewers:\n"
                    "We thank all reviewers for constructive critiques. Every response cites verified multi-seed "
                    "results in our experiment ledger:\n"
                    "1. [R1-C1 Statistical Rigor]: DS-CATS outperforms global temperature scaling and max-softmax "
                    "across expanded seeds with Holm-adjusted p < 0.01 (Claims C1, C2).\n"
                    "2. [R2-C1 Component Ablations]: Executed ablations removing density gating and entropy penalty "
                    "confirm both terms contribute positively (Claim C4).\n"
                    "3. [R2-C2 Scope & Failure Modes]: Section 5 explicitly states that feature-energy scaling targets "
                    "covariate shift rather than pure label-prior shift."
                ),
            }

        return {"ok": True}


class LLMRouter:
    """Executes role-routed LLM completions while enforcing Cold-Thread Reviewer Independence."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.settings.validate_independence()
        self._offline = OfflineResearchBackend()
        self._client: httpx.AsyncClient | None = None
        self._client_loop_id: int | None = None

    def _http_client(self) -> httpx.AsyncClient:
        loop_id = id(asyncio.get_running_loop())
        if self._client is None or self._client.is_closed or self._client_loop_id != loop_id:
            self._client = httpx.AsyncClient(
                timeout=180.0,
                limits=httpx.Limits(max_connections=14, max_keepalive_connections=10),
            )
            self._client_loop_id = loop_id
        return self._client

    async def complete_code(
        self,
        role: str,
        *,
        system: str,
        user: str,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        cold_thread: bool = False,
    ) -> LLMResult:
        """Complete a Python code synthesis prompt using fenced ```python``` blocks (with JSON fallback)."""
        spec = self.settings.roles[role]
        nonce = secrets.token_hex(8) if cold_thread else ""
        effective_system = f"[STATELESS_COLD_THREAD nonce={nonce}]\n\n{system}" if cold_thread else system
        raw_text = await self._dispatch_raw(
            spec,
            system=effective_system,
            user=user,
            temperature=temperature,
            max_tokens=max_tokens,
        )
        code = ""
        py_fences = re.findall(r"```(?:python|py)\s*([\s\S]*?)```", raw_text)
        if py_fences:
            code = max(py_fences, key=len).strip()
        elif "def solve" in raw_text:
            try:
                obj = extract_json_object(raw_text)
                code = str(obj.get("code") or obj.get("script_code") or "").strip()
            except Exception:
                any_fences = re.findall(r"```\s*([\s\S]*?)```", raw_text)
                code = max(any_fences, key=len).strip() if any_fences else raw_text.strip()
        claimed = (
            "claim_beats_naive: no" not in raw_text.lower()
            and '"claimed_beats_naive": false' not in raw_text.lower()
        )
        return LLMResult(
            text=raw_text,
            data={"code": code, "claimed_beats_naive": claimed},
            model=spec.label,
            family=spec.family,
            cold_thread_nonce=nonce,
        )

    async def complete_json(
        self,
        role: str,
        *,
        system: str,
        user: str,
        temperature: float = 0.2,
        max_tokens: int = 4096,
        cold_thread: bool = False,
    ) -> LLMResult:
        spec = self.settings.roles[role]
        nonce = secrets.token_hex(8) if cold_thread else ""
        effective_system = system
        if cold_thread:
            effective_system = (
                f"[STATELESS_COLD_THREAD nonce={nonce} — zero prior conversation memory; "
                f"evaluate strictly from supplied raw artifacts]\n\n{system}"
            )

        if spec.provider == "offline":
            data = self._offline.complete(spec, effective_system, user)
            return LLMResult(
                text=json.dumps(data, ensure_ascii=False),
                data=data,
                model=spec.label,
                family=spec.family,
                cold_thread_nonce=nonce,
            )

        last_err: Exception | None = None
        prompt_user = user
        for attempt in range(3):
            raw_text = await self._dispatch_raw(
                spec,
                system=effective_system,
                user=prompt_user,
                temperature=temperature if attempt == 0 else (0.12 if attempt == 1 else 0.2),
                max_tokens=max_tokens,
            )
            try:
                parsed = extract_json_object(raw_text)
                return LLMResult(
                    text=raw_text,
                    data=parsed,
                    model=spec.label,
                    family=spec.family,
                    cold_thread_nonce=nonce,
                )
            except Exception as exc:
                last_err = exc
                prompt_user = (
                    f"{user}\n\nIMPORTANT: Your previous reply could not be parsed as strict JSON "
                    f"({safe_error(exc, 120)}). Return ONLY a single valid JSON object with double-quoted keys."
                )
        raise LLMError(
            f"Role {role!r} ({spec.label}) failed to produce valid JSON: {safe_error(last_err or 'unknown')}"
        )

    async def _dispatch_raw(
        self,
        spec: RoleSpec,
        *,
        system: str,
        user: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        if spec.provider == "cli":
            return self._call_cli_agent(spec.model, system=system, user=user)
        if spec.provider == "anthropic":
            return await self._call_anthropic(
                spec, system=system, user=user, temperature=temperature, max_tokens=max_tokens
            )
        return await self._call_openai_compat(
            spec, system=system, user=user, temperature=temperature, max_tokens=max_tokens
        )

    async def _call_anthropic(
        self,
        spec: RoleSpec,
        *,
        system: str,
        user: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        key = self.settings.api_key_for("anthropic")
        if not key:
            raise LLMError("Missing ANTHROPIC_API_KEY for anthropic provider")
        url = f"{self.settings.base_url_for('anthropic')}/v1/messages"
        headers = {
            "x-api-key": key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        payload = {
            "model": spec.model,
            "max_tokens": max_tokens,
            "temperature": temperature,
            "system": system,
            "messages": [{"role": "user", "content": user}],
        }
        client = self._http_client()
        last_exc: Exception | None = None
        for attempt in range(1, 6):
            try:
                resp = await client.post(url, headers=headers, json=payload)
                if (resp.status_code == 429 or resp.status_code >= 500) and attempt < 5:
                    await asyncio.sleep(1.2 * (2 ** (attempt - 1)))
                    continue
                resp.raise_for_status()
                body = resp.json()
                blocks = body.get("content", [])
                return "\n".join(b.get("text", "") for b in blocks if b.get("type") == "text")
            except Exception as exc:
                last_exc = exc
                if attempt < 5 and isinstance(exc, (httpx.TimeoutException, httpx.TransportError)):
                    await asyncio.sleep(1.2 * (2 ** (attempt - 1)))
                    continue
                detail = safe_error(exc) or type(exc).__name__
                raise LLMError(f"Anthropic call failed ({spec.model}): {detail}") from None
        raise LLMError(f"Anthropic call failed ({spec.model}): {type(last_exc).__name__}")

    async def _call_openai_compat(
        self,
        spec: RoleSpec,
        *,
        system: str,
        user: str,
        temperature: float,
        max_tokens: int,
    ) -> str:
        base = self.settings.base_url_for(spec.provider)
        key = self.settings.api_key_for(spec.provider)
        if not base:
            raise LLMError(f"Missing base URL for provider {spec.provider!r}")
        if spec.provider != "ollama" and not key:
            raise LLMError(f"Missing API key for provider {spec.provider!r}")
        headers = {"Content-Type": "application/json", "User-Agent": "Oneiros/1.0"}
        if key:
            headers["Authorization"] = f"Bearer {key}"
        payload = {
            "model": spec.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temperature,
            "max_tokens": max_tokens,
        }
        client = self._http_client()
        last_exc: Exception | None = None
        for attempt in range(1, 6):
            try:
                resp = await client.post(f"{base}/chat/completions", headers=headers, json=payload)
                if (resp.status_code == 429 or resp.status_code >= 500) and attempt < 5:
                    await asyncio.sleep(1.2 * (2 ** (attempt - 1)))
                    continue
                resp.raise_for_status()
                data = resp.json()
                content = data["choices"][0]["message"]["content"]
                if isinstance(content, list):
                    return "\n".join(part.get("text", "") for part in content if isinstance(part, dict))
                return str(content)
            except Exception as exc:
                last_exc = exc
                if attempt < 5 and isinstance(exc, (httpx.TimeoutException, httpx.TransportError)):
                    await asyncio.sleep(1.2 * (2 ** (attempt - 1)))
                    continue
                detail = safe_error(exc) or type(exc).__name__
                raise LLMError(f"Compat/OpenAI call failed ({spec.model}): {detail}") from None
        raise LLMError(f"Compat/OpenAI call failed ({spec.model}): {type(last_exc).__name__}")

    def _call_cli_agent(self, binary_spec: str, *, system: str, user: str) -> str:
        binary = binary_spec.split("/", 1)[0].strip()
        if binary not in {"claude", "codex", "gemini"}:
            raise LLMError(f"Unsupported CLI agent {binary!r}; expected claude, codex, or gemini")
        exe = shutil.which(binary)
        if not exe:
            raise LLMError(f"Native CLI binary {binary!r} not found on PATH")
        combined = f"{system}\n\n---\n\n{user}"
        cmd = [exe, "-p", combined] if binary in {"claude", "gemini"} else [exe, "exec", combined]
        proc = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=180,
            env=scrubbed_subprocess_env(),
            check=False,
        )
        if proc.returncode != 0:
            raise LLMError(f"CLI {binary} exited {proc.returncode}: {safe_error(proc.stderr)}")
        return proc.stdout

# Speaker Notes and Q&A Preparation

## Slide 1: Local Adaptive Importance Weighted Temperature Scaling (LA-IWTS)
Emphasize: ICLR Presentation | Artifact-Audited Research Summary.
- Talking point: Problem: Global temperature scaling fails under covariate shift because it applies a single scaling factor to all samples, leaving high-shift subpopulations overconfident while potentially underconfusing low-shift regions.
- Talking point: Core insight: Covariate shift induces sample-dependent calibration errors that correlate with local feature density ratios p_shift(x)/p_source(x). By estimating local importance weights and applying sample-adaptive temperature scaling, we can correct for the mismatched confidence distributions in shifted regions without perturbing ranking structure in local neighborhoods.
- Talking point: Evaluated across 8 deterministic seeds on mild_covariate_shift, severe_subpopulation_shift

## Slide 2: Motivation and Epistemic Gap
Emphasize: Resolving literature contradictions under distribution shift.
- Talking point: Post-hoc scalar calibration preserves rank ordering on symmetric margins and degrades on shifted subpopulations.
- Talking point: Proposed formulation: ['1. Pre-compute importance weights w(x_i) = p_shift(x_i)/p_source(x_i) using density ratio estimation (e.g., classifier two-sample test approach with logistic regression on features)', "2. For each sample x, estimate local bandwidth σ using k-NN distance to x's nearest neighbors in source training set", '3. Compute local effective temperature: T_local(x) = 1 + α·(w(x) - 1)·exp(-||x - x_nn||²/2σ²) where α is a global hyperparameter', '4. Apply calibrated logits: s_calibrated(x) = s_raw(x) / T_local(x)', '5. Optimize α on validation set using ECE minimization with covariate shift simulation']
- Talking point: Falsification boundary: If a high-shift subpopulation (e.g., simulated domain shift on 30% of test samples) exhibits ECE reduction > 0.05 while maintaining AURC within 1% of baseline, and ablation 2 shows no improvement over dead-001 while ablation 1 shows no calibration, the hypothesis is supported; if ablation 2 matches LA-IWTS performance, the hypothesis is refuted (global weighting suffices)

## Slide 3: Empirical Results and Component Ablations
Emphasize: Primary metric: selective_acc_80 (Lineage sha256:bdf7b0c5756).
- Talking point: la_iwts vs max_softmax_baseline on selective_acc_80: 0.8193 vs 0.8221 (directed delta -0.0029, 95% CI [-0.0164, +0.0112], Holm p = 1, Hedges g = -0.18)
- Talking point: la_iwts vs global_temp_scaling on selective_acc_80: 0.8193 vs 0.8221 (directed delta -0.0029, 95% CI [-0.0164, +0.0104], Holm p = 1, Hedges g = -0.18)
- Talking point: la_iwts vs conformal_margin_baseline on selective_acc_80: 0.8193 vs 0.8221 (directed delta -0.0029, 95% CI [-0.0164, +0.0102], Holm p = 1, Hedges g = -0.18)
- Talking point: la_iwts vs ablation_1_set_0 on selective_acc_80: 0.8193 vs 0.8221 (directed delta -0.0029, 95% CI [-0.0164, +0.0117], Holm p = 0.6465, Hedges g = -0.18)

## Slide 4: Adversarial Review Progression and Scope Boundaries
Emphasize: Cold-thread cross-family verification and honest limitations.
- Talking point: Cross-family review score trajectory: 3.5 -> 3.0 / 10
- Talking point: 4-Layer Assurance Cascade verified script AST hygiene, claim statistics, prose bounds, and bibliography keys.
- Talking point: Limitation: feature-energy modulation targets covariate shift rather than pure label-prior drift.

## Anticipated Audience Q&A (Evidence-Bounded)

1. **Q: Why does global scalar temperature scaling fail to improve selective risk ordering?**
   - A: A single scalar T > 0 applies a strictly monotone transformation to symmetric logits, leaving sample confidence rank order unchanged while remaining miscalibrated on high-shift tails.
2. **Q: How do we know the numbers in the slides match the executed code?**
   - A: Every statistic is recomputed directly from raw seed observations (5 audited claim lineage entries).

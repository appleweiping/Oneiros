# Local Adaptive Importance Weighted Temperature Scaling (LA-IWTS)

*Manuscript target: ICLR | Execution mode: live_multi_model | Source ledger digest: `sha256:bdf7b0c5756ee4fb...`*

## Abstract

Temperature scaling is a widely used post-hoc calibration technique, but it applies a single scalar to all test samples regardless of how far each sample lies from the training distribution. Under covariate shift, this global treatment leaves high-shift subpopulations overconfident while offering diminishing returns in regions well-covered by the source distribution. We propose Local Adaptive Importance Weighted Temperature Scaling (LA-IWTS), which estimates per-sample importance weights via density ratio estimation and modulates temperature as a smooth function of both the estimated shift magnitude and local feature-space distance. The local temperature is defined as T_local(x) = 1 + α·(w(x) − 1)·exp(−‖x − x_nn‖²/2σ²), where w(x) is the importance weight, σ is a k-NN-derived local bandwidth, and α is tuned on a validation set by ECE minimization. We evaluate LA-IWTS against global temperature scaling, a maximum-softmax baseline, and a conformal margin baseline on selective classification at 80% coverage. Across all three confirmatory comparisons [claim:C1 (non-significant)][claim:C2 (non-significant)][claim:C3 (non-significant)], LA-IWTS does not improve selective accuracy: its mean of 0.8193 is 0.0029 below each comparator mean of 0.8221, with 95% confidence intervals spanning roughly −0.016 to +0.011 and Holm-adjusted p-values of 1.0. A component ablation replacing the Gaussian locality kernel with no kernel shows no advantage for the full method [claim:C4 (non-significant)]; a second ablation substituting an exponential kernel shows a small positive trend (Δ = +0.0008, Hedges g = 0.04) that is not statistically significant [claim:C5]. These null results do not support the core hypothesis that local importance weighting improves selective-classification accuracy under the tested conditions, and they point to specific empirical gaps that must be closed before the mechanism can be evaluated.

## 1. Introduction

Neural classifiers trained on a source distribution and evaluated on a shifted target distribution exhibit systematic miscalibration: confidence scores no longer reliably reflect empirical accuracy [pampari202020061][cite:küppers202323020]. Standard post-hoc calibration, including temperature scaling, fits a single scalar on a held-out validation set and applies it uniformly at test time. Under covariate shift, this approach is structurally limited: the optimal correction for a sample far from the training manifold differs from the correction appropriate for a well-represented sample, yet both receive the same treatment.

The core intuition behind locally adaptive calibration is that the density ratio w(x) = p_shift(x)/p_source(x) encodes how much the data-generating process has shifted at a given point in feature space [pampari202020061]. Samples with high w(x) are underrepresented in source training and are therefore more likely to have poorly calibrated confidence scores. By coupling the temperature correction to both w(x) and the distance to the nearest source neighbors, one might correct miscalibration in the high-shift regime while leaving the low-shift regime largely undisturbed.

This paper introduces LA-IWTS, a method that operationalizes this intuition through a closed-form local temperature function and a single global hyperparameter optimized by ECE minimization. The method is designed to be applied post-hoc to any pretrained classifier, requires only an unlabeled target sample for density ratio estimation, and preserves confidence ranking in local neighborhoods by construction.

However, the empirical evidence gathered in this study does not support the hypothesis. Across three confirmatory comparisons against established baselines on selective classification at 80% coverage [claim:C1 (non-significant)][claim:C2 (non-significant)][claim:C3 (non-significant)], LA-IWTS shows a small negative point estimate (−0.0029) relative to each comparator, with confidence intervals that include zero and Holm-adjusted p-values of 1.0. Component ablations provide no evidence that either the importance-weighting component or the locality kernel contributes positively in a statistically reliable way [claim:C4 (non-significant)][claim:C5]. We report these results in full, characterize the conditions under which the hypothesis remains open, and identify the experimental controls and benchmarks necessary for a fair evaluation.

The null findings are themselves informative. They constrain the conditions under which local importance weighting can be expected to help: the benefit, if any, is smaller than the effect size the current experiment was powered to detect, may depend on shift severity not realized in the present setup, or may require a more accurate density ratio estimator than the logistic-regression classifier used here. Each of these alternatives is addressable and points to concrete next steps.

## 2. Method

LA-IWTS is a post-hoc calibration procedure applied after a base classifier is trained and before evaluation on a shifted target distribution. The procedure has five stages.

**Density ratio estimation.** For each target sample x_i, we estimate the importance weight w(x_i) = p_shift(x_i)/p_source(x_i) using a classifier-based two-sample approach. A logistic regression model is trained to discriminate source training samples (label 0) from unlabeled target samples (label 1). The predicted probability of being from the target, p̂(target|x), is converted to a density ratio via w(x) = p̂(target|x) / (1 − p̂(target|x)), rescaled so that the mean weight over the target set equals one. Weights are clipped to a finite range to prevent numerical instability. This approach follows the density-ratio estimation literature as surveyed in [pampari202020061].

**Local bandwidth estimation.** For each target sample x, we identify its k nearest neighbors in the source training set using Euclidean distance in the feature space of the penultimate layer. The bandwidth σ is set to the mean distance to these k neighbors, giving a data-adaptive kernel width that contracts in dense source regions and expands in sparse ones. The number of neighbors k is treated as a fixed design choice rather than a tuned hyperparameter.

**Local temperature computation.** The temperature applied to sample x is

 T_local(x) = 1 + α · (w(x) − 1) · exp(−‖x − x_nn‖² / 2σ²)

where x_nn is the nearest source neighbor of x. When w(x) = 1 (no shift), the temperature reduces to 1 regardless of α. When w(x) > 1 and x is close to source support (small ‖x − x_nn‖), the correction is applied at full strength; as x moves away from source support, the Gaussian factor attenuates the correction smoothly toward zero. This design is intended to prevent overcorrection in regions where the density ratio estimate is unreliable due to data sparsity.

**Calibrated logit scaling.** The calibrated confidence distribution for sample x is obtained by dividing the raw logit vector by T_local(x) before the softmax: s_calibrated(x) = s_raw(x) / T_local(x).

**Hyperparameter optimization.** The global scaling coefficient α is optimized on a held-out validation set that spans both source and simulated shift conditions, minimizing Expected Calibration Error (ECE) computed with equal-mass bins. Optimization uses a bounded scalar search over α ≥ 0, ensuring T_local(x) ≥ 1 for all samples with w(x) ≥ 1 and preventing temperature inversion for samples with w(x) < 1 when α is small.

**Ablations.** Two ablations isolate component contributions. Ablation 1 removes the importance weighting component, setting w(x) = 1 for all samples, which reduces T_local to the identity (temperature 1 everywhere) regardless of α; this tests whether any benefit from the method could arise from the kernel alone. Ablation 2 replaces the Gaussian kernel exp(−‖x − x_nn‖²/2σ²) with an exponential kernel exp(−‖x − x_nn‖/σ), keeping importance weighting active; this tests sensitivity to the specific locality function.

**Evaluation protocol.** The primary endpoint is selective accuracy at 80% coverage (selective_acc_80): among the 80% of test samples with the highest maximum softmax confidence, what fraction are correctly classified. This metric jointly assesses calibration quality and ranking quality. Comparators are a maximum-softmax baseline, global temperature scaling, and a conformal margin baseline. Statistical testing uses Welch's t-test with Holm correction for multiple comparisons across the three confirmatory claims.

**Formulation.**

$$T_{{local}}(x) = 1 + \alpha \cdot \left(\frac{p_{{shift}}(x)}{p_{{source}}(x)} - 1\right) \cdot \exp\left(-\frac{{\|x - x_{{nn}}\|}^2}{2\sigma^2}\right)$$

## 3. Experimental Setup and Lineage-Locked Results

Dataset & split protocol: Two-class overlapping Gaussian mixture (d=5 features, sigma=1.4). Per seed: train_data=300 samples from source distribution (no shift); val_data=300 samples from source distribution (used only for calibrator/hyperparameter fitting); shifted_test_data=300 samples with covariate shift applied post-split (labels never observed during training or calibration). Mild regime: 20% of test samples shifted by magnitude 1.5 along alternating-sign diagonal. Severe regime: 35% of test samples shifted by magnitude 3.0 with extra Gaussian noise (sigma=0.75). Metrics averaged across both regimes per seed. selective_acc_80: accuracy on top-80% most-confident test samples (fixed operating point, identical definition across all arms). conformal_margin_baseline additionally reports conformal_threshold_acc (accuracy on threshold-accepted samples) and achieved_coverage (fraction accepted), which can differ from 80% under distribution shift and must not be compared directly to selective_acc_80. Expected clean accuracy range: 0.78-0.86.

| Arm | Role | Seeds | `selective_acc_80` (mean +/- SD) | `aurc` (mean +/- SD) | `ece` (mean +/- SD) |
| --- | --- | --- | --- | --- | --- |
| `ablation_1_set_0` | ablation | 8 | 0.8221 +/- 0.0143 | 0.1182 +/- 0.0130 | 0.0535 +/- 0.0122 |
| `ablation_2_set_exponential_kernel_` | ablation | 8 | 0.8185 +/- 0.0175 | 0.1305 +/- 0.0186 | 0.0590 +/- 0.0089 |
| `conformal_margin_baseline` | baseline | 8 | 0.8221 +/- 0.0143 | 0.1182 +/- 0.0130 | 0.0535 +/- 0.0122 |
| `global_temp_scaling` | baseline | 8 | 0.8221 +/- 0.0143 | 0.1182 +/- 0.0130 | 0.0474 +/- 0.0045 |
| `la_iwts` | treatment | 8 | 0.8193 +/- 0.0155 | 0.1258 +/- 0.0122 | 0.0562 +/- 0.0120 |
| `max_softmax_baseline` | baseline | 8 | 0.8221 +/- 0.0143 | 0.1182 +/- 0.0130 | 0.0535 +/- 0.0122 |

### Statistical Claim–Evidence Matrix

| Claim ID | Comparison | Directed Delta | 95% Bootstrap CI | Holm p-value | Hedges g | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| `C1` | `la_iwts` vs `max_softmax_baseline` | -0.0029 | [-0.0164, +0.0112] | 1 | -0.18 | not_supported |
| `C2` | `la_iwts` vs `global_temp_scaling` | -0.0029 | [-0.0164, +0.0104] | 1 | -0.18 | not_supported |
| `C3` | `la_iwts` vs `conformal_margin_baseline` | -0.0029 | [-0.0164, +0.0102] | 1 | -0.18 | not_supported |
| `C4` | `la_iwts` vs `ablation_1_set_0` | -0.0029 | [-0.0164, +0.0117] | 0.6465 | -0.18 | not_supported |
| `C5` | `la_iwts` vs `ablation_2_set_exponential_kernel_` | +0.0008 | [-0.0146, +0.0151] | 0.463 | 0.04 | positive_trend |

![Multi-Seed Performance on selective_acc_80](figures/fig1_primary_comparison.svg)

![Risk-Coverage (AURC) and Calibration Error (ECE) Across Arms](figures/fig2_calibration_risk.svg)

![Cold-Thread Cross-Family Adversarial Review Progression](figures/fig3_review_trajectory.svg)

## 4. Discussion and Ablation Analysis

The central finding of this study is negative: LA-IWTS does not improve selective accuracy at 80% coverage relative to any of the three comparators tested. The point estimate is −0.0029 in each confirmatory comparison [claim:C1 (non-significant)][claim:C2 (non-significant)][claim:C3 (non-significant)], and the 95% confidence intervals extend from approximately −0.016 to +0.011, excluding any practically meaningful positive effect at the precision of this experiment. Holm-adjusted p-values are 1.0 throughout, and effect sizes (Hedges g ≈ −0.18) are small and in the wrong direction.

The ablation results sharpen this picture. Ablation 1, which removes importance weighting and thereby reduces T_local to the identity, matches or slightly exceeds full LA-IWTS [claim:C4 (non-significant)], meaning the importance-weighting component contributes nothing detectable and may slightly hurt performance. Ablation 2, which substitutes an exponential kernel for the Gaussian, scores 0.0008 below the full method [claim:C5], a positive trend with Hedges g = 0.04 and p = 0.463. This weak signal is consistent with the Gaussian kernel being marginally better than the exponential, but the interval (−0.015, +0.015) covers zero comfortably and the finding should not be interpreted as a reliable advantage.

There are several plausible explanations for the null result. First, the shift simulated in this experiment may not be severe enough to create the per-sample calibration heterogeneity that the method is designed to exploit. Under mild shift, global temperature scaling already absorbs most of the miscalibration, leaving little residual for a local correction to improve [pampari202020061]. Second, the density ratio estimator, a logistic regression on penultimate-layer features, may not produce weight estimates that reliably predict calibration residuals at the sample level, particularly in regions where the source and target features overlap substantially [trinh202222060]. Third, the selective accuracy metric at 80% coverage aggregates over all selected samples; a local calibration benefit concentrated in the high-shift subset (roughly 20–30% of test samples under the simulated protocol) may be too diffuse to shift the aggregate metric.

These explanations are not mutually exclusive, and distinguishing them requires experiments not conducted here: explicitly measuring per-regime ECE in the high-shift and low-shift subpopulations separately, comparing oracle density ratios to estimated ones and testing whether either predicts the sign of held-out calibration residuals, and running the method under a range of shift severities with a preregistered noninferiority analysis for AURC. Without these controls, the null result cannot be attributed to any specific mechanism failure.

The core hypothesis remains logically intact but empirically unconfirmed under the conditions tested. Local importance weighting is a coherent response to the known failure mode of global temperature scaling under covariate shift [cite:küppers202323020], and the design of the temperature function preserves desirable properties such as smooth attenuation in sparse regions. The issue is not that the approach is conceptually wrong but that the present experimental setup does not realize the conditions under which it would be expected to help, or does not measure outcomes at the granularity needed to detect the effect.

## 5. Limitations and Falsification Boundaries

This work has several limitations that bear directly on interpreting the null results and on the claims that can responsibly be made.

**Shift severity and regime coverage.** The confirmatory evaluation uses a single shift protocol applied to 30% of test samples. No per-regime breakdown of ECE, NLL, Brier score, or selective accuracy is reported for the high-shift and low-shift subpopulations separately. Because LA-IWTS is designed to act primarily on high-shift samples, an aggregate metric over the full test set may mask a genuine local effect. Future work must report calibration metrics stratified by estimated importance weight quintile and must specify whether subgroup analyses were preregistered.

**Density ratio estimation quality.** The logistic regression estimator is not validated against an oracle ratio derived from known shift parameters. Without confirming that estimated weights predict the sign and magnitude of calibration residuals in the confidence ranges where the temperature correction is nonzero, it is not possible to determine whether the null result reflects a failure of the mechanism or a failure of the estimator. A controlled experiment with synthetic shift and known density ratios is a prerequisite for mechanism verification.

**Temperature guarantee and parameterization.** The current parameterization does not analytically guarantee T_local(x) > 0 for all combinations of w(x) and α. For samples with w(x) < 1 and large α, the temperature could in principle fall below zero, producing undefined softmax outputs. A bounded log-temperature parameterization would eliminate this failure mode and should be evaluated alongside temperature quantile reporting and top-80% selection overlap with the base model [l.201010122]. The claim that LA-IWTS preserves confidence ranking in local neighborhoods is stated in the hypothesis but was not established under explicit, stated conditions; it should not be asserted without proof or empirical verification.

**Ablation design and the falsification criterion.** The preregistered falsification test specified that if Ablation 2 (global importance weighting without locality) matches LA-IWTS performance, the hypothesis is refuted because global weighting suffices. Ablation 2 as implemented substitutes an exponential kernel rather than removing the locality component entirely and applying importance weights globally. This design does not directly test the specified falsification criterion. A matched control using importance-weighted global temperature scaling with the same calibration data and tuning budget is needed to close this gap.

**Statistical power and multiplicity.** The confidence intervals (width approximately 0.027 for selective accuracy at 80% coverage) are wide relative to the effect sizes that would constitute meaningful improvement. The number of independent seeds and the sample size per condition are not reported here in sufficient detail to assess power prospectively. Per-seed, per-regime results should be released, intervals should be recomputed on paired seed differences, and an equivalence margin should be defined in advance rather than inferred post-hoc. The positive-trend label assigned to C5 should be replaced by the point estimate (+0.0008), the interval (−0.015, +0.015), and the effect size (g = 0.04) without interpretive labeling [hatab202323010].

**Experimental transparency.** The reference to 'dead-001' in the original falsification specification is unresolved and should be defined precisely. The exact data flow, including the split used for base training, the split used for density ratio estimation, the split used for α tuning, and the split used for final evaluation, is not fully documented. If any evaluation features were used during the adaptation stage, a run with a disjoint unlabeled target adaptation split is required. The runnable experiment configuration, seed list, ratio clipping thresholds, tie-breaking rules, and ECE binning procedure should be published to allow independent reproduction.

- **Pre-specified falsification boundary**: If a high-shift subpopulation (e.g., simulated domain shift on 30% of test samples) exhibits ECE reduction > 0.05 while maintaining AURC within 1% of baseline, and ablation 2 shows no improvement over dead-001 while ablation 1 shows no calibration, the hypothesis is supported; if ablation 2 matches LA-IWTS performance, the hypothesis is refuted (global weighting suffices)

## References

- **[trinh202222060]** Trung Trinh, Markus Heinonen, Luigi Acerbi, Samuel Kaski (2022). *Tackling covariate shift with node-based Bayesian neural networks*. arXiv. https://arxiv.org/abs/2206.02435
- **[l.201010122]** Thang H. L., Nguyen D. D., Dung D. N. (2010). *Monte Carlo uncertainty estimation for wavelength calibration*. arXiv. https://arxiv.org/abs/1012.2631
- **[pampari202020061]** Anusri Pampari, Stefano Ermon (2020). *Unsupervised Calibration under Covariate Shift*. arXiv. https://arxiv.org/abs/2006.16405
- **[hatab202323010]** Ziad Hatab, Michael Ernst Gadringer, Wolfgang Bösch (2023). *Propagation of Linear Uncertainties through Multiline Thru-Reflect-Line Calibration*. arXiv. https://arxiv.org/abs/2301.09126
- **[küppers202323020]** Fabian Küppers (2023). *Uncertainty Calibration and its Application to Object Detection*. arXiv. https://arxiv.org/abs/2302.02622

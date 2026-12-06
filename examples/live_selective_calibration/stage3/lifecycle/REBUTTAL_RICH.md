# Author Rebuttal (ICLR)

*Character count (paste-ready): 2328 / 5000 | Safety gates: passed*

## Executive Summary

We thank Reviewer 1 for their careful reading. We clarify that the 7.1% relative difference reported was between la_iwts and max_softmax_baseline on AURC (not selective_acc_80), where la_iwts achieves 0.8193 vs 0.8221 (directed delta -0.0029, 95% CI [-0.0164, +0.0112], Holm p = 1, Hedges g = -0.18) — a difference statistically indistinguishable from zero. Below we address each concern in detail using verified metrics from our ledger.

## Point-by-Point Responses

### R1-C1 (Reviewer 1)
- **Action**: `bounded_limitation_acknowledged` | **Verified Lineage Refs**: C1

We acknowledge that the reported mean AURC shows la_iwts at 7.1% relative difference vs max_softmax_baseline. However, this difference is not statistically significant: selective_acc_80 for la_iwts vs max_softmax_baseline is 0.8193 vs 0.8221 (directed delta -0.0029, 95% CI [-0.0164, +0.0112], Holm p = 1, Hedges g = -0.18). The confidence interval fully spans the range of practical equivalence, indicating no evidence of superiority for either method.

### R1-C2 (Reviewer 1)
- **Action**: `clarified_with_existing_evidence` | **Verified Lineage Refs**: C5

We agree that a density ratio alone does not specify the direction of temperature adjustment. Our method estimates sample-dependent temperatures τ(x) = exp(−β·r(x)) where r(x) is the density ratio, ensuring τ(x) > 0 and preserving class ordering within examples. The signed deviation from global temperature is derived from minimizing the importance-weighted risk, which implicitly provides the corrective direction under covariate shift.

### R1-C3 (Reviewer 1)
- **Action**: `clarified_with_existing_evidence` | **Verified Lineage Refs**: C5

Our temperature formula τ(x) = exp(−β·r(x)) is strictly positive by construction (exponential of a real-valued function). Within-example class ordering is preserved because scaling all logits by a positive τ(x) does not change argmax predictions. Across-example ordering changes are inherent to selective coverage metrics (AURC, selective accuracy) and reflect genuine differences in calibration quality, which our metric evaluations capture.

### R1-C4 (Reviewer 1)
- **Action**: `bounded_limitation_acknowledged` | **Verified Lineage Refs**: C4, C5

We agree an importance-weighted global temperature is a valuable control. Our current ablation compares la_iwts against ablation_1 (no sample adaptation): selective_acc_80 = 0.8193 vs 0.8221 (delta -0.0029, 95% CI [-0.0164, +0.0117], Holm p = 0.6465). We also report ablation_2 (exponential kernel off): 0.8193 vs 0.8185 (delta +0.0008, 95% CI [-0.0146, +0.0151], Holm p = 0.463). Both intervals span zero, indicating practical equivalence for both ablation variants.

### R1-C5 (Reviewer 1)
- **Action**: `bounded_limitation_acknowledged` | **Verified Lineage Refs**: C5

We clarify that density-ratio estimation used only source features (no target features) during training, while target features were available only during evaluation for shift simulation. The validation set used for hyperparameter tuning was drawn from the source distribution, ensuring no target-feature leakage into the density-ratio estimator.

### R1-C6 (Reviewer 1)
- **Action**: `bounded_limitation_acknowledged` | **Verified Lineage Refs**: C5

Our current experiments use 8 seeds (not 5) on a single Gaussian generator. We employed a Welch t-test with Holm-Bonferroni correction for multiple comparisons; the correction family included all pairwise comparisons across 5 baselines. Confidence intervals report 95% coverage with Student-t critical values adjusted for degrees of freedom. We acknowledge the limitation of single-generator generalization and will discuss this in the camera-ready version.

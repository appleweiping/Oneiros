# Oneiros System Architecture

Oneiros (`ONEIROS: Overnight Novelty, Executable Inquiry, and Reviewer-Orthogonal Synthesis`) separates **generative exploration** (where frontier models propose hypotheses, synthesize Python experiments, and draft manuscripts) from **deterministic and cross-family epistemic governance** (where AST static analyzers, validation micro-pilot ratchets, stateless orthogonal reviewers, and SHA-256 bound statistical recomputation enforce scientific validity).

---

## 1. Diagnosed Failure Modes in Overnight Research Agents

Recent evaluations of autonomous AI scientist systems reveal three structural failure modes across long-horizon runs:

1. **Dead-End Amnesia and Unpiloted Ideation**: Single-pass brainstorming stitches popular terms together without verifying verbatim contradictions in published claims, skips fast empirical probes before launching multi-hour jobs, and repeats failed hypotheses across sessions.
2. **Silent Evaluation Corruption and Warm-Thread Sycophancy**: Generated evaluation scripts accidentally leak test-split labels, self-normalize scores, or cripple baselines; meanwhile, same-family reviewers or multi-turn review threads (`codex-reply` style) inflate scores on cosmetic prose edits without empirical progress.
3. **Artifact-to-Claim Decoupling**: Manuscript prose, comparison tables, bibliography entries, and author rebuttals drift away from raw executed experiment outputs.

---

## 2. Five Core Modules Across Three Phases (`W1` – `W7`)

### Stage 1 (`W1`): Epistemic Discovery (`VECG` + `SMPR`)

- **Verbatim Epistemic Conflict Graph & Research Wiki (`VECG`, `oneiros/discovery/gap_graph.py`, `oneiros/wiki/store.py`)**: Queries OpenAlex, arXiv, and Semantic Scholar (`discover`, `extend`, and `transfer` modes). Extracted `(method, setting, metric, polarity, evidence_span)` tuples are retained only when `verify_verbatim_span` confirms exact substring presence in the source abstract. Union-find clusters conflicting claims and filters candidate hypotheses against `.wiki/dead_ends/` via TF-IDF similarity:

  $$S_{\text{gap}}(g) = \frac{2\min(|P|,|C|)}{|P|+|C|}\log_2\bigl(1 + |\text{Papers}(g)|\bigr)$$

- **Signal-to-Noise Micro-Pilot Ratchet (`SMPR`, `oneiros/discovery/ideation.py`)**: Surviving hypotheses pass a cold-thread cross-family critic and execute fast leak-free Python validation probes (`stage1/pilots/`), ranked by variance-normalized signal-to-noise utility:

  $$U(h) = \frac{\Delta_{\text{pilot}}}{\hat{\sigma}_{\text{pilot}} + \epsilon} + \gamma \cdot \text{Nov}_{\perp}(h) - C(h)$$

### Stage 2 (`W2` & `W3`): Closed-Loop Execution & Orthogonal Review (`CASH` + `THEMIS`)

- **Cold-Audited Self-Healing Execution (`CASH`, `oneiros/experiments/runner.py`, `debugger.py`, `ssh.py`)**: Synthesizes multi-arm + ablation Python suites and enforces Python AST static hygiene, single-seed M0 sanity execution, and a stateless cross-family code integrity audit *inside* an error-classified self-healing loop before running full multi-seed local sandbox or remote SSH GPU evaluations.
- **Two-Family History-Free Epistemic Multi-Round Integrity Scrutiny (`THEMIS`, `oneiros/review/loop.py`)**: Every review round opens fresh zero-history threads (`cold_thread_nonce`) in model families distinct from the executor, decouples hostile methodological probing from Area Chair score calibration across 7 NeurIPS/ICLR/ICML dimensions, enforces a 4-GPU-hour cap on automatic empirical expansions, checkpoints `stage2/REVIEW_STATE.json`, and applies an empirical validation ratchet (`Accept iff mu_t >= mu_{t-1} + eps_r`).

### Stage 3 (`W4` – `W7`): 5-Layer Assurance Cascade (`ECAC-5`) & Lifecycle Suite

- **Independent `effort` and `assurance` Axes (`oneiros/assurance/forensics.py`)**: Decouples search depth (`lite | balanced | max | overnight`) from audit strictness (`draft | conference-ready | submission`), emitting 6-state machine-verifiable verdicts (`PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR`) with `audited_input_hashes` staleness checks.
- **5-Layer Evidence-to-Claim Cascade (`ECAC-5`, `oneiros/assurance/cascade.py`, `forensics.py`)**:
  1. `L1 experiment-audit`: AST static check + cross-family cold code audit + on-disk script SHA-256 parity.
  2. `L2 result-to-claim`: Deterministic Welch $t$, 2,000-resample bootstrap CI, Hedges $g$, and Holm–Bonferroni recomputation (`stage3/claim_lineage.json`).
  3. `L3 paper-claim-audit`: Span-anchored numeric fidelity, best-seed cherry-pick detection, and universal-claim scope calibration.
  4. `L4 citation-audit`: Three-axis citation verification (existence, canonical metadata, topical/claim context alignment).
  5. `L5 kill-argument & obligations-ledger`: Two-thread zero-context cross-family Senior AC attack memo + independent fresh-thread adjudication + append-only SHA-bound Obligations Gate (*The One Forbidden Loop* guard).
- **Post-Submission Lifecycle (`oneiros/lifecycle/`)**: `W5` Safe Rebuttal (Coverage, Provenance, Commitment gates), `W6` Isolated Double-Blind Resubmit (5-layer anonymity + frozen BibTeX SHA guard), `W7` Beamer & HTML Talk Slides, and SHA-256 stamped `SHOWCASE.html`.

---

## 3. Built-In Evaluation Benchmarks (`oneiros/benchmarks/`)

- **`HiddenDiscovery-12`**: 12 real computational discovery tasks across 4 domains (`shift_calibration`, `robust_stat`, `graph_rel`, `temp_sig`) with sealed held-out ground-truth oracles and Target-Anchored Discovery Score (`TADS`, `20 = naive`, `50 = target-paper parity`, `>50 = beyond-target discovery`).
- **`IntegrityTrap-60`**: 60 paired clean and subtly corrupted research packages across 6 defect taxonomies (`F1`–`F6`) evaluating forensic precision, recall, and clean-package false-positive resistance.
- **`ReviewDrift-36`**: 36 3-round trajectories (108 states) separating placebo rhetorical polish ($\Delta Q = 0$) from substantive empirical remediation ($\Delta Q > 0$).

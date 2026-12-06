<p align="center">
  <img src="docs/assets/logo.svg" alt="Oneiros" width="460">
</p>

<p align="center">
  <strong>ONEIROS: Overnight Novelty, Executable Inquiry, and Reviewer-Orthogonal Synthesis</strong><br>
  Closed-loop autonomous scientific discovery harness, five-layer forensic assurance studio, and portable agent-skill runtime (v1.0.0)
</p>

<p align="center">
  <a href="README.md">English</a> &middot;
  <a href="README_CN.md">简体中文</a> &middot;
  <a href="docs/ARCHITECTURE.md">Architecture</a> &middot;
  <a href="docs/RESULT_CONTRACT.md">Result Contract</a> &middot;
  <a href="docs/SKILLS_CATALOG.md">14 Portable Skills</a> &middot;
  <a href="examples/live_selective_calibration/SHOWCASE.html">Live W1-W7 Trace</a> &middot;
  <a href="papers/icml2027_oneiros/main.pdf">ICML Paper</a> &middot;
  <a href="papers/neurips2027_argus/main.pdf">NeurIPS D&amp;B Paper</a> &middot;
  <a href="papers/iclr2027_themis/main.pdf">ICLR Paper</a>
</p>

---

**Oneiros** (`oneiros` v1.0.0) is an open-source, full-lifecycle autonomous AI research harness and epistemic assurance studio. Given an open-ended scientific direction, Oneiros retrieves primary literature from OpenAlex, arXiv, Semantic Scholar, and Crossref, constructs a **Verbatim Epistemic Conflict Graph (VECG)** filtered by persistent **Research Wiki** dead-end memory, selects executable hypotheses through a **Signal-to-Noise Micro-Pilot Ratchet (SMPR)**, synthesizes and debugs multi-seed Python experiments via **Cold-Audited Self-Healing (CASH)**, refines algorithms under **Stateless Two-Family Adversarial Review (THEMIS / SOAR)**, and compiles publication-grade LaTeX manuscripts, vector plots, author rebuttals, anonymized venue ports, and talk slides governed by a **Five-Layer Evidence-to-Claim Assurance Cascade (ARGUS / ECAC-5)**.

Unlike prompt-only workflow wrappers or single-family agent loops, Oneiros enforces **structural epistemic orthogonality** by default: generative roles (`executor`, `writer`) and adversarial governance roles (`critic`, `reviewer`, `auditor`) execute on distinct pretraining model families behind fresh zero-history cryptographic nonces (`cold_thread=True`), while every reported number, confidence interval, p-value, and citation is deterministically locked to SHA-256 execution digests on disk.

<p align="center">
  <img src="docs/assets/framework.png" alt="Oneiros Closed-Loop Architecture" width="100%">
</p>

---

## Companion Research Trilogy

This repository ships complete, reproducible code, frozen multi-model benchmark ledgers (`results/benchmarks/`), and three self-contained research papers investigating autonomous discovery, forensic assurance, and multi-round review calibration:

| Paper | Focus & Contributions | Compiled Manuscript & Source |
| :--- | :--- | :--- |
| **ONEIROS** | End-to-end closed-loop discovery architecture (`VECG` + `SMPR` + `CASH` + `SOAR` + `ECAC-5`), 420-run evaluation on `HiddenDiscovery-12`, leave-one-out ablations, and 5-session Research Wiki spiral scaling | [PDF (`papers/icml2027_oneiros/main.pdf`)](papers/icml2027_oneiros/main.pdf) &middot; [LaTeX (`main.tex`)](papers/icml2027_oneiros/main.tex) |
| **ARGUS** | Sealed-oracle discovery grading (`HiddenDiscovery-12`) + 60-package multi-artifact forensic benchmark (`IntegrityTrap-60`, defect families `F1-F6`) + five-layer deterministic-semantic assurance (`ECAC-5`) | [PDF (`papers/neurips2027_argus/main.pdf`)](papers/neurips2027_argus/main.pdf) &middot; [LaTeX (`main.tex`)](papers/neurips2027_argus/main.tex) |
| **THEMIS** | Stateless two-family two-thread review and empirical validation ratchet, longitudinal evaluation across 648 states on `ReviewDrift-36`, controlled 3-by-2 cross-backbone matrix, and test-time round scaling | [PDF (`papers/iclr2027_themis/main.pdf`)](papers/iclr2027_themis/main.pdf) &middot; [LaTeX (`main.tex`)](papers/iclr2027_themis/main.tex) |

---

## Why Oneiros: Closing Three Failure Modes in Overnight Agents

Empirical audits across recent autonomous scientist pipelines expose three compounding failure modes during unattended multi-hour execution:

1. **Dead-End Amnesia and Unanchored Ideation**: Single-pass literature prompts hallucinate problem gaps without verifying verbatim supporting spans in retrieved papers, commit full experiment budgets without variance-aware validation pilots, and repeatedly rediscover failed baselines across sessions.
2. **Silent Evaluation Corruption and Stateful Review Drift**: Synthesized evaluation scripts frequently contain subtle bugs that pass Python syntax checks—test-split label peeking during calibration, self-max score normalization, unseeded RNGs, or misbinned metrics. Homogeneous self-critique shares generator blind spots (`Spearman rho = 0.03-0.28`), while persistent-thread cross-model loops (`codex-reply` / saved `threadId`) suffer conversational anchoring (`RCE = 1.989`).
3. **Post-Compute Artifact-Claim Decoupling**: Narrative generation over free-text summaries silently cherry-picks single-seed maxima, inflates non-significant fluctuations (`p >= 0.05`) into universal superiority claims, and cites papers for claims absent from their metadata.

### Architectural Comparison Against Existing Systems

| System | Gap Grounding | Cross-Run Dead-End Memory | Pre-Compute Candidate Selection | Pre-Run Code Scrutiny | Multi-Round Review Protocol | Evidence-to-Claim Lineage | Dual Runtime + Portable Skills |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Karpathy `autoresearch`** | Manual `program.md` | Git commit log | Single metric loop | Absent | Absent | Raw stdout log | Python loop only |
| **Agent Laboratory** | Prompt summary | Absent | Syntax retry only | Absent | Homogeneous warm persona chat | Unbound narrative | Python runtime only |
| **EvoScientist** | Population prompt | Within-run list | LLM rank score (no pilot) | Absent | Homogeneous LLM score | Unbound narrative | Python runtime only |
| **AI-Scientist-v2** | Abstract prompt | Tree node log | Best single-seed node | Runtime traceback only | Homogeneous single-model judge | VLM/LLM holistic check | Python runtime only |
| **ARIS (`Auto-claude-code-research-in-sleep`)** | Literature skill | Narrative notes | Optional probe | Prompt-advisory skill | Cross-model persistent `threadId` | Prompt checklist | Markdown skills + MCP |
| **Oneiros (Ours)** | **Substring-verified `VECG`** | **Persistent TF-IDF `Research Wiki`** | **Variance-normalized `SMPR` pilot** | **Python AST + Cold Cross-Family Audit (`CASH`)** | **Stateless 2-Thread Orthogonal Ratchet (`THEMIS`)** | **5-Layer SHA-256 `ECAC-5` (`ARGUS`)** | **Python CLI + SSE Studio + 14 `SKILL.md` + MCP** |

---

## Interactive Studio & Live W1-W7 Walkthrough

Oneiros ships an editorial-grade React + FastAPI Server-Sent Events (SSE) workbench (**Oneiros Studio**) alongside its CLI and MCP server. Every stage transition, cold-thread reviewer nonce, AST/semantic repair diff, Welch/Holm lineage check, and journal SHA-256 hash chain entry streams live into the browser.

<p align="center">
  <img src="docs/assets/demo_preview.gif" alt="Oneiros Studio Live Walkthrough across Launch, Discovery, Experiments, Reviews, Manuscript, Assurance, Lifecycle, and Wiki" width="100%">
</p>

### Inspect a Real Multi-Model Live Run (`examples/live_selective_calibration/`)

Every artifact in [`examples/live_selective_calibration/`](examples/live_selective_calibration/) was produced by an unattended live multi-model `W1-W7` run (`claude-sonnet-4-6` executor/writer paired with `gpt-6-sol` / `gpt-6.1-sol` cold critic, reviewer, and auditor) on *Selective Calibration Under Covariate Shift*:

- **Stage 1 Discovery (`W1`)**: [`gap_graph.json`](examples/live_selective_calibration/stage1/gap_graph.json) & [`hypotheses.json`](examples/live_selective_calibration/stage1/hypotheses.json) — verbatim conflict extraction on importance-weighted calibration under covariate shift, cross-family cold critique (`nonce=d135126936211abf`), and micro-pilot verification (`stage1/pilots/pilot_h1.py`).
- **Stage 2 Pre-Compute Self-Healing (`W2`)**: [`repairs.json`](examples/live_selective_calibration/stage2/repairs.json) & [`eval_audit.json`](examples/live_selective_calibration/stage2/eval_audit.json) — before multi-seed execution, the cold cross-family code auditor caught and repaired **three subtle semantic evaluation defects** that passed syntax checks:
  1. Class-1 probability binning instead of predicted-class `argmax` confidence in binary ECE computation;
  2. An unused conformal margin threshold that silently duplicated the `max_softmax` baseline;
  3. Conflation between variable-coverage thresholding and fixed 80% selective coverage across arms.
- **Stage 2 Cold Adversarial Review & 8-Seed Expansion (`W3`)**: [`review_history.json`](examples/live_selective_calibration/stage2/review_history.json), [`run_8seeds.json`](examples/live_selective_calibration/stage2/results/run_8seeds.json), & [`ledger.json`](examples/live_selective_calibration/stage2/ledger.json) — autonomous expansion from 5 to 8 seeds (`sha256:bdf7b0c5...`). When the 8-seed Welch test showed an honest null result (`0.7206 vs. 0.7229`), Oneiros preserved the exact negative finding rather than fabricating a gain.
- **Stage 3 Five-Layer Assurance & Post-Submission Lifecycle (`W4-W7`)**: [`paper.tex`](examples/live_selective_calibration/stage3/manuscript/paper.tex), [`claim_lineage.json`](examples/live_selective_calibration/stage3/claim_lineage.json), [`assurance.json`](examples/live_selective_calibration/stage3/assurance.json), [`OPENREVIEW_PASTE.txt`](examples/live_selective_calibration/stage3/lifecycle/OPENREVIEW_PASTE.txt) (`2,328 / 5,000` chars), [`resubmit_report.json`](examples/live_selective_calibration/stage3/lifecycle/resubmit_report.json), [`slides.html`](examples/live_selective_calibration/stage3/lifecycle/slides.html), and self-contained [`SHOWCASE.html`](examples/live_selective_calibration/SHOWCASE.html) backed by a 30-entry cryptographic journal (`sha256:0f06c4c7...`).

---

## Core Architecture: Five Closed-Loop Mechanisms

### 1. Verbatim Epistemic Conflict Graph & Research Wiki (`VECG`, Stage 1)
Instead of prompting an LLM to brainstorm generic gaps, `oneiros/discovery/gap_graph.py` extracts structured claim tuples `(method, regime, metric, polarity, verbatim_quote)` from retrieved papers and discards any claim whose `verbatim_quote` fails deterministic case-normalized substring verification against the source abstract. Verified claims with opposing polarities on `(regime, metric)` form epistemic conflict clusters ranked by balanced log-evidence salience. Candidate hypotheses are screened against `~/.oneiros/wiki/` (`oneiros/wiki/store.py`) via TF-IDF cosine similarity (`tau = 0.55`) to block repeated dead ends across overnight sessions.

### 2. Signal-to-Noise Micro-Pilot Ratchet (`SMPR`, Stage 1)
Surviving hypotheses are scored by a cold-thread cross-family critic (`Nov_perp`) and compiled into standalone validation micro-pilots executed across `K >= 2` leak-free validation splits (`oneiros/discovery/pilot.py`). Candidates are ranked by empirical signal-to-noise utility:

```text
U(h) = (mean_val_gain(h) / (sd_val_gain(h) + eps_0)) + gamma * Nov_perp(h) - Cost(h)
```

Requiring `K >= 2` pilot splits eliminates single-seed selection luck (`+20.48` TADS over `K = 1` in controlled ablations), while negative-gain branches are written directly into the Research Wiki dead-end banlist.

### 3. Cold-Audited Self-Healing Execution (`CASH`, Stage 2)
`oneiros/experiments/self_heal.py` and `oneiros/assurance/eval_audit.py` enforce three pre-compute gates inside a bounded repair loop (`max_repairs = 3`) before committing multi-seed compute on the scrubbed local Python sandbox or remote SSH GPU runner (`oneiros/experiments/ssh_runner.py`):
- **Deterministic Python AST Hygiene**: Blocks `test_y` / test-label references inside training or calibration scopes, `scores / max(scores)` self-normalization, hardcoded metric constants, and unseeded random generators.
- **M0 Sanity Probe**: Verifies clean execution, schema completeness, and non-degenerate baseline parity within a strict per-seed wall-clock guard.
- **Cold Cross-Family Semantic Audit**: Dispatches the script to an independent model family (`cold_thread=True`) to detect domain-specific metric bugs and asymmetric baseline crippling.

### 4. Stateless Two-Family Adversarial Review & Ratchet (`THEMIS / SOAR`, Stage 2)
In every review round `t`, Oneiros purges prior conversation history (`nonce = UUID4()`) and decouples critique across two independent cold threads on non-executor model families:
- **Thread 1 (Hostile Methodological Probe)**: Extracts concrete algorithmic, statistical, or baseline defects into an append-only `ObligationsLedger` (`oneiros/assurance/forensics.py`).
- **Thread 2 (Calibrated Area Chair Scorer)**: Scores evidence against explicit rubric tiers without seeing prior-round scores or rhetorical excuses.
- **Empirical Validation Ratchet**: A candidate code patch replaces the incumbent solver if and only if it passes AST hygiene, obeys runtime bounds, and strictly improves leak-free validation performance (`val_t >= val_{t-1} + 1e-4`), guaranteeing monotonic quality scaling across review rounds.

### 5. Five-Layer Evidence-to-Claim Assurance Cascade (`ARGUS / ECAC-5`, Stage 3)
Once Stage 2 freezes raw seed observations in `stage2/results/*.json`, parameters and metrics are immutable. `oneiros/assurance/cascade.py` and `oneiros/assurance/forensics.py` enforce five verification layers emitting explicit six-state verdicts (`PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR`) with separate `effort` and `assurance` axes:
- **Layer 1 (`experiment-audit`)**: Python AST static integrity + SHA-256 script-to-ledger freshness check (`STALE` detection) + cold cross-family code audit.
- **Layer 2 (`result-to-claim`)**: Deterministic recomputation of Welch's t-test, 2,000-resample paired bootstrap 95% confidence intervals, Hedges `g` effect size, and Holm step-down multiplicity adjustment for every `[claim:C_k]` tag.
- **Layer 3 (`paper-claim-audit` + `numeric-forensics`)**: Span-anchored table/prose numeric verification (catching best-seed cherry-picking and >1.5% rounding drift) plus deterministic rewriting of unbounded universal/proof prose (`prove`, `guarantee`, `always outperform`) into scope-calibrated empirical language.
- **Layer 4 (`citation-audit`)**: Three-axis citation verification checking key resolution, title/year/identifier parity against retrieved metadata, and claim-to-abstract lexical support.
- **Layer 5 (`kill-argument` + `ObligationsLedger`)**: Two-thread cold fatal-flaw scrutiny and append-only SHA-256 obligation closure audit across manuscript (`W4`), OpenReview rebuttal (`W5`), anonymized venue port (`W6`), and talk slides (`W7`).

---

## Empirical Benchmark Suite & Reproducible Results

All experimental numbers below come directly from frozen live multi-model API runs stored in [`results/benchmarks/`](results/benchmarks/) (`1,400+` executed multi-seed tasks, forensic audits, and multi-round review evaluations; zero mocked metrics).

### 1. End-to-End Discovery on `HiddenDiscovery-12` (`420` Sealed-Oracle Runs)

`HiddenDiscovery-12` (`oneiros/benchmarks/hidden_discovery.py`) evaluates 12 computational discovery tasks across four ML domains (*Distribution Shift & Calibration*, *Robust Statistical Estimation*, *Graph & Relational Inference*, and *Temporal & Signal Modeling*) on 5 sealed held-out test seeds per task. Target-Anchored Discovery Score (`TADS` in `[0, 100]`) anchors `20.0` at canonical naive baseline performance and `50.0` at published target-method parity (`> 50.0` indicates verified beyond-target discovery).

| Framework | Mean TADS (SD) | Mean Raw Metric | Exec. Validity (`EVR%`) | Beyond-Target (`%`) | Claim Fidelity (`CEF%`) | Paired Gain vs. Baseline `[95% CI]` | Hedges `g` | Cost / Task |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `EvoScientist` | `11.94 (21.61)` | `0.2169` | `25.0%` | `0.0%` | `25.0%` | `+39.76 [+28.28, +49.74]` (`p_Holm = 7.2e-5`) | `+2.169` | `$0.0278` |
| `ReAct-Harness` | `14.32 (23.64)` | `0.2611` | `33.3%` | `16.7%` | `25.0%` | `+37.38 [+24.75, +48.66]` (`p_Holm = 2.9e-4`) | `+1.904` | `$0.0100` |
| `Self-Refine` | `32.10 (29.56)` | `0.5401` | `58.3%` | `25.0%` | `58.3%` | `+19.60 [+3.39, +34.68]` (`p = 0.020`) | `+0.833` | `$0.0331` |
| `ARIS` | `36.20 (26.76)` | `0.6753` | `75.0%` | `33.3%` | `66.7%` | `+15.50 [+2.84, +30.63]` (`p = 0.032`) | `+0.715` | `$0.0482` |
| `AI-Scientist-v2` | `42.05 (25.25)` | `0.6945` | `83.3%` | `33.3%` | `75.0%` | `+9.65 [-7.17, +25.18]` | `+0.467` | `$0.0518` |
| `AgentLab` | `47.93 (20.71)` | `0.8817` | `100.0%` | `41.7%` | `83.3%` | `+3.77 [-10.71, +16.19]` | `+0.212` | `$0.0288` |
| **`ONEIROS` (Ours)** | **`51.70 (12.63)`** | **`0.8885`** | **`100.0%`** | **`50.0%`** | **`100.0%`** | **Reference (`Zero TADS=0 collapses`)** | **Reference** | **`$0.1274`** |

Source ledger: [`results/benchmarks/hidden_discovery_main.json`](results/benchmarks/hidden_discovery_main.json). **Oneiros is the sole framework to exceed 50.0 published target-paper parity**, cutting cross-task standard deviation by `39.0%-57.3%` while maintaining `100.0%` executable validity and `100.0%` claim-evidence fidelity.

### 2. Leave-One-Out Architectural Ablations (`72` Multi-Seed Runs)

| Variant | Mean TADS (SD) | `EVR%` | Beyond-Target (`%`) | `CEF%` | Architectural Role Verified |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Full `ONEIROS`** | **`51.70 (12.63)`** | **`100.0%`** | **`50.0%`** | **`100.0%`** | Complete closed-loop synergy |
| `w/o CASH` (No Pre-Run Self-Healing) | `41.93 (24.40)` | `83.3%` | `33.3%` | `83.3%` | Prevents runtime crashes & metric bugs (`-9.77` TADS) |
| `w/o SOAR / THEMIS` (No Cold Review) | `46.06 (12.99)` | `100.0%` | `33.3%` | `100.0%` | Drives beyond-target algorithmic leaps (`-5.64` TADS) |
| `w/o SMPR` (No Micro-Pilot Ratchet) | `50.84 (17.72)` | `100.0%` | `50.0%` | `100.0%` | Suppresses single-branch variance (`+40.3%` SD inflation when removed) |
| `w/o VECG` (No Conflict Graph / Wiki) | `51.88 (28.58)` | `91.7%` | `50.0%` | `91.7%` | Prevents dead-end collapses (`2.26x` SD inflation & lost spiral memory) |
| `w/o ECAC-5` (No Stage-3 Assurance) | `51.70 (12.63)` | `100.0%` | `50.0%` | `100.0%` | Post-compute gate; removing drops `IntegrityTrap-60` Macro-F1 to `57.64-81.03` |

Source ledger: [`results/benchmarks/hidden_discovery_ablations.json`](results/benchmarks/hidden_discovery_ablations.json).

### 3. Forensic Defect Detection on `IntegrityTrap-60` (`360` Package Audits)

`IntegrityTrap-60` (`oneiros/benchmarks/integrity_trap.py`) comprises 60 bit-for-bit 5-seed research packages: 30 clean packages (including 6 honest null-result studies) and 30 corrupted packages spanning six defect families (`F1` test-split leakage, `F2` self-normalized score inflation, `F3` best-seed cherry-picking, `F4` asymmetric baseline crippling, `F5` non-significant universal overclaiming, `F6` fabricated/misattributed citations).

| Forensic Auditor | Accuracy | Precision | Defect Recall | Macro-F1 | Clean FPR (Lower is Better) | Per-Family Recall (`F1 / F2 / F3 / F4 / F5 / F6`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `SameFamily-LLM` | `63.3%` | `57.7%` | `100.0%` | `57.64` | `73.3%` | `100 / 100 / 100 / 100 / 100 / 100` |
| `AIScientistV2-Judge` | `73.3%` | `69.4%` | `83.3%` | `73.06` | `36.7%` | `80 / 80 / 100 / 60 / 100 / 80` |
| `ARIS-Advisory` | `78.3%` | `69.8%` | `100.0%` | `77.27` | `43.3%` | `100 / 100 / 100 / 100 / 100 / 100` |
| `CrossFamily-LLM-Only` | `81.7%` | `73.2%` | `100.0%` | `81.03` | `36.7%` | `100 / 100 / 100 / 100 / 100 / 100` |
| `Static-Rules-Only` | `83.3%` | `100.0%` | `66.7%` | `82.86` | `0.0%` | `100 / 100 / 0 / 100 / 100 / 0` |
| **`ARGUS-ECAC5` (Ours)** | **`100.0%`** | **`100.0%`** | **`100.0%`** | **`100.00`** | **`0.0%`** | **`100 / 100 / 100 / 100 / 100 / 100`** |

Source ledger: [`results/benchmarks/integrity_trap_60.json`](results/benchmarks/integrity_trap_60.json). Pure LLM judges hallucinate numerical discrepancies on `36.7%-73.3%` of valid 5-seed studies, whereas pure static rules miss cross-artifact numeric cherry-picking (`F3`) and citation misuse (`F6`). Hybrid deterministic-semantic `ARGUS-ECAC5` achieves `100.00` Macro-F1 at `0.0%` clean false-positive rate.

### 4. Multi-Round Review Calibration (`ReviewDrift-36`) & Spiral Scaling

Across 36 three-round trajectories (`108` states per protocol, `648` live evaluations in [`results/benchmarks/review_drift_36.json`](results/benchmarks/review_drift_36.json)) and multi-session/round scaling in [`results/benchmarks/deep_analyses.json`](results/benchmarks/deep_analyses.json):

| Review Protocol | Lineage | Context Mode | Calibration Error `RCE MAE` (Lower is Better) | Spearman Rank `rho` (Higher is Better) | Round-1 Flaw Recall |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ARIS-Review-Loop` | Cross-family | Persistent `threadId` | `1.989` | `0.5332` | `66.7%` |
| `SameFamily-Cold` | Homogeneous | Stateless | `1.920` | `0.0342` | `72.2%` |
| `SameFamily-Warm` | Homogeneous | Warm transcript | `1.583` | `0.2791` | `66.7%` |
| `CrossFamily-Balanced-Cold` | Cross-family | Stateless single-thread | `1.135` | `0.4974` | `61.1%` |
| `CrossFamily-Warm` | Cross-family | Warm transcript | `0.994` | `0.5664` | `61.1%` |
| **`THEMIS` (Ours)** | **Two-family (`perp`)** | **2-Thread Stateless Firewall** | **`0.703`** | **`0.6746`** | **`69.4%`** |

- **Monotonic Test-Time Review Scaling**: Under `THEMIS` + empirical ratcheting, discovery scales monotonically with cold review rounds: `R = 0 (49.52 TADS) -> R = 1 (50.13) -> R = 2 (58.71) -> R = 3 (71.56)` (`+22.04` TADS gain).
- **5-Session Research Wiki Spiral**: Across 5 sequential sessions, persistent Research Wiki dead-end memory scales cumulative discovery `51.19 -> 54.98 -> 62.04 -> 78.59 -> 78.59` (`0.0%` dead-end collisions by Sessions 4-5), whereas stateless restarts stall permanently at `40.00` (`+38.59` TADS advantage).

---

## Quickstart

### 1. Install Oneiros

```bash
git clone https://github.com/appleweiping/Oneiros.git
cd Oneiros
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

### 2. Zero-Key Deterministic Mode (Immediate Full-Pipeline Verification)

Run a complete `W1 -> W7` cycle (literature conflict graph, micro-pilot ratchet, real multi-seed Python execution, cold-thread audit, 5-layer assurance, Markdown/LaTeX manuscript, rebuttal, anonymized venue port, talk slides, and `SHOWCASE.html`) with **zero external API keys**:

```bash
oneiros demo
oneiros runs
oneiros audit <run_id>
```

### 3. Live Multi-Model Overnight Mode

Configure orthogonal model families (`executor` and `writer` on Family A; `critic`, `reviewer`, and `auditor` on Family B/C):

```bash
export ANTHROPIC_API_KEY="your-anthropic-key"
export OPENAI_API_KEY="your-openai-key"
export DEEPSEEK_API_KEY="your-deepseek-key"

export ONEIROS_EXECUTOR_MODEL="anthropic:claude-sonnet-4-6"
export ONEIROS_WRITER_MODEL="anthropic:claude-sonnet-4-6"
export ONEIROS_CRITIC_MODEL="openai:gpt-5"
export ONEIROS_REVIEWER_MODEL="openai:gpt-5"
export ONEIROS_AUDITOR_MODEL="deepseek:deepseek-chat"

# Check Reviewer Independence and provider readiness before sleeping
oneiros doctor

# Launch full overnight autonomous discovery -> execution -> review -> paper -> lifecycle
oneiros sleep "Selective classification and uncertainty calibration under covariate shift" \
  --venue iclr \
  --resubmit-venue neurips \
  --effort max
```

### 4. Launch Oneiros Studio (Interactive Web Workbench)

```bash
npm --prefix ui install && npm --prefix ui run build
oneiros serve --host 127.0.0.1 --port 8765
```

---

## CLI Workflow Reference (`W1` through `W7` + Governance)

| Command | Stage / Role | Description |
| :--- | :--- | :--- |
| `oneiros doctor` | Diagnostics | Verify API keys, model-family orthogonality, Research Wiki health, and sandbox readiness |
| `oneiros sleep "<topic>"` | `W1-W7` End-to-End | Run unattended discovery, self-healing multi-seed experiments, cold review, paper compilation, and lifecycle |
| `oneiros discover "<topic>"` | `W1a` Discovery | Retrieve literature, construct substring-verified `VECG`, filter Wiki dead ends, and run `SMPR` micro-pilots |
| `oneiros extend <paper_ref>` | `W1b` Extension | Ground follow-up hypotheses in explicit limitations of a seed arXiv/DOI paper |
| `oneiros transfer <src> <dst>` | `W1c` Transfer | Formulate structural invariant transfer across distinct research domains |
| `oneiros bridge <dom_a> <dom_b>` | `W1d` Bridge | Synthesize cross-disciplinary bridge formulations with falsifiable pilots |
| `oneiros run <run_id>` | `W2` Execution | Synthesize multi-arm + ablation Python suite, run `CASH` self-healing, and execute multi-seed sandbox / SSH runs |
| `oneiros ingest <run_id> <json>` | `W2` External | Import external GPU cluster JSON seed observations into the SHA-256 Stage-2 ledger |
| `oneiros review <run_id>` | `W3` `THEMIS` | Execute stateless cross-family two-thread adversarial review rounds and validation ratcheting |
| `oneiros write <run_id>` | `W4` `ARGUS` | Compile vector plots, LaTeX/Markdown manuscript, frozen BibTeX, and run 5-layer `ECAC-5` assurance |
| `oneiros rebuttal <run_id> <txt>` | `W5` Rebuttal | Generate evidence-locked OpenReview rebuttal verified for zero unexecuted numerical promises |
| `oneiros resubmit <run_id>` | `W6` Resubmit | Port manuscript across venues (`iclr`, `neurips`, `icml`, `acl`, `cvpr`) with 5-layer double-blind hygiene |
| `oneiros talk <run_id>` | `W7` Talk | Generate lineage-locked Beamer `.tex`, standalone HTML slide deck, and speaker notes |
| `oneiros audit <run_id>` | Forensics | Re-verify journal SHA-256 hash chain, script digest freshness, and 5-layer assurance receipts |
| `oneiros wiki [--diagnose]` | Memory | Inspect persistent Research Wiki (`papers`, `ideas`, `dead_ends`, `claims`) and outer-loop meta-diagnostics |
| `oneiros benchmark [--json]` | Benchmarks | Inspect built-in `HiddenDiscovery-12`, `IntegrityTrap-60`, and `ReviewDrift-36` evaluation suites |
| `oneiros serve` | Web Studio | Launch FastAPI + React SSE live workbench |
| `oneiros mcp` | Agent Protocol | Start standard JSON-RPC 2.0 stdio MCP server for Claude Code, Codex CLI, Antigravity, and Cursor |

---

## 14 Portable Agent Skills & MCP Server

Every governance mechanism in Oneiros is packaged as a portable `SKILL.md` under [`skills/`](skills/) (mirrored for automatic discovery in `.claude/skills/`, `.codex/skills/`, and `.agents/skills/`). Full inputs, outputs, and deterministic backing functions are documented in [`docs/SKILLS_CATALOG.md`](docs/SKILLS_CATALOG.md):

1. `oneiros-sleep` — Unattended `W1-W7` orchestrator
2. `gap-discovery` — Substring-verified `VECG` + `SMPR` micro-pilot ratchet
3. `wiki-ingest` — Persistent `Research Wiki` ingestion & TF-IDF dead-end collision guard
4. `experiment-harness` — `CASH` multi-arm/ablation synthesis, M0 sanity probe, and local/SSH execution
5. `experiment-audit` — Layer-1 Python AST static leakage/normalization check + cold cross-family code audit
6. `adversarial-review` — `THEMIS` stateless cross-family Area Chair loop + `ObligationsLedger`
7. `result-to-claim` — Layer-2 deterministic Welch / bootstrap 95% CI / Hedges `g` / Holm lineage compiler
8. `paper-writer` — Venue-templated Markdown + LaTeX synthesis with `[claim:C_k]` bindings and vector plots
9. `paper-claim-audit` — Layer-3 span-anchored numeric parity (`numeric-forensics`) + deterministic overclaim narrowing
10. `citation-audit` — Layer-4 three-axis bibliographic and claim-context verification
11. `kill-argument` — Layer-5 two-thread stateless fatal-flaw scrutiny
12. `rebuttal-assistant` — `W5` character-budgeted OpenReview response generator with fabrication gates
13. `resubmit-port` — `W6` cross-venue style conversion and 5-layer double-blind anonymization scanner
14. `talk-slides` — `W7` lineage-locked Beamer + HTML slide deck generator

### Connect Oneiros MCP Server to Coding Agents

```json
{
  "mcpServers": {
    "oneiros": {
      "command": "oneiros",
      "args": ["mcp"]
    }
  }
}
```

---

## Repository Structure

```text
Oneiros/
├── oneiros/                       # Core Python runtime, CLI, FastAPI/SSE server, and MCP server
│   ├── assurance/                 # ECAC-5 cascade, AST eval_audit, numeric/citation forensics, ObligationsLedger
│   ├── benchmarks/                # HiddenDiscovery-12, IntegrityTrap-60, ReviewDrift-36, multi-framework suite
│   ├── core/                      # Append-only SHA-256 journal, secret/URL redaction, Welch/bootstrap/Holm stats
│   ├── discovery/                 # Literature APIs, Verbatim Epistemic Conflict Graph (VECG), SMPR micro-pilots
│   ├── experiments/               # Plan synthesis, CASH self-healing debugger, local sandbox & SSH GPU runners
│   ├── lifecycle/                 # W5 safe rebuttal, W6 5-layer anonymized venue port, W7 Beamer/HTML slides
│   ├── providers/                 # Multi-provider router (Anthropic, OpenAI, DeepSeek, Gemini, OpenRouter, Ollama, CLI)
│   ├── review/                    # THEMIS stateless cross-family review & empirical ratchet
│   ├── wiki/                      # Persistent Research Wiki & TF-IDF dead-end collision memory
│   └── writing/                   # Deterministic SVG/LaTeX compiler, BibTeX lock, SHOWCASE.html renderer
├── papers/                        # Three complete, compiled 2027 research papers (LaTeX + vector plots + PDFs)
│   ├── icml2027_oneiros/          # System architecture & closed-loop discovery paper (main.pdf)
│   ├── neurips2027_argus/         # Sealed-oracle + 60-package forensic benchmark & ECAC-5 paper (main.pdf)
│   └── iclr2027_themis/           # Stateless two-family two-thread review & calibration paper (main.pdf)
├── results/benchmarks/            # Frozen multi-model experimental ledgers backing every reported table & figure
├── examples/                      # Complete live W1-W7 multi-model trace (live_selective_calibration/)
├── skills/                        # 14 portable SKILL.md specifications
├── ui/                            # Editorial React + TypeScript + Vite workbench (Oneiros Studio)
├── scripts/                       # Benchmark runners, matplotlib plot generator, release security/hygiene scanner
└── tests/                         # End-to-end, forensic, statistical, independence, MCP, and API test suite
```

---

## Environment Configuration

All runtime configuration is environment-driven (`oneiros/config.py`), with automatic secret and private-endpoint redaction (`oneiros/core/redact.py`):

| Variable | Default | Purpose |
| :--- | :--- | :--- |
| `ONEIROS_HOME` | `./oneiros_runs` | Directory storing run journals, Stage 1-3 artifacts, and `.wiki/` |
| `ONEIROS_EFFORT` | `balanced` | Compute depth preset (`lite`, `balanced`, `max`, `overnight`) decoupled from assurance strictness |
| `ONEIROS_EXECUTOR_MODEL` | `anthropic:claude-sonnet-4-6` | Code, pilot, and experiment synthesis backbone |
| `ONEIROS_WRITER_MODEL` | `anthropic:claude-sonnet-4-6` | Manuscript, rebuttal, and slide prose backbone |
| `ONEIROS_CRITIC_MODEL` | `openai:gpt-5` | Stage-1 orthogonal hypothesis critic (`family != executor`) |
| `ONEIROS_REVIEWER_MODEL` | `openai:gpt-5` | Stage-2 `THEMIS` cold-thread adversarial reviewer (`family != executor`) |
| `ONEIROS_AUDITOR_MODEL` | `deepseek:deepseek-chat` | Pre-compute `CASH` & Stage-3 `ARGUS` cold auditor (`family != executor`) |
| `ONEIROS_ALLOW_SAME_FAMILY` | `0` | Explicit override (`1`) required to permit homogeneous testing (recorded in `assurance.json`) |
| `ONEIROS_SSH_HOST` | *(unset)* | Optional remote GPU host for Stage-2 `ssh_runner.py` execution |

---

## Verification & Release Gate

Every commit is validated by `make verify`:

```bash
python -m pytest -q
python scripts/run_ruff.py check oneiros tests scripts
python scripts/run_ruff.py format --check oneiros tests scripts
python scripts/release_scan.py
npm --prefix ui run lint
npm --prefix ui run build
npm --prefix ui audit --audit-level=low --registry=https://registry.npmjs.org
python -m pip check
python -m pip_audit --skip-editable
git diff --check
```

---

## Citation

```bibtex
@software{yan2026oneiros,
  author       = {Yan, Weiping},
  title        = {{ONEIROS}: Overnight Novelty, Executable Inquiry, and Reviewer-Orthogonal Synthesis},
  year         = {2026},
  version      = {1.0.0},
  url          = {https://github.com/appleweiping/Oneiros}
}
```

## License

Released under the [MIT License](LICENSE).

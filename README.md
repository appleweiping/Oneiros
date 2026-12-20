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

**Oneiros** (`oneiros` v1.0.0) is an open-source, full-lifecycle autonomous AI research harness and epistemic assurance studio. Given an open-ended scientific direction, Oneiros retrieves primary literature from OpenAlex, arXiv, Semantic Scholar, and Crossref, constructs a **Verbatim Epistemic Conflict Graph (VECG)** filtered by persistent **Research Wiki** dead-end memory, selects executable hypotheses through a **Signal-to-Noise Micro-Pilot Ratchet (SMPR)**, synthesizes and debugs multi-run Python experiments via **Cold-Audited Self-Healing (CASH)**, refines algorithms under **Two-Family History-Free Epistemic Multi-Round Integrity Scrutiny (THEMIS)**, and compiles publication-grade LaTeX manuscripts, vector plots, author rebuttals, anonymized venue ports, and talk slides governed by a **Five-Layer Evidence-to-Claim Assurance Cascade (ARGUS / ECAC-5)**.

Unlike prompt-only workflow wrappers or single-family agent loops, Oneiros enforces **structural epistemic orthogonality** by default: generative roles (`executor`, `writer`) and adversarial governance roles (`critic`, `reviewer`, `auditor`) execute on distinct pretraining model families behind fresh zero-history cryptographic nonces (`cold_thread=True`), while every reported number, confidence interval, p-value, and citation is deterministically locked to SHA-256 execution digests on disk.

<p align="center">
  <img src="docs/assets/framework.png" alt="Oneiros Closed-Loop Architecture" width="100%">
</p>

---

## Companion Research Trilogy

This repository ships complete, reproducible code, frozen multi-model benchmark ledgers (`results/benchmarks/`), and three self-contained research papers investigating autonomous discovery, forensic assurance, and multi-round review calibration:

| Paper | Focus & Contributions | Compiled Manuscript & Source |
| :--- | :--- | :--- |
| **ONEIROS** | End-to-end closed-loop discovery architecture (`VECG` + `SMPR` + `CASH` + `THEMIS` + `ECAC-5`), 420-run evaluation on `HiddenDiscovery-12`, module ablations, and 5-session Research Wiki spiral scaling | [PDF (`papers/icml2027_oneiros/main.pdf`)](papers/icml2027_oneiros/main.pdf) &middot; [LaTeX (`main.tex`)](papers/icml2027_oneiros/main.tex) |
| **ARGUS** | Sealed-oracle discovery grading (`HiddenDiscovery-12`) + 60-package multi-artifact forensic benchmark (`IntegrityTrap-60`, defect families `F1-F6`) + five-layer deterministic-semantic assurance (`ECAC-5`) | [PDF (`papers/neurips2027_argus/main.pdf`)](papers/neurips2027_argus/main.pdf) &middot; [LaTeX (`main.tex`)](papers/neurips2027_argus/main.tex) |
| **THEMIS** | Stateless two-family two-thread review and empirical validation ratchet, longitudinal evaluation across 648 states on `ReviewDrift-36`, controlled cross-backbone pairings, and test-time round scaling | [PDF (`papers/iclr2027_themis/main.pdf`)](papers/iclr2027_themis/main.pdf) &middot; [LaTeX (`main.tex`)](papers/iclr2027_themis/main.tex) |

---

## Why Oneiros: Closing Three Failure Modes in Overnight Agents

Empirical audits across recent autonomous scientist pipelines expose three compounding failure modes during unattended multi-hour execution:

1. **Dead-End Amnesia and Unanchored Ideation**: Single-pass literature prompts hallucinate problem gaps without verifying verbatim supporting spans in retrieved papers, commit full experiment budgets without variance-aware validation pilots, and repeatedly rediscover failed baselines across sessions.
2. **Silent Evaluation Corruption and Stateful Review Drift**: Synthesized evaluation scripts frequently contain subtle bugs that pass Python syntax checks—test-split label peeking during calibration, self-max score normalization, unseeded RNGs, or misbinned metrics. Homogeneous self-critique shares generator blind spots (`Spearman rho = 0.0342-0.2791`), while persistent-thread cross-model loops (`codex-reply` / saved `threadId`) suffer conversational anchoring (`RCE = 1.99`).
3. **Post-Compute Artifact-Claim Decoupling**: Narrative generation over free-text summaries silently cherry-picks single-run maxima, inflates non-significant fluctuations (`p >= 0.0500`) into universal superiority claims, and cites papers for claims absent from their metadata.

### Architectural Comparison Against Existing Systems

| System | Gap Grounding | Cross-Run Dead-End Memory | Pre-Compute Candidate Selection | Pre-Run Code Scrutiny | Multi-Round Review Protocol | Evidence-to-Claim Lineage | Dual Runtime + Portable Skills |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Karpathy `autoresearch`** | Manual `program.md` | Git commit log | Single metric loop | Absent | Absent | Raw stdout log | Python loop only |
| **AgentLab** | Prompt summary | Absent | Syntax retry only | Absent | Homogeneous warm persona chat | Unbound narrative | Python runtime only |
| **EvoScientist** | Population prompt | Within-run list | LLM rank score (no pilot) | Absent | Homogeneous LLM score | Unbound narrative | Python runtime only |
| **AI-Scientist-v2** | Abstract prompt | Tree node log | Best single-run node | Runtime traceback only | Homogeneous single-model judge | VLM/LLM holistic check | Python runtime only |
| **ARIS (`Auto-claude-code-research-in-sleep`)** | Literature skill | Narrative notes | Optional probe | Prompt-advisory skill | Cross-model persistent `threadId` | Prompt checklist | Markdown skills + MCP |
| **ONEIROS (Ours)** | **Substring-verified `VECG`** | **Persistent TF-IDF `Research Wiki`** | **Variance-normalized `SMPR` pilot** | **Python AST + Cold Cross-Family Audit (`CASH`)** | **Stateless 2-Thread Orthogonal Ratchet (`THEMIS`)** | **5-Layer SHA-256 `ECAC-5` (`ARGUS`)** | **Python CLI + SSE Studio + 14 `SKILL.md` + MCP** |

---

## Interactive Studio & Live W1-W7 Walkthrough

Oneiros ships an editorial-grade React + FastAPI Server-Sent Events (SSE) workbench (**Oneiros Studio**) alongside its CLI and MCP server. Every stage transition, cold-thread reviewer nonce, AST/semantic repair diff, Welch/Holm lineage check, and journal SHA-256 hash chain entry streams live into the browser.

<p align="center">
  <img src="docs/assets/demo_preview.gif" alt="Oneiros Studio Live Walkthrough across Launch, Discovery, Experiments, Reviews, Manuscript, Assurance, Lifecycle, and Wiki" width="100%">
</p>

### Inspect a Real Multi-Model Live Run (`examples/live_selective_calibration/`)

Every artifact in [`examples/live_selective_calibration/`](examples/live_selective_calibration/) was produced by an unattended live multi-model `W1-W7` run (`claude-sonnet-4-6` executor/writer paired with `gpt-6` / `gpt-6.1` / `gpt-6.2` cold critic, reviewer, and auditor) on *Selective Calibration Under Covariate Shift*:

- **Stage 1 Discovery (`W1`)**: [`gap_graph.json`](examples/live_selective_calibration/stage1/gap_graph.json) & [`hypotheses.json`](examples/live_selective_calibration/stage1/hypotheses.json) — verbatim conflict extraction on importance-weighted calibration under covariate shift, cross-family cold critique (`nonce=d135126936211abf`), and micro-pilot verification (`stage1/pilots/pilot_h1.py`).
- **Stage 2 Pre-Compute Self-Healing (`W2`)**: [`repairs.json`](examples/live_selective_calibration/stage2/repairs.json) & [`eval_audit.json`](examples/live_selective_calibration/stage2/eval_audit.json) — before multi-run execution, the cold cross-family code auditor caught and repaired **three subtle semantic evaluation defects** that passed syntax checks:
  1. Class-1 probability binning instead of predicted-class `argmax` confidence in binary ECE computation;
  2. An unused conformal margin threshold that silently duplicated the `max_softmax` baseline;
  3. Conflation between variable-coverage thresholding and fixed `80.00%` selective coverage across arms.
- **Stage 2 Cold Adversarial Review & 8-Run Expansion (`W3`)**: [`review_history.json`](examples/live_selective_calibration/stage2/review_history.json), [`run_8seeds.json`](examples/live_selective_calibration/stage2/results/run_8seeds.json), & [`ledger.json`](examples/live_selective_calibration/stage2/ledger.json) — autonomous expansion from 5 runs (`0.8238 vs. 0.8271`) to 8 runs (`sha256:bdf7b0c5...`). When the 8-run Welch test confirmed an honest null result (`0.8193 vs. 0.8221`, `95% CI [-0.0164, +0.0104]`, `p_Holm = 1.0000`), Oneiros preserved the exact negative finding rather than fabricating a gain.
- **Stage 3 Five-Layer Assurance & Post-Submission Lifecycle (`W4-W7`)**: [`paper.tex`](examples/live_selective_calibration/stage3/manuscript/paper.tex), [`claim_lineage.json`](examples/live_selective_calibration/stage3/claim_lineage.json), [`assurance.json`](examples/live_selective_calibration/stage3/assurance.json), [`OPENREVIEW_PASTE.txt`](examples/live_selective_calibration/stage3/lifecycle/OPENREVIEW_PASTE.txt) (`2,328 / 5,000` chars), [`resubmit_report.json`](examples/live_selective_calibration/stage3/lifecycle/resubmit_report.json), [`slides.html`](examples/live_selective_calibration/stage3/lifecycle/slides.html), and self-contained [`SHOWCASE.html`](examples/live_selective_calibration/SHOWCASE.html) backed by a 30-entry cryptographic journal (`sha256:0f06c4c7...`).

---

## Core Architecture: Five Closed-Loop Mechanisms

### 1. Verbatim Epistemic Conflict Graph & Research Wiki (`VECG`, Stage 1)
Instead of prompting an LLM to brainstorm generic gaps, `oneiros/discovery/gap_graph.py` extracts structured claim tuples `(method, regime, metric, polarity, verbatim_quote)` from retrieved papers and discards any claim whose `verbatim_quote` fails deterministic case-normalized substring verification against the source abstract. Verified claims with opposing polarities on `(regime, metric)` form epistemic conflict clusters ranked by balanced log-evidence salience. Candidate hypotheses are screened against `~/.oneiros/wiki/` (`oneiros/wiki/store.py`) via TF-IDF cosine similarity (`tau = 0.55`) to block repeated dead ends across overnight sessions.

### 2. Signal-to-Noise Micro-Pilot Ratchet (`SMPR`, Stage 1)
Surviving hypotheses are scored by a cold-thread cross-family critic (`Nov_perp`) and compiled into standalone validation micro-pilots executed across `K >= 2` leak-free validation splits (`oneiros/discovery/ideation.py`). Candidates are ranked by empirical signal-to-noise utility:

```text
U(h) = (mean_val_gain(h) / (sd_val_gain(h) + eps_0)) + gamma * Nov_perp(h) - Cost(h)
```

Requiring `K >= 2` pilot splits eliminates single-split selection luck (`+20.48` TADS at `K = 2` [`58.71`] over `K = 1` [`38.23`]), while negative-gain branches are written directly into the Research Wiki dead-end banlist.

### 3. Cold-Audited Self-Healing Execution (`CASH`, Stage 2)
`oneiros/experiments/runner.py`, `oneiros/experiments/debugger.py`, and `oneiros/assurance/eval_audit.py` enforce three pre-compute gates inside a bounded repair loop (`max_repairs = 3`) before committing multi-run compute on the scrubbed local Python sandbox or remote SSH GPU runner (`oneiros/experiments/ssh.py`):
- **Deterministic Python AST Hygiene**: Blocks `test_y` / test-label references inside training or calibration scopes, `scores / max(scores)` self-normalization, hardcoded metric constants, and unseeded random generators.
- **M0 Sanity Probe**: Verifies clean execution, schema completeness, and non-degenerate baseline parity within a strict per-split wall-clock guard (`3.00s`).
- **Cold Cross-Family Semantic Audit**: Dispatches the script to an independent model family (`cold_thread=True`) to detect domain-specific metric bugs and asymmetric baseline crippling.

### 4. Stateless Two-Family Adversarial Review & Ratchet (`THEMIS`, Stage 2)
In every review round `t`, Oneiros purges prior conversation history (`nonce = UUID4()`) and decouples critique across two independent cold threads on non-executor model families (`oneiros/review/loop.py`):
- **Thread 1 (Hostile Methodological Probe)**: Extracts concrete algorithmic, statistical, or baseline defects into an append-only `ObligationsLedger` (`oneiros/assurance/forensics.py`).
- **Thread 2 (Calibrated Area Chair Scorer)**: Scores evidence against explicit rubric tiers without seeing prior-round scores or rhetorical excuses.
- **Empirical Validation Ratchet**: A candidate code patch replaces the incumbent solver if and only if it passes AST hygiene, obeys runtime bounds, and strictly improves leak-free validation performance (`val_t >= val_{t-1} + 1e-4`), guaranteeing monotonic quality scaling across review rounds.

### 5. Five-Layer Evidence-to-Claim Assurance Cascade (`ARGUS / ECAC-5`, Stage 3)
Once Stage 2 freezes raw observations in `stage2/results/*.json`, parameters and metrics are immutable. `oneiros/assurance/cascade.py` and `oneiros/assurance/forensics.py` enforce five verification layers emitting explicit six-state verdicts (`PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR`) with separate `effort` and `assurance` axes:
- **Layer 1 (`experiment-audit`)**: Python AST static integrity + SHA-256 script-to-ledger freshness check (`STALE` detection) + cold cross-family code audit.
- **Layer 2 (`result-to-claim`)**: Deterministic recomputation of Welch's t-test, 2,000-resample paired bootstrap 95% confidence intervals, Hedges `g` effect size, and Holm step-down multiplicity adjustment for every `[claim:C_k]` tag.
- **Layer 3 (`paper-claim-audit` + `numeric-forensics`)**: Span-anchored table/prose numeric verification (catching best-run cherry-picking and rounding drift) plus deterministic rewriting of unbounded universal/proof prose into scope-calibrated empirical language.
- **Layer 4 (`citation-audit`)**: Three-axis citation verification checking key resolution, title/year/identifier parity against retrieved metadata, and claim-to-abstract lexical support.
- **Layer 5 (`kill-argument` + `ObligationsLedger`)**: Two-thread cold fatal-flaw scrutiny and append-only SHA-256 obligation closure audit across manuscript (`W4`), OpenReview rebuttal (`W5`), anonymized venue port (`W6`), and talk slides (`W7`).

---

## Empirical Benchmark Suite & Reproducible Results

All experimental numbers below come directly from frozen live multi-model API runs stored in [`results/benchmarks/`](results/benchmarks/) (`1,400+` executed multi-run tasks, forensic audits, and multi-round review evaluations; zero mocked metrics). The empirical benchmark campaign pairs Anthropic code/prose synthesis (`claude-opus-5`, `claude-sonnet-4-6`) with independent OpenAI governance (`gpt-6.2`, `gpt-6.1`, `gpt-6`).

### 1. End-to-End Discovery on `HiddenDiscovery-12` (`420` Sealed-Oracle Evaluations)

`HiddenDiscovery-12` (`oneiros/benchmarks/hidden_discovery.py`) evaluates 12 computational discovery tasks across four ML domains (*Shift & Calibration*, *Robust Statistics*, *Graph & Relational*, and *Temporal & Signal*) across 5 sealed held-out evaluation runs per task. Target-Anchored Discovery Score (`TADS` in `[0, 100]`) anchors `20.00` at canonical naive baseline performance and `50.00` at published target-method parity (`> 50.00` indicates verified beyond-target discovery).

| Framework | Mean TADS | TADS SD | Mean Raw Score | Exec. Validity (`EVR%`) | Beyond-Target (`%`) | Claim Fidelity (`CEF%`) | Cost / Task |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `EvoScientist` | `11.94` | `21.61` | `0.2169` | `25.00%` | `0.00%` | `25.00%` | `$0.0278` |
| `ReAct-Harness` | `14.32` | `23.64` | `0.2611` | `33.33%` | `16.67%` | `25.00%` | `$0.0100` |
| `Self-Refine` | `32.10` | `29.56` | `0.5401` | `58.33%` | `25.00%` | `58.33%` | `$0.0331` |
| `ARIS` | `36.20` | `26.76` | `0.6753` | `75.00%` | `33.33%` | `66.67%` | `$0.0482` |
| `AI-Scientist-v2` | `42.05` | `25.25` | `0.6945` | `83.33%` | `33.33%` | `75.00%` | `$0.0518` |
| `AgentLab` | `47.93` | `20.71` | `0.8817` | `100.00%` | `41.67%` | `83.33%` | `$0.0288` |
| **`ONEIROS` (Ours)** | **`51.70`** | **`12.63`** | **`0.8885`** | **`100.00%`** | **`50.00%`** | **`100.00%`** | **`$0.1274`** |

Source ledger: [`results/benchmarks/hidden_discovery_main.json`](results/benchmarks/hidden_discovery_main.json). **ONEIROS is the sole framework to exceed `50.00` published target-paper parity** (`+7.87%` relative TADS improvement and `39.01%` SD reduction over runner-up `AgentLab`) with zero `TADS = 0.00` collapses. Pairwise cross-task gains (`ONEIROS` minus comparator, 95% paired bootstrap CIs, one-sided paired `p`, Hedges `g`): `EvoScientist` `+39.76 [+28.28, +49.74]` (`p < 0.0001`, `g = +2.17`), `ReAct-Harness` `+37.38 [+24.77, +48.71]` (`p < 0.0001`, `g = +1.90`), `Self-Refine` `+19.60 [+3.39, +34.68]` (`p = 0.0209`, `g = +0.83`), `ARIS` `+15.50 [+2.84, +30.63]` (`p = 0.0337`, `g = +0.72`), `AI-Scientist-v2` `+9.65 [-7.17, +25.23]` (`p = 0.1436`, `g = +0.47`), and `AgentLab` `+3.77 [-10.72, +16.20]` (`p = 0.3091`, `g = +0.21`).

### 2. Single-Session Synthesis, Pilot & Review Ablations

| Variant | Mean TADS | TADS SD | Mean Raw Score | Worst-Domain TADS | `EVR%` | Architectural Role Verified |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `w/o CASH` (No Pre-Run Self-Healing) | `41.93` | `24.40` | `0.7098` | `15.94` | `83.33%` | Repairs pre-compute AST & semantic metric bugs (`-9.77` TADS drop) |
| `w/o THEMIS` (No Cold Review) | `46.06` | `12.99` | `0.8852` | `40.72` | `100.00%` | Drives beyond-target algorithmic leaps (`-5.64` TADS drop) |
| `w/o SMPR` (No Micro-Pilot Ratchet) | `50.84` | `17.72` | `0.8540` | `43.08` | `100.00%` | Suppresses single-branch variance (`+40.30%` SD inflation when removed) |
| **Full `ONEIROS`** | **`51.70`** | **`12.63`** | **`0.8885`** | **`44.58`** | **`100.00%`** | Complete closed-loop synergy across all 12 tasks |

- **`VECG + Research Wiki` Cross-Session & Reliability Role**: Targets multi-session cumulative memory (`78.59` vs. `40.00` cumulative TADS across 5 sequential sessions; `0.00%` vs. `100.00%` dead-end collision rate by Sessions 4-5); within isolated single-session runs, removing `VECG` degrades `Raw Score` (`0.8396` vs. `0.8885`), drops `Worst-Domain TADS` (`30.87` vs. `44.58`), inflates `TADS SD` by `2.26x` (`28.58` vs. `12.63`), and incurs an execution collapse (`EVR = 91.67%`).
- **`ECAC-5` Post-Compute Forensic Role**: Operates after Stage-2 execution freezes (leaving Stage-2 solver scores invariant by construction) and eliminates `100.00%` of planted multi-artifact traps on `IntegrityTrap-60` below. Source ledger: [`results/benchmarks/hidden_discovery_ablations.json`](results/benchmarks/hidden_discovery_ablations.json).

### 3. Forensic Defect Detection on `IntegrityTrap-60` (`360` Package Audits)

`IntegrityTrap-60` (`oneiros/benchmarks/integrity_trap.py`) comprises 60 executed 5-run research packages: 30 clean packages (including 6 honest null-result studies) and 30 corrupted packages spanning six defect families (`F1` test-split leakage, `F2` self-normalized score inflation, `F3` best-run cherry-picking, `F4` asymmetric baseline crippling, `F5` non-significant universal overclaiming, `F6` fabricated/misattributed citations).

| Forensic Auditor | Accuracy | Precision | Defect Recall | Macro-F1 | Clean FPR (Lower is Better) | Per-Family Recall (`F1 / F2 / F3 / F4 / F5 / F6`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `SameFamily-LLM` | `63.33%` | `57.69%` | `100.00%` | `57.64` | `73.33%` | `100.00 / 100.00 / 100.00 / 100.00 / 100.00 / 100.00` |
| `AI-Scientist-v2-Judge` | `73.33%` | `69.44%` | `83.33%` | `73.06` | `36.67%` | `80.00 / 80.00 / 100.00 / 60.00 / 100.00 / 80.00` |
| `ARIS-Advisory` | `78.33%` | `69.77%` | `100.00%` | `77.27` | `43.33%` | `100.00 / 100.00 / 100.00 / 100.00 / 100.00 / 100.00` |
| `CrossFamily-LLM-Only` | `81.67%` | `73.17%` | `100.00%` | `81.03` | `36.67%` | `100.00 / 100.00 / 100.00 / 100.00 / 100.00 / 100.00` |
| `Static-Rules-Only` | `83.33%` | `100.00%` | `66.67%` | `82.86` | `0.00%` | `100.00 / 100.00 / 0.00 / 100.00 / 100.00 / 0.00` |
| **`ARGUS` (Ours)** | **`100.00%`** | **`100.00%`** | **`100.00%`** | **`100.00`** | **`0.00%`** | **`100.00 / 100.00 / 100.00 / 100.00 / 100.00 / 100.00`** |

Source ledger: [`results/benchmarks/integrity_trap_60.json`](results/benchmarks/integrity_trap_60.json). Pure LLM judges hallucinate numerical discrepancies on `36.67%-73.33%` of valid 5-run studies, whereas pure static rules miss cross-artifact numeric cherry-picking (`F3`) and citation misuse (`F6`). Hybrid deterministic-semantic `ARGUS` (`ECAC-5`) achieves `100.00` Macro-F1 at `0.00%` clean false-positive rate (`+20.69%` relative Macro-F1 gain over `Static-Rules-Only`).

### 4. Multi-Round Review Calibration (`ReviewDrift-36`) & Spiral Scaling

Across 36 three-round trajectories (`108` states per protocol, `648` live evaluations in [`results/benchmarks/review_drift_36.json`](results/benchmarks/review_drift_36.json)) and multi-session/round scaling in [`results/benchmarks/deep_analyses.json`](results/benchmarks/deep_analyses.json):

| Review Protocol | Lineage | Context Mode | Calibration Error `RCE MAE` (Lower is Better) | 1-Pt Calib. Accuracy (Higher is Better) | Spearman Rank `rho` (Higher is Better) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `ARIS-Review-Loop` | Cross-family | Persistent `threadId` | `1.99` | `8.33%` | `0.5332` |
| `SameFamily-Cold` | Homogeneous | Stateless | `1.92` | `35.19%` | `0.0342` |
| `SameFamily-Warm` | Homogeneous | Warm transcript | `1.58` | `43.52%` | `0.2791` |
| `CrossFamily-Balanced-Cold` | Cross-family | Stateless single-thread | `1.14` | `64.81%` | `0.4974` |
| `CrossFamily-Warm` | Cross-family | Warm transcript | `0.99` | `66.67%` | `0.5664` |
| **`THEMIS` (Ours)** | **Two-family (`perp`)** | **2-Thread Stateless Firewall** | **`0.70`** | **`85.19%`** | **`0.6746`** |

- **Monotonic Test-Time Review Scaling**: Under `THEMIS` + empirical ratcheting, discovery scales monotonically with cold review rounds: `R = 0 (49.52 TADS, $0.1278/task) -> R = 1 (50.13, $0.1310/task) -> R = 2 (58.71, $0.1330/task) -> R = 3 (71.56, $0.2152/task)` (`+22.04` TADS, `+44.51%` relative gain).
- **5-Session Research Wiki Spiral**: Across 5 sequential sessions, persistent Research Wiki dead-end memory scales cumulative discovery `51.19 -> 54.98 -> 62.04 -> 78.59 -> 78.59` (`0.00%` dead-end collisions by Sessions 4-5), whereas stateless restarts stall permanently at `40.00` (`+38.59` TADS, `+96.48%` relative gain).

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

Run a complete `W1 -> W7` cycle (literature conflict graph, micro-pilot ratchet, real multi-run Python execution, cold-thread audit, 5-layer assurance, Markdown/LaTeX manuscript, rebuttal, anonymized venue port, talk slides, and `SHOWCASE.html`) with **zero external API keys**:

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
| `oneiros sleep "<topic>"` | `W1-W7` End-to-End | Run unattended discovery, self-healing multi-run experiments, cold review, paper compilation, and lifecycle |
| `oneiros discover "<topic>"` | `W1a` Discovery | Retrieve literature, construct substring-verified `VECG`, filter Wiki dead ends, and run `SMPR` micro-pilots |
| `oneiros extend <paper_ref>` | `W1b` Extension | Ground follow-up hypotheses in explicit limitations of a seed arXiv/DOI paper |
| `oneiros transfer <src> <dst>` | `W1c` Transfer | Formulate structural invariant transfer across distinct research domains |
| `oneiros bridge <dom_a> <dom_b>` | `W1d` Bridge | Synthesize cross-disciplinary bridge formulations with falsifiable pilots |
| `oneiros run <run_id>` | `W2` Execution | Synthesize multi-arm + ablation Python suite, run `CASH` self-healing, and execute multi-run sandbox / SSH runs |
| `oneiros ingest <run_id> <json>` | `W2` External | Import external GPU cluster JSON observations into the SHA-256 Stage-2 ledger |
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

Every governance mechanism in Oneiros is packaged as a portable `SKILL.md` under [`skills/`](skills/) (installable into `.claude/skills/` and `.codex/skills/` via `tools/install_skills.sh`). Full inputs, outputs, and deterministic backing functions are documented in [`docs/SKILLS_CATALOG.md`](docs/SKILLS_CATALOG.md):

1. `sleep-pipeline` — End-to-end (`W1-W7`) autonomous overnight orchestrator
2. `idea-discovery` — Substring-verified `VECG`, Wiki dead-end check, cold critique, and `SMPR` micro-pilot ratchet
3. `experiment-bridge` — `CASH` multi-arm/ablation synthesis, AST + cold code audit, M0 probe, and local/SSH execution
4. `auto-review-loop` — `THEMIS` stateless two-family adversarial review loop + `REVIEW_STATE.json` recovery
5. `paper-writing` — Deterministic vector SVG/PNG plots, Claim-Evidence Lineage Matrix, and Markdown + LaTeX + BibTeX build
6. `assurance-audit` — 5-Layer Evidence-to-Claim Cascade (`ECAC-5`) plus SHA-256 hash-chain and staleness verification
7. `kill-argument` — Layer-5 two-thread zero-context cross-family Senior AC attack memo and independent adjudication
8. `integrity-forensics` — Span-anchored numeric fidelity, cherry-pick detection, 3-axis citation verification, and `ObligationsLedger`
9. `rebuttal` — `W5` OpenReview rebuttal generator enforced by Coverage, Provenance, and character-limit gates
10. `resubmit` — `W6` isolated cross-venue port with 5-layer double-blind anonymity scan and frozen-BibTeX verification
11. `paper-talk` — `W7` lineage-locked LaTeX Beamer deck (`slides.tex`), HTML slides (`slides.html`), and speaker Q&A notes
12. `research-wiki` — Persistent Markdown + JSON memory of papers, hypotheses, dead ends, experiments, and audited claims
13. `meta-optimize` — Outer-loop harness diagnostics surfacing error classes, pilot pruning ratios, and config recommendations
14. `render-html` — Single-file SHA-256 source-stamped `SHOWCASE.html` report renderer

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
│   ├── discovery/                 # Verbatim Epistemic Conflict Graph (VECG) and SMPR micro-pilot ideation
│   ├── experiments/               # Plan synthesis, CASH self-healing debugger, local sandbox & SSH GPU runners
│   ├── lifecycle/                 # W5 safe rebuttal, W6 5-layer anonymized venue port, W7 Beamer/HTML slides
│   ├── literature/                # Multi-source OpenAlex, arXiv, Semantic Scholar, Crossref, and TF-IDF client
│   ├── llm/                       # Multi-provider router and cold-thread prompt templates
│   ├── manuscript/                # Deterministic SVG/PNG figure renderer and Markdown/LaTeX/BibTeX compiler
│   ├── review/                    # THEMIS stateless cross-family review & empirical ratchet
│   └── wiki/                      # Persistent Research Wiki & TF-IDF dead-end collision memory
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
| `ONEIROS_SSH_HOST` | *(unset)* | Optional remote GPU host for Stage-2 `ssh.py` execution |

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

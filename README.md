<div align="center">

<img src="docs/assets/logo.svg" alt="ExAnte" width="440" />

### A pre-registration-first AI research agent

**Predictions are locked before evidence exists, and no claim may go further than its evidence.**

[![Version](https://img.shields.io/badge/version-2.0.0-1f9e95?style=flat-square)](CHANGELOG.md)
[![Python](https://img.shields.io/badge/python-3.11%2B-3776ab?style=flat-square&logo=python&logoColor=white)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-22303c?style=flat-square)](LICENSE)
[![Tests](https://img.shields.io/badge/tests-pytest-0a9edc?style=flat-square)](tests)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-d7ff64?style=flat-square)](https://github.com/astral-sh/ruff)
[![Offline demo](https://img.shields.io/badge/demo-offline%20%C2%B7%20no%20keys-7b5cc4?style=flat-square)](#quickstart)

**English** · [简体中文](README_zh.md)

</div>

---

Autonomous research agents are good at producing papers. They are less good at making sure the
papers are **true**. ExAnte is built around one rule from experimental science that most AI
scientist systems skip: *decide what would prove you wrong before you look at the data.*

ExAnte (Latin *ex ante*, "before the event") runs a three-stage loop:

1. **Anomaly-grounded conjecture.** Hypotheses must explain a *verified contradiction* in the
   literature, not just recombine a method with a domain.
2. **Ex-ante lock.** Predictions, minimum effects, analysis plan, sample sizes and kill criteria
   are SHA-256 locked and recorded in a hash-chained journal *before any result exists*.
3. **Evidence ledger and claim calibration.** Every statistic is recomputed from raw per-seed
   observations, each prediction gets a deterministic verdict, and every sentence in the final
   report is linted so its wording never claims more than its evidence level allows.

Language models propose. Deterministic code with recorded inputs decides.

<p align="center">
  <img src="docs/assets/framework.png" alt="ExAnte framework: the diagnosed problem (claim inflation) and the proposed three-stage framework" width="100%" />
</p>

<sub>**Figure 1.** *Top:* the three failure modes behind claim inflation in autonomous research
agents. *Bottom:* ExAnte's three stages and the falsification feedback loop. Every component in
the figure corresponds to a module in [`exante/`](exante) (see [Architecture](#architecture)).
Source: [`docs/assets/framework.svg`](docs/assets/framework.svg).</sub>

---

## Contents

- [Why ExAnte](#why-exante)
- [What you get](#what-you-get)
- [How it works](#how-it-works)
  - [Stage 1: Anomaly-grounded conjecture](#stage-1-anomaly-grounded-conjecture)
  - [Stage 2: Ex-ante lock](#stage-2-ex-ante-lock)
  - [Stage 3: Evidence ledger and claim calibration](#stage-3-evidence-ledger-and-claim-calibration)
- [How ExAnte compares](#how-exante-compares)
- [Quickstart](#quickstart)
- [Using ExAnte on a real study](#using-exante-on-a-real-study)
- [CLI reference](#cli-reference)
- [Ledger Console and API](#ledger-console-and-api)
- [Artifacts and the result contract](#artifacts-and-the-result-contract)
- [Configuration](#configuration)
- [Architecture](#architecture)
- [Limitations and non-goals](#limitations-and-non-goals)
- [Roadmap](#roadmap)
- [Development](#development)
- [Citation](#citation) · [License](#license)

---

## Why ExAnte

LLM research agents now generate ideas, write code, run experiments and draft papers end to
end. The weak point is no longer *producing* a paper. It is **claim inflation**: the gap between
what a paper says and what its evidence supports. ExAnte traces claim inflation to three
failure modes, shown in the top half of Figure 1:

| Failure mode | What goes wrong | ExAnte's mechanism |
|---|---|---|
| **A. Derivative conjecture** | Ideas are recombinations ("method X for domain Y") with no evidence that anything needs explaining. They are cheap to produce and rarely informative. | Hypotheses must cite an **anomaly**: a conflict between verified claims from *different* papers. Claims are kept only if their quoted span appears verbatim in the source. |
| **B. Post-hoc hypothesis drift** | Metrics, baselines, seeds or the hypothesis itself change *after* results come in (HARKing, the garden of forking paths). Positive findings then look stronger than they are. | Predictions, minimum effects, the analysis plan and kill criteria are **hash-locked** before any result exists. Every later change becomes a versioned, reported **Deviation**. |
| **C. Evidence–claim gap** | Results get rounded up into prose: one noisy run becomes "significantly outperforms", and negative results quietly disappear. | All statistics are **recomputed** from raw observations. Each sentence carries a `[[P#]]` tag and is **linted** against its evidence level. Negative and Deviation sections are **always generated**. |

The direction is not new. Pre-registration, registered reports and severe testing are
established practice in the empirical sciences. What ExAnte adds is **mechanical enforcement
inside an agent loop**: the agent cannot change its own predictions without leaving a trace,
and its writer cannot outrun its own ledger.

## What you get

- 🧭 **Grounded ideation.** Claim tuples are verified against verbatim quotes, an anomaly graph
  is built deterministically, TF-IDF and BM25 check for novelty and duplicates, a kill test runs
  with a *different-family* adversary, and a Bradley–Terry tournament checks for position bias.
- 🔒 **Tamper-evident commitment.** A pre-registration compiler enforces at least two baselines,
  at least one kill criterion and argv-only commands. An a-priori power analysis sets the number
  of seeds. Canonical JSON is SHA-256 locked, and an append-only hash-chained journal records
  everything.
- 🧪 **Attested execution.** A runner executes only the frozen commands, in a scrubbed
  environment, stamps provenance, journals the SHA-256 of each result file, and refuses
  re-runs.
- 📒 **Deterministic evidence ledger.** One-sided Welch t, a bootstrap CI seeded from the
  digest, Hedges g and Holm correction give four verdicts per prediction and evidence levels
  L0–L4 with monotone caps. The ledger is a pure function of its inputs.
- ✍️ **Calibrated reporting.** The writer's verbs are bounded by evidence level and violations
  are replaced automatically. Reports in Markdown and LaTeX always include *Negative and
  Inconclusive Results* and *Deviations* sections.
- 🔁 **Falsification loop.** When a kill criterion trips, `exante fork` starts a new
  pre-registration on the next surviving hypothesis instead of rescuing the old one.
- ✅ **`exante verify`.** Anyone holding the run folder can re-derive the journal chain, the
  lock, the result files, the ledger and the report.
- 🖥️ **Ledger Console.** A read-only React UI to inspect every stage, CI bars, lint repairs and
  the journal.
- 🔌 **Bring your own models.** Anthropic, OpenAI, DeepSeek, OpenRouter, Ollama or any
  OpenAI-compatible endpoint, configured per role (proposer, adversary, judge, writer).
- 📦 **Small footprint.** Six runtime dependencies. Statistics use only the Python standard
  library, and the tests check them against precomputed SciPy reference values.

---

## How it works

### Stage 1: Anomaly-grounded conjecture

*Code: [`exante/conjecture/`](exante/conjecture), [`exante/literature.py`](exante/literature.py)*

1. **Retrieve.** Papers come from OpenAlex, arXiv and Semantic Scholar, or from an offline corpus
   file (`--corpus`). `extend` adds your own project as a pseudo-paper. `transfer` retrieves both
   a source and a target domain.
2. **Verified claim tuples.** The proposer extracts `(method, setting, metric, direction)`
   tuples, with direction ∈ {improves, degrades, no_effect}. A tuple is **kept only if** its
   `evidence_span` is an exact (whitespace- and case-normalised) substring of the cited paper,
   and that paper exists in the retrieved corpus. Fabricated findings cannot enter the graph.
3. **Anomaly graph.** Claims are grouped by (method, metric) similarity with union-find. A group
   is an *anomaly* when it contains an `improves` claim and a `degrades`/`no_effect` claim from
   **different papers**. With $P$ the pro claims and $C$ the con claims:

   $$\mathrm{severity}(a) \;=\; \frac{2\,\min(|P|,|C|)}{|P|+|C|}\;\cdot\;\log_2\bigl(1+\#\mathrm{papers}(a)\bigr)$$

   Balanced conflicts with broad support rank highest.
4. **Hypotheses.** Each hypothesis must cite at least one existing anomaly id. In `transfer`
   mode it must also cite a source-domain claim id. Ungrounded hypotheses are rejected and
   logged. Novelty is the maximum TF-IDF cosine similarity to the corpus, and BM25 lists the
   closest prior work. Similarity ≥ `EXANTE_DUPLICATE_THRESHOLD` (default 0.55) marks a
   hypothesis as a duplicate.
5. **Kill test.** An adversary from a **different model family** than the proposer tries to kill
   each hypothesis. A `prior_work` kill counts only if every paper it cites exists in the corpus.
   Kills that cite hallucinated papers are recorded as `unverified` and discarded.
6. **Tournament.** The judge compares survivors in pairs, **in both presentation orders**. If the
   two orders disagree, the match counts as a tie, which guards against position bias. Strengths
   are fitted with the Bradley–Terry MM algorithm (Hunter, 2004), with one virtual tie against a
   unit-strength phantom player as a prior:

   $$\pi_i \;\leftarrow\; \frac{W_i + \tfrac12}{\dfrac{1}{\pi_i + 1} \;+\; \sum_{j} \dfrac{n_{ij}}{\pi_i + \pi_j}}$$

   where $W_i$ is the number of wins (ties count ½) and $n_{ij}$ is the number of games between
   $i$ and $j$.

### Stage 2: Ex-ante lock

*Code: [`exante/prereg/`](exante/prereg), [`exante/core/journal.py`](exante/core/journal.py)*

1. **Compile.** The proposer drafts a design from the winning hypothesis, or you write one by
   hand (`--from-file`). The compiler checks it: at least two baselines, unique arms, at least
   one confirmatory prediction, a minimum effect δ > 0 and an expected SD σ > 0 for every
   prediction, at least one kill criterion, α ∈ (0, 0.1], and argv-only commands (shells and
   inline code are rejected).
2. **A-priori power.** For each confirmatory prediction with $d=\delta/\sigma$, planned with
   Bonferroni over $m$ confirmatory predictions (conservative relative to the Holm analysis):

   $$n_k \;=\; \Bigl\lceil 2\,\Bigl(\frac{z_{1-\alpha/m} + z_{1-\beta}}{d_k}\Bigr)^{2} \Bigr\rceil,\qquad \text{seeds/arm} = \max\bigl(\max_k n_k,\ \texttt{min\_seeds}\bigr)$$

   If any $n_k$ exceeds `max_seeds` the design is rejected. The fix is an honest, larger δ, not
   fewer seeds.
3. **Lock.** The reviewed draft is serialised as canonical JSON and SHA-256 hashed into
   `stage2/prereg.v1.json` and `stage2/LOCK.json`, and `prereg.locked` is journaled. Every read
   re-hashes the file, and any mismatch is a hard error.
4. **Journal.** Each event is chained as
   $e_t = \mathrm{SHA256}(e_{t-1} \,\Vert\, \mathrm{seq}_t, \mathrm{event}_t, \mathrm{payload}_t)$.
   Editing, reordering or deleting an entry breaks the chain. Truncating the tail cannot be
   detected locally, so `verify` prints the head digest for you to publish or store elsewhere.
5. **Amend.** `exante amend` creates version *n+1*, and every difference is recorded as a
   Deviation in the report. **After results exist**, added or changed predictions are demoted to
   exploratory, predictions can no longer be removed, and loosening the analysis (α, arms, kill
   criteria) demotes *every* prediction.
6. **Result channels.** Either the **attested runner** executes the frozen commands
   (`exante run`), or you **ingest** external result files (`exante ingest`). Ingested files are
   never attested, so claims based on them are capped at L3.

### Stage 3: Evidence ledger and claim calibration

*Code: [`exante/ledger/`](exante/ledger)*

1. **Untrusted ingest.** A result file is used only if it is journaled, unmodified, and bound to
   a locked digest. It must contain raw `{arm, metric, seed, value}` observations. Producer
   p-values, verdicts, levels and "attested" flags are ignored. Duplicate keys inside one file
   are dropped, and across files the first journaled observation wins. See
   [`docs/RESULT_CONTRACT.md`](docs/RESULT_CONTRACT.md).
2. **Recomputed statistics.** For a prediction "treatment beats comparator on a metric by at
   least δ", the directed difference is $\Delta$. Each prediction gets a one-sided Welch *t* test,
   a $(1-\alpha)$ percentile bootstrap CI (seeded from the prereg digest and the prediction id,
   so it is reproducible), Hedges *g*, and a Holm adjustment across confirmatory predictions.
3. **Verdicts.** Checked in this order:

   | Verdict | Rule |
   |---|---|
   | `missing` | fewer than 2 observations in either arm |
   | `refuted` | $\mathrm{CI}_{hi}(\Delta) < \delta$: the pre-registered smallest effect of interest is excluded, **including significant but trivial effects** |
   | `corroborated` | $p_{\mathrm{Holm}} < \alpha$ **and** $\mathrm{CI}_{lo}(\Delta) > 0$ |
   | `inconclusive` | anything else |

   Kill criteria trip when their prediction is refuted or when `mean(arm, metric) <op> value`
   holds. Any tripped kill criterion makes the run outcome **falsified**.
4. **Evidence levels.** The claim level of each entry is the minimum over all caps that apply:

   | Level | Allowed verbs | Required |
   |---|---|---|
   | **L4** | establishes, demonstrates | confirmatory · corroborated · attested · powered · complete provenance |
   | **L3** | indicates, shows | as L4, but external (unattested) results |
   | **L2** | suggests, is consistent with | fewer observations than planned seeds, or incomplete provenance |
   | **L1** | "in this exploratory analysis we observe" | exploratory prediction, or synthetic demo data |
   | **L0** | was refuted / inconclusive / could not be evaluated | verdict ≠ corroborated |

5. **Claim linter.** The writer LLM drafts only the abstract, introduction and discussion, and
   must tag every empirical sentence with `[[P#]]`. A sentence fails the lint if its strongest
   phrase needs a higher level than its weakest cited entry licenses, if it is untagged but
   makes a claim at L2 or above, or if it uses an always-forbidden word (*prove*, *guarantee*,
   …). Failing sentences are **replaced** with a deterministic sentence generated from the
   ledger. A negation window prevents false positives such as "does *not* outperform".
6. **Report and verify.** Everything except the narrative is generated from locked artifacts:
   the pre-registration table, the results table with CIs, the forced *Negative and Inconclusive
   Results* and *Deviations* sections, and a provenance appendix. `exante verify` checks the
   journal chain, the lock, every result file hash, recomputes the ledger and compares digests,
   and checks that the report matches the journal and the **current** ledger.

---

## How ExAnte compares

ExAnte covers a different part of the research loop than most AI scientist systems. It is a
**discipline layer**, not a replacement for open-ended exploration. The table is a qualitative
summary based only on each project's **public paper or README**. "Not documented" means we found
no description of the feature, not that it is impossible. Corrections are welcome.

| | [AI Scientist-v2](https://github.com/SakanaAI/AI-Scientist-v2) | [Agent Laboratory](https://github.com/SamuelSchmidgall/AgentLaboratory) | [AI co-scientist](https://arxiv.org/abs/2502.18864) (Google) | [POPPER](https://github.com/snap-stanford/POPPER) | [DeepScientist](https://github.com/ResearAI/DeepScientist) | **ExAnte** |
|---|---|---|---|---|---|---|
| Primary goal | End-to-end paper generation via agentic tree search | Research assistant: literature → experiments → report, with co-pilot mode | Multi-agent hypothesis generation and research proposals | Statistically rigorous validation of a given free-form hypothesis | Long-horizon, goal-driven discovery framed as Bayesian optimisation | Hypothesis-to-report loop where every claim is bounded by locked, recomputed evidence |
| Where hypotheses come from | LLM ideation with literature novelty check | Human-provided idea | Generate–debate–evolve agents with an Elo tournament | Given as input | Findings memory plus optimisation over ideas | Verified **cross-paper contradictions** (anomaly graph) plus a cross-family kill test and a BT tournament |
| Predictions hash-locked before results | Not documented | Not documented | Not documented | Each falsification test is designed before it is run | Not documented | **Yes**: SHA-256 lock, hash-chained journal, versioned Deviations |
| Statistics recomputed by the system from raw data | Agent-written experiment code | Agent-written experiment code | n/a (wet-lab validation by collaborators) | Test agents compute p-values | Agent-run evaluations | **Yes**: producer statistics ignored |
| Error control | Not documented | Not documented | n/a | **Sequential e-value testing with Type-I control** | Not documented | Fixed-n power analysis, Holm correction, minimum-effect refutation |
| Prose bounded by evidence strength | LLM/VLM reviewer | LLM reviewer | Not applicable | Not applicable | Not documented | **Deterministic linter** plus forced negative-results section |
| Independent re-verification | Logs | Logs | Not documented | Not documented | Not documented | `exante verify` re-derives everything from disk |
| Openly available | Yes | Yes | No (trusted-tester programme) | Yes | Yes | Yes (MIT) |

**Takeaways.** POPPER is the closest in spirit and has *stronger* sequential error control.
ExAnte's fixed-n design is simpler, and adding e-values is on the [roadmap](#roadmap).
AI Scientist-v2 and DeepScientist explore much larger idea spaces and write their own
experiment code. ExAnte deliberately leaves experiment code to you (or to those systems) and
concentrates on making their outputs *auditable*.

---

## Quickstart

Requires Python ≥ 3.11 (CI uses 3.12) and, for the UI, Node.js ≥ 22.18.

```bash
git clone https://github.com/appleweiping/ExAnte.git
cd ExAnte
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"

exante demo          # offline, deterministic, no API keys, no network
```

The demo runs the **whole loop on synthetic data**: 8 generated papers, a scripted LLM for every
role, and a toy experiment executed by the real attested runner. It exists to show the mechanics,
**not** to report a finding. Every artifact is stamped `SYNTHETIC DEMO`, and the ledger caps
every claim at L1. Actual output (run ids and digests will differ on your machine):

```text
SYNTHETIC DEMO — illustrates the mechanics; not a scientific finding.
run       20261205-synthetic-demo-reranking-in-rag-4b39ac
locked    sha256:374bf80d5ee27932…
  P1   corroborated  L1 · exploratory
  P2   refuted       L0 · no claim
  P3   corroborated  L1 · exploratory
  K1   kill criterion tripped
  K2   kill criterion not_tripped
outcome   falsified
report    exante_runs/20261205-synthetic-demo-reranking-in-rag-4b39ac/stage3/report/report.md
lint      1 over-strong sentence(s) repaired
verify    ok  head sha256:803c8a7a581ef883…
```

Two things in this output are deliberate:

- **P2 is "refuted" even though its p-value is tiny.** The synthetic effect is real but smaller
  than the pre-registered minimum effect δ = 0.03 (its CI upper bound is below δ). Because kill
  criterion K1 is tied to P2, the run is **falsified**. ExAnte reports that result instead of
  quietly dropping P2.
- **The scripted writer over-claims on purpose.** It writes "Together these results demonstrate
  a state-of-the-art method [[P1]]." The linter flags it (`'demonstrate' needs L4 but the cited
  evidence licenses L1`) and replaces it with a ledger sentence. The repair is recorded in
  `stage3/report/lint.json`.

Then explore the run:

```bash
exante runs                       # list runs
exante show <run_id>              # hypotheses, kills, tournament ranking
exante graph <run_id>             # anomaly graph as Mermaid
exante verify <run_id>            # re-derive every digest (exit 1 on failure)
exante serve                      # Ledger Console + read-only API on port 8765
```

To try tamper detection, edit any number in `stage3/ledger.json` or any sentence in `report.md`
and run `exante verify` again.

## Using ExAnte on a real study

```bash
cp .env.example .env              # add the keys for the providers you use
exante status                     # roles, model families, cross-family rule, thresholds

# Stage 1: pick one entry point
exante discover "reranking in retrieval-augmented generation"
exante extend "long-context QA" --method "my retriever" --results "…" --limitations "…"
exante transfer "conformal prediction" "LLM-based recommendation"

# Stage 2
exante preregister <run_id>       # LLM draft → stage2/draft.json (validated, power-planned)
$EDITOR exante_runs/<run_id>/stage2/draft.json   # review it: this is the moment that matters
exante lock <run_id>

# Stage 3
exante run <run_id> --project-root ../my-experiments   # attested
# or: exante ingest <run_id> results/*.json            # external, capped at L3
exante score <run_id>
exante report <run_id>            # Markdown + LaTeX in stage3/report/
exante verify <run_id>

# If a kill criterion tripped:
exante fork <run_id> --hypothesis h3
```

**Bring your own hypothesis.** Skip Stage 1 with `exante init "My study"` and then
`exante preregister <run_id> --from-file design.json --lock`. A design file looks like this
(fields as accepted by [`compiler.py`](exante/prereg/compiler.py); the values are placeholders):

```json
{
  "hypothesis": "Adaptive reranking beats never and always reranking on answer accuracy.",
  "rationale": "Published results disagree; a context-length moderator would explain both.",
  "treatment": "rerank_adaptive",
  "baselines": ["no_rerank", "rerank_fixed"],
  "metrics": ["accuracy"],
  "datasets": ["my-dataset-v2"],
  "alpha": 0.05,
  "power": 0.8,
  "predictions": [
    {"id": "P1", "statement": "rerank_adaptive beats rerank_fixed on accuracy by at least 0.02",
     "metric": "accuracy", "treatment": "rerank_adaptive", "comparator": "rerank_fixed",
     "direction": "greater", "min_effect": 0.02, "expected_sd": 0.03, "confirmatory": true}
  ],
  "kill_criteria": [
    {"id": "K1", "description": "the moderator account is falsified if P1 is refuted", "prediction_id": "P1"}
  ],
  "commands": [{"id": "main", "argv": ["python", "run_experiment.py"], "timeout_s": 3600}]
}
```

Your experiment reads `EXANTE_SEEDS`, `EXANTE_ARMS` and `EXANTE_METRICS` and writes
`{"observations": [{"arm", "metric", "seed", "value"}, …]}` to `EXANTE_OUTPUT`. See
[`toy_experiment.py`](exante/demo/toy_experiment.py) for a short, complete example.

## CLI reference

| Command | Stage | What it does |
|---|---|---|
| `exante demo` | all | Offline synthetic end-to-end run (no keys, no network) |
| `exante discover <domain> [--corpus F] [--title T]` | 1 | Retrieve → claims → anomalies → hypotheses → kill tests → tournament |
| `exante extend <domain> --method M [--results R] [--limitations L]` | 1 | Same, grounded in your own project |
| `exante transfer <source> <target>` | 1 | Hypotheses must cite a target anomaly **and** a source-domain claim |
| `exante init <title>` | – | Create a run without Stage 1 |
| `exante preregister <run> [--hypothesis H] [--from-file F] [--lock]` | 2 | Compile a validated, power-planned draft |
| `exante lock <run>` | 2 | Hash-lock the draft as version 1 |
| `exante amend <run> --file F --reason R` | 2 | Version n+1, each change recorded as a Deviation |
| `exante run <run> --project-root DIR [--only ID…]` | 3 | Execute the frozen commands under the attested runner |
| `exante ingest <run> FILES…` | 3 | Ingest external result files (unattested, ≤ L3) |
| `exante score <run> [--json]` | 3 | Recompute statistics and build the ledger |
| `exante report <run> [--offline]` | 3 | Ledger-bounded report (`--offline` uses a template narrative) |
| `exante verify <run> [--json]` | – | Re-derive every digest; exit 1 on failure, 2 on error |
| `exante fork <run> --hypothesis H` | loop | New run on another surviving hypothesis |
| `exante runs` · `show <run>` · `graph <run> [--format mermaid\|json]` | – | Inspect runs |
| `exante status [--json]` · `version` | – | Configuration (secrets never printed) and version |
| `exante serve [--host H] [--port P]` | – | Read-only API plus Ledger Console |

## Ledger Console and API

`exante serve` starts a **read-only** FastAPI app (interactive docs at `/api/docs`). If
`ui/dist` has been built, it also serves the Ledger Console:

```bash
npm --prefix ui ci && npm --prefix ui run build
exante serve --port 8765
```

The console shows the runs list, a three-stage progress strip, anomalies and the tournament,
pre-registration versions and Deviations, a ledger table with CI bars against 0 and δ, the
report with each lint repair shown side by side, the journal timeline, and a re-run button for
verification.

| Endpoint | Returns |
|---|---|
| `GET /api/status` | version, roles and families, thresholds (no secrets) |
| `GET /api/runs` · `/api/runs/{id}` | run list · run metadata and stage completion |
| `GET /api/runs/{id}/graph` · `/hypotheses` | anomaly graph · hypotheses, kills, tournament |
| `GET /api/runs/{id}/prereg` | draft, locked versions, Deviations |
| `GET /api/runs/{id}/ledger` · `/report` | evidence ledger · report Markdown and lint record |
| `GET /api/runs/{id}/journal` · `/verify` | journal entries · live verification |

For development, `npm --prefix ui run dev` serves the UI on port 5173 and proxies `/api` to
port 8765.

## Artifacts and the result contract

```text
exante_runs/<run_id>/
├── run.json                    run metadata (title, mode, status, outcome, digests, synthetic flag)
├── journal.jsonl               append-only, hash-chained event log (incl. configured models)
├── stage1/  corpus.json · claims.json · anomaly_graph.json · hypotheses.json · tournament.json
├── stage2/  draft.json · prereg.v1.json [· prereg.v2.json … · DEVIATIONS.json] · LOCK.json
└── stage3/  results/*.json · ledger.json · report/{report.md, report.tex, lint.json}
```

Result files follow **result contract 2.0**: raw per-seed observations bound to a locked
`prereg_digest`, with optional provenance (`code_revision`, `working_tree_dirty`,
`config_digest`, `dataset_version`). The full schema, the ignored fields, the duplicate policy
and the runner environment are in [`docs/RESULT_CONTRACT.md`](docs/RESULT_CONTRACT.md).

## Configuration

Everything is configured through environment variables, optionally loaded from `.env` (see
[`.env.example`](.env.example)). `exante status` shows the resolved configuration without
revealing keys.

| Variable | Default | Meaning |
|---|---|---|
| `EXANTE_PROPOSER_MODEL` | `anthropic:claude-sonnet-4-6` | claims, hypotheses, pre-registration drafts |
| `EXANTE_ADVERSARY_MODEL` | `openai:gpt-5` | kill tests (must be a different family from the proposer) |
| `EXANTE_JUDGE_MODEL` | `deepseek:deepseek-chat` | tournament judge (must be a different family from the proposer) |
| `EXANTE_WRITER_MODEL` | `anthropic:claude-sonnet-4-6` | report narrative (always linted) |
| `EXANTE_ALLOW_SAME_FAMILY` | `0` | `1` disables the cross-family rule (recorded in the journal) |
| `ANTHROPIC_API_KEY`, `OPENAI_API_KEY`, `DEEPSEEK_API_KEY`, `OPENROUTER_API_KEY` | – | only for providers you reference |
| `EXANTE_COMPAT_BASE_URL`, `EXANTE_COMPAT_API_KEY` | – | any OpenAI-compatible endpoint, as provider `compat` |
| `EXANTE_OPENALEX_MAILTO`, `SEMANTIC_SCHOLAR_API_KEY` | – | polite-pool contact and an optional S2 key |
| `EXANTE_HOME` | `./exante_runs` | where runs are stored |
| `EXANTE_ALPHA` · `EXANTE_POWER` | `0.05` · `0.8` | significance level and target power |
| `EXANTE_MIN_SEEDS` · `EXANTE_MAX_SEEDS` | `5` · `100` | seed bounds for the power analysis |
| `EXANTE_MIN_BASELINES` | `2` | minimum number of baselines |
| `EXANTE_DUPLICATE_THRESHOLD` | `0.55` | TF-IDF similarity above which a hypothesis counts as a duplicate |
| `EXANTE_PAPERS_PER_QUERY` · `EXANTE_MAX_HYPOTHESES` | `12` · `6` | retrieval and generation budgets |
| `EXANTE_BOOTSTRAP_RESAMPLES` | `4000` | bootstrap resamples |

Model specs have the form `provider:model`, where provider is one of `anthropic`, `openai`,
`deepseek`, `openrouter`, `ollama` or `compat`. The model family is inferred from the model name
(for example `claude-*` → anthropic, `gpt-*`/`o3*` → openai, `qwen*` → qwen), so routing
`openrouter:anthropic/claude-…` as the adversary is still caught.

## Architecture

```text
exante/
├── cli.py · api.py · service.py      CLI (Typer), read-only API (FastAPI), shared orchestration
├── config.py                         env-driven settings, roles, model families
├── literature.py · textutil.py       OpenAlex / arXiv / S2 clients, TF-IDF, BM25, stemming
├── core/                             canonical JSON, hash-chained journal, models, workspace, redaction
├── llm/                              Anthropic + OpenAI-compatible backends, prompts, ScriptedLLM
├── conjecture/                       Stage 1: claims · anomaly · hypotheses · tournament · pipeline
├── prereg/                           Stage 2: compiler · power · lock · runner
├── ledger/                           Stage 3: ingest · stats · scorer · calibrator · writer · verify
└── demo/                             synthetic corpus, design and toy experiment for `exante demo`
ui/                                   Ledger Console (React 19 + Vite), reads /api only
tests/                                unit, integration and end-to-end tests (pytest)
docs/                                 result contract, logo, framework figure (SVG source + PNG)
```

## Limitations and non-goals

ExAnte enforces process. It cannot make a bad experiment good. Specifically:

- **A lock proves the order of events only within the run folder.** The journal is local. To
  prove *when* you committed, publish the head digest printed by `exante verify` somewhere
  external (a commit, a registry, an email). Truncating the journal tail cannot be detected
  without that external anchor.
- **Attested does not mean correct.** The runner proves *which* frozen command produced a file,
  in which code revision. It does not prove the experiment code is bug-free or the dataset
  appropriate.
- **The statistics are deliberately narrow.** The analysis covers two-arm, per-seed comparisons
  with a fixed-n design. There are no sequential or e-value designs yet, no hierarchical models
  and no paired tests. A wrong σ guess gives a wrong sample size, and the ledger reports this as
  `underpowered` (≤ L2).
- **The linter is lexical and English-only.** It is conservative and transparent, not a semantic
  judge. A determined writer could paraphrase around it. That is why the numbers and the
  negative-results sections are not written by the LLM at all.
- **LLM judgment still shapes Stage 1.** Verbatim checks and cross-family rules limit
  hallucination and self-preference, but the choice of hypothesis is still a model's choice.
- **Non-goals:** writing experiment code, replacing peer review, or producing papers fast.

## Roadmap

- [ ] Anytime-valid sequential designs (e-values), so experiments can stop early without
      inflating error.
- [ ] Paired and hierarchical analyses (per-dataset × per-seed).
- [ ] External anchoring of the journal head (signed git tags, timestamping services).
- [ ] Adapters that let other agents' experiment code run under the attested runner.
- [ ] A semantic second pass for the claim linter (it may only *lower* levels, never raise them).

## Development

```bash
python -m pip install -e ".[dev]"
make verify        # pytest, ruff check + format, release scan, UI lint/build/audit, pip-audit
```

Contributor and agent rules, including invariants that must not be weakened, are in
[`AGENTS.md`](AGENTS.md). The release history is in [`CHANGELOG.md`](CHANGELOG.md). ExAnte 2.0.0 is
a clean-slate rewrite of an earlier evidence-gated research workbench, and the changelog
explains what changed and which errors were corrected.

## Citation

```bibtex
@software{exante2026,
  author  = {Yan, Weiping},
  title   = {ExAnte: a pre-registration-first AI research agent},
  year    = {2026},
  version = {2.0.0},
  url     = {https://github.com/appleweiping/ExAnte}
}
```

See also [`CITATION.cff`](CITATION.cff).

## License

[MIT](LICENSE)

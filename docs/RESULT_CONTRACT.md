# ExAnte Result Contract 2.0

Result files are **untrusted input**. A file existing does not prove an experiment ran, and
anything a producer writes about its own statistics, verdicts or trustworthiness is ignored.
ExAnte only accepts raw per-seed observations bound to a locked pre-registration, then
recomputes every statistic itself (`exante/ledger/ingest.py`, `exante/ledger/scorer.py`).

## Two channels

| Channel | How a file enters | Attested? | Highest claim level |
|---|---|---|---|
| Attested runner | `exante run <run_id> --project-root <dir>` executes the commands frozen in the lock and writes the envelope itself | yes: the file's SHA-256 is recorded in a `run.completed` journal entry | L4 |
| External file | `exante ingest <run_id> <file.json>` validates and copies the file into the run | no, never (a self-declared `attestation` block is ignored) | L3 |

A file is used only if it is journaled (`run.completed` or `results.ingested`) **and** its bytes
still hash to the journaled SHA-256. Files dropped into `stage3/results/` by hand, or edited
after journaling, are reported and ignored.

## Schema

```json
{
  "schema_version": "2.0",
  "run_id": "20260101-my-study-1a2b3c",
  "prereg_digest": "sha256:<64 hex of the locked pre-registration version>",
  "prereg_version": 1,
  "provenance": {
    "code_revision": "3f9c2e1",
    "working_tree_dirty": false,
    "config_digest": "sha256:<64 hex>",
    "dataset_version": "my-dataset-v2"
  },
  "observations": [
    {"arm": "treatment_arm", "metric": "accuracy", "seed": 0, "value": 0.713},
    {"arm": "baseline_arm",  "metric": "accuracy", "seed": 0, "value": 0.698}
  ]
}
```

| Field | Rule |
|---|---|
| file | ≤ 5 MiB, strict UTF-8 JSON, no `NaN`/`Infinity`, top level is an object |
| `schema_version` | exactly `"2.0"` |
| `run_id` | must equal the run the file is ingested into |
| `prereg_digest` | must equal the digest of a **locked** version, so results cannot be produced against an unregistered design |
| `prereg_version` | optional; if present it must agree with `prereg_digest` |
| `observations` | non-empty list, ≤ 200 000 rows; `arm` and `metric` must be registered in that version; `seed` is a non-negative integer; `value` is a finite number |
| `provenance` | optional; *complete* only if `code_revision` is a 7–64 char hex revision, `working_tree_dirty` is not `true`, `config_digest` is a `sha256:` digest and `dataset_version` is not a placeholder (`unknown`, `latest`, `n/a`, …). Incomplete provenance caps claims at L2 |

### Ignored fields

`statistics`, `p_value`, `confidence_interval`, `verdict`, `level` and `attestation` are never
read. When present they produce a warning that is journaled with the ingest.

## Version binding

A prediction added or changed in pre-registration version *v* (its `added_in_version`) only
uses observations from files bound to version ≥ *v*. Evidence collected under an older design
cannot be reused to support a prediction written later.

## Duplicates (anti-cherry-picking)

* Within one file, an `(arm, metric, seed)` key that appears more than once is ambiguous, and
  every copy is dropped.
* Across files, the **first journaled** observation for a key wins. Later files can add new
  seeds but cannot overwrite existing evidence.
* The runner refuses to re-run a command that already completed for the same pre-registration
  version. To run it again you have to `exante amend`, and the amendment is reported as a
  Deviation.

## Runner environment

The attested runner starts each frozen command with `shell=False`, stdin closed, a per-command
timeout, the working directory confined to `--project-root`, and an environment with secret-like
variables removed. The command receives:

| Variable | Meaning |
|---|---|
| `EXANTE_OUTPUT` | path where the command writes `{"observations": [...]}` |
| `EXANTE_SEEDS` | comma-separated seeds (`seeds_per_arm` from the power analysis) |
| `EXANTE_ARMS` | comma-separated registered arms |
| `EXANTE_METRICS` | comma-separated registered metrics |
| `EXANTE_PREREG_DIGEST` | digest of the locked version being executed |
| `EXANTE_PREREG_VERSION` | its version number |

The experiment writes only observations. The runner wraps them in the envelope above and
stamps the digest, git revision and dirty flag, config digest, stdout/stderr digests and timing.
It then journals the file's SHA-256. A non-zero exit, or a run that writes no observations, is
journaled as a failure and produces no evidence.

A minimal compatible experiment is [`exante/demo/toy_experiment.py`](../exante/demo/toy_experiment.py).

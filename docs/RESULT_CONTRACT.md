# Oneiros Result Contract 1.0

Oneiros treats every experiment output file as untrusted raw input. Statistics, confidence intervals, multiplicity-adjusted p-values, and empirical ratchet decisions are always recomputed by `oneiros/experiments/runner.py` and `oneiros/core/stats.py` directly from raw per-seed observations.

---

## Execution Channels

| Channel | Entry Command | Provenance | Attestation |
| --- | --- | --- | --- |
| Local Self-Healing Sandbox | `oneiros run <run_id>` | Pre-run AST + cross-family cold code audit, M0 single-seed sanity check, scrubbed subprocess environment, script SHA-256 recorded | `attested = true` |
| Remote SSH GPU Dispatcher | `oneiros run <run_id> --ssh` | Script staged over `scp`, executed on remote GPU host with explicit seed list, SHA-256 recorded | `attested = true` |
| External Cluster File | `oneiros ingest <run_id> <results.json>` | Schema and arm/metric completeness validated locally; source bytes SHA-256 recorded | `attested = false` |

---

## Output JSON Schema (`ONEIROS_OUTPUT`)

Experiment scripts executed by Oneiros receive `ONEIROS_SEEDS` (comma-separated non-negative integers, e.g. `0,1,2,3,4`) and `ONEIROS_OUTPUT` (destination JSON path) via environment variables, and emit:

```json
{
  "observations": [
    {
      "arm": "ds_cats_proposed",
      "seed": 0,
      "metrics": {
        "selective_acc_80": 0.8942,
        "aurc": 0.0615,
        "ece": 0.0318
      }
    },
    {
      "arm": "global_temp_scaling",
      "seed": 0,
      "metrics": {
        "selective_acc_80": 0.8014,
        "aurc": 0.1184,
        "ece": 0.0842
      }
    }
  ],
  "dataset_summary": "Train (n=400), clean calibration (n=200), shifted test (n=360) across mild and severe shift regimes."
}
```

### Mandatory Validation Rules

1. Strict UTF-8 JSON without `NaN` or `Infinity` values.
2. `observations` must be a non-empty list covering `treatment_arm` and registered `baseline_arms`.
3. Every `metrics` entry must include `primary_metric` with finite numeric values (`bool` values are rejected).
4. Scripts executed under `oneiros run` must pass Layer 1 `experiment-audit` (`oneiros/assurance/eval_audit.py`):
   - Zero `TODO` / `FIXME` / `NotImplementedError` stubs.
   - Explicit deterministic seed initialization (`random.Random` / `.seed`).
   - Zero forbidden network/shell/dynamic-execution calls (`subprocess`, `socket`, `httpx`, `requests`, `eval`, `exec`).
   - Zero test-split parameter updates (label leakage guard).

---

## Recomputed Ledger (`stage2/ledger.json`)

From raw `observations`, Oneiros computes:

- Per-arm sample mean and sample standard deviation across seeds.
- Directed one-sided Welch $t$-statistic and Student-$t$ survival tail $p$-value.
- Deterministic percentile bootstrap 95% confidence interval (`2000` resamples seeded by `SHA-256(run_id:claim_id)`).
- Small-sample-corrected Hedges $g$ effect size.
- Step-down Holm–Bonferroni multiplicity adjustment across baseline comparisons.
- **Empirical Ratchet**: when a revision re-runs an existing plan without increasing seed coverage, a regression in primary treatment performance is rejected (`ratchet_accepted = false`) and logged into the Research Wiki dead-end registry.

---
name: experiment-bridge
description: Workflow 2 (W2) — Synthesize runnable multi-arm and ablation Python scripts, audit AST/eval integrity before compute, self-heal crashes, and execute locally or via SSH GPU with an empirical ratchet.
---

# Self-Healing Experiment Bridge (`/experiment-bridge`)

## Workflow Steps

1. Synthesize the multi-arm experiment suite (or mount an existing repo):
   ```bash
   oneiros bridge <run_id> [--mount-repo /path/to/repo]
   ```
2. Audit the generated script with MCP `oneiros_audit_script` (zero `TODO` stubs, deterministic seed control, strict train/val/test separation, zero forbidden imports).
3. Run M0 single-seed sanity check, error-class self-healing repair, and full multi-seed evaluation:
   ```bash
   oneiros run <run_id> [--seeds 8] [--ssh]
   ```
   Or ingest external cluster outputs under Result Contract 1.0:
   ```bash
   oneiros ingest <run_id> /path/to/results.json
   ```
4. Inspect `stage2/ledger.json` for Welch $t$, 95% bootstrap CIs, Hedges $g$, Holm-adjusted $p$-values, and `ratchet_accepted`.

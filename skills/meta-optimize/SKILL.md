---
name: meta-optimize
description: Outer-loop harness diagnostics over persistent Research Wiki and hash-chained event logs to surface dead-end patterns, repair bottlenecks, and reviewer-gated configuration updates.
---

# `/meta-optimize` — Outer-Loop Harness Diagnostics

## CLI Counterpart

```bash
oneiros wiki --diagnose
```

## Workflow

1. **Passive Trace Ingestion**: Reads `events.jsonl` journals and `.wiki/{experiments,dead_ends,claims}` across completed runs.
2. **Bottleneck Attribution**: Aggregates self-healing error classes (`syntax_or_import`, `timeout_or_resource`, `output_contract_mismatch`, `audit_integrity_violation`), pilot pruning ratios, and review score plateaus.
3. **Reviewer-Gated Recommendations**: Emits concrete, user-approved recommendations for effort presets, pilot seed counts, and prompt constraints without silently mutating standing assurance gates.

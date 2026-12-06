---
name: assurance-audit
description: Cross-cutting 4-Layer Assurance Cascade (experiment-audit -> result-to-claim -> paper-claim-audit -> citation-audit) plus hash-chained journal verification.
---

# 4-Layer Assurance Audit (`/assurance-audit`)

Run this skill before treating any manuscript, rebuttal, or slide deck as submission-ready.

## The Four Layers

1. **Layer 1 (`experiment-audit`)**: Static Python AST analyzer + cross-family cold code audit verifying deterministic seed control, strict split separation, and SHA-256 script identity.
2. **Layer 2 (`result-to-claim`)**: Recomputes Welch $t$, bootstrap CIs, Hedges $g$, and Holm $p$-values from raw observations into `stage3/claim_lineage.json`.
3. **Layer 3 (`paper-claim-audit`)**: Narrows unbounded proof/universal language to finite-seed empirical scope and verifies every `[claim:C#]` tag.
4. **Layer 4 (`citation-audit`)**: Confirms every cited reference exists in the retrieved literature corpus and emits verified BibTeX.

## Command

```bash
oneiros audit <run_id>
```

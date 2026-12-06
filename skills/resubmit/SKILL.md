---
name: resubmit
description: Workflow 6 (W6) — Port an audited manuscript to a new conference in an isolated directory under frozen-BibTeX and 5-layer double-blind anonymity checks.
---

# Isolated Venue Resubmit (`/resubmit`)

## Hard Constraints

- Never modifies the original `stage3/manuscript/` submission directory; writes exclusively to `stage3/lifecycle/resubmit_<venue>/`.
- `references.bib` SHA-256 must remain identical (`frozen_bib_intact`).
- Passes all 5 double-blind anonymity checks (author block, GitHub URLs, institutional emails, Overleaf links, identifying acknowledgements).

## Command

```bash
oneiros resubmit <run_id> --venue NeurIPS
```

---
name: rebuttal
description: Workflow 5 (W5) — Draft safe, character-bounded OpenReview author rebuttals enforced by Coverage, Provenance, and Commitment gates.
---

# Safe Author Rebuttal (`/rebuttal`)

## Three Mandatory Gates

1. **Coverage**: Every reviewer concern ID must map to an explicit point-by-point response.
2. **Provenance**: Every quantitative defense must reference verified `C#` lineage entries from `stage3/claim_lineage.json`.
3. **Commitment & Character Budget**: Never promise unexecuted future experiments ("we will run in camera-ready"), and keep `OPENREVIEW_PASTE.txt` strictly within the venue character limit.

## Command

```bash
oneiros rebuttal <run_id> [--reviews reviews.txt] --venue ICML --char-limit 5000
```

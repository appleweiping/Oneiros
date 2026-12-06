---
name: paper-talk
description: Workflow 7 (W7) — Generate LaTeX Beamer slides, standalone HTML slide decks, speaker notes, and evidence-bounded Q&A preparation from an audited run.
---

# Conference Talk & Slides (`/paper-talk`)

## Command

```bash
oneiros talk <run_id> --venue ICLR
```

Produces `stage3/lifecycle/slides.tex`, `stage3/lifecycle/slides.html`, and `stage3/lifecycle/SPEAKER_NOTES.md` without introducing claims outside `stage3/claim_lineage.json`.

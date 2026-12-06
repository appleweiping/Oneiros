---
name: paper-writing
description: Workflow 4 (W4) — Compile deterministic SVG/PNG figures, Claim-Evidence Lineage Matrix, Markdown + LaTeX + BibTeX manuscript, and run the 4-Layer Assurance Cascade.
---

# Lineage-Locked Paper Writing (`/paper-writing`)

## Workflow Steps

1. Ensure `stage2/ledger.json` is finalized.
2. Compile figures, lineage matrix, Markdown + LaTeX manuscript, verified `references.bib`, and run all 4 assurance layers:
   ```bash
   oneiros write <run_id> --venue ICLR
   ```
3. Verify zero audit failures:
   ```bash
   oneiros audit <run_id>
   ```
4. Artifacts produced under `stage3/manuscript/`:
   - `paper.md`, `paper.tex`, `references.bib` (and `paper.pdf` when `pdflatex` is installed)
   - `figures/fig1_primary_comparison.svg`, `fig2_calibration_risk.svg`, `fig3_review_trajectory.svg`
   - `prose_repairs.json` and `../assurance.json`

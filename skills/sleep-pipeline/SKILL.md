---
name: sleep-pipeline
description: Run the end-to-end Oneiros overnight autonomous research pipeline (W1 gap discovery and micro-pilots -> W2 self-healing experiments -> W3 cold-thread cross-family review -> W4 lineage-locked paper and 4-layer assurance -> W5-W7 rebuttal, resubmit, and talk).
---

# Oneiros Overnight Sleep Pipeline (`/sleep-pipeline`)

Use this skill when the user wants an autonomous overnight research run from a problem direction to an audited manuscript and post-submission package.

## Non-Negotiable Invariants

1. **Cross-Family Reviewer Independence**: Executor and Critic/Reviewer/Auditor must belong to distinct model lineages (`oneiros doctor` verifies this before launch).
2. **Stateless Cold-Thread Review**: Every review and audit pass runs in a zero-history thread reading raw artifacts directly.
3. **Real Execution Only**: Never fabricate metrics, baselines, or BibTeX entries. All claims map to `stage2/ledger.json` digests.

## Execution Protocol

1. Verify environment readiness:
   ```bash
   oneiros doctor
   ```
2. Launch the full autonomous pipeline:
   ```bash
   oneiros sleep "<research topic>" --venue ICLR --resubmit-venue NeurIPS
   ```
3. Re-verify the completed run independently:
   ```bash
   oneiros audit <run_id>
   ```
4. Inspect `SHOWCASE.html` and `stage3/manuscript/paper.md`, and surface any scope boundaries from `stage3/assurance.json` to the user.

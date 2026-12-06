---
name: integrity-forensics
description: Span-anchored numeric fidelity, seed cherry-picking, 3-axis citation verification, and append-only SHA-bound Obligations Ledger preventing silent span-deletion laundering.
---

# `/integrity-forensics` — Forensic Audit & Append-Only Obligations Gate

## Purpose

Executes reviewer-side scientific integrity forensics (`oneiros.assurance.forensics`) across code, raw result envelopes, manuscript prose, and bibliography:

1. **Numeric & Cherry-Pick Forensics (`audit_numeric_fidelity`)**: Cross-checks every decimal statistic in manuscript claims against `stage2/ledger.json`, blocking missing raw evidence (`BLOCKED`) and single-seed cherry-picking (`FAIL`).
2. **Three-Axis Citation Verification (`audit_citation_context`)**: Validates (i) canonical existence, (ii) author/year/title metadata completeness, and (iii) topical/claim context alignment.
3. **Append-Only Obligations Gate (`ObligationsLedger`)**: Enforces *The One Forbidden Loop* guard — re-sweeping after silently deleting a flagged sentence triggers `UNRESOLVED_DISAPPEARANCE` (`BLOCK`) unless closed with a SHA-256 verified evidence receipt (`corrected-from-results`, `claim-narrowed`, `claim-withdrawn`, or `citation-replaced`).

---
name: kill-argument
description: Two-thread zero-context cross-family adversarial attack (Senior AC rejection memo) followed by independent fresh-thread point-by-point adjudication.
---

# `/kill-argument` — Two-Thread Adversarial Rejection & Adjudication Audit

## Purpose

Standard balanced peer-review rubrics distribute attention across minor and major points and frequently miss the single sharpest ~180-word rejection argument that a Senior Area Chair would use to kill a paper. `/kill-argument` executes two strictly isolated cold threads in cross-family models:

1. **Thread 1 (Hostile Attack Memo)**: Reads `stage3/manuscript/paper.md` and `stage2/ledger.json` cold, committing to the single strongest ~180-word rejection argument across assumption-vs-claim mismatch, baseline adequacy, statistical fragility, or scope overclaim.
2. **Thread 2 (Independent AC Adjudicator)**: Opens a separate zero-history thread (never continuing Thread 1) and classifies each atomic attack point strictly as `answered_by_current_text`, `partially_answered`, or `still_unresolved`.

## Output Contract

Emits `stage3/kill_argument.json` conforming to the 6-state Assurance Verdict schema (`PASS | WARN | FAIL | NOT_APPLICABLE | BLOCKED | ERROR`) with `audited_input_hashes` staleness binding.

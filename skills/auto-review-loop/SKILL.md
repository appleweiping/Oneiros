---
name: auto-review-loop
description: Workflow 3 (W3) — Stateless cold-thread cross-family adversarial review loop with 7-dimension NeurIPS/ICLR rubric, AC kill memo, 4-GPU-hour budget cap, and REVIEW_STATE.json crash recovery.
---

# Cold-Thread Auto Review Loop (`/auto-review-loop`)

## Hard Rules

- **Never continue a prior reviewer conversation thread.** Every round must open a fresh stateless thread (`cold_thread_nonce`) in a model family distinct from the executor.
- **4 GPU-hour cap**: Action items exceeding 4 GPU-hours are deferred and documented transparently in Limitations rather than silently launched.
- **No hiding weaknesses**: Address flaws via empirical runs or scoped reframing, never by deleting negative comparisons.

## Command

```bash
oneiros review <run_id> --rounds 3
```

Inspect `stage2/review_history.json` and `stage2/REVIEW_STATE.json` for round-by-round score progression and executed actions.

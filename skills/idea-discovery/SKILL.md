---
name: idea-discovery
description: Workflow 1 (W1) — Discover research hypotheses grounded in verbatim literature contradictions, Research Wiki dead-end memory, cross-family kill critiques, and runnable micro-pilots.
---

# Epistemic Gap & Micro-Pilot Discovery (`/idea-discovery`)

## Modes

- **Domain discovery**: `oneiros discover "<domain>"`
- **Project extension**: `oneiros extend "<domain>" --method "<current method>" --limitations "<observed failure>"`
- **Cross-domain transfer**: `oneiros transfer "<source_domain>" "<target_domain>"`

## Workflow Steps

1. Query `oneiros wiki` (or MCP tool `oneiros_wiki_query`) so previously failed ideas in `dead_ends` are never repeated.
2. Retrieve real papers from OpenAlex, arXiv, and Semantic Scholar (`stage1/corpus.json`).
3. Extract `(method, setting, metric, polarity, evidence_span)` claims verified verbatim against source abstracts (`stage1/gap_graph.json`).
4. Run cold-thread cross-family kill critique (`critic` role) and execute fast multi-seed Python micro-pilots (`stage1/pilots/`) to rank surviving hypotheses by empirical utility $U(h) = \Delta_{\text{pilot}}/\hat{\sigma} + \gamma\,\text{Novelty} - \text{Cost}$.
5. Log pruned pilots into Research Wiki via `oneiros_wiki_record_dead_end`.

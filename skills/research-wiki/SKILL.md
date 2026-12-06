---
name: research-wiki
description: Persistent cross-run Research Wiki storing retrieved papers, hypotheses, dead ends (anti-repetition memory), experiments, and verified claims.
---

# Persistent Research Wiki (`/research-wiki`)

## Usage

- Inspect tracked entities and dead ends:
  ```bash
  oneiros wiki
  ```
- Run outer-loop meta-diagnostics across historical runs:
  ```bash
  oneiros wiki --diagnose
  ```
- Via MCP: call `oneiros_wiki_query` before proposing hypotheses and `oneiros_wiki_record_dead_end` whenever a pilot or experiment fails.

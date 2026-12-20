# Oneiros Composable Skills & MCP Catalog

Oneiros ships as a **dual-surface harness**: every research workflow is implemented both as an executable Python module (`oneiros.*`) and as a plain-Markdown `SKILL.md` workflow compatible with **Claude Code**, **Codex CLI**, **Antigravity**, **Cursor**, and **OpenClaw**.

---

## Installing Skills into an Agent Host

```bash
# Link all 14 skills into Claude Code (.claude/skills)
bash tools/install_skills.sh .claude/skills

# Or into Codex (.codex/skills)
bash tools/install_skills.sh .codex/skills
```

To expose Oneiros's deterministic AST audit, Research Wiki, and pipeline verification tools over the Model Context Protocol (MCP):

```bash
claude mcp add oneiros -- python3 -m oneiros.cli mcp
```

---

## Workflow Skills (`skills/*/SKILL.md` — 14 Portable Packs)

| Skill | Lifecycle Stage | CLI Counterpart | Purpose |
| --- | --- | --- | --- |
| `sleep-pipeline` | End-to-End (`W1`–`W7`) | `oneiros sleep "<topic>"` | Full overnight autonomous loop from problem prompt to audited paper, rebuttal, resubmit check, slides, and HTML report |
| `idea-discovery` | Stage 1 (`W1`) | `oneiros discover / extend / transfer` | Literature retrieval, Verbatim Epistemic Conflict Graph (`VECG`), Wiki dead-end check, cold critique, and SNR Micro-Pilot Ratchet (`SMPR`) |
| `experiment-bridge` | Stage 2 (`W2`) | `oneiros bridge` + `oneiros run` | Multi-arm and ablation synthesis, pre-run AST + cross-family cold code audit, M0 sanity probe, error-class self-healing (`CASH`), local or SSH GPU execution, and empirical ratchet |
| `auto-review-loop` | Stage 2 (`W3`) | `oneiros review <run_id>` | Two-Family History-Free Epistemic Multi-Round Integrity Scrutiny (`THEMIS`) with fresh nonce, 7-dimension rubric, 4-GPU-hour cap, and `REVIEW_STATE.json` recovery |
| `paper-writing` | Stage 3 (`W4`) | `oneiros write <run_id>` | Deterministic vector SVG/PNG plots, Claim–Evidence Lineage Matrix, Markdown + LaTeX + BibTeX compilation |
| `assurance-audit` | Cross-Cutting | `oneiros audit <run_id>` | 5-Layer Evidence-to-Claim Cascade (`ECAC-5`) plus SHA-256 hash-chain and staleness verification |
| `kill-argument` | Layer 5 Audit | `oneiros.assurance.forensics` | Two-thread zero-context cross-family Senior AC attack memo + independent fresh-thread point-by-point adjudication |
| `integrity-forensics` | Forensic Gate | `oneiros.assurance.forensics` | Span-anchored numeric fidelity, seed cherry-pick detection, 3-axis citation verification, and append-only Obligations Ledger |
| `rebuttal` | Stage 3 (`W5`) | `oneiros rebuttal <run_id>` | Author rebuttal enforced by Coverage, Provenance, and Commitment/character-limit gates |
| `resubmit` | Stage 3 (`W6`) | `oneiros resubmit <run_id>` | Physically isolated venue port with 5-layer double-blind anonymity scan and frozen-BibTeX verification |
| `paper-talk` | Stage 3 (`W7`) | `oneiros talk <run_id>` | LaTeX Beamer deck (`slides.tex`), standalone HTML slides (`slides.html`), and speaker Q&A notes |
| `research-wiki` | Cross-Cutting | `oneiros wiki` | Persistent Markdown + JSON memory of papers, hypotheses, dead ends, experiments, and audited claims |
| `meta-optimize` | Outer-Loop | `oneiros wiki --diagnose` | Outer-loop harness diagnostics surfacing error classes, pilot pruning ratios, and reviewer-gated config recommendations |
| `render-html` | Cross-Cutting | `oneiros render-html <run_id>` | Single-file, SHA-256 source-stamped `SHOWCASE.html` report renderer |

---

## MCP Tools (`oneiros mcp`)

| MCP Tool | Input Parameters | Behavior |
| --- | --- | --- |
| `oneiros_status` | `{}` | Returns role-to-model routing, family lineages, Reviewer Independence status, doctor checks, and Wiki counts |
| `oneiros_wiki_query` | `{title?, method_summary?}` | Checks TF-IDF collision against documented dead ends and returns Research Wiki snapshot + meta-diagnostics |
| `oneiros_wiki_record_dead_end` | `{title, method_summary, failure_reason, stage?}` | Persists a failed pilot or negative finding into `.wiki/dead_ends/` so future runs steer around it |
| `oneiros_audit_script` | `{code}` | Runs Layer 1 Python AST evaluation-integrity analysis on candidate experiment scripts |
| `oneiros_sleep_run` | `{topic, venue?, offline?}` | Executes the end-to-end `W1`–`W7` autonomous pipeline and returns artifact paths + verification status |
| `oneiros_verify_run` | `{run_id}` | Independently re-verifies event hash chain, script SHA-256, raw result provenance, and assurance layers |

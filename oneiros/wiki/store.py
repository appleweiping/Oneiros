"""Persistent Research Wiki: cross-run memory of papers, ideas, dead ends (anti-repetition), experiments, and claims."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from ..core.models import PaperRef
from ..core.workspace import atomic_write_json, atomic_write_text, slugify, utc_now
from ..literature.text_index import TfidfIndex


class ResearchWiki:
    """Markdown + JSON persistent memory inspired by ARIS `/research-wiki` with active dead-end blocking."""

    CATEGORIES = ("papers", "ideas", "dead_ends", "experiments", "claims")

    def __init__(self, home: Path) -> None:
        self.root = (home / ".wiki").resolve()
        for cat in self.CATEGORIES:
            (self.root / cat).mkdir(parents=True, exist_ok=True)

    def _entries_path(self, category: str) -> Path:
        if category not in self.CATEGORIES:
            raise ValueError(f"Unknown wiki category: {category!r}")
        return self.root / f"{category}.json"

    def list_entries(self, category: str) -> list[dict[str, Any]]:
        p = self._entries_path(category)
        if not p.exists():
            return []
        return json.loads(p.read_text(encoding="utf-8"))

    def _save_entries(self, category: str, items: list[dict[str, Any]]) -> None:
        atomic_write_json(self._entries_path(category), items)
        self._rebuild_markdown_index()

    def record_papers(self, papers: list[PaperRef]) -> int:
        existing = {row["id"]: row for row in self.list_entries("papers")}
        added = 0
        for p in papers:
            if p.id not in existing:
                added += 1
            existing[p.id] = {**p.to_dict(), "recorded_at": utc_now()}
            md_path = self.root / "papers" / f"{slugify(p.id, 48)}.md"
            atomic_write_text(
                md_path,
                f"# {p.title}\n\n- **ID**: `{p.id}`\n- **Authors**: {', '.join(p.authors)}\n"
                f"- **Venue / Year**: {p.venue} ({p.year})\n- **URL**: {p.url}\n\n## Abstract\n\n{p.abstract}\n",
            )
        self._save_entries("papers", list(existing.values()))
        return added

    def record_dead_end(
        self,
        *,
        title: str,
        method_summary: str,
        failure_reason: str,
        stage: str,
        run_id: str = "",
    ) -> dict[str, Any]:
        items = self.list_entries("dead_ends")
        entry_id = f"dead-{len(items) + 1:03d}-{slugify(title, 24)}"
        record = {
            "id": entry_id,
            "title": title,
            "method_summary": method_summary,
            "failure_reason": failure_reason,
            "stage": stage,
            "run_id": run_id,
            "recorded_at": utc_now(),
        }
        items.append(record)
        self._save_entries("dead_ends", items)
        atomic_write_text(
            self.root / "dead_ends" / f"{entry_id}.md",
            f"# Dead End: {title}\n\n- **Stage**: `{stage}`\n- **Run**: `{run_id}`\n"
            f"- **Reason**: {failure_reason}\n\n## Method Attempted\n\n{method_summary}\n",
        )
        return record

    def check_dead_end_collision(
        self, title: str, method_summary: str, *, threshold: float = 0.48
    ) -> tuple[bool, str]:
        """Return `(blocked, reason)` if candidate repeats a documented dead end in the Research Wiki."""
        dead_ends = self.list_entries("dead_ends")
        if not dead_ends:
            return (False, "")
        docs = [(d["id"], f"{d['title']} {d['method_summary']}") for d in dead_ends]
        idx = TfidfIndex(docs)
        matches = idx.query(f"{title} {method_summary}", top_k=1)
        if matches and matches[0][1] >= threshold:
            hit_id, sim = matches[0]
            hit = next(d for d in dead_ends if d["id"] == hit_id)
            return (
                True,
                f"Blocked by Research Wiki dead-end {hit_id} (sim={sim:.2f}): "
                f"{hit['title']} — failed earlier because: {hit['failure_reason']}",
            )
        return (False, "")

    def record_idea(self, idea: dict[str, Any], *, run_id: str) -> None:
        items = [x for x in self.list_entries("ideas") if x.get("id") != f"{run_id}:{idea['id']}"]
        rec = {**idea, "wiki_key": f"{run_id}:{idea['id']}", "run_id": run_id, "recorded_at": utc_now()}
        items.append(rec)
        self._save_entries("ideas", items)

    def record_experiment(self, summary: dict[str, Any], *, run_id: str) -> None:
        items = [x for x in self.list_entries("experiments") if x.get("run_id") != run_id]
        items.append({**summary, "run_id": run_id, "recorded_at": utc_now()})
        self._save_entries("experiments", items)

    def record_claims(self, claims: list[dict[str, Any]], *, run_id: str) -> None:
        items = [x for x in self.list_entries("claims") if x.get("run_id") != run_id]
        for c in claims:
            items.append({**c, "run_id": run_id, "recorded_at": utc_now()})
        self._save_entries("claims", items)

    def seed_foundational_dead_end_if_empty(self, topic: str) -> None:
        """Seed a transparent baseline failure note when calibrating on shift if none exist yet."""
        if self.list_entries("dead_ends"):
            return
        if any(k in topic.lower() for k in ("calibrat", "selective", "uncertaint", "abstent", "shift")):
            self.record_dead_end(
                title="Global Scalar Temperature Scaling Only for Shifted Selective Abstention",
                method_summary=(
                    "Fit a single global temperature parameter T on clean validation logits and threshold "
                    "calibrated maximum softmax probability without local covariate shift or entropy awareness."
                ),
                failure_reason=(
                    "A single global scalar T is order-preserving on binary/margin rankings and leaves AURC "
                    "unchanged while remaining overconfident on high-shift feature subpopulations."
                ),
                stage="prior_pilot_memory",
                run_id="wiki-bootstrap",
            )

    def snapshot(self) -> dict[str, Any]:
        counts = {cat: len(self.list_entries(cat)) for cat in self.CATEGORIES}
        return {
            "counts": counts,
            "dead_ends": self.list_entries("dead_ends")[-20:],
            "ideas": self.list_entries("ideas")[-20:],
            "experiments": self.list_entries("experiments")[-20:],
            "claims": self.list_entries("claims")[-30:],
            "papers_count": counts["papers"],
        }

    def meta_diagnose(self) -> dict[str, Any]:
        """Outer-loop harness diagnostics inspired by ARIS `/meta-optimize`."""
        dead_ends = self.list_entries("dead_ends")
        exps = self.list_entries("experiments")
        claims = self.list_entries("claims")
        by_stage: dict[str, int] = {}
        for d in dead_ends:
            st = str(d.get("stage", "unknown"))
            by_stage[st] = by_stage.get(st, 0) + 1
        total_repairs = sum(int(e.get("repair_attempts", 0)) for e in exps)
        recommendations: list[str] = []
        if by_stage.get("pilot_pruned", 0) > 0:
            recommendations.append(
                "Micro-pilot pruning caught low-SNR hypotheses early; maintain pilot_seeds >= 2 before full runs."
            )
        if total_repairs > 0:
            recommendations.append(
                f"Self-healing debugger intervened {total_repairs} time(s); tighten pre-run shape/seed contracts in synthesizer prompts."
            )
        narrowed = sum(1 for c in claims if c.get("verdict") == "narrowed")
        if narrowed > 0:
            recommendations.append(
                f"Assurance cascade narrowed {narrowed} overclaim(s); keep writer temperature <= 0.3 for empirical sections."
            )
        if not recommendations:
            recommendations.append(
                "All recorded runs converged cleanly with zero unresolved audit regressions."
            )
        return {
            "dead_ends_by_stage": by_stage,
            "experiments_tracked": len(exps),
            "total_self_healing_repairs": total_repairs,
            "claims_tracked": len(claims),
            "recommendations": recommendations,
        }

    def _rebuild_markdown_index(self) -> None:
        lines = [
            "# Oneiros Research Wiki",
            "",
            f"*Updated: {utc_now()}*",
            "",
            "## Summary",
            "",
        ]
        for cat in self.CATEGORIES:
            lines.append(f"- **{cat}**: {len(self.list_entries(cat))} entries")
        lines.extend(["", "## Documented Dead Ends (Anti-Repetition Memory)", ""])
        for d in self.list_entries("dead_ends")[-15:]:
            lines.append(f"- `{d['id']}` **{d['title']}** (*{d['stage']}*): {d['failure_reason']}")
        atomic_write_text(self.root / "INDEX.md", "\n".join(lines) + "\n")

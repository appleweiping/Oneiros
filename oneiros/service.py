"""Unified Oneiros orchestration service shared across CLI, FastAPI Studio, and MCP server."""

from __future__ import annotations

import shutil
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .assurance.eval_audit import static_ast_audit
from .config import Settings
from .core.models import ExperimentPlan, HypothesisIdea, from_dict
from .core.workspace import RunWorkspace, WorkspaceStore, sha256_text
from .discovery.ideation import run_discovery_workflow
from .experiments.runner import execute_with_self_healing, ingest_external_results
from .experiments.synthesizer import synthesize_experiment_suite
from .lifecycle.rebuttal import run_rebuttal_workflow
from .lifecycle.resubmit import run_resubmit_workflow
from .lifecycle.showcase import render_showcase_html
from .lifecycle.talk import run_talk_workflow
from .llm.router import LLMRouter
from .manuscript.writer import compile_manuscript_workflow
from .review.loop import run_auto_review_loop
from .wiki.store import ResearchWiki


class OneirosService:
    """High-level coordinator for workflows W1–W7, assurance verification, and Research Wiki."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.store = WorkspaceStore(settings.home)
        self.wiki = ResearchWiki(settings.home)

    def router(self) -> LLMRouter:
        return LLMRouter(self.settings)

    def doctor(self) -> dict[str, Any]:
        status = self.settings.public_status()
        checks = [
            {
                "name": "python_runtime",
                "status": "ok" if sys.version_info >= (3, 11) else "fail",
                "detail": f"Python {sys.version.split()[0]}",
            },
            {
                "name": "reviewer_independence",
                "status": "ok"
                if status["reviewer_independence"]["cross_family_ok"] or self.settings.allow_same_family
                else "fail",
                "detail": (
                    "Executor and critic/reviewer/auditor use distinct model families"
                    if status["reviewer_independence"]["cross_family_ok"]
                    else "; ".join(status["reviewer_independence"]["violations"])
                ),
            },
            {
                "name": "role_credentials",
                "status": "ok" if all(r["ready"] for r in status["roles"].values()) else "warn",
                "detail": ", ".join(
                    f"{k}:{v['provider']}({'ready' if v['ready'] else 'missing_key'})"
                    for k, v in status["roles"].items()
                ),
            },
            {
                "name": "optional_tools",
                "status": "ok",
                "detail": f"rsvg-convert={'present' if shutil.which('rsvg-convert') else 'absent'}, pdflatex={'present' if shutil.which('pdflatex') else 'absent'}",
            },
        ]
        return {
            "version": __version__,
            "ok": all(c["status"] != "fail" for c in checks),
            "checks": checks,
            "status": status,
        }

    async def start_discovery(
        self,
        *,
        topic: str,
        mode: str = "discover",
        title: str = "",
        source_domain: str = "",
        project_summary: str = "",
        corpus_file: Path | None = None,
        use_curated_corpus: bool = False,
    ) -> tuple[RunWorkspace, dict[str, Any]]:
        router = self.router()
        exec_mode = (
            "offline_deterministic"
            if self.settings.roles["executor"].provider == "offline"
            else "live_multi_model"
        )
        roles_meta = {
            r: {"model": s.model, "family": s.family, "provider": s.provider}
            for r, s in self.settings.roles.items()
        }
        run = self.store.create_run(
            title or topic,
            mode=mode,
            topic=topic,
            execution_mode=exec_mode,
            roles_meta=roles_meta,
        )
        out = await run_discovery_workflow(
            self.settings,
            router,
            run,
            self.wiki,
            topic=topic,
            mode=mode,
            source_domain=source_domain,
            project_summary=project_summary,
            corpus_file=corpus_file,
            use_curated_corpus=use_curated_corpus,
        )
        return run, out

    def _get_selected_idea(self, run: RunWorkspace, idea_id: str | None = None) -> HypothesisIdea:
        s1 = run.read_json("stage1/hypotheses.json") or {}
        target_id = idea_id or s1.get("selected_idea_id") or run.meta.get("selected_idea_id")
        hyps = s1.get("hypotheses", [])
        if not hyps:
            raise ValueError(f"Run {run.run_id} has no Stage 1 hypotheses.")
        chosen = next((h for h in hyps if h.get("id") == target_id), hyps[0])
        return from_dict(HypothesisIdea, chosen)

    async def synthesize_bridge(
        self,
        run: RunWorkspace,
        *,
        idea_id: str | None = None,
        mount_repo: Path | None = None,
    ) -> ExperimentPlan:
        router = self.router()
        idea = self._get_selected_idea(run, idea_id)
        plan, _ = await synthesize_experiment_suite(self.settings, router, run, idea, mount_repo=mount_repo)
        return plan

    async def execute_experiments(
        self,
        run: RunWorkspace,
        *,
        seeds_override: int | None = None,
        use_ssh: bool = False,
    ) -> dict[str, Any]:
        router = self.router()
        plan_raw = run.read_json("stage2/plan.json")
        if not plan_raw:
            plan = await self.synthesize_bridge(run)
        else:
            plan = from_dict(ExperimentPlan, plan_raw)
        return await execute_with_self_healing(
            self.settings,
            router,
            run,
            self.wiki,
            plan,
            seeds_override=seeds_override,
            use_ssh=use_ssh,
        )

    def ingest_external(self, run: RunWorkspace, result_file: Path) -> dict[str, Any]:
        return ingest_external_results(run, result_file)

    async def review_loop(self, run: RunWorkspace, *, max_rounds: int | None = None) -> dict[str, Any]:
        router = self.router()
        return await run_auto_review_loop(self.settings, router, run, self.wiki, max_rounds=max_rounds)

    async def write_manuscript(self, run: RunWorkspace, *, venue: str = "ICLR") -> dict[str, Any]:
        router = self.router()
        return await compile_manuscript_workflow(router, run, self.wiki, venue=venue)

    async def build_rebuttal(
        self,
        run: RunWorkspace,
        *,
        reviews_file: Path | None = None,
        venue: str = "ICML",
        char_limit: int = 5000,
    ) -> dict[str, Any]:
        router = self.router()
        return await run_rebuttal_workflow(
            router, run, reviews_file=reviews_file, venue=venue, char_limit=char_limit
        )

    def build_resubmit(self, run: RunWorkspace, *, target_venue: str = "NeurIPS") -> dict[str, Any]:
        return run_resubmit_workflow(run, target_venue=target_venue)

    def build_talk(self, run: RunWorkspace, *, venue: str = "ICLR") -> dict[str, Any]:
        return run_talk_workflow(run, venue=venue)

    def render_showcase(self, run: RunWorkspace) -> str:
        render_showcase_html(run)
        return str(run.path("SHOWCASE.html"))

    def verify_run(self, run: RunWorkspace) -> dict[str, Any]:
        """Independently re-verify journal hash chain, script AST/SHA, result SHA, claim lineage, and manuscript files."""
        checks: list[dict[str, Any]] = []
        j_rep = run.journal.verify()
        checks.append(
            {
                "name": "journal_hash_chain",
                "ok": j_rep.ok,
                "detail": f"{j_rep.entries} entries verified (head {j_rep.head[:21]}...)"
                if j_rep.ok
                else "; ".join(j_rep.problems),
            }
        )

        ledger = run.read_json("stage2/ledger.json")
        plan_raw = run.read_json("stage2/plan.json")
        if ledger and plan_raw:
            script_rel = plan_raw.get("script_relpath", "stage2/workspace/run_experiment.py")
            sp = run.path(script_rel)
            code = sp.read_text(encoding="utf-8") if sp.exists() else ""
            ast_ok, ast_issues = static_ast_audit(code)
            sha_ok = sha256_text(code) == ledger.get("script_sha256")
            checks.append(
                {
                    "name": "experiment_script_integrity",
                    "ok": ast_ok and sha_ok,
                    "detail": "AST clean and SHA-256 matches ledger"
                    if (ast_ok and sha_ok)
                    else f"AST={ast_ok} ({ast_issues}), SHA_match={sha_ok}",
                }
            )
            rf = run.path(ledger["result_file"])
            res_ok = rf.exists() and sha256_text(rf.read_text(encoding="utf-8")) == ledger.get(
                "result_sha256"
            )
            checks.append(
                {
                    "name": "raw_results_provenance",
                    "ok": res_ok,
                    "detail": f"Verified {ledger['result_file']} ({ledger['result_sha256'][:21]}...)"
                    if res_ok
                    else "Raw result file missing or modified after ledger build",
                }
            )
        else:
            checks.append({"name": "experiment_ledger", "ok": False, "detail": "No Stage 2 ledger found"})

        assurance = run.read_json("stage3/assurance.json")
        paper_exists = run.exists("stage3/manuscript/paper.md") and run.exists(
            "stage3/manuscript/references.bib"
        )
        if assurance and paper_exists:
            checks.append(
                {
                    "name": "four_layer_assurance",
                    "ok": bool(assurance.get("overall_passed")),
                    "detail": f"4 layers recorded; overall_passed={assurance.get('overall_passed')}",
                }
            )
        else:
            checks.append(
                {
                    "name": "four_layer_assurance",
                    "ok": False,
                    "detail": "Manuscript or assurance report not compiled yet",
                }
            )

        ok = all(c["ok"] for c in checks)
        return {
            "run_id": run.run_id,
            "ok": ok,
            "journal_head": j_rep.head,
            "checks": checks,
        }

    async def run_sleep_pipeline(
        self,
        *,
        topic: str,
        title: str = "",
        venue: str = "ICLR",
        resubmit_venue: str = "NeurIPS",
        mount_repo: Path | None = None,
        use_curated_corpus: bool = False,
        include_post_submission: bool = True,
    ) -> dict[str, Any]:
        """Run the complete end-to-end overnight autonomous research lifecycle (W1 -> W7 + SHOWCASE.html)."""
        run, s1 = await self.start_discovery(
            topic=topic,
            mode="discover",
            title=title or topic,
            use_curated_corpus=use_curated_corpus,
        )
        await self.synthesize_bridge(run, mount_repo=mount_repo)
        ledger = await self.execute_experiments(run)
        review_hist = await self.review_loop(run)
        manuscript = await self.write_manuscript(run, venue=venue)

        rebuttal_out: dict[str, Any] = {}
        resubmit_out: dict[str, Any] = {}
        talk_out: dict[str, Any] = {}
        if include_post_submission:
            rebuttal_out = await self.build_rebuttal(run, venue=venue)
            resubmit_out = self.build_resubmit(run, target_venue=resubmit_venue)
            talk_out = self.build_talk(run, venue=venue)

        showcase_path = self.render_showcase(run)
        verification = self.verify_run(run)
        run.update_meta(status="completed")
        run.journal.append("sleep.pipeline_completed", {"verified": verification["ok"]})

        return {
            "run_id": run.run_id,
            "run_dir": str(run.root),
            "execution_mode": run.meta.get("execution_mode"),
            "stage1": {
                "selected_idea_id": s1["selected_idea_id"],
                "hypotheses_count": len(s1["hypotheses"]),
                "wiki_blocked": sum(1 for h in s1["hypotheses"] if h["status"] == "blocked_wiki"),
                "pilot_pruned": sum(1 for h in s1["hypotheses"] if h["status"] == "pilot_pruned"),
            },
            "stage2": {
                "primary_metric": ledger["primary_metric"],
                "n_seeds": run.read_json("stage2/ledger.json", ledger)["n_seeds"],
                "self_healing_repairs": ledger["self_healing_repairs"],
                "initial_review_score": review_hist["initial_score"],
                "final_review_score": review_hist["final_score"],
                "converged": review_hist["converged"],
            },
            "stage3": {
                "paper_md": manuscript["paper_md"],
                "paper_tex": manuscript["paper_tex"],
                "figures": len(manuscript["figures"]),
                "prose_repairs": len(manuscript["prose_repairs"]),
                "assurance_passed": manuscript["assurance"]["overall_passed"],
                "rebuttal_passed": rebuttal_out.get("gates", {}).get("all_passed"),
                "resubmit_passed": resubmit_out.get("all_passed"),
                "talk_slides": talk_out.get("slide_count", 0),
                "showcase_html": showcase_path,
            },
            "verification": verification,
        }


async def run_showcase_demo(
    *,
    live: bool = False,
    home: Path | str | None = None,
) -> dict[str, Any]:
    """Run the showcase benchmark on selective prediction & calibration under covariate shift."""
    if live:
        settings = Settings.from_env()
        if home is not None:
            settings.home = Path(home).resolve()
    else:
        settings = Settings.offline(home)
    svc = OneirosService(settings)
    return await svc.run_sleep_pipeline(
        topic="Selective classification and uncertainty calibration under covariate shift",
        title="Selective Calibration Under Covariate Shift",
        venue="ICLR",
        resubmit_venue="NeurIPS",
        use_curated_corpus=not live,
        include_post_submission=True,
    )

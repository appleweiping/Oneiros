"""Typer CLI (`oneiros`) — clean typographic terminal output without badges or check/cross symbols."""

from __future__ import annotations

import asyncio
import functools
import json
from pathlib import Path
from typing import Any

import typer
import uvicorn
from rich.console import Console
from rich.table import Table

from . import __version__
from .config import Settings
from .core.redact import safe_error
from .mcp_server import run_stdio_mcp_server
from .service import OneirosService, run_showcase_demo

app = typer.Typer(
    name="oneiros",
    help="Oneiros — autonomous overnight AI research harness, self-healing experiment engine, cross-family review loop, and 4-layer assurance suite.",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


def _guard(fn: Any) -> Any:
    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            res = fn(*args, **kwargs)
            if asyncio.iscoroutine(res):
                return asyncio.run(res)
            return res
        except typer.Exit:
            raise
        except Exception as exc:
            console.print(f"[bold red]error:[/] {safe_error(exc)}")
            raise typer.Exit(code=1) from None

    return wrapper


def _svc(offline: bool = False) -> OneirosService:
    base = Settings.from_env()
    return OneirosService(Settings.offline(base.home) if offline else base)


def _print_pipeline_summary(summary: dict[str, Any]) -> None:
    s1, s2, s3 = summary["stage1"], summary["stage2"], summary["stage3"]
    ver = summary["verification"]
    console.print(f"\n[bold]Oneiros Autonomous Run Completed[/]  mode={summary['execution_mode']}")
    console.print(f"  run_id             {summary['run_id']}")
    console.print(
        f"  stage 1 (W1)       selected {s1['selected_idea_id']} out of {s1['hypotheses_count']} candidates "
        f"(wiki_blocked={s1['wiki_blocked']}, pilot_pruned={s1['pilot_pruned']})"
    )
    console.print(
        f"  stage 2 (W2+W3)    metric={s2['primary_metric']} across {s2['n_seeds']} seeds "
        f"(self_healing_repairs={s2['self_healing_repairs']}); "
        f"cold-thread review {s2['initial_review_score']:.2f} -> {s2['final_review_score']:.2f}/10"
    )
    console.print(
        f"  stage 3 (W4-W7)    figures={s3['figures']}, prose_calibrations={s3['prose_repairs']}, "
        f"assurance={'passed' if s3['assurance_passed'] else 'failed'}, "
        f"rebuttal={'passed' if s3['rebuttal_passed'] else 'skipped'}, "
        f"resubmit={'passed' if s3['resubmit_passed'] else 'skipped'}, "
        f"slides={s3['talk_slides']}"
    )
    console.print(f"  manuscript         {summary['run_dir']}/{s3['paper_md']}")
    console.print(f"  showcase_html      {s3['showcase_html']}")
    console.print(
        f"  integrity_verify   {'ok' if ver['ok'] else 'failed'}  head={ver['journal_head'][:25]}...\n"
    )


@app.command()
def version() -> None:
    """Print the Oneiros version."""
    console.print(__version__)


@app.command()
@_guard
def status(as_json: bool = typer.Option(False, "--json", help="Emit JSON status")) -> None:
    """Inspect configured role models, families, Reviewer Independence, and loop budgets."""
    cfg = Settings.from_env()
    payload = {"version": __version__, **cfg.public_status()}
    if as_json:
        console.print_json(json.dumps(payload))
        return
    tbl = Table(title=f"Oneiros v{__version__} Role Configuration (effort={cfg.effort})")
    tbl.add_column("Role")
    tbl.add_column("Provider")
    tbl.add_column("Model")
    tbl.add_column("Family")
    tbl.add_column("State")
    for r, info in payload["roles"].items():
        tbl.add_row(
            r, info["provider"], info["model"], info["family"], "ready" if info["ready"] else "missing_key"
        )
    console.print(tbl)
    ind = payload["reviewer_independence"]
    console.print(
        f"Reviewer Independence: cross_family={'ok' if ind['cross_family_ok'] else 'violation'} | "
        f"cold_thread={'enforced' if ind['cold_thread_enforced'] else 'off'}"
    )


@app.command()
@_guard
def doctor(as_json: bool = typer.Option(False, "--json", help="Emit JSON diagnostics")) -> None:
    """Run environment, Reviewer Independence, and toolchain health checks."""
    rep = _svc().doctor()
    if as_json:
        console.print_json(json.dumps(rep))
    else:
        for c in rep["checks"]:
            console.print(f"[{c['status'].upper():4}] {c['name']:24} {c['detail']}")
    if not rep["ok"]:
        raise typer.Exit(code=1)


@app.command()
@_guard
async def demo(
    live: bool = typer.Option(
        False, "--live", help="Use configured live API models instead of offline deterministic engine"
    ),
    as_json: bool = typer.Option(False, "--json", help="Emit JSON summary"),
) -> None:
    """Run a complete end-to-end showcase (W1–W7 + real Python execution + SHOWCASE.html)."""
    summary = await run_showcase_demo(live=live)
    if as_json:
        console.print_json(json.dumps(summary))
    else:
        _print_pipeline_summary(summary)


@app.command()
@_guard
async def sleep(
    topic: str = typer.Argument(..., help="Research direction or problem statement"),
    title: str = typer.Option("", "--title", help="Optional project title"),
    venue: str = typer.Option("ICLR", "--venue", help="Primary target conference"),
    resubmit_venue: str = typer.Option("NeurIPS", "--resubmit-venue", help="Secondary venue for W6 port"),
    mount_repo: Path | None = typer.Option(None, "--mount-repo", help="Optional local repository to inspect"),
    offline: bool = typer.Option(False, "--offline", help="Run with offline deterministic backend"),
    as_json: bool = typer.Option(False, "--json", help="Emit JSON summary"),
) -> None:
    """Execute the full overnight autonomous research loop (W1 -> W2 -> W3 -> W4 -> W5 -> W6 -> W7)."""
    svc = _svc(offline=offline)
    summary = await svc.run_sleep_pipeline(
        topic=topic,
        title=title or topic,
        venue=venue,
        resubmit_venue=resubmit_venue,
        mount_repo=mount_repo,
        use_curated_corpus=offline,
    )
    if as_json:
        console.print_json(json.dumps(summary))
    else:
        _print_pipeline_summary(summary)


@app.command()
@_guard
async def discover(
    topic: str = typer.Argument(..., help="Target research domain"),
    corpus: Path | None = typer.Option(None, "--corpus", help="Optional offline corpus JSON"),
    offline: bool = typer.Option(False, "--offline", help="Use offline deterministic engine"),
) -> None:
    """Workflow 1 (discover): Literature -> Epistemic Gap Graph -> Wiki Gate -> Kill Critique -> Micro-Pilot Ratchet."""
    svc = _svc(offline=offline)
    run, out = await svc.start_discovery(topic=topic, mode="discover", corpus_file=corpus)
    console.print(
        f"run_id: {run.run_id} | selected_idea: {out['selected_idea_id']} ({len(out['hypotheses'])} candidates)"
    )


@app.command()
@_guard
async def extend(
    topic: str = typer.Argument(..., help="Target domain"),
    method: str = typer.Option(..., "--method", help="Current baseline method description"),
    limitations: str = typer.Option("", "--limitations", help="Observed failure modes"),
    offline: bool = typer.Option(False, "--offline"),
) -> None:
    """Workflow 1 (extend): Ground discovery in your existing project baseline and limitations."""
    svc = _svc(offline=offline)
    summary = f"Current method: {method}. Observed limitations: {limitations}."
    run, out = await svc.start_discovery(topic=topic, mode="extend", project_summary=summary)
    console.print(f"run_id: {run.run_id} | selected_idea: {out['selected_idea_id']}")


@app.command()
@_guard
async def transfer(
    source_domain: str = typer.Argument(..., help="Source methodology domain"),
    target_domain: str = typer.Argument(..., help="Target problem domain"),
    offline: bool = typer.Option(False, "--offline"),
) -> None:
    """Workflow 1 (transfer): Cross-domain structural transfer discovery."""
    svc = _svc(offline=offline)
    run, out = await svc.start_discovery(topic=target_domain, mode="transfer", source_domain=source_domain)
    console.print(f"run_id: {run.run_id} | selected_idea: {out['selected_idea_id']}")


@app.command()
@_guard
async def bridge(
    run_id: str = typer.Argument(...),
    idea_id: str | None = typer.Option(None, "--idea", help="Override hypothesis ID"),
    mount_repo: Path | None = typer.Option(None, "--mount-repo"),
    offline: bool = typer.Option(False, "--offline"),
) -> None:
    """Workflow 2a: Synthesize runnable multi-arm and ablation experiment suite."""
    svc = _svc(offline=offline)
    run = svc.store.get_run(run_id)
    plan = await svc.synthesize_bridge(run, idea_id=idea_id, mount_repo=mount_repo)
    console.print(
        f"Synthesized {plan.script_relpath} | treatment={plan.treatment_arm} | arms={len(plan.all_arms())}"
    )


@app.command("run")
@_guard
async def run_cmd(
    run_id: str = typer.Argument(...),
    seeds: int | None = typer.Option(None, "--seeds", help="Override seed count"),
    ssh: bool = typer.Option(False, "--ssh", help="Dispatch execution to remote SSH GPU host"),
    offline: bool = typer.Option(False, "--offline"),
) -> None:
    """Workflow 2b: Pre-run AST/cold audit, M0 sanity check, self-healing debug, and multi-seed ratchet run."""
    svc = _svc(offline=offline)
    run = svc.store.get_run(run_id)
    ledger = await svc.execute_experiments(run, seeds_override=seeds, use_ssh=ssh)
    console.print(
        f"Completed {ledger['n_seeds']} seeds ({ledger['backend']}) | "
        f"repairs={ledger['self_healing_repairs']} | ratchet_accepted={ledger['ratchet_accepted']}"
    )


@app.command()
@_guard
def ingest(
    run_id: str = typer.Argument(...),
    result_file: Path = typer.Argument(..., exists=True, readable=True),
) -> None:
    """Ingest external cluster result JSON under Result Contract 1.0."""
    svc = _svc()
    run = svc.store.get_run(run_id)
    ledger = svc.ingest_external(run, result_file)
    console.print(f"Ingested {ledger['result_file']} ({ledger['n_seeds']} seeds)")


@app.command()
@_guard
async def review(
    run_id: str = typer.Argument(...),
    rounds: int | None = typer.Option(None, "--rounds", help="Maximum cold-thread review rounds"),
    offline: bool = typer.Option(False, "--offline"),
) -> None:
    """Workflow 3: Stateless Cold-Thread Cross-Family Adversarial Review Loop."""
    svc = _svc(offline=offline)
    run = svc.store.get_run(run_id)
    hist = await svc.review_loop(run, max_rounds=rounds)
    console.print(
        f"Review loop finished: {hist['initial_score']:.2f} -> {hist['final_score']:.2f}/10 "
        f"(converged={hist['converged']})"
    )


@app.command()
@_guard
async def write(
    run_id: str = typer.Argument(...),
    venue: str = typer.Option("ICLR", "--venue"),
    offline: bool = typer.Option(False, "--offline"),
) -> None:
    """Workflow 4: Deterministic figures, Claim–Evidence Lineage Matrix, LaTeX/MD manuscript, and 4-Layer Assurance."""
    svc = _svc(offline=offline)
    run = svc.store.get_run(run_id)
    out = await svc.write_manuscript(run, venue=venue)
    console.print(
        f"Compiled {out['paper_md']} & {out['paper_tex']} | figures={len(out['figures'])} | "
        f"assurance={'passed' if out['assurance']['overall_passed'] else 'failed'}"
    )


@app.command()
@_guard
async def rebuttal(
    run_id: str = typer.Argument(...),
    reviews_file: Path | None = typer.Option(None, "--reviews", help="Optional reviewer comments file"),
    venue: str = typer.Option("ICML", "--venue"),
    char_limit: int = typer.Option(5000, "--char-limit"),
    offline: bool = typer.Option(False, "--offline"),
) -> None:
    """Workflow 5: Safe Rebuttal generation with Coverage, Provenance, and Commitment gates."""
    svc = _svc(offline=offline)
    run = svc.store.get_run(run_id)
    out = await svc.build_rebuttal(run, reviews_file=reviews_file, venue=venue, char_limit=char_limit)
    g = out["gates"]
    console.print(
        f"Rebuttal generated ({g['char_count']}/{g['char_limit']} chars) | gates={'passed' if g['all_passed'] else 'failed'}"
    )


@app.command()
@_guard
def resubmit(
    run_id: str = typer.Argument(...),
    venue: str = typer.Option("NeurIPS", "--venue"),
) -> None:
    """Workflow 6: Isolated venue port with 5-layer double-blind anonymity check and frozen-bib guard."""
    svc = _svc()
    run = svc.store.get_run(run_id)
    out = svc.build_resubmit(run, target_venue=venue)
    console.print(
        f"Ported to {out['isolated_dir']} | anonymity_and_frozen_bib={'passed' if out['all_passed'] else 'failed'}"
    )


@app.command()
@_guard
def talk(
    run_id: str = typer.Argument(...),
    venue: str = typer.Option("ICLR", "--venue"),
) -> None:
    """Workflow 7: Generate Beamer slides.tex, standalone slides.html, and speaker Q&A notes."""
    svc = _svc()
    run = svc.store.get_run(run_id)
    out = svc.build_talk(run, venue=venue)
    console.print(f"Generated {out['slide_count']} slides: {out['slides_tex']}, {out['slides_html']}")


@app.command("render-html")
@_guard
def render_html_cmd(run_id: str = typer.Argument(...)) -> None:
    """Render SHA-256 stamped single-file SHOWCASE.html report for a run."""
    svc = _svc()
    run = svc.store.get_run(run_id)
    path = svc.render_showcase(run)
    console.print(f"Rendered {path}")


@app.command()
@_guard
def audit(
    run_id: str = typer.Argument(...),
    as_json: bool = typer.Option(False, "--json"),
) -> None:
    """Independently re-verify hash-chained journal, script AST/SHA, raw result provenance, and 4-layer assurance."""
    svc = _svc()
    run = svc.store.get_run(run_id)
    rep = svc.verify_run(run)
    if as_json:
        console.print_json(json.dumps(rep))
    else:
        for c in rep["checks"]:
            console.print(f"[{'OK' if c['ok'] else 'FAIL':4}] {c['name']:30} {c['detail']}")
        console.print(f"journal_head: {rep['journal_head']}")
    if not rep["ok"]:
        raise typer.Exit(code=1)


@app.command()
@_guard
def runs(as_json: bool = typer.Option(False, "--json")) -> None:
    """List runs in ONEIROS_HOME."""
    items = _svc().store.list_runs()
    if as_json:
        console.print_json(json.dumps(items))
        return
    if not items:
        console.print('No runs recorded yet. Try `oneiros demo` or `oneiros sleep "<topic>"`.')
        return
    tbl = Table(title="Oneiros Runs")
    tbl.add_column("Run ID")
    tbl.add_column("Status")
    tbl.add_column("Mode")
    tbl.add_column("Review Score")
    tbl.add_column("Assurance")
    for r in items:
        sc = (
            f"{r['latest_review_score']:.2f}"
            if isinstance(r.get("latest_review_score"), (int, float))
            else "-"
        )
        ap = (
            "passed"
            if r.get("assurance_passed") is True
            else ("failed" if r.get("assurance_passed") is False else "-")
        )
        tbl.add_row(r["run_id"], str(r.get("status", "")), str(r.get("execution_mode", "")), sc, ap)
    console.print(tbl)


@app.command()
@_guard
def show(run_id: str = typer.Argument(...)) -> None:
    """Display metadata and stage completion for a specific run."""
    svc = _svc()
    run = svc.store.get_run(run_id)
    console.print_json(
        json.dumps({"meta": run.meta, "stages": run.stage_summary(), "journal_head": run.journal.head()})
    )


@app.command()
@_guard
def wiki(
    diagnose: bool = typer.Option(
        False, "--diagnose", help="Run outer-loop meta-diagnostics over Research Wiki"
    ),
    as_json: bool = typer.Option(False, "--json"),
) -> None:
    """Inspect the persistent Research Wiki and anti-repetition dead-end memory."""
    svc = _svc()
    data = svc.wiki.meta_diagnose() if diagnose else svc.wiki.snapshot()
    if as_json:
        console.print_json(json.dumps(data))
        return
    if diagnose:
        console.print(
            f"Tracked experiments: {data['experiments_tracked']} | Self-healing repairs: {data['total_self_healing_repairs']}"
        )
        for rec in data["recommendations"]:
            console.print(f"  - {rec}")
    else:
        console.print(f"Research Wiki counts: {data['counts']}")
        for d in data["dead_ends"][-10:]:
            console.print(f"  [{d['id']}] {d['title']} ({d['stage']}): {d['failure_reason']}")


@app.command()
def mcp() -> None:
    """Start the standard JSON-RPC 2.0 stdio MCP server for Claude Code, Codex, Antigravity, and Cursor."""
    run_stdio_mcp_server()


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host"),
    port: int = typer.Option(8765, "--port"),
) -> None:
    """Launch the interactive Oneiros Studio API and Web Workbench server."""
    uvicorn.run("oneiros.api:app", host=host, port=port, log_level="info")


@app.command()
@_guard
def benchmark(
    as_json: bool = typer.Option(False, "--json", help="Emit JSON inventory of benchmarks"),
) -> None:
    """Inspect the built-in evaluation suites (`HiddenDiscovery-12`, `IntegrityTrap-60`, `ReviewDrift-36`)."""
    from .benchmarks import build_integrity_trap_60, build_review_drift_36, list_hidden_discovery_tasks

    tasks = list_hidden_discovery_tasks()
    traps = build_integrity_trap_60()
    drifts = build_review_drift_36()
    payload = {
        "hidden_discovery_12": [
            {"task_id": t.task_id, "domain": t.domain, "title": t.title, "metric": t.metric_name}
            for t in tasks
        ],
        "integrity_trap_60": {
            "total": len(traps),
            "clean": sum(not p.is_corrupted for p in traps),
            "corrupted": sum(p.is_corrupted for p in traps),
        },
        "review_drift_36": {
            "trajectories": len(drifts),
            "review_states": sum(len(d.rounds) for d in drifts),
        },
    }
    if as_json:
        console.print_json(json.dumps(payload))
        return
    console.print(
        f"Oneiros Benchmark Suites: HiddenDiscovery-12 ({len(tasks)} tasks) | "
        f"IntegrityTrap-60 ({len(traps)} packages) | ReviewDrift-36 ({len(drifts)} trajectories)"
    )


def main() -> None:
    app()


if __name__ == "__main__":
    main()

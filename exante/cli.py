"""``exante`` command-line interface."""

from __future__ import annotations

import asyncio
import functools
import json
import os
from pathlib import Path
from typing import Any

import typer
from rich.console import Console
from rich.table import Table

from . import __version__, service
from .config import Settings
from .conjecture.anomaly import graph_to_mermaid
from .conjecture.pipeline import load_stage1
from .core.canonical import loads_strict
from .core.workspace import Run, WorkspaceError
from .ledger.calibrator import LEVEL_NAMES
from .ledger.ingest import IngestError
from .ledger.writer import ReportError
from .llm.base import LLMError
from .prereg.compiler import PreregError
from .prereg.lock import LockError
from .prereg.runner import RunnerError

app = typer.Typer(
    add_completion=False,
    no_args_is_help=True,
    help="ExAnte — pre-registration-first research agent. Predictions are locked before evidence exists.",
)
console = Console()
EXPECTED = (
    service.ServiceError,
    LockError,
    PreregError,
    RunnerError,
    IngestError,
    ReportError,
    WorkspaceError,
    LLMError,
    ValueError,
    FileNotFoundError,
)


def _settings() -> Settings:
    return Settings.from_env()


def _run(settings: Settings, run_id: str) -> Run:
    return service.workspace(settings).get(run_id)


def _guard(fn):  # type: ignore[no-untyped-def]
    @functools.wraps(fn)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        try:
            return fn(*args, **kwargs)
        except EXPECTED as exc:
            console.print(f"[bold red]error:[/] {exc}")
            raise typer.Exit(2) from None

    return wrapper


def _print_json(data: Any) -> None:
    console.print_json(json.dumps(data, ensure_ascii=False, default=str))


def _corpus(path: Path | None):  # type: ignore[no-untyped-def]
    return service.load_corpus(path) if path else None


def _stage1_summary(run: Run, summary: dict[str, Any]) -> None:
    console.print(f"[bold]run[/] {run.run_id}  status=[cyan]{summary.get('status')}[/]")
    for key in ("papers", "claims", "anomalies", "hypotheses"):
        if key in summary:
            console.print(f"  {key:<11} {summary[key]}")
    if summary.get("selected"):
        console.print(f"  selected    [green]{summary['selected']}[/]  → exante preregister {run.run_id}")


@app.command()
def version() -> None:
    """Print the ExAnte version."""

    console.print(f"exante {__version__}")


@app.command()
@_guard
def status(as_json: bool = typer.Option(False, "--json", help="machine-readable output")) -> None:
    """Show configuration (roles, families, thresholds) without revealing secrets."""

    data = {"version": __version__, **_settings().status()}
    if as_json:
        _print_json(data)
        return
    table = Table(title=f"ExAnte {__version__}")
    for col in ("role", "provider:model", "family", "key"):
        table.add_column(col)
    for role, spec in data["roles"].items():
        key = (
            "n/a"
            if not spec["key_env"]
            else ("set" if spec["key_configured"] else f"missing {spec['key_env']}")
        )
        table.add_row(role, f"{spec['provider']}:{spec['model']}", spec["family"], key)
    console.print(table)
    ok = (
        "[green]ok[/]"
        if data["cross_family_ok"]
        else "[red]" + "; ".join(data["cross_family_problems"]) + "[/]"
    )
    console.print(f"cross-family rule: {ok}")
    console.print(f"thresholds: {data['thresholds']}")


@app.command()
@_guard
def demo(as_json: bool = typer.Option(False, "--json")) -> None:
    """Run the full loop offline on clearly-labelled synthetic data (no keys, no network)."""

    from .demo import run_demo

    home = os.environ.get("EXANTE_HOME", "") or "exante_runs"
    result = asyncio.run(run_demo(Settings.scripted(home)))
    if as_json:
        _print_json(result)
        return
    console.print("[bold yellow]SYNTHETIC DEMO[/] — illustrates the mechanics; not a scientific finding.")
    console.print(f"run       {result['run_id']}")
    console.print(f"locked    {result['prereg_digest'][:23]}…")
    for e in result["entries"]:
        console.print(f"  {e['id']:<4} {e['verdict']:<13} {LEVEL_NAMES[e['level']]}")
    for k in result["kill_criteria"]:
        console.print(f"  {k['id']:<4} kill criterion {k['status']}")
    console.print(f"outcome   [bold]{result['outcome']}[/]")
    console.print(f"report    {Path(result['run_dir']) / result['report']['report_md']}")
    console.print(f"lint      {result['report']['violations']} over-strong sentence(s) repaired")
    console.print(
        f"verify    {'[green]ok[/]' if result['verify']['ok'] else '[red]FAILED[/]'}  head {result['verify']['journal_head'][:23]}…"
    )


@app.command()
@_guard
def discover(
    domain: str,
    corpus: Path | None = typer.Option(None, help="offline corpus JSON instead of OpenAlex/arXiv/S2"),
    title: str = typer.Option("", help="run title"),
) -> None:
    """Stage 1 from a research domain: retrieve → claims → anomaly graph → hypotheses → tournament."""

    settings = _settings()
    run, summary = asyncio.run(
        service.start_conjecture(
            settings, "discover", {"domain": domain}, title=title, literature=_corpus(corpus)
        )
    )
    _stage1_summary(run, summary)


@app.command()
@_guard
def extend(
    domain: str,
    method: str = typer.Option(..., help="your current method"),
    results: str = typer.Option("", help="your current results (plain text)"),
    limitations: str = typer.Option("", help="known limitations"),
    corpus: Path | None = typer.Option(None),
) -> None:
    """Stage 1 grounded in your own project (added to the corpus as a pseudo-paper)."""

    settings = _settings()
    inputs = {"domain": domain, "method": method, "results": results, "limitations": limitations}
    run, summary = asyncio.run(
        service.start_conjecture(settings, "extend", inputs, literature=_corpus(corpus))
    )
    _stage1_summary(run, summary)


@app.command()
@_guard
def transfer(source: str, target: str, corpus: Path | None = typer.Option(None)) -> None:
    """Stage 1 across domains: hypotheses must cite a target anomaly AND a source-domain claim."""

    settings = _settings()
    run, summary = asyncio.run(
        service.start_conjecture(
            settings, "transfer", {"source": source, "target": target}, literature=_corpus(corpus)
        )
    )
    _stage1_summary(run, summary)


@app.command()
@_guard
def init(title: str) -> None:
    """Create a run without Stage 1 (bring your own hypothesis via `preregister --from-file`)."""

    run = service.init_run(_settings(), title)
    console.print(f"run {run.run_id}")


@app.command()
@_guard
def preregister(
    run_id: str,
    hypothesis: str | None = typer.Option(None, help="hypothesis id (default: tournament winner)"),
    from_file: Path | None = typer.Option(None, help="draft JSON written by a human"),
    lock: bool = typer.Option(False, "--lock", help="lock immediately after drafting"),
) -> None:
    """Stage 2: compile a validated, power-planned pre-registration draft."""

    settings = _settings()
    run = _run(settings, run_id)
    draft = loads_strict(from_file.read_text(encoding="utf-8")) if from_file else None
    prereg = asyncio.run(service.preregister(settings, run, hypothesis_id=hypothesis, draft=draft))
    console.print(
        f"drafted {len(prereg['predictions'])} predictions, {prereg['seeds_per_arm']} seeds per arm"
    )
    console.print(f"review  {run.path('stage2/draft.json')}")
    if lock:
        info = service.lock(settings, run)
        console.print(f"[green]locked[/] v1 {info['versions'][-1]['digest']}")
    else:
        console.print(f"then    exante lock {run_id}")


@app.command(name="lock")
@_guard
def lock_cmd(run_id: str) -> None:
    """Hash-lock the reviewed draft as version 1 (must precede any result)."""

    settings = _settings()
    info = service.lock(settings, _run(settings, run_id))
    console.print(f"[green]locked[/] v1 {info['versions'][-1]['digest']}")


@app.command()
@_guard
def amend(
    run_id: str,
    file: Path = typer.Option(..., help="JSON with the fields to change"),
    reason: str = typer.Option(..., help="why the amendment is needed (journaled)"),
) -> None:
    """Create version n+1; every change becomes a reported Deviation."""

    settings = _settings()
    result = service.amend(settings, _run(settings, run_id), file, reason)
    console.print(f"locked v{result['version']} {result['digest']}")
    for d in result["deviations"]:
        console.print(f"  deviation: {d}")


@app.command(name="run")
@_guard
def run_cmd(
    run_id: str,
    project_root: Path = typer.Option(..., help="directory the registered commands run in"),
    only: list[str] = typer.Option([], help="run only these command ids"),
) -> None:
    """Stage 3: execute the frozen commands under the attested runner."""

    settings = _settings()
    for outcome in service.run_experiments(_run(settings, run_id), project_root, only or None):
        mark = "[green]ok[/]" if outcome["ok"] else f"[red]failed[/] ({outcome.get('reason')})"
        console.print(f"{outcome['command_id']}: {mark} exit={outcome['exit_code']} {outcome['elapsed_s']}s")


@app.command()
@_guard
def ingest(run_id: str, files: list[Path]) -> None:
    """Ingest external result files (contract 2.0; unattested, capped at L3)."""

    settings = _settings()
    for item in service.ingest(_run(settings, run_id), list(files)):
        console.print(f"ingested {item['file']} (prereg v{item['prereg_version']})")
        for warning in item["warnings"]:
            console.print(f"  [yellow]warning[/] {warning}")


@app.command()
@_guard
def score(run_id: str, as_json: bool = typer.Option(False, "--json")) -> None:
    """Recompute every statistic and build the evidence ledger."""

    settings = _settings()
    ledger = service.score(settings, _run(settings, run_id))
    if as_json:
        _print_json(ledger)
        return
    table = Table(title=f"ledger · outcome: {ledger['outcome']}")
    for col in ("id", "verdict", "level", "Δ", "CI", "adj. p", "attested"):
        table.add_column(col)
    for e in ledger["entries"]:
        s = e["stats"] or {}
        ci = s.get("ci")
        table.add_row(
            e["prediction_id"],
            e["verdict"],
            LEVEL_NAMES[e["level"]],
            f"{s['directed_diff']:.4g}" if s else "—",
            f"[{ci[0]:.4g}, {ci[1]:.4g}]" if ci else "—",
            f"{s['p_adjusted']:.3g}" if s else "—",
            "yes" if e["attested"] else "no",
        )
    console.print(table)
    for k in ledger["kill_criteria"]:
        console.print(f"kill {k['id']}: {k['status']} ({k['rule']})")
    for problem in ledger["ingest_problems"]:
        console.print(f"[yellow]ingest[/] {problem}")


@app.command()
@_guard
def report(
    run_id: str, offline: bool = typer.Option(False, help="template narrative, no writer LLM")
) -> None:
    """Compile the ledger-bounded report (Markdown + LaTeX)."""

    settings = _settings()
    run = _run(settings, run_id)
    result = asyncio.run(service.report(settings, run, offline=offline))
    console.print(f"report {run.path(result['report_md'])}")
    console.print(
        f"lint   {result['violations']} sentence(s) repaired · narrative: {result['narrative_source']}"
    )


@app.command()
@_guard
def verify(run_id: str, as_json: bool = typer.Option(False, "--json")) -> None:
    """Re-derive lock, results, ledger and report integrity from disk (exit 1 on failure)."""

    settings = _settings()
    result = service.verify(_run(settings, run_id))
    if as_json:
        _print_json(result)
    else:
        for check in result["checks"]:
            mark = "skip" if check["skipped"] else ("[green] ok [/]" if check["ok"] else "[red]FAIL[/]")
            console.print(f"[{mark}] {check['name']:<14} {check['detail']}")
        console.print(f"journal head {result['journal_head']}  (anchor this externally)")
    if not result["ok"]:
        raise typer.Exit(1)


@app.command()
@_guard
def runs() -> None:
    """List runs in EXANTE_HOME."""

    table = Table()
    for col in ("run", "mode", "status", "outcome", "demo"):
        table.add_column(col)
    for meta in service.workspace(_settings()).list_runs():
        table.add_row(
            meta.get("run_id", ""),
            meta.get("mode", ""),
            meta.get("status", ""),
            meta.get("outcome", ""),
            "yes" if meta.get("synthetic_demo") else "",
        )
    console.print(table)


@app.command()
@_guard
def show(run_id: str) -> None:
    """Show a run's metadata and surviving hypotheses."""

    run = _run(_settings(), run_id)
    _print_json(run.meta)
    _, _, anomalies, hypotheses = load_stage1(run)
    for a in anomalies:
        console.print(f"[magenta]{a.id}[/] severity={a.severity} {a.summary}")
    for h in sorted(hypotheses, key=lambda h: (h.rank or 99, h.id)):
        console.print(f"[cyan]{h.id}[/] {h.status:<9} rank={h.rank or '-'} {h.title}")


@app.command()
@_guard
def graph(run_id: str, fmt: str = typer.Option("mermaid", "--format", help="mermaid | json")) -> None:
    """Print the anomaly graph."""

    run = _run(_settings(), run_id)
    data = run.read_json("stage1/anomaly_graph.json", {}) or {}
    if fmt == "json":
        _print_json(data)
    else:
        print(graph_to_mermaid(data.get("graph", {})))


@app.command()
@_guard
def fork(run_id: str, hypothesis: str = typer.Option(..., help="surviving hypothesis id")) -> None:
    """Start a new run on another surviving hypothesis (e.g. after a kill criterion tripped)."""

    settings = _settings()
    child = service.fork(settings, _run(settings, run_id), hypothesis)
    console.print(f"forked → {child.run_id}  (next: exante preregister {child.run_id})")


@app.command()
def serve(host: str = "127.0.0.1", port: int = 8765) -> None:
    """Serve the read-only API and the Ledger Console UI."""

    import uvicorn

    uvicorn.run("exante.api:app", host=host, port=port, log_level="info")


def main() -> None:
    app()


if __name__ == "__main__":
    main()

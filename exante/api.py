"""Read-only HTTP API for the Ledger Console UI.

The API never mutates a run: every lifecycle step goes through the CLI so it is journaled
from a single place. Responses contain artifact content only — never environment values.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from . import __version__, service
from .config import Settings
from .core.workspace import Run, WorkspaceError
from .prereg.lock import LockError, load_current

app = FastAPI(title="ExAnte API", version=__version__, docs_url="/api/docs", openapi_url="/api/openapi.json")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET"],
    allow_headers=["*"],
)
UI_DIST = Path(__file__).resolve().parent.parent / "ui" / "dist"


def _settings() -> Settings:
    try:
        return Settings.from_env()
    except ValueError as exc:
        raise HTTPException(500, f"invalid configuration: {exc}") from None


def _run(run_id: str) -> Run:
    try:
        return service.workspace(_settings()).get(run_id)
    except WorkspaceError as exc:
        raise HTTPException(404, str(exc)) from None


@app.get("/api/status")
def status() -> dict[str, Any]:
    return {"version": __version__, **_settings().status()}


@app.get("/api/runs")
def runs() -> list[dict[str, Any]]:
    return service.workspace(_settings()).list_runs()


@app.get("/api/runs/{run_id}")
def run_detail(run_id: str) -> dict[str, Any]:
    run = _run(run_id)
    return {
        "meta": run.meta,
        "lock": run.read_json("stage2/LOCK.json"),
        "stages": {
            "conjecture": run.exists("stage1/hypotheses.json") or run.exists("stage1/anomaly_graph.json"),
            "draft": run.exists("stage2/draft.json"),
            "locked": run.exists("stage2/LOCK.json"),
            "ledger": run.exists("stage3/ledger.json"),
            "report": run.exists("stage3/report/report.md"),
        },
        "journal_head": run.journal.head(),
    }


@app.get("/api/runs/{run_id}/graph")
def graph(run_id: str) -> dict[str, Any]:
    return _run(run_id).read_json("stage1/anomaly_graph.json", {}) or {}


@app.get("/api/runs/{run_id}/hypotheses")
def hypotheses(run_id: str) -> dict[str, Any]:
    run = _run(run_id)
    return {
        **(run.read_json("stage1/hypotheses.json", {}) or {}),
        "tournament": run.read_json("stage1/tournament.json", {}) or {},
    }


@app.get("/api/runs/{run_id}/prereg")
def prereg(run_id: str) -> dict[str, Any]:
    run = _run(run_id)
    try:
        current, value = load_current(run)
        locked: dict[str, Any] | None = {"digest": value, "prereg": current.to_dict()}
        error = ""
    except LockError as exc:
        locked, error = None, str(exc)
    return {
        "locked": locked,
        "lock_error": error if run.exists("stage2/LOCK.json") else "",
        "draft": run.read_json("stage2/draft.json"),
        "lock": run.read_json("stage2/LOCK.json"),
        "deviations": run.read_json("stage2/DEVIATIONS.json", []) or [],
    }


@app.get("/api/runs/{run_id}/ledger")
def ledger(run_id: str) -> dict[str, Any]:
    data = _run(run_id).read_json("stage3/ledger.json")
    if data is None:
        raise HTTPException(404, "not scored yet")
    return data


@app.get("/api/runs/{run_id}/report")
def report(run_id: str) -> dict[str, Any]:
    run = _run(run_id)
    if not run.exists("stage3/report/report.md"):
        raise HTTPException(404, "no report yet")
    return {
        "markdown": run.path("stage3/report/report.md").read_text(encoding="utf-8"),
        "lint": run.read_json("stage3/report/lint.json", {}) or {},
    }


@app.get("/api/runs/{run_id}/journal")
def journal(run_id: str) -> list[dict[str, Any]]:
    return [e.to_dict() for e in _run(run_id).journal.entries()]


@app.get("/api/runs/{run_id}/verify")
def verify(run_id: str) -> dict[str, Any]:
    return service.verify(_run(run_id))


if UI_DIST.is_dir():

    @app.get("/{path:path}", include_in_schema=False)
    def ui(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="not found")
        candidate = (UI_DIST / path).resolve()
        if path and candidate.is_file() and candidate.is_relative_to(UI_DIST):
            return FileResponse(candidate)
        return FileResponse(UI_DIST / "index.html")

"""Interactive FastAPI + SSE backend powering Oneiros Studio (`ui/`)."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

from fastapi import BackgroundTasks, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, HTMLResponse, StreamingResponse
from pydantic import BaseModel, Field

from . import __version__
from .config import Settings
from .core.redact import safe_error
from .core.workspace import GLOBAL_BUS, RunWorkspace
from .service import OneirosService, run_showcase_demo

UI_DIST = Path(__file__).resolve().parent.parent / "ui" / "dist"

app = FastAPI(
    title="Oneiros Research Studio API",
    version=__version__,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)


def _service() -> OneirosService:
    try:
        return OneirosService(Settings.from_env())
    except Exception as exc:
        raise HTTPException(status_code=500, detail=safe_error(exc)) from None


def _run(run_id: str) -> tuple[OneirosService, RunWorkspace]:
    svc = _service()
    try:
        return svc, svc.store.get_run(run_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from None


class SleepLaunchRequest(BaseModel):
    topic: str = Field(..., min_length=4, max_length=300)
    title: str = ""
    venue: str = "ICLR"
    resubmit_venue: str = "NeurIPS"
    offline: bool = False


class DemoLaunchRequest(BaseModel):
    live: bool = False


class VenueActionRequest(BaseModel):
    venue: str = "NeurIPS"
    char_limit: int = 5000


@app.get("/api/status")
def api_status() -> dict[str, Any]:
    svc = _service()
    return {"version": __version__, **svc.settings.public_status()}


@app.get("/api/doctor")
def api_doctor() -> dict[str, Any]:
    return _service().doctor()


@app.get("/api/wiki")
def api_wiki() -> dict[str, Any]:
    svc = _service()
    return {"snapshot": svc.wiki.snapshot(), "diagnostics": svc.wiki.meta_diagnose()}


@app.get("/api/runs")
def api_runs() -> list[dict[str, Any]]:
    return _service().store.list_runs()


@app.get("/api/runs/{run_id}")
def api_run_detail(run_id: str) -> dict[str, Any]:
    _, run = _run(run_id)
    return {
        "meta": run.meta,
        "stages": run.stage_summary(),
        "journal_head": run.journal.head(),
    }


@app.get("/api/runs/{run_id}/gap-graph")
def api_gap_graph(run_id: str) -> dict[str, Any]:
    _, run = _run(run_id)
    return run.read_json("stage1/gap_graph.json") or {"claims": [], "gaps": [], "mermaid": ""}


@app.get("/api/runs/{run_id}/hypotheses")
def api_hypotheses(run_id: str) -> dict[str, Any]:
    _, run = _run(run_id)
    return {
        "corpus": run.read_json("stage1/corpus.json") or [],
        **(run.read_json("stage1/hypotheses.json") or {"hypotheses": [], "selected_idea_id": ""}),
    }


@app.get("/api/runs/{run_id}/experiments")
def api_experiments(run_id: str) -> dict[str, Any]:
    _, run = _run(run_id)
    plan = run.read_json("stage2/plan.json") or {}
    script_rel = plan.get("script_relpath", "stage2/workspace/run_experiment.py")
    return {
        "plan": plan,
        "ledger": run.read_json("stage2/ledger.json"),
        "repairs": run.read_json("stage2/repairs.json") or [],
        "eval_audit": run.read_json("stage2/eval_audit.json"),
        "script_code": run.read_text(script_rel, ""),
    }


@app.get("/api/runs/{run_id}/reviews")
def api_reviews(run_id: str) -> dict[str, Any]:
    _, run = _run(run_id)
    return run.read_json("stage2/review_history.json") or {"rounds": []}


@app.get("/api/runs/{run_id}/manuscript")
def api_manuscript(run_id: str) -> dict[str, Any]:
    _, run = _run(run_id)
    figures = run.read_json("stage3/manuscript/figures/manifest.json") or []
    inline_figures = []
    for f in figures:
        inline_figures.append({**f, "svg_markup": run.read_text(f["svg"], "")})
    return {
        "markdown": run.read_text("stage3/manuscript/paper.md", ""),
        "latex": run.read_text("stage3/manuscript/paper.tex", ""),
        "bibtex": run.read_text("stage3/manuscript/references.bib", ""),
        "claim_lineage": run.read_json("stage3/claim_lineage.json") or [],
        "prose_repairs": run.read_json("stage3/manuscript/prose_repairs.json") or [],
        "figures": inline_figures,
    }


@app.get("/api/runs/{run_id}/assurance")
def api_assurance(run_id: str) -> dict[str, Any]:
    svc, run = _run(run_id)
    return {
        "assurance": run.read_json("stage3/assurance.json"),
        "verification": svc.verify_run(run),
    }


@app.get("/api/runs/{run_id}/lifecycle")
def api_lifecycle(run_id: str) -> dict[str, Any]:
    _, run = _run(run_id)
    return {
        "rebuttal": run.read_json("stage3/lifecycle/rebuttal_audit.json"),
        "rebuttal_markdown": run.read_text("stage3/lifecycle/REBUTTAL_RICH.md", ""),
        "openreview_paste": run.read_text("stage3/lifecycle/OPENREVIEW_PASTE.txt", ""),
        "resubmit": run.read_json("stage3/lifecycle/resubmit_report.json"),
        "talk": run.read_json("stage3/lifecycle/talk_manifest.json"),
        "speaker_notes": run.read_text("stage3/lifecycle/SPEAKER_NOTES.md", ""),
    }


@app.get("/api/runs/{run_id}/events")
def api_events(run_id: str) -> list[dict[str, Any]]:
    _, run = _run(run_id)
    return run.journal.entries()


@app.get("/api/runs/{run_id}/verify")
def api_verify(run_id: str) -> dict[str, Any]:
    svc, run = _run(run_id)
    return svc.verify_run(run)


@app.get("/api/runs/{run_id}/showcase", response_class=HTMLResponse)
def api_showcase_html(run_id: str) -> HTMLResponse:
    svc, run = _run(run_id)
    if not run.exists("SHOWCASE.html"):
        svc.render_showcase(run)
    return HTMLResponse(run.read_text("SHOWCASE.html"))


@app.post("/api/demo")
async def api_launch_demo(req: DemoLaunchRequest) -> dict[str, Any]:
    svc = _service()
    try:
        return await run_showcase_demo(live=req.live, home=svc.settings.home)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=safe_error(exc)) from None


@app.post("/api/sleep")
async def api_launch_sleep(req: SleepLaunchRequest, background: BackgroundTasks) -> dict[str, Any]:
    base_svc = _service()
    cfg = Settings.offline(base_svc.settings.home) if req.offline else base_svc.settings
    try:
        cfg.validate_independence()
    except Exception as exc:
        raise HTTPException(status_code=400, detail=safe_error(exc)) from None

    async def _job() -> None:
        svc = OneirosService(cfg)
        await svc.run_sleep_pipeline(
            topic=req.topic,
            title=req.title or req.topic,
            venue=req.venue,
            resubmit_venue=req.resubmit_venue,
            use_curated_corpus=req.offline,
        )

    background.add_task(_job)
    return {"accepted": True, "topic": req.topic, "mode": "offline_deterministic" if req.offline else "live"}


@app.post("/api/runs/{run_id}/rebuttal")
async def api_trigger_rebuttal(run_id: str, req: VenueActionRequest) -> dict[str, Any]:
    svc, run = _run(run_id)
    out = await svc.build_rebuttal(run, venue=req.venue, char_limit=req.char_limit)
    svc.render_showcase(run)
    return out


@app.post("/api/runs/{run_id}/resubmit")
def api_trigger_resubmit(run_id: str, req: VenueActionRequest) -> dict[str, Any]:
    svc, run = _run(run_id)
    out = svc.build_resubmit(run, target_venue=req.venue)
    svc.render_showcase(run)
    return out


@app.post("/api/runs/{run_id}/talk")
def api_trigger_talk(run_id: str, req: VenueActionRequest) -> dict[str, Any]:
    svc, run = _run(run_id)
    out = svc.build_talk(run, venue=req.venue)
    svc.render_showcase(run)
    return out


@app.get("/api/stream")
async def api_sse_stream(run_id: str = "*") -> StreamingResponse:
    async def event_gen():
        async with GLOBAL_BUS.subscribe(run_id) as queue:
            yield f"data: {json.dumps({'event': 'stream.connected', 'run_id': run_id})}\n\n"
            while True:
                try:
                    item = await asyncio.wait_for(queue.get(), timeout=15.0)
                    yield f"data: {json.dumps(item, ensure_ascii=False)}\n\n"
                except TimeoutError:
                    yield ": keepalive\n\n"

    return StreamingResponse(event_gen(), media_type="text/event-stream")


if UI_DIST.is_dir():

    @app.get("/{path:path}", include_in_schema=False)
    def serve_spa(path: str) -> FileResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        candidate = (UI_DIST / path).resolve()
        if path and candidate.is_file() and candidate.is_relative_to(UI_DIST):
            return FileResponse(candidate)
        return FileResponse(UI_DIST / "index.html")

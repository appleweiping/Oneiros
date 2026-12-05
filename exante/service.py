"""Service layer shared by the CLI, the API and the demo.

Each function performs one lifecycle step on a run and journals it. The lifecycle is:

    discover|extend|transfer|init → preregister → lock → (amend)* → run|ingest → score → report → verify
"""

from __future__ import annotations

import shutil
from pathlib import Path
from typing import Any

from .config import ROLES, Settings
from .conjecture.pipeline import conjecture, load_stage1
from .core.canonical import loads_strict
from .core.models import Hypothesis, Paper
from .core.workspace import Run, Workspace
from .ledger.ingest import ingest_external
from .ledger.scorer import score as score_ledger
from .ledger.verify import verify_run
from .ledger.writer import compile_report
from .literature import LiteratureSource, StaticLiterature, WebLiterature
from .llm.base import LLM, build_llm
from .prereg.compiler import PreregError, compile_prereg, finalize, from_draft
from .prereg.lock import amend as amend_prereg
from .prereg.lock import lock as lock_prereg
from .prereg.lock import lock_info
from .prereg.runner import run_commands


class ServiceError(RuntimeError):
    pass


def workspace(settings: Settings) -> Workspace:
    return Workspace(settings.home)


def build_llms(settings: Settings, roles: tuple[str, ...] = ROLES) -> dict[str, LLM]:
    """Instantiate role models, enforcing the cross-family rule (adversary/judge ≠ proposer)."""

    problems = settings.cross_family_problems()
    if problems and not settings.allow_same_family:
        raise ServiceError(
            "cross-family rule violated: "
            + "; ".join(problems)
            + ". Choose different model families or set EXANTE_ALLOW_SAME_FAMILY=1 (recorded in the journal)."
        )
    return {role: build_llm(settings.roles[role]) for role in roles}


def _record_models(run: Run, settings: Settings) -> None:
    run.journal.append(
        "models.configured",
        {
            "roles": {r: f"{s.provider}:{s.model}" for r, s in settings.roles.items()},
            "families": {r: s.family for r, s in settings.roles.items()},
            "same_family_override": bool(settings.cross_family_problems()) and settings.allow_same_family,
        },
    )


def load_corpus(path: Path | str) -> StaticLiterature:
    data = loads_strict(Path(path).read_text(encoding="utf-8"))
    papers = data.get("papers", data) if isinstance(data, dict) else data
    if not isinstance(papers, list):
        raise ServiceError('corpus file must be a list of papers or {"papers": [...]}')
    return StaticLiterature([Paper.from_dict(p) for p in papers if isinstance(p, dict)])


# ── Stage 1 ──────────────────────────────────────────────────────────────────────────────────


async def start_conjecture(
    settings: Settings,
    mode: str,
    inputs: dict[str, Any],
    *,
    title: str = "",
    literature: LiteratureSource | None = None,
    llms: dict[str, LLM] | None = None,
    synthetic_demo: bool = False,
) -> tuple[Run, dict[str, Any]]:
    llms = llms or build_llms(settings)
    literature = literature or WebLiterature(mailto=settings.openalex_mailto)
    label = title or inputs.get("domain") or f"{inputs.get('source', '')} to {inputs.get('target', '')}"
    run = workspace(settings).create_run(mode, label, inputs, synthetic_demo=synthetic_demo)
    _record_models(run, settings)
    summary = await conjecture(
        run, settings=settings, mode=mode, inputs=inputs, literature=literature, llms=llms
    )
    return run, summary


def init_run(settings: Settings, title: str) -> Run:
    """A run without Stage 1, for users who bring their own hypothesis."""

    return workspace(settings).create_run("manual", title, {"title": title})


def fork(settings: Settings, run: Run, hypothesis_id: str) -> Run:
    """Start a new run on another surviving hypothesis (e.g. after a falsification)."""

    _, _, _, hypotheses = load_stage1(run)
    target = next((h for h in hypotheses if h.id == hypothesis_id), None)
    if target is None or target.status != "survived":
        raise ServiceError(f"{hypothesis_id} is not a surviving hypothesis of {run.run_id}")
    meta = run.meta
    child = workspace(settings).create_run(
        meta.get("mode", "discover"),
        f"{meta.get('title', 'fork')} ({hypothesis_id})",
        meta.get("inputs", {}),
        synthetic_demo=run.synthetic_demo,
        parent_run=run.run_id,
    )
    shutil.copytree(run.path("stage1"), child.path("stage1"))
    child.journal.append(
        "run.forked", {"parent": run.run_id, "parent_head": run.journal.head(), "hypothesis": hypothesis_id}
    )
    child.set_status("ranked", selected_hypothesis=hypothesis_id)
    run.journal.append("run.forked_to", {"child": child.run_id, "hypothesis": hypothesis_id})
    return child


# ── Stage 2 ──────────────────────────────────────────────────────────────────────────────────


def _selected_hypothesis(run: Run, hypothesis_id: str | None) -> Hypothesis | None:
    _, _, _, hypotheses = load_stage1(run)
    if not hypotheses:
        return None
    hid = hypothesis_id or run.meta.get("selected_hypothesis")
    chosen = next((h for h in hypotheses if h.id == hid), None)
    if chosen is None:
        raise ServiceError(f"hypothesis {hid!r} not found in {run.run_id}")
    if chosen.status != "survived":
        raise ServiceError(
            f"hypothesis {chosen.id} has status {chosen.status!r}; only survivors can be registered"
        )
    return chosen


async def preregister(
    settings: Settings,
    run: Run,
    *,
    hypothesis_id: str | None = None,
    draft: dict[str, Any] | None = None,
    context: dict[str, Any] | None = None,
    llm: LLM | None = None,
) -> dict[str, Any]:
    """Compile a pre-registration draft (validated + power-planned) into ``stage2/draft.json``."""

    if lock_info(run):
        raise ServiceError("already locked; use `exante amend`")
    hypothesis = _selected_hypothesis(run, hypothesis_id)
    try:
        if draft is not None:
            prereg = finalize(
                from_draft(
                    draft,
                    run_id=run.run_id,
                    hypothesis=hypothesis,
                    settings=settings,
                    synthetic_demo=run.synthetic_demo,
                ),
                settings,
            )
            source = "file"
        else:
            if hypothesis is None:
                raise ServiceError("no Stage-1 hypothesis in this run; pass a draft file (--from-file)")
            llm = llm or build_llms(settings, ("proposer",))["proposer"]
            prereg = await compile_prereg(
                llm,
                run_id=run.run_id,
                hypothesis=hypothesis,
                context=context or run.meta.get("inputs", {}),
                settings=settings,
                synthetic_demo=run.synthetic_demo,
            )
            source = f"{llm.spec.provider}:{llm.spec.model}"
    except PreregError as exc:
        raise ServiceError(f"pre-registration rejected: {exc}") from None
    run.write_json("stage2/draft.json", prereg.to_dict())
    run.journal.append("prereg.drafted", {"source": source, "seeds_per_arm": prereg.seeds_per_arm})
    run.set_status("drafted")
    return prereg.to_dict()


def lock(settings: Settings, run: Run) -> dict[str, Any]:
    from .core.models import Preregistration

    data = run.read_json("stage2/draft.json")
    if not data:
        raise ServiceError("no draft; run `exante preregister` first")
    prereg = Preregistration.from_dict(data)
    try:
        finalize(prereg, settings)
    except PreregError as exc:
        raise ServiceError(f"draft is no longer valid: {exc}") from None
    return lock_prereg(run, prereg)


def amend(settings: Settings, run: Run, draft_path: Path | str, reason: str) -> dict[str, Any]:
    draft = loads_strict(Path(draft_path).read_text(encoding="utf-8"))
    if not isinstance(draft, dict):
        raise ServiceError("amendment file must be a JSON object")
    return amend_prereg(run, draft, settings=settings, reason=reason)


# ── Stage 3 ──────────────────────────────────────────────────────────────────────────────────


def run_experiments(
    run: Run, project_root: Path | str, only: list[str] | None = None
) -> list[dict[str, Any]]:
    return run_commands(run, project_root=project_root, only=only)


def ingest(run: Run, files: list[Path | str]) -> list[dict[str, Any]]:
    return [ingest_external(run, f) for f in files]


def score(settings: Settings, run: Run) -> dict[str, Any]:
    return score_ledger(run, settings)


async def report(
    settings: Settings, run: Run, *, llm: LLM | None = None, offline: bool = False
) -> dict[str, Any]:
    if llm is None and not offline:
        llm = build_llms(settings, ("writer",))["writer"]
    return await compile_report(run, llm)


def verify(run: Run) -> dict[str, Any]:
    return verify_run(run)

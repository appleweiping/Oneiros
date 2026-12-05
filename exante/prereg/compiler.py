"""Pre-registration compiler: LLM (or human) draft → validated, power-planned registration."""

from __future__ import annotations

import math
import re
from typing import Any

from ..config import Settings
from ..core.models import Command, Hypothesis, KillCriterion, Prediction, Preregistration
from ..llm.base import LLM
from .power import plan_power

ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_\-]{0,31}$")
ARM_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.@\-]{0,63}$")
SHELLS = {"sh", "bash", "zsh", "fish", "dash", "cmd", "cmd.exe", "powershell", "pwsh", "csh", "tcsh"}
OPS = {"<", "<=", ">", ">="}


class PreregError(ValueError):
    def __init__(self, problems: list[str]):
        super().__init__("; ".join(problems))
        self.problems = problems


def _num(value: Any) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if math.isfinite(value) else None


def from_draft(
    draft: dict[str, Any],
    *,
    run_id: str,
    hypothesis: Hypothesis | None,
    settings: Settings,
    synthetic_demo: bool = False,
) -> Preregistration:
    """Coerce a draft into a ``Preregistration`` (types only; semantics checked by ``validate``)."""

    predictions = []
    for index, item in enumerate(draft.get("predictions", []) or [], start=1):
        if not isinstance(item, dict):
            continue
        predictions.append(
            Prediction(
                id=str(item.get("id") or f"P{index}"),
                statement=" ".join(str(item.get("statement", "")).split()),
                metric=str(item.get("metric", "")).strip(),
                treatment=str(item.get("treatment", draft.get("treatment", ""))).strip(),
                comparator=str(item.get("comparator", "")).strip(),
                direction=str(item.get("direction", "")).strip().lower(),
                min_effect=_num(item.get("min_effect")) or 0.0,
                expected_sd=_num(item.get("expected_sd")) or 0.0,
                confirmatory=item.get("confirmatory", True) is not False,
                added_in_version=1,
            )
        )
    kills = []
    for index, item in enumerate(draft.get("kill_criteria", []) or [], start=1):
        if not isinstance(item, dict):
            continue
        kills.append(
            KillCriterion(
                id=str(item.get("id") or f"K{index}"),
                description=" ".join(str(item.get("description", "")).split()),
                prediction_id=str(item.get("prediction_id", "") or ""),
                arm=str(item.get("arm", "") or ""),
                metric=str(item.get("metric", "") or ""),
                op=str(item.get("op", "") or ""),
                value=_num(item.get("value")),
            )
        )
    commands = []
    for index, item in enumerate(draft.get("commands", []) or [], start=1):
        if not isinstance(item, dict):
            continue
        argv = item.get("argv", [])
        commands.append(
            Command(
                id=str(item.get("id") or f"cmd{index}"),
                argv=[str(a) for a in argv] if isinstance(argv, list) else [],
                timeout_s=int(item.get("timeout_s", 3600) or 3600),
                config_file=str(item.get("config_file", "") or ""),
            )
        )
    prereg = Preregistration(
        run_id=run_id,
        version=1,
        hypothesis_id=hypothesis.id if hypothesis else str(draft.get("hypothesis_id", "manual")),
        hypothesis=(hypothesis.statement if hypothesis else str(draft.get("hypothesis", ""))).strip(),
        rationale=" ".join(str(draft.get("rationale", "")).split()),
        treatment=str(draft.get("treatment", "")).strip(),
        baselines=[str(b).strip() for b in draft.get("baselines", []) or []],
        metrics=[str(m).strip() for m in draft.get("metrics", []) or []],
        datasets=[str(d).strip() for d in draft.get("datasets", []) or []],
        predictions=predictions,
        kill_criteria=kills,
        alpha=_num(draft.get("alpha")) or settings.alpha,
        power=_num(draft.get("power")) or settings.power,
        seeds_per_arm=0,
        commands=commands,
        synthetic_demo=synthetic_demo,
    )
    return prereg


def validate(prereg: Preregistration, settings: Settings, *, require_confirmatory: bool = True) -> list[str]:
    problems: list[str] = []
    arms = prereg.arms
    if not prereg.hypothesis:
        problems.append("hypothesis statement is empty")
    if not ARM_RE.match(prereg.treatment or ""):
        problems.append(f"invalid treatment arm name {prereg.treatment!r}")
    if len(prereg.baselines) < settings.min_baselines:
        problems.append(f"need >= {settings.min_baselines} baselines, got {len(prereg.baselines)}")
    if len(set(arms)) != len(arms):
        problems.append("arm names must be unique (treatment must not also be a baseline)")
    for arm in prereg.baselines:
        if not ARM_RE.match(arm):
            problems.append(f"invalid baseline arm name {arm!r}")
    if not prereg.metrics or len(set(prereg.metrics)) != len(prereg.metrics):
        problems.append("metrics must be a non-empty list of unique names")
    if not 0 < prereg.alpha <= 0.1:
        problems.append("alpha must be in (0, 0.1]")
    if not 0.5 <= prereg.power < 1:
        problems.append("power must be in [0.5, 1)")

    ids = [p.id for p in prereg.predictions]
    if not prereg.predictions:
        problems.append("at least one prediction is required")
    if len(set(ids)) != len(ids):
        problems.append("prediction ids must be unique")
    if require_confirmatory and not any(p.confirmatory for p in prereg.predictions):
        problems.append("at least one confirmatory prediction is required")
    for p in prereg.predictions:
        where = f"prediction {p.id}"
        if not ID_RE.match(p.id):
            problems.append(f"{where}: invalid id")
        if not p.statement:
            problems.append(f"{where}: empty statement")
        if p.metric not in prereg.metrics:
            problems.append(f"{where}: metric {p.metric!r} not in metrics")
        if p.treatment not in arms:
            problems.append(f"{where}: treatment arm {p.treatment!r} not registered")
        if p.comparator not in arms or p.comparator == p.treatment:
            problems.append(f"{where}: comparator must be a different registered arm")
        if p.direction not in {"greater", "less"}:
            problems.append(f"{where}: direction must be 'greater' or 'less'")
        if not p.min_effect > 0:
            problems.append(f"{where}: min_effect must be > 0 (smallest effect of interest)")
        if not p.expected_sd > 0:
            problems.append(f"{where}: expected_sd must be > 0")

    if not prereg.kill_criteria:
        problems.append("at least one kill criterion is required (what would falsify the hypothesis?)")
    for k in prereg.kill_criteria:
        where = f"kill criterion {k.id}"
        if not k.description:
            problems.append(f"{where}: empty description")
        if k.prediction_id:
            if k.prediction_id not in ids:
                problems.append(f"{where}: unknown prediction {k.prediction_id!r}")
        elif not (k.arm in arms and k.metric in prereg.metrics and k.op in OPS and k.value is not None):
            problems.append(f"{where}: needs prediction_id or a complete (arm, metric, op, value) rule")

    cmd_ids = [c.id for c in prereg.commands]
    if len(set(cmd_ids)) != len(cmd_ids):
        problems.append("command ids must be unique")
    for c in prereg.commands:
        where = f"command {c.id}"
        if not c.argv or any((not a) or ("\x00" in a) for a in c.argv):
            problems.append(f"{where}: argv must be a non-empty list of non-empty strings")
        elif c.argv[0].rsplit("/", 1)[-1].lower() in SHELLS or c.argv[:2] == ["python", "-c"]:
            problems.append(f"{where}: shells and inline code are not allowed (argv-only execution)")
        if not 1 <= c.timeout_s <= 7 * 24 * 3600:
            problems.append(f"{where}: timeout_s out of range")
    return problems


def finalize(
    prereg: Preregistration, settings: Settings, *, require_confirmatory: bool = True
) -> Preregistration:
    """Validate, run the power analysis, and fail closed on any problem."""

    problems = validate(prereg, settings, require_confirmatory=require_confirmatory)
    if not problems:
        plan = plan_power(
            prereg.predictions,
            alpha=prereg.alpha,
            power=prereg.power,
            min_seeds=settings.min_seeds,
            max_seeds=settings.max_seeds,
        )
        prereg.seeds_per_arm = plan.seeds_per_arm
        prereg.power_analysis = plan.to_dict()
        problems += plan.problems
    if problems:
        raise PreregError(problems)
    return prereg


async def compile_prereg(
    llm: LLM,
    *,
    run_id: str,
    hypothesis: Hypothesis,
    context: dict[str, Any],
    settings: Settings,
    synthetic_demo: bool = False,
) -> Preregistration:
    payload = {
        "hypothesis": hypothesis.to_dict(),
        "context": context,
        "min_baselines": settings.min_baselines,
        "alpha": settings.alpha,
        "power": settings.power,
    }
    draft = await llm.complete_json("draft_prereg", payload)
    prereg = from_draft(
        draft, run_id=run_id, hypothesis=hypothesis, settings=settings, synthetic_demo=synthetic_demo
    )
    return finalize(prereg, settings)

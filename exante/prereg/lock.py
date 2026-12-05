"""Hash lock and amendment policy for pre-registrations.

* ``lock``  — freezes version 1: ``stage2/prereg.v1.json`` + ``stage2/LOCK.json`` + journal entry.
* ``load_current`` — re-hashes the file on every read; a mismatch with the lock is a hard error.
* ``amend`` — creates version n+1. Every difference is logged as a *Deviation*. Once any result
  exists, added or changed predictions are permanently demoted to exploratory, predictions can
  no longer be removed, and loosening the analysis (alpha, arms, kill criteria) demotes every
  prediction.
"""

from __future__ import annotations

from typing import Any

from ..config import Settings
from ..core.canonical import digest
from ..core.journal import utc_now
from ..core.models import Preregistration
from ..core.workspace import Run
from .compiler import PreregError, finalize

_PRED_FIELDS = (
    "statement",
    "metric",
    "treatment",
    "comparator",
    "direction",
    "min_effect",
    "expected_sd",
    "confirmatory",
)
_GLOBAL_FIELDS = ("hypothesis", "treatment", "baselines", "metrics", "datasets", "alpha", "power")
_LOOSENING_FIELDS = ("alpha", "treatment", "baselines")


class LockError(RuntimeError):
    pass


def _path(version: int) -> str:
    return f"stage2/prereg.v{version}.json"


def lock_info(run: Run) -> dict[str, Any] | None:
    return run.read_json("stage2/LOCK.json")


def results_exist(run: Run) -> bool:
    journal = run.journal
    return bool(journal.find("run.completed") or journal.find("results.ingested"))


def lock(run: Run, prereg: Preregistration) -> dict[str, Any]:
    if lock_info(run):
        raise LockError("pre-registration already locked; use `exante amend`")
    if results_exist(run):
        raise LockError("results already exist for this run; a pre-registration must precede them")
    prereg.version = 1
    data = prereg.to_dict()
    value = digest(data)
    run.write_json(_path(1), data)
    entry = run.journal.append(
        "prereg.locked", {"version": 1, "digest": value, "seeds_per_arm": prereg.seeds_per_arm}
    )
    info = {
        "current": 1,
        "versions": [{"version": 1, "digest": value, "locked_at": utc_now(), "journal_seq": entry.seq}],
    }
    run.write_json("stage2/LOCK.json", info)
    run.set_status("locked", prereg_digest=value)
    return info


def load_version(run: Run, version: int) -> tuple[Preregistration, str]:
    info = lock_info(run)
    if not info:
        raise LockError("no locked pre-registration")
    record = next((v for v in info["versions"] if v["version"] == version), None)
    if record is None:
        raise LockError(f"version {version} was never locked")
    data = run.read_json(_path(version))
    if data is None:
        raise LockError(f"locked file for version {version} is missing")
    actual = digest(data)
    if actual != record["digest"]:
        raise LockError(
            f"pre-registration v{version} was modified after locking "
            f"(expected {record['digest'][:19]}…, found {actual[:19]}…)"
        )
    return Preregistration.from_dict(data), actual


def load_current(run: Run) -> tuple[Preregistration, str]:
    info = lock_info(run)
    if not info:
        raise LockError("no locked pre-registration")
    return load_version(run, int(info["current"]))


def locked_digests(run: Run) -> dict[str, int]:
    info = lock_info(run) or {"versions": []}
    return {v["digest"]: int(v["version"]) for v in info["versions"]}


def _pred_core(p: Any) -> dict[str, Any]:
    return {f: getattr(p, f) for f in _PRED_FIELDS}


def amend(run: Run, draft: dict[str, Any], *, settings: Settings, reason: str) -> dict[str, Any]:
    if not reason.strip():
        raise LockError("an amendment requires a written reason")
    current, current_digest = load_current(run)
    post_result = results_exist(run)
    new = Preregistration.from_dict({**current.to_dict(), **draft})
    new.run_id = current.run_id
    new.version = current.version + 1
    new.parent_digest = current_digest
    new.synthetic_demo = current.synthetic_demo  # a demo can never be upgraded to real evidence
    new.hypothesis_id = current.hypothesis_id

    deviations: list[dict[str, Any]] = []
    old_preds = {p.id: p for p in current.predictions}
    new_ids = {p.id for p in new.predictions}
    removed = sorted(set(old_preds) - new_ids)
    if removed and post_result:
        raise LockError(f"predictions {removed} cannot be removed after results exist; they must be reported")
    for pid in removed:
        deviations.append({"kind": "prediction_removed", "id": pid, "post_result": False})

    loosened = post_result and any(getattr(current, f) != getattr(new, f) for f in _LOOSENING_FIELDS)
    old_kills = [k.to_dict() for k in current.kill_criteria]
    new_kills = [k.to_dict() for k in new.kill_criteria]
    if old_kills != new_kills:
        deviations.append({"kind": "kill_criteria_changed", "post_result": post_result})
        loosened = loosened or post_result
    for field in _GLOBAL_FIELDS:
        if getattr(current, field) != getattr(new, field):
            deviations.append(
                {
                    "kind": "field_changed",
                    "field": field,
                    "old": getattr(current, field),
                    "new": getattr(new, field),
                    "post_result": post_result,
                }
            )
    if [c.to_dict() for c in current.commands] != [c.to_dict() for c in new.commands]:
        deviations.append({"kind": "commands_changed", "post_result": post_result})

    for p in new.predictions:
        old = old_preds.get(p.id)
        if old is None:
            kind = "prediction_added"
        elif _pred_core(old) != _pred_core(p):
            kind = "prediction_changed"
        else:
            p.added_in_version = old.added_in_version
            p.confirmatory = old.confirmatory
            kind = ""
        if kind:
            p.added_in_version = new.version
            demote = post_result and p.confirmatory
            if post_result:
                p.confirmatory = False
            deviations.append(
                {"kind": kind, "id": p.id, "post_result": post_result, "demoted_to_exploratory": demote}
            )
        if loosened and p.confirmatory:
            p.confirmatory = False
            deviations.append(
                {"kind": "analysis_loosened_after_results", "id": p.id, "demoted_to_exploratory": True}
            )

    if not deviations:
        raise LockError("amendment is identical to the current version")
    try:
        finalize(new, settings, require_confirmatory=not post_result)
    except PreregError as exc:
        raise LockError(f"amended pre-registration is invalid: {exc}") from None

    data = new.to_dict()
    value = digest(data)
    run.write_json(_path(new.version), data)
    entry = run.journal.append(
        "prereg.amended",
        {
            "version": new.version,
            "digest": value,
            "parent": current_digest,
            "reason": reason[:1000],
            "deviations": deviations,
        },
    )
    info = lock_info(run) or {"versions": []}
    info["current"] = new.version
    info["versions"].append(
        {"version": new.version, "digest": value, "locked_at": utc_now(), "journal_seq": entry.seq}
    )
    run.write_json("stage2/LOCK.json", info)
    log = run.read_json("stage2/DEVIATIONS.json", []) or []
    log.append({"version": new.version, "reason": reason[:1000], "deviations": deviations})
    run.write_json("stage2/DEVIATIONS.json", log)
    run.update_meta(prereg_digest=value)
    return {"version": new.version, "digest": value, "deviations": deviations}

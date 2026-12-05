"""Untrusted result ingestion (result contract 2.0).

Result files are untrusted input. A file is usable only if it:

* is ≤ 5 MiB of UTF-8 JSON without NaN/Infinity, with ``schema_version == "2.0"``;
* names this run and a ``prereg_digest`` that matches a *locked* version (results cannot be
  produced against an unregistered design);
* contains raw per-seed ``observations`` ``{arm, metric, seed, value}`` whose arms and metrics
  were registered in that version.

Attestation is never read from the file: a file is *attested* only if its SHA-256 appears in a
``run.completed`` journal entry written by the runner. Duplicates of the same
``(arm, metric, seed)`` inside one file are dropped (ambiguity fails closed); across files the
first journaled observation wins, so re-runs can never overwrite existing evidence.
"""

from __future__ import annotations

import re
import shutil
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..core.canonical import CanonicalError, is_digest, loads_strict, sha256_bytes
from ..core.models import Observation
from ..core.workspace import Run
from ..prereg.lock import LockError, load_version, locked_digests

MAX_BYTES = 5 * 1024 * 1024
MAX_OBSERVATIONS = 200_000
SCHEMA = "2.0"
_REV = re.compile(r"^[0-9a-f]{7,64}$")
_PLACEHOLDERS = {"", "unknown", "n/a", "na", "none", "null", "todo", "latest", "current", "default"}


@dataclass
class ResultFile:
    relative: str
    sha256: str
    attested: bool
    prereg_version: int
    provenance_complete: bool
    observations: list[Observation] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    def summary(self) -> dict[str, Any]:
        return {
            "file": self.relative,
            "sha256": self.sha256,
            "attested": self.attested,
            "prereg_version": self.prereg_version,
            "provenance_complete": self.provenance_complete,
            "observations": len(self.observations),
            "warnings": self.warnings,
        }


class IngestError(ValueError):
    pass


def provenance_complete(prov: dict[str, Any]) -> bool:
    rev = str(prov.get("code_revision", "")).lower().removeprefix("git:")
    dataset = str(prov.get("dataset_version", "")).strip().lower()
    return (
        bool(_REV.match(rev))
        and prov.get("working_tree_dirty") is not True
        and is_digest(prov.get("config_digest"))
        and dataset not in _PLACEHOLDERS
    )


def parse_result(raw: bytes, run: Run) -> tuple[dict[str, Any], int, list[Observation], list[str]]:
    """Validate one result document; raise ``IngestError`` on any structural problem."""

    if len(raw) > MAX_BYTES:
        raise IngestError(f"file is {len(raw)} bytes (max {MAX_BYTES})")
    try:
        doc = loads_strict(raw)
    except (UnicodeDecodeError, ValueError, CanonicalError, RecursionError) as exc:
        raise IngestError(f"not strict UTF-8 JSON: {exc}") from None
    if not isinstance(doc, dict):
        raise IngestError("top-level value must be an object")
    if doc.get("schema_version") != SCHEMA:
        raise IngestError(f"schema_version must be {SCHEMA!r}")
    if doc.get("run_id") != run.run_id:
        raise IngestError(f"run_id {doc.get('run_id')!r} does not match {run.run_id!r}")
    digests = locked_digests(run)
    declared = doc.get("prereg_digest")
    if declared not in digests:
        raise IngestError("prereg_digest does not match any locked pre-registration version")
    version = digests[declared]
    if doc.get("prereg_version") not in (None, version):
        raise IngestError("prereg_version disagrees with prereg_digest")
    try:
        prereg, _ = load_version(run, version)
    except LockError as exc:
        raise IngestError(str(exc)) from None
    arms, metrics = set(prereg.arms), set(prereg.metrics)
    raw_obs = doc.get("observations")
    if not isinstance(raw_obs, list) or not raw_obs:
        raise IngestError("observations must be a non-empty list")
    if len(raw_obs) > MAX_OBSERVATIONS:
        raise IngestError(f"too many observations ({len(raw_obs)})")
    warnings: list[str] = []
    observations: list[Observation] = []
    for index, item in enumerate(raw_obs):
        if not isinstance(item, dict):
            raise IngestError(f"observations[{index}] must be an object")
        arm, metric, seed, value = item.get("arm"), item.get("metric"), item.get("seed"), item.get("value")
        if arm not in arms:
            raise IngestError(f"observations[{index}]: arm {arm!r} was not registered")
        if metric not in metrics:
            raise IngestError(f"observations[{index}]: metric {metric!r} was not registered")
        if isinstance(seed, bool) or not isinstance(seed, int) or seed < 0:
            raise IngestError(f"observations[{index}]: seed must be a non-negative integer")
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            raise IngestError(f"observations[{index}]: value must be a finite number")
        observations.append(Observation(arm=arm, metric=metric, seed=seed, value=float(value)))
    for ignored in ("statistics", "p_value", "confidence_interval", "verdict", "level"):
        if ignored in doc:
            warnings.append(f"producer-supplied '{ignored}' ignored; ExAnte recomputes everything")
    return doc, version, observations, warnings


def ingest_external(run: Run, source: Path | str) -> dict[str, Any]:
    """Validate an external result file and copy it into the run (journaled, unattested)."""

    src = Path(source)
    if not src.is_file():
        raise IngestError(f"not a file: {src}")
    raw = src.read_bytes()
    doc, version, observations, warnings = parse_result(raw, run)
    if isinstance(doc.get("attestation"), dict):
        warnings.append("self-declared 'attestation' ignored; only runner-journaled files are attested")
    file_digest = sha256_bytes(raw)
    relative = f"stage3/results/external-{file_digest[7:19]}.json"
    target = run.path(relative)
    if target.exists():
        raise IngestError("this exact file was already ingested")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, target)
    run.journal.append(
        "results.ingested",
        {
            "result_file": relative,
            "sha256": file_digest,
            "prereg_version": version,
            "observations": len(observations),
            "warnings": warnings[:10],
        },
    )
    run.set_status("results_available")
    return {"file": relative, "sha256": file_digest, "prereg_version": version, "warnings": warnings}


def load_results(run: Run) -> tuple[list[ResultFile], list[str]]:
    """Load every journaled result file; unjournaled or altered files are rejected."""

    problems: list[str] = []
    journaled: dict[str, tuple[str, bool]] = {}
    order: dict[str, int] = {}
    for entry in run.journal.entries():
        if entry.event in {"run.completed", "results.ingested"}:
            journaled[entry.payload["result_file"]] = (
                entry.payload["sha256"],
                entry.event == "run.completed",
            )
            order.setdefault(entry.payload["result_file"], entry.seq)
    results_dir = run.path("stage3/results")
    files: list[ResultFile] = []
    on_disk = sorted(results_dir.glob("*.json")) if results_dir.exists() else []
    for path in on_disk:
        relative = f"stage3/results/{path.name}"
        raw = path.read_bytes()
        file_digest = sha256_bytes(raw)
        record = journaled.get(relative)
        if record is None:
            problems.append(f"{relative}: not entered via `exante run`/`exante ingest`; ignored")
            continue
        if record[0] != file_digest:
            problems.append(f"{relative}: modified after it was journaled; ignored")
            continue
        try:
            doc, version, observations, warnings = parse_result(raw, run)
        except IngestError as exc:
            problems.append(f"{relative}: {exc}")
            continue
        files.append(
            ResultFile(
                relative=relative,
                sha256=file_digest,
                attested=record[1],
                prereg_version=version,
                provenance_complete=provenance_complete(doc.get("provenance") or {}),
                observations=observations,
                warnings=warnings,
            )
        )
    for relative in sorted(set(journaled) - {f"stage3/results/{p.name}" for p in on_disk}):
        problems.append(f"{relative}: journaled result file is missing")

    # Duplicate policy (anti-cherry-picking):
    # * inside one file, conflicting (arm, metric, seed) rows are ambiguous → dropped entirely;
    # * across files, the FIRST journaled observation wins, so a later re-run can add new seeds
    #   but can never overwrite evidence that already exists.
    files.sort(key=lambda f: order.get(f.relative, 1 << 30))
    seen: set[tuple[str, str, int]] = set()
    within = superseded = 0
    for f in files:
        counts: dict[tuple[str, str, int], int] = {}
        for o in f.observations:
            key = (o.arm, o.metric, o.seed)
            counts[key] = counts.get(key, 0) + 1
        kept = []
        for o in f.observations:
            key = (o.arm, o.metric, o.seed)
            if counts[key] > 1:
                within += 1
            elif key in seen:
                superseded += 1
            else:
                kept.append(o)
        seen.update((o.arm, o.metric, o.seed) for o in kept)
        f.observations = kept
    if within:
        problems.append(f"{within} observations dropped: duplicated (arm, metric, seed) inside one file")
    if superseded:
        problems.append(
            f"{superseded} observations ignored: (arm, metric, seed) already recorded by an earlier file"
        )
    return files, problems

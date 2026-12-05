"""Run workspaces: one directory per research run, atomic JSON checkpoints, safe paths."""

from __future__ import annotations

import contextlib
import json
import os
import re
import secrets
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .canonical import loads_strict
from .journal import Journal, utc_now

RUN_ID_RE = re.compile(r"^[a-z0-9][a-z0-9\-]{2,80}$")


class WorkspaceError(RuntimeError):
    pass


def slugify(text: str, limit: int = 32) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return (slug[:limit].rstrip("-")) or "run"


def atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            os.unlink(tmp)
        raise


def atomic_write_json(path: Path, data: Any) -> None:
    atomic_write_text(path, json.dumps(data, indent=2, sort_keys=True, ensure_ascii=False) + "\n")


@dataclass
class Run:
    root: Path

    @property
    def run_id(self) -> str:
        return self.root.name

    @property
    def journal(self) -> Journal:
        return Journal(self.root / "journal.jsonl")

    def path(self, relative: str) -> Path:
        candidate = (self.root / relative).resolve()
        if not candidate.is_relative_to(self.root.resolve()):
            raise WorkspaceError(f"path escapes run directory: {relative}")
        return candidate

    def exists(self, relative: str) -> bool:
        return self.path(relative).exists()

    def read_json(self, relative: str, default: Any = None) -> Any:
        target = self.path(relative)
        if not target.exists():
            return default
        return loads_strict(target.read_text(encoding="utf-8"))

    def write_json(self, relative: str, data: Any) -> Path:
        target = self.path(relative)
        atomic_write_json(target, data)
        return target

    def write_text(self, relative: str, text: str) -> Path:
        target = self.path(relative)
        atomic_write_text(target, text)
        return target

    # -- run metadata ------------------------------------------------------------------------
    @property
    def meta(self) -> dict[str, Any]:
        return self.read_json("run.json", {}) or {}

    def update_meta(self, **changes: Any) -> dict[str, Any]:
        meta = self.meta
        meta.update(changes)
        meta["updated_at"] = utc_now()
        self.write_json("run.json", meta)
        return meta

    def set_status(self, status: str, **extra: Any) -> None:
        self.update_meta(status=status, **extra)

    @property
    def synthetic_demo(self) -> bool:
        return bool(self.meta.get("synthetic_demo"))


class Workspace:
    """Collection of runs under a root directory (``EXANTE_HOME`` or ``./exante_runs``)."""

    def __init__(self, root: Path | str):
        self.root = Path(root)

    def create_run(
        self,
        mode: str,
        title: str,
        inputs: dict[str, Any] | None = None,
        *,
        synthetic_demo: bool = False,
        parent_run: str = "",
    ) -> Run:
        stamp = datetime.now(UTC).strftime("%Y%m%d")
        run_id = f"{stamp}-{slugify(title)}-{secrets.token_hex(3)}"
        run = Run(self.root / run_id)
        run.root.mkdir(parents=True, exist_ok=False)
        run.write_json(
            "run.json",
            {
                "run_id": run_id,
                "mode": mode,
                "title": title,
                "inputs": inputs or {},
                "status": "created",
                "synthetic_demo": synthetic_demo,
                "parent_run": parent_run,
                "created_at": utc_now(),
            },
        )
        run.journal.append(
            "run.created",
            {"mode": mode, "title": title, "synthetic_demo": synthetic_demo, "parent": parent_run},
        )
        return run

    def get(self, run_id: str) -> Run:
        if not RUN_ID_RE.match(run_id or ""):
            raise WorkspaceError(f"invalid run id: {run_id!r}")
        run = Run(self.root / run_id)
        if not (run.root / "run.json").exists():
            raise WorkspaceError(f"run not found: {run_id}")
        return run

    def list_runs(self) -> list[dict[str, Any]]:
        if not self.root.exists():
            return []
        runs = []
        for child in sorted(self.root.iterdir(), reverse=True):
            if child.is_dir() and (child / "run.json").exists():
                try:
                    runs.append(Run(child).meta)
                except (ValueError, OSError):
                    continue
        return runs

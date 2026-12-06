"""Crash-safe workspace persistence, hash-chained event journal, and live SSE event bus."""

from __future__ import annotations

import asyncio
import contextlib
import hashlib
import json
import os
import re
import secrets
import tempfile
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .redact import redact_obj, redact_text

GENESIS_HASH = "sha256:" + ("0" * 64)
SAFE_RUN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_\-]{2,96}$")


def utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_bytes(data: bytes) -> str:
    return "sha256:" + hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def canonical_json(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)


def slugify(title: str, max_len: int = 38) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return s[:max_len].rstrip("-") or "research-run"


def atomic_write_text(path: Path, content: str) -> str:
    """Crash-safe write via temp file + fsync + os.replace; returns sha256 digest."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=".tmp-", dir=str(path.parent))
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(content)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(tmp, path)
    except BaseException:
        with contextlib.suppress(OSError):
            tmp.unlink()
        raise
    return sha256_text(content)


def atomic_write_json(path: Path, payload: Any, *, scrub: bool = True) -> str:
    clean = redact_obj(payload) if scrub else payload
    text = json.dumps(clean, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False) + "\n"
    return atomic_write_text(path, text)


class EventBus:
    """In-process async pub/sub bus powering live SSE updates in Oneiros Studio."""

    def __init__(self) -> None:
        self._subscribers: dict[str, set[asyncio.Queue[dict[str, Any]]]] = defaultdict(set)

    def publish(self, run_id: str, entry: dict[str, Any]) -> None:
        for q in list(self._subscribers.get(run_id, ())):
            with contextlib.suppress(asyncio.QueueFull):
                q.put_nowait(entry)
        for q in list(self._subscribers.get("*", ())):
            with contextlib.suppress(asyncio.QueueFull):
                q.put_nowait(entry)

    @contextlib.asynccontextmanager
    async def subscribe(self, run_id: str = "*"):
        q: asyncio.Queue[dict[str, Any]] = asyncio.Queue(maxsize=256)
        self._subscribers[run_id].add(q)
        try:
            yield q
        finally:
            self._subscribers[run_id].discard(q)


GLOBAL_BUS = EventBus()


@dataclass
class JournalVerifyReport:
    ok: bool
    entries: int
    head: str
    problems: list[str]


class HashJournal:
    """Append-only SHA-256 hash-chained event trace (`events.jsonl`)."""

    def __init__(self, path: Path, run_id: str) -> None:
        self.path = path
        self.run_id = run_id

    def entries(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        rows: list[dict[str, Any]] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
        return rows

    def head(self) -> str:
        rows = self.entries()
        return str(rows[-1]["hash"]) if rows else GENESIS_HASH

    def append(self, event: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        rows = self.entries()
        seq = len(rows) + 1
        prev = str(rows[-1]["hash"]) if rows else GENESIS_HASH
        clean_payload = redact_obj(payload or {})
        ts = utc_now()
        body = canonical_json({"seq": seq, "ts": ts, "prev": prev, "event": event, "payload": clean_payload})
        digest = sha256_text(f"{prev}|{body}")
        record = {
            "seq": seq,
            "ts": ts,
            "event": event,
            "prev": prev,
            "hash": digest,
            "payload": clean_payload,
        }
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        GLOBAL_BUS.publish(self.run_id, {"run_id": self.run_id, **record})
        return record

    def verify(self) -> JournalVerifyReport:
        if not self.path.exists():
            return JournalVerifyReport(ok=True, entries=0, head=GENESIS_HASH, problems=[])
        problems: list[str] = []
        prev = GENESIS_HASH
        rows = self.entries()
        for idx, row in enumerate(rows, start=1):
            if row.get("seq") != idx:
                problems.append(f"entry {idx}: expected seq={idx}, got {row.get('seq')}")
            if row.get("prev") != prev:
                problems.append(f"entry {idx}: prev hash mismatch")
            body = canonical_json(
                {
                    "seq": row.get("seq"),
                    "ts": row.get("ts"),
                    "prev": row.get("prev"),
                    "event": row.get("event"),
                    "payload": row.get("payload", {}),
                }
            )
            expected = sha256_text(f"{row.get('prev')}|{body}")
            if row.get("hash") != expected:
                problems.append(f"entry {idx}: payload/hash tampered")
            prev = str(row.get("hash", ""))
        return JournalVerifyReport(ok=not problems, entries=len(rows), head=prev, problems=problems)


class RunWorkspace:
    """Single research project run folder (`<home>/<run_id>/`)."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.run_id = self.root.name
        self.journal = HashJournal(self.root / "events.jsonl", self.run_id)

    def path(self, rel: str) -> Path:
        target = (self.root / rel).resolve()
        if not target.is_relative_to(self.root):
            raise ValueError(f"Unsafe relative path: {rel!r}")
        return target

    def exists(self, rel: str) -> bool:
        return self.path(rel).exists()

    def write_json(self, rel: str, data: Any, *, scrub: bool = True) -> str:
        return atomic_write_json(self.path(rel), data, scrub=scrub)

    def read_json(self, rel: str, default: Any = None) -> Any:
        p = self.path(rel)
        if not p.exists():
            return default
        return json.loads(p.read_text(encoding="utf-8"))

    def write_text(self, rel: str, text: str, *, scrub: bool = True) -> str:
        return atomic_write_text(self.path(rel), redact_text(text) if scrub else text)

    def read_text(self, rel: str, default: str = "") -> str:
        p = self.path(rel)
        return p.read_text(encoding="utf-8") if p.exists() else default

    @property
    def meta(self) -> dict[str, Any]:
        return self.read_json("run.json", {}) or {}

    def update_meta(self, **updates: Any) -> dict[str, Any]:
        cur = self.meta
        cur.update(redact_obj(updates))
        cur["updated_at"] = utc_now()
        self.write_json("run.json", cur)
        return cur

    def stage_summary(self) -> dict[str, bool]:
        return {
            "w1_discovery": self.exists("stage1/hypotheses.json"),
            "w2_experiments": self.exists("stage2/ledger.json"),
            "w3_review": self.exists("stage2/review_history.json"),
            "w4_manuscript": self.exists("stage3/manuscript/paper.md"),
            "assurance": self.exists("stage3/assurance.json"),
            "w5_rebuttal": self.exists("stage3/lifecycle/REBUTTAL_RICH.md"),
            "w6_resubmit": self.exists("stage3/lifecycle/resubmit_report.json"),
            "w7_talk": self.exists("stage3/lifecycle/slides.html"),
            "showcase": self.exists("SHOWCASE.html"),
        }


class WorkspaceStore:
    """Manages all Oneiros runs and the shared Research Wiki under `ONEIROS_HOME`."""

    def __init__(self, home: Path) -> None:
        self.home = home.resolve()
        self.home.mkdir(parents=True, exist_ok=True)

    def create_run(
        self,
        title: str,
        *,
        mode: str = "discover",
        topic: str = "",
        execution_mode: str = "live",
        roles_meta: dict[str, Any] | None = None,
    ) -> RunWorkspace:
        stamp = datetime.now(UTC).strftime("%Y%m%d")
        rid = f"{stamp}-{slugify(title)}-{secrets.token_hex(3)}"
        run = RunWorkspace(self.home / rid)
        run.root.mkdir(parents=True, exist_ok=True)
        now = utc_now()
        meta = {
            "run_id": rid,
            "title": title,
            "topic": topic or title,
            "mode": mode,
            "execution_mode": execution_mode,  # "live" | "offline_deterministic"
            "status": "initialized",
            "created_at": now,
            "updated_at": now,
            "roles": roles_meta or {},
            "selected_idea_id": "",
            "latest_review_score": None,
            "assurance_passed": None,
        }
        run.write_json("run.json", meta)
        run.journal.append("run.created", {"title": title, "mode": mode, "execution_mode": execution_mode})
        return run

    def get_run(self, run_id: str) -> RunWorkspace:
        if not SAFE_RUN_ID_RE.match(run_id):
            raise FileNotFoundError(f"Invalid run id: {run_id!r}")
        candidate = (self.home / run_id).resolve()
        if not candidate.is_relative_to(self.home) or not (candidate / "run.json").is_file():
            raise FileNotFoundError(f"Run not found: {run_id}")
        return RunWorkspace(candidate)

    def list_runs(self) -> list[dict[str, Any]]:
        items: list[dict[str, Any]] = []
        if not self.home.exists():
            return items
        for child in sorted(self.home.iterdir(), reverse=True):
            if child.is_dir() and (child / "run.json").is_file():
                ws = RunWorkspace(child)
                meta = ws.meta
                meta["stages"] = ws.stage_summary()
                meta["journal_head"] = ws.journal.head()
                items.append(meta)
        items.sort(key=lambda r: r.get("updated_at", ""), reverse=True)
        return items

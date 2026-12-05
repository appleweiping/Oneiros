"""Append-only, hash-chained run journal.

Each entry stores the digest of the previous entry, so rewriting, reordering or deleting any
entry in the middle of the history breaks the chain and is detected by :meth:`Journal.verify`.
Truncating the *tail* cannot be detected from the file alone; ``exante verify`` therefore
prints the head digest so it can be anchored externally (e.g. in a git commit or a paper
appendix).
"""

from __future__ import annotations

import json
import os
import threading
from collections.abc import Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from .canonical import CanonicalError, digest, loads_strict

GENESIS = "sha256:" + "0" * 64


def utc_now() -> str:
    return datetime.now(UTC).replace(microsecond=0).isoformat()


@dataclass(frozen=True)
class JournalEntry:
    seq: int
    ts: str
    event: str
    payload: dict[str, Any]
    prev: str
    hash: str

    def body(self) -> dict[str, Any]:
        return {
            "seq": self.seq,
            "ts": self.ts,
            "event": self.event,
            "payload": self.payload,
            "prev": self.prev,
        }

    def to_dict(self) -> dict[str, Any]:
        return {**self.body(), "hash": self.hash}


@dataclass
class JournalReport:
    ok: bool
    entries: int
    head: str
    problems: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {"ok": self.ok, "entries": self.entries, "head": self.head, "problems": self.problems}


class Journal:
    """Hash-chained JSONL journal stored at ``<run>/journal.jsonl``."""

    _lock = threading.Lock()

    def __init__(self, path: Path):
        self.path = Path(path)

    # -- reading -----------------------------------------------------------------------------
    def entries(self) -> Iterator[JournalEntry]:
        if not self.path.exists():
            return
        with self.path.open("r", encoding="utf-8") as handle:
            for line in handle:
                line = line.strip()
                if not line:
                    continue
                raw = loads_strict(line)
                yield JournalEntry(
                    seq=int(raw["seq"]),
                    ts=str(raw["ts"]),
                    event=str(raw["event"]),
                    payload=dict(raw.get("payload") or {}),
                    prev=str(raw["prev"]),
                    hash=str(raw["hash"]),
                )

    def head(self) -> str:
        last = GENESIS
        for entry in self.entries():
            last = entry.hash
        return last

    def find(self, event: str) -> list[JournalEntry]:
        return [entry for entry in self.entries() if entry.event == event]

    # -- writing -----------------------------------------------------------------------------
    def append(self, event: str, payload: dict[str, Any] | None = None) -> JournalEntry:
        payload = dict(payload or {})
        with self._lock:
            entries = list(self.entries())
            prev = entries[-1].hash if entries else GENESIS
            seq = len(entries)
            body = {"seq": seq, "ts": utc_now(), "event": event, "payload": payload, "prev": prev}
            entry = JournalEntry(hash=digest(body), **body)
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(entry.to_dict(), sort_keys=True, ensure_ascii=False) + "\n")
                handle.flush()
                os.fsync(handle.fileno())
            return entry

    # -- verification ------------------------------------------------------------------------
    def verify(self) -> JournalReport:
        problems: list[str] = []
        prev = GENESIS
        count = 0
        try:
            for index, entry in enumerate(self.entries()):
                count += 1
                if entry.seq != index:
                    problems.append(f"entry {index}: sequence number {entry.seq} out of order")
                if entry.prev != prev:
                    problems.append(f"entry {index} ({entry.event}): broken prev-link")
                try:
                    recomputed = digest(entry.body())
                except CanonicalError as exc:
                    problems.append(f"entry {index}: not canonical ({exc})")
                    recomputed = ""
                if recomputed != entry.hash:
                    problems.append(f"entry {index} ({entry.event}): content hash mismatch")
                prev = entry.hash
        except (ValueError, KeyError, TypeError) as exc:
            problems.append(f"journal unreadable: {exc}")
        return JournalReport(ok=not problems, entries=count, head=prev, problems=problems)

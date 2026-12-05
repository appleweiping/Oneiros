"""``exante verify``: re-derive every trust claim of a run from files on disk.

Checks, in order:

1. the journal hash chain is intact;
2. every locked pre-registration file still hashes to its LOCK.json digest, and LOCK.json
   agrees with the ``prereg.locked`` / ``prereg.amended`` journal entries;
3. every result file was journaled and is unmodified (no unjournaled files);
4. the stored ledger equals the last journaled ledger digest **and** an independent
   recomputation from the locked pre-registration + result files reproduces it byte-for-byte;
5. the report on disk matches the last ``report.compiled`` entry and was compiled from the current ledger.

Tail truncation of the journal cannot be detected from the run alone, so the head digest is
always printed for external anchoring.
"""

from __future__ import annotations

from typing import Any

from ..core.canonical import CanonicalError, digest, sha256_bytes
from ..core.workspace import Run
from ..prereg.lock import LockError, load_version, lock_info
from .ingest import load_results
from .scorer import recompute


def _check(name: str, ok: bool, detail: str, *, skipped: bool = False) -> dict[str, Any]:
    return {"name": name, "ok": ok, "skipped": skipped, "detail": detail}


def verify_run(run: Run) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    report = run.journal.verify()
    checks.append(
        _check(
            "journal_chain",
            report.ok,
            f"{report.entries} entries intact" if report.ok else "; ".join(report.problems[:5]),
        )
    )
    entries = list(run.journal.entries()) if report.ok else []

    # 2. pre-registration lock
    info = lock_info(run)
    if not info:
        checks.append(_check("prereg_lock", True, "no pre-registration locked yet", skipped=True))
    else:
        journaled = {
            int(e.payload["version"]): e.payload["digest"]
            for e in entries
            if e.event in {"prereg.locked", "prereg.amended"}
        }
        problems = []
        for record in info.get("versions", []):
            version = int(record["version"])
            try:
                _, actual = load_version(run, version)
            except (LockError, CanonicalError, ValueError) as exc:
                problems.append(str(exc))
                continue
            if journaled.get(version) != actual:
                problems.append(f"v{version} digest disagrees with the journal")
        if set(journaled) != {int(r["version"]) for r in info.get("versions", [])}:
            problems.append("LOCK.json versions disagree with journaled versions")
        checks.append(
            _check(
                "prereg_lock",
                not problems,
                f"{len(journaled)} version(s) match their digests" if not problems else "; ".join(problems),
            )
        )

    # 3. result files
    if info:
        files, problems = load_results(run)
        bad = [p for p in problems if "modified" in p or "not entered" in p or "missing" in p]
        checks.append(
            _check(
                "result_files",
                not bad,
                f"{len(files)} journaled file(s) unmodified" if not bad else "; ".join(bad[:5]),
            )
        )

    # 4. ledger
    stored = run.read_json("stage3/ledger.json")
    built = [e for e in entries if e.event == "ledger.built"]
    if not stored:
        checks.append(_check("ledger", True, "not scored yet", skipped=True))
    else:
        stored_digest = digest(stored)
        problems = []
        if not built or built[-1].payload.get("digest") != stored_digest:
            problems.append("ledger.json differs from the last journaled ledger digest")
        try:
            fresh = digest(recompute(run, stored))
            if fresh != stored_digest:
                problems.append(
                    "independent recomputation does not reproduce ledger.json "
                    "(tampered ledger, or results/amendments added after scoring — re-run `exante score`)"
                )
        except (LockError, ValueError) as exc:
            problems.append(f"recomputation failed: {exc}")
        checks.append(
            _check(
                "ledger",
                not problems,
                f"recomputed ledger matches {stored_digest[:23]}…" if not problems else "; ".join(problems),
            )
        )

    # 5. report
    compiled = [e for e in entries if e.event == "report.compiled"]
    path = run.path("stage3/report/report.md")
    if not compiled and not path.exists():
        checks.append(_check("report", True, "no report compiled yet", skipped=True))
    elif not compiled or not path.exists():
        checks.append(_check("report", False, "report file and journal disagree about its existence"))
    else:
        actual = sha256_bytes(path.read_bytes())
        ok = actual == compiled[-1].payload.get("report_md")
        stale = stored is not None and compiled[-1].payload.get("ledger_digest") != digest(stored)
        if not ok:
            detail = "report.md was edited after compilation"
        elif stale:
            detail = "report.md was compiled from an older ledger; its claims may not match - re-run `exante report`"
        else:
            detail = "report.md matches the journal and the current ledger"
        checks.append(_check("report", ok and not stale, detail))

    return {
        "run_id": run.run_id,
        "ok": all(c["ok"] for c in checks),
        "synthetic_demo": run.synthetic_demo,
        "journal_head": report.head,
        "checks": checks,
    }

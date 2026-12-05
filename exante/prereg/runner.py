"""Attested runner: executes ONLY the commands frozen in the locked pre-registration.

Safety and provenance properties:

* argv-only (``shell=False``), stdin closed, per-command timeout, cwd confined to an existing
  project root, environment scrubbed of anything secret-looking;
* the command receives ``EXANTE_OUTPUT`` (where to write ``{"observations": [...]}``),
  ``EXANTE_SEEDS``, ``EXANTE_ARMS``, ``EXANTE_METRICS`` and ``EXANTE_PREREG_DIGEST``;
* the runner — not the experiment — writes the result envelope, stamping the prereg digest,
  git revision (+ dirty flag), config digest, stdout/stderr digests and timing, and records the
  result file's SHA-256 in the journal. Only files whose digest appears in a ``run.completed``
  journal entry are treated as *attested*.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

from ..core.canonical import loads_strict, sha256_bytes
from ..core.journal import utc_now
from ..core.redact import safe_error, scrubbed_env
from ..core.workspace import Run
from .lock import load_current

RESULT_SCHEMA = "2.0"


class RunnerError(RuntimeError):
    pass


def _git(project_root: Path, *args: str) -> str:
    try:
        out = subprocess.run(
            ["git", *args], cwd=project_root, capture_output=True, text=True, timeout=20, check=True
        )
        return out.stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def _resolve_argv(argv: list[str], env: dict[str, str]) -> list[str]:
    head = argv[0]
    if head in {"python", "python3"}:
        return [sys.executable, *argv[1:]]
    resolved = shutil.which(head, path=env.get("PATH"))
    if not resolved:
        raise RunnerError(f"executable not found: {head}")
    return [resolved, *argv[1:]]


def run_commands(
    run: Run, *, project_root: Path | str, only: list[str] | None = None
) -> list[dict[str, Any]]:
    prereg, prereg_digest = load_current(run)
    if not prereg.commands:
        raise RunnerError("the locked pre-registration declares no commands; use `exante ingest`")
    root = Path(project_root).resolve()
    if not root.is_dir():
        raise RunnerError(f"project root does not exist: {root}")
    seeds = list(range(prereg.seeds_per_arm))
    revision = _git(root, "rev-parse", "HEAD")
    dirty = bool(_git(root, "status", "--porcelain")) if revision else False
    outcomes = []
    completed = {
        (e.payload.get("command_id"), e.payload.get("prereg_version"))
        for e in run.journal.find("run.completed")
    }
    for command in prereg.commands:
        if only and command.id not in only:
            continue
        if (command.id, prereg.version) in completed:
            raise RunnerError(
                f"{command.id} already completed for pre-registration v{prereg.version}; re-running "
                "until a result looks better is p-hacking — amend the pre-registration to re-run"
            )
        staging = run.path(f"stage3/staging/{command.id}.json")
        staging.parent.mkdir(parents=True, exist_ok=True)
        if staging.exists():
            staging.unlink()
        env = scrubbed_env(
            {
                "EXANTE_OUTPUT": str(staging),
                "EXANTE_SEEDS": ",".join(str(s) for s in seeds),
                "EXANTE_ARMS": ",".join(prereg.arms),
                "EXANTE_METRICS": ",".join(prereg.metrics),
                "EXANTE_PREREG_DIGEST": prereg_digest,
                "EXANTE_PREREG_VERSION": str(prereg.version),
            }
        )
        config_digest = sha256_bytes(" ".join(command.argv).encode("utf-8"))
        if command.config_file:
            config_path = (root / command.config_file).resolve()
            if not config_path.is_relative_to(root) or not config_path.is_file():
                raise RunnerError(f"{command.id}: config_file must be a file inside the project root")
            config_digest = sha256_bytes(config_path.read_bytes())
        argv = _resolve_argv(command.argv, env)
        started = utc_now()
        t0 = time.monotonic()
        try:
            proc = subprocess.run(
                argv,
                cwd=root,
                env=env,
                stdin=subprocess.DEVNULL,
                capture_output=True,
                timeout=command.timeout_s,
                shell=False,
                check=False,
            )
            exit_code, stdout, stderr = proc.returncode, proc.stdout, proc.stderr
        except subprocess.TimeoutExpired as exc:
            exit_code, stdout, stderr = -9, exc.stdout or b"", (exc.stderr or b"") + b"\n[timeout]"
        elapsed = round(time.monotonic() - t0, 3)
        base = {
            "command_id": command.id,
            "exit_code": exit_code,
            "elapsed_s": elapsed,
            "stdout_sha256": sha256_bytes(stdout or b""),
            "stderr_sha256": sha256_bytes(stderr or b""),
        }
        if exit_code != 0 or not staging.exists():
            reason = "non-zero exit" if exit_code != 0 else "no observations written to EXANTE_OUTPUT"
            run.journal.append(
                "run.failed",
                {
                    **base,
                    "reason": reason,
                    "stderr_tail": safe_error((stderr or b"")[-400:].decode("utf-8", "replace"), 400),
                },
            )
            outcomes.append({**base, "ok": False, "reason": reason})
            continue
        try:
            produced = loads_strict(staging.read_bytes())
            observations = produced["observations"]
            if not isinstance(observations, list):
                raise TypeError("observations must be a list")
        except (ValueError, KeyError, TypeError) as exc:
            run.journal.append("run.failed", {**base, "reason": f"bad output: {safe_error(exc, 200)}"})
            outcomes.append({**base, "ok": False, "reason": "bad output"})
            continue
        envelope = {
            "schema_version": RESULT_SCHEMA,
            "run_id": run.run_id,
            "prereg_version": prereg.version,
            "prereg_digest": prereg_digest,
            "provenance": {
                "code_revision": revision,
                "working_tree_dirty": dirty,
                "dataset_version": ",".join(prereg.datasets),
                "config_digest": config_digest,
                "command_id": command.id,
                "argv": command.argv,
            },
            "attestation": {"runner": "exante", "started_at": started, "finished_at": utc_now(), **base},
            "observations": observations,
        }
        relative = f"stage3/results/attested-{command.id}-v{prereg.version}.json"
        target = run.write_json(relative, envelope)
        file_digest = sha256_bytes(target.read_bytes())
        run.journal.append(
            "run.completed",
            {
                **base,
                "result_file": relative,
                "sha256": file_digest,
                "prereg_version": prereg.version,
                "prereg_digest": prereg_digest,
                "observations": len(observations),
            },
        )
        staging.unlink(missing_ok=True)
        outcomes.append({**base, "ok": True, "result_file": relative, "sha256": file_digest})
    if not outcomes:
        raise RunnerError("no matching commands to run")
    run.set_status("results_pending" if not any(o["ok"] for o in outcomes) else "results_available")
    return outcomes

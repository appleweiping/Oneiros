"""Remote SSH GPU execution bridge: stages experiment script via scp, runs via ssh, polls milestones, and fetches results."""

from __future__ import annotations

import json
import shlex
import shutil
import subprocess
import time
from pathlib import Path
from typing import Any

from ..config import Settings
from ..core.redact import safe_error


class SSHRunnerError(RuntimeError):
    pass


def dispatch_and_collect_ssh(
    settings: Settings,
    *,
    script_path: Path,
    seeds: list[int],
    timeout_s: int = 600,
) -> dict[str, Any]:
    """Upload `script_path` to configured remote GPU host, run with seed list, and collect JSON output."""
    if not settings.ssh_host or not settings.ssh_user:
        raise SSHRunnerError(
            "SSH remote runner requires ONEIROS_SSH_HOST and ONEIROS_SSH_USER in environment."
        )
    ssh_bin = shutil.which("ssh")
    scp_bin = shutil.which("scp")
    if not ssh_bin or not scp_bin:
        raise SSHRunnerError("`ssh` and `scp` binaries are required on PATH for remote execution.")

    remote_root = (settings.ssh_remote_dir or "~/oneiros_remote_runs").rstrip("/")
    job_dir = f"{remote_root}/job_{int(time.time())}"
    target = f"{settings.ssh_user}@{settings.ssh_host}"
    port_str = str(settings.ssh_port)
    ssh_base = [ssh_bin, "-p", port_str, "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", target]

    mkdir_proc = subprocess.run(
        [*ssh_base, f"mkdir -p {shlex.quote(job_dir)}"],
        capture_output=True,
        text=True,
        timeout=30,
        check=False,
    )
    if mkdir_proc.returncode != 0:
        raise SSHRunnerError(f"SSH mkdir failed: {safe_error(mkdir_proc.stderr)}")

    scp_up = subprocess.run(
        [
            scp_bin,
            "-P",
            port_str,
            "-o",
            "BatchMode=yes",
            str(script_path),
            f"{target}:{job_dir}/run_experiment.py",
        ],
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    if scp_up.returncode != 0:
        raise SSHRunnerError(f"SCP upload failed: {safe_error(scp_up.stderr)}")

    seeds_csv = ",".join(str(s) for s in seeds)
    out_remote = f"{job_dir}/results.json"
    remote_cmd = (
        f"cd {shlex.quote(job_dir)} && "
        f"ONEIROS_SEEDS={shlex.quote(seeds_csv)} ONEIROS_OUTPUT={shlex.quote(out_remote)} "
        f"python3 run_experiment.py"
    )
    exec_proc = subprocess.run(
        [*ssh_base, remote_cmd],
        capture_output=True,
        text=True,
        timeout=timeout_s,
        check=False,
    )
    if exec_proc.returncode != 0:
        raise SSHRunnerError(
            f"Remote GPU script exited {exec_proc.returncode}: {safe_error(exec_proc.stderr)}"
        )

    fetch_proc = subprocess.run(
        [*ssh_base, f"cat {shlex.quote(out_remote)}"],
        capture_output=True,
        text=True,
        timeout=45,
        check=False,
    )
    if fetch_proc.returncode != 0:
        raise SSHRunnerError(f"Failed to read remote results.json: {safe_error(fetch_proc.stderr)}")

    return json.loads(fetch_proc.stdout)

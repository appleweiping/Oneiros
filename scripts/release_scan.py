"""Release gate: secrets, private endpoints, legacy names, version drift, oversized files.

Scans git-tracked (and staged) files only. Exit code 1 on any finding.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_BYTES = 2 * 1024 * 1024
BINARY = {".png", ".jpg", ".jpeg", ".gif", ".ico", ".woff", ".woff2", ".pdf"}

SECRET_PATTERNS = {
    "anthropic key": re.compile(r"sk-ant-[A-Za-z0-9_\-]{20,}"),
    "openai-style key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9]{32,}"),
    "github token": re.compile(r"\b(?:ghp|gho|ghs|ghu|github_pat)_[A-Za-z0-9_]{20,}"),
    "aws access key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "slack token": re.compile(r"\bxox[abprs]-[A-Za-z0-9\-]{10,}"),
    "private key block": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "assigned secret": re.compile(
        r"(?i)\b[A-Z0-9_]*(?:API_KEY|TOKEN|SECRET|PASSWORD)\s*=\s*['\"]?[A-Za-z0-9_\-]{16,}"
    ),
}
PRIVATE_ENDPOINT = re.compile(
    r"\b(?:10\.\d{1,3}|192\.168|172\.(?:1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}\b|\.internal\b|\.corp\b"
)
LEGACY = re.compile(
    r"WEIPING_LAB|weiping-lab|weiping_lab|VIPIN_|vlab\b|agentmemory|WEIPING_WIKI|WEIPING_COUNCIL"
)
LEGACY_ALLOWED = {"CHANGELOG.md", "scripts/release_scan.py"}


def tracked_files() -> list[str]:
    out = subprocess.run(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    return [line for line in out.splitlines() if line and (ROOT / line).is_file()]


def versions() -> dict[str, str]:
    found: dict[str, str] = {}
    init = (ROOT / "exante/__init__.py").read_text(encoding="utf-8")
    match = re.search(r'__version__\s*=\s*"([^"]+)"', init)
    found["exante/__init__.py"] = match.group(1) if match else "?"
    found["pyproject.toml"] = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"][
        "version"
    ]
    ui = ROOT / "ui/package.json"
    if ui.exists():
        found["ui/package.json"] = json.loads(ui.read_text(encoding="utf-8")).get("version", "?")
    citation = ROOT / "CITATION.cff"
    if citation.exists():
        match = re.search(r"^version:\s*\"?([^\"\n]+)\"?", citation.read_text(encoding="utf-8"), re.M)
        found["CITATION.cff"] = match.group(1).strip() if match else "?"
    return found


def main() -> int:
    findings: list[str] = []
    files = tracked_files()
    for rel in files:
        path = ROOT / rel
        if rel == ".env" or rel.endswith("/.env"):
            findings.append(f"{rel}: .env must never be tracked")
        size = path.stat().st_size
        if size > MAX_BYTES:
            findings.append(f"{rel}: {size} bytes exceeds {MAX_BYTES}")
        if path.suffix.lower() in BINARY or "node_modules/" in rel or rel.endswith("package-lock.json"):
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for lineno, line in enumerate(text.splitlines(), start=1):
            for name, pattern in SECRET_PATTERNS.items():
                if pattern.search(line) and rel != "scripts/release_scan.py":
                    findings.append(f"{rel}:{lineno}: possible {name}")
            if PRIVATE_ENDPOINT.search(line) and rel != "scripts/release_scan.py":
                findings.append(f"{rel}:{lineno}: private network endpoint")
            if LEGACY.search(line) and rel not in LEGACY_ALLOWED:
                findings.append(f"{rel}:{lineno}: legacy project name ({LEGACY.search(line).group(0)})")

    found = versions()
    if len(set(found.values())) != 1:
        findings.append(f"version drift: {found}")
    version = found["pyproject.toml"]
    for doc in ("README.md", "CHANGELOG.md"):
        path = ROOT / doc
        if path.exists() and version not in path.read_text(encoding="utf-8"):
            findings.append(f"{doc}: does not mention version {version}")

    if findings:
        print(f"release scan: {len(findings)} finding(s)")
        for item in findings:
            print(f"  - {item}")
        return 1
    print(f"release scan: ok ({len(files)} files, version {version})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

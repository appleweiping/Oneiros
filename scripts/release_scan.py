"""Public-release guard: blocks secrets, private endpoints, retired names, and version drift."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_FILE_BYTES = 8 * 1024 * 1024  # allow animated GIF / high-res PNG assets up to 8 MiB

SECRET_PATTERNS = (
    ("OpenAI/compat key", re.compile(r"\bsk-[A-Za-z0-9_\-]{16,}\b")),
    ("Anthropic key", re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{12,}\b")),
    ("GitHub token", re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{20,}\b")),
    ("GitHub fine-grained PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Google API key", re.compile(r"\bAIza[0-9A-Za-z_\-]{30,}\b")),
    ("Private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |)PRIVATE KEY-----")),
)

PRIVATE_HOST_RE = re.compile(
    r"https?://(?!(?:localhost|127\.0\.0\.1|example\.com|api\.openai\.com|openai\.com|api\.anthropic\.com|"
    r"anthropic\.com|api\.deepseek\.com|openrouter\.ai|generativelanguage\.googleapis\.com|"
    r"api\.openalex\.org|export\.arxiv\.org|arxiv\.org|api\.semanticscholar\.org|api\.crossref\.org|"
    r"doi\.org|github\.com|raw\.githubusercontent\.com|pypi\.org|registry\.npmjs\.org|"
    r"python\.org|keepachangelog\.com|semver\.org|(?:www\.)?w3\.org|xmlns\.com|cdn\.jsdelivr\.net|"
    r"aclanthology\.org|openreview\.net|proceedings\.neurips\.cc|proceedings\.mlr\.press|"
    r"jmlr\.org|dl\.acm\.org|aaai\.org|neurips\.cc|iclr\.cc|icml\.cc|sakana\.ai|anonymous\.4open\.science)"
    r"(?:[:/\"'\s)]|$))[a-zA-Z0-9.\-]+(?:\.[a-zA-Z]{2,})(?::\d+)?",
)

FORBIDDEN_VISUAL_RE = re.compile(r"shields\.io|[✓✔√✗✘×✅❌]")
VISUAL_CLEAN_PREFIXES = ("README", "docs/", "ui/src/", "examples/", "papers/")
VISUAL_SKIP_SUFFIXES = {".json", ".jsonl", ".bib", ".sty"}

LEGACY_RE = re.compile(
    r"\b(?:WEIPING_LAB|weiping-lab|weiping_lab|VIPIN_LAB|vlab|agentmemory|"
    r"WEIPING_WIKI|WEIPING_COUNCIL|ExAnte|exante)\b"
)
LEGACY_ALLOWED = {"CHANGELOG.md", "scripts/release_scan.py"}
BINARY_SUFFIXES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".ico", ".pdf", ".woff", ".woff2"}


def tracked_files() -> list[Path]:
    out = subprocess.run(["git", "ls-files"], cwd=ROOT, check=True, capture_output=True, text=True).stdout
    paths = [ROOT / line for line in out.splitlines() if line.strip()]
    return [p for p in paths if p.exists()]


def check_versions(findings: list[str]) -> str:
    init_text = (ROOT / "oneiros" / "__init__.py").read_text(encoding="utf-8")
    m = re.search(r'__version__\s*=\s*"([^"]+)"', init_text)
    if not m:
        findings.append("oneiros/__init__.py: missing __version__")
        return ""
    version = m.group(1)

    pyproject = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    if pyproject["project"]["version"] != version:
        findings.append(f"pyproject.toml version {pyproject['project']['version']} != {version}")
    if pyproject["project"]["name"] != "oneiros":
        findings.append("pyproject.toml project.name must be 'oneiros'")

    ui_pkg = ROOT / "ui" / "package.json"
    if ui_pkg.exists():
        pkg = json.loads(ui_pkg.read_text(encoding="utf-8"))
        if pkg.get("version") != version:
            findings.append(f"ui/package.json version {pkg.get('version')} != {version}")

    cff = ROOT / "CITATION.cff"
    if cff.exists() and f"version: {version}" not in cff.read_text(encoding="utf-8"):
        findings.append(f"CITATION.cff does not declare version: {version}")

    for doc in ("README.md", "CHANGELOG.md"):
        p = ROOT / doc
        if p.exists() and version not in p.read_text(encoding="utf-8"):
            findings.append(f"{doc} does not mention current version {version}")
    return version


def main() -> int:
    findings: list[str] = []
    version = check_versions(findings)
    files = tracked_files()
    for path in files:
        rel = path.relative_to(ROOT).as_posix()
        size = path.stat().st_size
        if size > MAX_FILE_BYTES:
            findings.append(f"{rel}: oversized tracked file ({size} bytes > {MAX_FILE_BYTES})")
        if path.suffix.lower() in BINARY_SUFFIXES:
            raw = path.read_bytes()
            if b"sk-" in raw and re.search(rb"sk-[A-Za-z0-9_\-]{16,}", raw):
                findings.append(f"{rel}: binary file contains secret-like token")
            if b"sbbbbbbbbb" in raw:
                findings.append(f"{rel}: binary file contains private gateway host")
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        check_visual = (
            rel.startswith(VISUAL_CLEAN_PREFIXES) and path.suffix.lower() not in VISUAL_SKIP_SUFFIXES
        )
        for lineno, line in enumerate(text.splitlines(), start=1):
            for label, pat in SECRET_PATTERNS:
                if pat.search(line):
                    findings.append(f"{rel}:{lineno}: {label} pattern detected")
            if rel not in LEGACY_ALLOWED:
                hit = LEGACY_RE.search(line)
                if hit:
                    findings.append(f"{rel}:{lineno}: retired project identifier ({hit.group(0)})")
            if rel != "ui/package-lock.json":
                host_hit = PRIVATE_HOST_RE.search(line)
                if host_hit:
                    findings.append(f"{rel}:{lineno}: unapproved/private URL ({host_hit.group(0)})")
            if check_visual:
                vis_hit = FORBIDDEN_VISUAL_RE.search(line)
                if vis_hit:
                    findings.append(f"{rel}:{lineno}: forbidden badge/checkmark symbol ({vis_hit.group(0)})")

    if findings:
        for item in findings[:40]:
            print(f"FAIL: {item}", file=sys.stderr)
        return 1
    print(f"release scan: ok ({len(files)} tracked files, version {version})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

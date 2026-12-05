"""Small, auditable secret redaction for logs, errors and persisted diagnostics."""

from __future__ import annotations

import os
import re
from urllib.parse import urlsplit

_PATTERNS: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bsk-[A-Za-z0-9_\-]{8,}"), "sk-<redacted>"),
    (re.compile(r"\b(?:ghp|gho|ghs|github_pat)_[A-Za-z0-9_]{12,}"), "<redacted-token>"),
    (re.compile(r"\bAIza[0-9A-Za-z_\-]{20,}"), "<redacted-token>"),
    (re.compile(r"(?i)\b(bearer|token|apikey|api-key)\s+[A-Za-z0-9._\-]{8,}"), r"\1 <redacted>"),
    (
        re.compile(r"(?i)\b([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)\s*[=:]\s*['\"]?[^\s'\"]{4,}"),
        r"\1=<redacted>",
    ),
    (re.compile(r"(?i)([a-z][a-z0-9+.\-]*://)[^\s/@]+@"), r"\1<redacted>@"),
)

SENSITIVE_ENV = re.compile(r"(?i)(KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL|AUTH)")


def _configured_secrets() -> list[str]:
    values = []
    for name, value in os.environ.items():
        if SENSITIVE_ENV.search(name) and value and len(value) >= 8:
            values.append(value)
    return sorted(values, key=len, reverse=True)


def redact(value: object, limit: int | None = None) -> str:
    """Remove secret-shaped substrings and any configured secret values."""

    text = str(value)
    for secret in _configured_secrets():
        text = text.replace(secret, "<redacted>")
    for pattern, replacement in _PATTERNS:
        text = pattern.sub(replacement, text)
    if limit is not None and len(text) > limit:
        text = text[: max(0, limit - 1)] + "…"
    return text


def safe_error(error: object, limit: int = 500) -> str:
    """Single-line, redacted, length-bounded description of an exception or message."""

    text = redact(error)
    text = " ".join(text.split())
    return text[:limit]


def endpoint_host(url: str | None) -> str:
    """Return only the host part of an endpoint URL (never credentials or paths)."""

    if not url:
        return ""
    try:
        parts = urlsplit(url if "://" in url else f"https://{url}")
    except ValueError:
        return ""
    return parts.hostname or ""


def scrubbed_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    """Environment for child processes: keep basics, drop anything secret-looking."""

    keep = {"PATH", "HOME", "LANG", "LC_ALL", "TMPDIR", "SYSTEMROOT", "PYTHONHASHSEED"}
    env = {k: v for k, v in os.environ.items() if k in keep and not SENSITIVE_ENV.search(k)}
    if extra:
        env.update(extra)
    return env

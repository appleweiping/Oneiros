"""Strict credential, private-endpoint, and environment scrubbing across all artifacts and subprocesses."""

from __future__ import annotations

import os
import re
from typing import Any

PUBLIC_HOST_ALLOWLIST = frozenset(
    {
        "localhost",
        "127.0.0.1",
        "example.com",
        "api.openai.com",
        "api.anthropic.com",
        "api.deepseek.com",
        "openrouter.ai",
        "generativelanguage.googleapis.com",
        "api.openalex.org",
        "export.arxiv.org",
        "arxiv.org",
        "api.semanticscholar.org",
        "api.crossref.org",
        "doi.org",
        "github.com",
        "raw.githubusercontent.com",
        "pypi.org",
    }
)

_TOKEN_RES = (
    re.compile(r"\bsk-ant-[A-Za-z0-9_\-]{10,}\b"),
    re.compile(r"\bsk-[A-Za-z0-9_\-]{12,}\b"),
    re.compile(r"\b(?:ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{16,}\b"),
    re.compile(r"\bgithub_pat_[A-Za-z0-9_]{16,}\b"),
    re.compile(r"\bAIza[0-9A-Za-z_\-]{24,}\b"),
    re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._\-]{12,}"),
)

_URL_RE = re.compile(r"(https?://)([A-Za-z0-9.\-]+)(:\d+)?(/[^\s\"'<>)]*)?")
_SECRET_ENV_RE = re.compile(
    r"(?i)(?:KEY|TOKEN|SECRET|PASSWORD|PASSWD|CREDENTIAL|AUTH|COMPAT_BASE_URL|SSH_HOST)"
)


def _redact_url(match: re.Match[str]) -> str:
    host = match.group(2).lower()
    if host in PUBLIC_HOST_ALLOWLIST:
        return match.group(0)
    return "<redacted-endpoint>"


def redact_text(text: str) -> str:
    """Scrub secret tokens, runtime secret values, and non-public URLs from text."""
    if not text:
        return text
    out = text
    for key, val in os.environ.items():
        if val and len(val) >= 8 and _SECRET_ENV_RE.search(key) and val in out:
            out = out.replace(val, "<redacted>")
    for pat in _TOKEN_RES:
        out = pat.sub("<redacted-key>", out)
    out = _URL_RE.sub(_redact_url, out)
    return out


def redact_obj(value: Any) -> Any:
    """Recursively scrub strings inside dicts/lists before persisting to disk or streaming."""
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, list):
        return [redact_obj(item) for item in value]
    if isinstance(value, tuple):
        return [redact_obj(item) for item in value]
    if isinstance(value, dict):
        cleaned: dict[str, Any] = {}
        for k, v in value.items():
            key_str = str(k)
            if re.search(r"(?i)(?:api_key|secret|token|password|authorization)", key_str) and not isinstance(
                v, (int, float, bool)
            ):
                cleaned[key_str] = "<redacted>" if v else ""
            elif re.search(r"(?i)base_url", key_str) and isinstance(v, str) and v:
                cleaned[key_str] = redact_text(v)
            else:
                cleaned[key_str] = redact_obj(v)
        return cleaned
    return value


def safe_error(exc: BaseException | str, limit: int = 600) -> str:
    msg = redact_text(str(exc)).strip()
    return msg if len(msg) <= limit else msg[: limit - 1] + "…"


def scrubbed_subprocess_env(extra: dict[str, str] | None = None) -> dict[str, str]:
    """Return a clean environment for child Python experiments with all keys/endpoints stripped."""
    keep_exact = {
        "PATH",
        "HOME",
        "USER",
        "LANG",
        "LC_ALL",
        "TMPDIR",
        "TEMP",
        "TMP",
        "SYSTEMROOT",
        "PYTHONPATH",
        "VIRTUAL_ENV",
        "CUDA_VISIBLE_DEVICES",
    }
    env: dict[str, str] = {}
    for k, v in os.environ.items():
        if k in keep_exact and not _SECRET_ENV_RE.search(k):
            env[k] = v
    env["PYTHONUNBUFFERED"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    if extra:
        env.update(extra)
    return env

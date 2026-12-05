"""Canonical JSON serialisation and content digests.

Every artifact that participates in a lock, a journal entry, or a ledger is hashed through
:func:`digest`. Canonical form = UTF-8 JSON with sorted keys, no insignificant whitespace,
and no non-finite numbers. Two semantically identical objects therefore always share a digest.
"""

from __future__ import annotations

import hashlib
import json
import math
from typing import Any

DIGEST_PREFIX = "sha256:"


class CanonicalError(ValueError):
    """Raised when a value cannot be represented canonically (e.g. NaN, sets, objects)."""


def _check(value: Any, depth: int = 0) -> None:
    if depth > 64:
        raise CanonicalError("structure nested deeper than 64 levels")
    if value is None or isinstance(value, (bool, str)):
        return
    if isinstance(value, int):
        return
    if isinstance(value, float):
        if not math.isfinite(value):
            raise CanonicalError("non-finite float cannot be canonicalised")
        return
    if isinstance(value, (list, tuple)):
        for item in value:
            _check(item, depth + 1)
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if not isinstance(key, str):
                raise CanonicalError(f"non-string key {key!r}")
            _check(item, depth + 1)
        return
    raise CanonicalError(f"unsupported type {type(value).__name__}")


def canonical_bytes(value: Any) -> bytes:
    """Return the canonical UTF-8 encoding of a JSON-compatible value."""

    _check(value)
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def sha256_bytes(data: bytes) -> str:
    return DIGEST_PREFIX + hashlib.sha256(data).hexdigest()


def digest(value: Any) -> str:
    """SHA-256 digest of the canonical form, prefixed with ``sha256:``."""

    return sha256_bytes(canonical_bytes(value))


def is_digest(value: Any) -> bool:
    if not isinstance(value, str) or not value.startswith(DIGEST_PREFIX):
        return False
    hexpart = value[len(DIGEST_PREFIX) :]
    return len(hexpart) == 64 and all(c in "0123456789abcdef" for c in hexpart)


def reject_nonfinite(token: str) -> None:
    """``json.loads(parse_constant=...)`` hook that refuses NaN/Infinity."""

    raise CanonicalError(f"non-finite JSON constant {token}")


def loads_strict(text: str | bytes) -> Any:
    """Parse JSON while refusing NaN / Infinity literals."""

    if isinstance(text, bytes):
        text = text.decode("utf-8")
    return json.loads(text, parse_constant=reject_nonfinite)

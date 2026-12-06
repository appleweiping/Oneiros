"""Error-class traceback classifier and Self-Healing Experiment Debugger."""

from __future__ import annotations

import json

from ..core.models import RepairEvent
from ..core.redact import safe_error
from ..core.workspace import sha256_text
from ..llm.prompts import DEBUGGER_SYSTEM
from ..llm.router import LLMRouter


def classify_failure(stderr: str, reason: str = "") -> str:
    combined = f"{reason}\n{stderr}".lower()
    if (
        "syntaxerror" in combined
        or "indentationerror" in combined
        or "modulenotfounderror" in combined
        or "importerror" in combined
    ):
        return "syntax_or_import"
    if "nameerror" in combined or "attributeerror" in combined or "typeerror" in combined:
        return "name_or_type_error"
    if (
        "indexerror" in combined
        or "keyerror" in combined
        or "valueerror" in combined
        or "zerodivisionerror" in combined
    ):
        return "numerical_or_index_error"
    if "timeout" in combined or "timed out" in combined or "memoryerror" in combined:
        return "timeout_or_resource"
    if "integrity" in combined or "forbidden" in combined or "leakage" in combined:
        return "audit_integrity_violation"
    return "output_contract_mismatch"


async def repair_experiment_code(
    router: LLMRouter,
    *,
    attempt: int,
    broken_code: str,
    stderr: str,
    reason: str,
    required_arms: list[str],
) -> tuple[str, RepairEvent]:
    """Classify the failure and request a targeted self-healing code repair."""
    err_class = classify_failure(stderr, reason)
    excerpt = safe_error(f"{reason}\n{stderr}".strip(), 900)
    prompt = json.dumps(
        {
            "attempt": attempt,
            "error_class": err_class,
            "error_trace": excerpt,
            "required_arms": required_arms,
            "broken_script": broken_code,
        },
        ensure_ascii=False,
        indent=2,
    )
    res = await router.complete_json(
        "executor",
        system=DEBUGGER_SYSTEM,
        user=f"Repair this Python experiment script while preserving strict train/val/test hygiene:\n{prompt}",
        temperature=0.1,
    )
    repaired_code = str(res.data.get("script_code") or "").strip()
    fix_summary = str(res.data.get("fix_summary") or f"Resolved {err_class}").strip()
    if not repaired_code:
        repaired_code = broken_code
    ev = RepairEvent(
        attempt=attempt,
        error_class=err_class,
        error_excerpt=excerpt[:280],
        fix_summary=fix_summary,
        repaired_sha256=sha256_text(repaired_code),
        succeeded=bool(repaired_code and repaired_code != broken_code),
    )
    return repaired_code, ev

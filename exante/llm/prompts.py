"""Typed task prompts. Each task documents the exact JSON shape the model must return.

Model outputs are *proposals*: every field is re-validated deterministically by the stage
that consumes it (verbatim evidence spans, existing anomaly IDs, existing citation IDs,
pre-registration schema, claim-strength lint).
"""

from __future__ import annotations

import json
from typing import Any

_COMMON = (
    "You are one role inside ExAnte, a pre-registration-first research agent. "
    "Your output is untrusted and will be checked by deterministic code. "
    "Never invent paper IDs, numbers, or results. Reply with ONE JSON object only."
)

TASKS: dict[str, dict[str, str]] = {
    "extract_claims": {
        "role": "proposer",
        "instruction": (
            "For each paper, extract empirical claim tuples (method, setting, metric, direction). "
            "direction is one of: improves, degrades, no_effect. evidence_span MUST be copied "
            "verbatim from the abstract (claims whose span is not an exact substring are dropped). "
            "Skip papers without an explicit empirical finding."
        ),
        "schema": (
            '{"claims": [{"paper_id": str, "method": str, "setting": str, "metric": str, '
            '"direction": "improves|degrades|no_effect", "evidence_span": str}]}'
        ),
    },
    "generate_hypotheses": {
        "role": "proposer",
        "instruction": (
            "Propose falsifiable hypotheses that EXPLAIN the listed anomalies (conflicting "
            "findings). Every hypothesis must cite at least one anomaly id from the input and "
            "state a mechanism and an observation that would refute it. Do not propose 'apply "
            "method X to domain Y' without an anomaly it explains. In transfer mode, also cite "
            "source-domain claim ids in source_claim_ids."
        ),
        "schema": (
            '{"hypotheses": [{"title": str, "anomaly_ids": [str], "mechanism": str, '
            '"statement": str, "method_sketch": str, "predicted_observation": str, '
            '"source_claim_ids": [str]}]}'
        ),
    },
    "kill_test": {
        "role": "adversary",
        "instruction": (
            "Act as the strongest possible reviewer trying to KILL this hypothesis before any "
            "code is written. flaw_type: prior_work (already done; cite closest_prior_ids from "
            "the provided prior_work list ONLY), unfalsifiable, confounded, infeasible, or none. "
            "Use verdict 'survive' if you cannot find a fatal flaw."
        ),
        "schema": (
            '{"verdict": "kill|survive", "flaw_type": '
            '"prior_work|unfalsifiable|confounded|infeasible|none", "argument": str, '
            '"closest_prior_ids": [str]}'
        ),
    },
    "judge_pair": {
        "role": "judge",
        "instruction": (
            "Compare hypotheses A and B as research bets: explanatory power over the cited "
            "anomalies, falsifiability, novelty versus the prior work, and feasibility. Pick a "
            "winner or 'tie'. Ignore presentation order."
        ),
        "schema": '{"winner": "A|B|tie", "reason": str}',
    },
    "draft_prereg": {
        "role": "proposer",
        "instruction": (
            "Draft a pre-registration for the hypothesis BEFORE any experiment exists. Define one "
            "treatment arm, at least min_baselines baseline arms, metrics, datasets, directional "
            "predictions (metric, treatment, comparator, direction greater|less, min_effect = "
            "smallest effect of interest in metric units, expected_sd = anticipated per-seed "
            "standard deviation), and kill criteria that would falsify the hypothesis. Commands "
            "are optional argv arrays (no shell) that write observations to $EXANTE_OUTPUT."
        ),
        "schema": (
            '{"rationale": str, "treatment": str, "baselines": [str], "metrics": [str], '
            '"datasets": [str], "predictions": [{"id": str, "statement": str, "metric": str, '
            '"treatment": str, "comparator": str, "direction": "greater|less", '
            '"min_effect": number, "expected_sd": number, "confirmatory": bool}], '
            '"kill_criteria": [{"id": str, "description": str, "prediction_id": str} | '
            '{"id": str, "description": str, "arm": str, "metric": str, '
            '"op": "<|<=|>|>=", "value": number}], '
            '"commands": [{"id": str, "argv": [str], "timeout_s": int, "config_file": str}]}'
        ),
    },
    "write_narrative": {
        "role": "writer",
        "instruction": (
            "Write the abstract, introduction and discussion of a report. Tag EVERY empirical "
            "sentence with the ledger id it relies on, e.g. [[P1]]. Never use a verb stronger "
            "than the entry's allowed_verbs; refuted or inconclusive predictions must be "
            "described as such. Do not introduce numbers that are not in the ledger."
        ),
        "schema": '{"abstract": str, "introduction": str, "discussion": str}',
    },
}


def render_prompt(task: str, payload: dict[str, Any]) -> tuple[str, str]:
    if task not in TASKS:
        raise KeyError(f"unknown task {task!r}")
    spec = TASKS[task]
    system = f"{_COMMON}\nTask: {task}.\n{spec['instruction']}\nReturn JSON shaped like: {spec['schema']}"
    user = "Input (JSON):\n" + json.dumps(payload, ensure_ascii=False, indent=1)
    return system, user

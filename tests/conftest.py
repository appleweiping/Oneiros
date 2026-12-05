from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest

from exante import service
from exante.config import Settings
from exante.core.workspace import Run

BASE_DRAFT: dict[str, Any] = {
    "hypothesis": "Arm B has higher accuracy than arm A.",
    "rationale": "test fixture",
    "treatment": "B",
    "baselines": ["A", "C"],
    "metrics": ["acc", "cost"],
    "datasets": ["toy-v1"],
    "predictions": [
        {
            "id": "P1",
            "statement": "B has higher acc than A",
            "metric": "acc",
            "treatment": "B",
            "comparator": "A",
            "direction": "greater",
            "min_effect": 0.5,
            "expected_sd": 0.5,
        }
    ],
    "kill_criteria": [{"id": "K1", "description": "P1 refuted", "prediction_id": "P1"}],
}

PROVENANCE = {
    "code_revision": "0123456789abcdef0123456789abcdef01234567",
    "working_tree_dirty": False,
    "config_digest": "sha256:" + "a" * 64,
    "dataset_version": "toy-v1",
}


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    s = Settings.scripted(tmp_path / "runs")
    s.bootstrap_resamples = 500
    return s


def draft(**changes: Any) -> dict[str, Any]:
    data = json.loads(json.dumps(BASE_DRAFT))
    data.update(changes)
    return data


async def locked_run(settings: Settings, **changes: Any) -> Run:
    run = service.init_run(settings, "fixture run")
    await service.preregister(settings, run, draft=draft(**changes))
    service.lock(settings, run)
    return run


def write_result(
    run: Run,
    path: Path,
    values: dict[tuple[str, str], list[float]],
    *,
    provenance: dict[str, Any] | None = None,
    seed_offset: int = 0,
    **extra: Any,
) -> Path:
    info = run.read_json("stage2/LOCK.json")
    current = info["versions"][-1]
    doc = {
        "schema_version": "2.0",
        "run_id": run.run_id,
        "prereg_digest": current["digest"],
        "prereg_version": current["version"],
        "provenance": PROVENANCE if provenance is None else provenance,
        "observations": [
            {"arm": arm, "metric": metric, "seed": seed + seed_offset, "value": value}
            for (arm, metric), series in values.items()
            for seed, value in enumerate(series)
        ],
        **extra,
    }
    path.write_text(json.dumps(doc), encoding="utf-8")
    return path


def series(mean: float, n: int, spread: float = 0.1) -> list[float]:
    """Deterministic symmetric series with the given mean."""

    return [round(mean + spread * ((i % 5) - 2) / 2, 6) for i in range(n)]

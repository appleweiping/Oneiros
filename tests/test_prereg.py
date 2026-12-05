from __future__ import annotations

import json

import pytest

from exante import service
from exante.prereg.lock import LockError, load_current

from .conftest import draft, locked_run, write_result


async def test_preregister_validates_and_plans_power(settings):
    run = service.init_run(settings, "t")
    prereg = await service.preregister(settings, run, draft=draft())
    # d = 0.5 / 0.5 = 1, one confirmatory prediction: n = ceil(2 * (1.645 + 0.842)^2) = 13
    assert prereg["seeds_per_arm"] == 13
    assert prereg["power_analysis"]["per_prediction"]["P1"]["n"] == 13


@pytest.mark.parametrize(
    ("changes", "fragment"),
    [
        ({"kill_criteria": []}, "kill criterion"),
        ({"baselines": ["A"]}, "baselines"),
        ({"commands": [{"id": "x", "argv": ["bash", "-c", "echo 1"]}]}, "shells"),
        ({"commands": [{"id": "x", "argv": ["python", "-c", "print(1)"]}]}, "inline code"),
    ],
)
async def test_preregister_rejects_bad_designs(settings, changes, fragment):
    run = service.init_run(settings, "t")
    with pytest.raises(service.ServiceError, match=fragment):
        await service.preregister(settings, run, draft=draft(**changes))


async def test_comparator_must_differ(settings):
    bad = draft()
    bad["predictions"][0]["comparator"] = "B"
    run = service.init_run(settings, "t")
    with pytest.raises(service.ServiceError, match="comparator"):
        await service.preregister(settings, run, draft=bad)


async def test_lock_detects_tampering(settings):
    run = await locked_run(settings)
    path = run.path("stage2/prereg.v1.json")
    data = json.loads(path.read_text())
    data["alpha"] = 0.1
    path.write_text(json.dumps(data))
    with pytest.raises(LockError, match="modified after locking"):
        load_current(run)


async def test_cannot_lock_twice(settings):
    run = await locked_run(settings)
    with pytest.raises(LockError):
        service.lock(settings, run)


async def test_amend_before_results_keeps_confirmatory(settings, tmp_path):
    run = await locked_run(settings)
    change = tmp_path / "a.json"
    preds = draft()["predictions"] + [
        {
            "id": "P2",
            "statement": "B has lower cost than C",
            "metric": "cost",
            "treatment": "B",
            "comparator": "C",
            "direction": "less",
            "min_effect": 0.5,
            "expected_sd": 0.5,
        }
    ]
    change.write_text(json.dumps({"predictions": preds}))
    result = service.amend(settings, run, change, "add cost prediction")
    assert result["version"] == 2
    current, _ = load_current(run)
    assert current.prediction("P2").confirmatory and current.prediction("P2").added_in_version == 2
    assert current.prediction("P1").added_in_version == 1


async def test_amend_after_results_demotes_and_blocks_removal(settings, tmp_path):
    run = await locked_run(settings)
    service.ingest(
        run, [write_result(run, tmp_path / "r.json", {("B", "acc"): [1, 2], ("A", "acc"): [0, 1]})]
    )

    removal = tmp_path / "remove.json"
    removal.write_text(json.dumps({"predictions": []}))
    with pytest.raises(LockError, match="cannot be removed"):
        service.amend(settings, run, removal, "drop P1")

    changed = draft()["predictions"]
    changed[0]["min_effect"] = 0.2
    edit = tmp_path / "edit.json"
    edit.write_text(json.dumps({"predictions": changed}))
    result = service.amend(settings, run, edit, "smaller margin")
    assert any(d.get("demoted_to_exploratory") for d in result["deviations"])
    current, _ = load_current(run)
    assert current.prediction("P1").confirmatory is False


async def test_loosening_alpha_after_results_demotes_everything(settings, tmp_path):
    run = await locked_run(settings)
    service.ingest(
        run, [write_result(run, tmp_path / "r.json", {("B", "acc"): [1, 2], ("A", "acc"): [0, 1]})]
    )
    edit = tmp_path / "alpha.json"
    edit.write_text(json.dumps({"alpha": 0.1}))
    service.amend(settings, run, edit, "relax alpha")
    current, _ = load_current(run)
    assert all(not p.confirmatory for p in current.predictions)
    assert run.read_json("stage2/DEVIATIONS.json")[0]["reason"] == "relax alpha"

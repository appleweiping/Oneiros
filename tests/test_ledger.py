from __future__ import annotations

import json

import pytest

from exante import service
from exante.ledger.ingest import IngestError

from .conftest import PROVENANCE, draft, locked_run, series, write_result


def entry(ledger, pid="P1"):
    return next(e for e in ledger["entries"] if e["prediction_id"] == pid)


async def test_corroborated_external_is_capped_at_l3(settings, tmp_path):
    run = await locked_run(settings)
    f = write_result(run, tmp_path / "r.json", {("B", "acc"): series(1.0, 13), ("A", "acc"): series(0.0, 13)})
    service.ingest(run, [f])
    ledger = service.score(settings, run)
    e = entry(ledger)
    assert e["verdict"] == "corroborated"
    assert e["level"] == 3 and not e["attested"]
    assert ledger["outcome"] == "corroborated"


async def test_self_declared_attestation_is_ignored(settings, tmp_path):
    run = await locked_run(settings)
    f = write_result(
        run,
        tmp_path / "r.json",
        {("B", "acc"): series(1.0, 13), ("A", "acc"): series(0.0, 13)},
        attestation={"runner": "exante"},
        p_value=0.0001,
    )
    item = service.ingest(run, [f])[0]
    assert any("attestation" in w for w in item["warnings"])
    assert any("p_value" in w for w in item["warnings"])
    assert entry(service.score(settings, run))["attested"] is False


async def test_refuted_when_interval_excludes_min_effect(settings, tmp_path):
    run = await locked_run(settings)
    f = write_result(run, tmp_path / "r.json", {("B", "acc"): series(0.1, 13), ("A", "acc"): series(0.0, 13)})
    service.ingest(run, [f])
    ledger = service.score(settings, run)
    assert entry(ledger)["verdict"] == "refuted" and entry(ledger)["level"] == 0
    assert ledger["kill_criteria"][0]["status"] == "tripped"
    assert ledger["outcome"] == "falsified"


async def test_inconclusive_and_missing(settings, tmp_path):
    run = await locked_run(settings)
    noisy = {("B", "acc"): series(0.4, 13, spread=4.0), ("A", "acc"): series(0.0, 13, spread=4.0)}
    service.ingest(run, [write_result(run, tmp_path / "r.json", noisy)])
    assert entry(service.score(settings, run))["verdict"] == "inconclusive"

    run2 = await locked_run(settings)
    service.ingest(
        run2, [write_result(run2, tmp_path / "m.json", {("B", "acc"): [1.0], ("A", "acc"): [0.0]})]
    )
    ledger = service.score(settings, run2)
    assert entry(ledger)["verdict"] == "missing"
    assert ledger["kill_criteria"][0]["status"] == "undetermined"


async def test_underpowered_and_incomplete_provenance_cap_at_l2(settings, tmp_path):
    run = await locked_run(settings)
    f = write_result(
        run,
        tmp_path / "r.json",
        {("B", "acc"): series(1.0, 13), ("A", "acc"): series(0.0, 13)},
        provenance={**PROVENANCE, "working_tree_dirty": True},
    )
    service.ingest(run, [f])
    assert entry(service.score(settings, run))["level"] == 2

    run2 = await locked_run(settings)
    service.ingest(
        run2,
        [
            write_result(
                run2, tmp_path / "s.json", {("B", "acc"): series(1.0, 6), ("A", "acc"): series(0.0, 6)}
            )
        ],
    )
    e = entry(service.score(settings, run2))
    assert e["verdict"] == "corroborated" and e["level"] == 2
    assert any("seeds" in r for r in e["level_reasons"])


@pytest.mark.parametrize(
    ("mutate", "fragment"),
    [
        (lambda d: d.update(prereg_digest="sha256:" + "0" * 64), "locked"),
        (lambda d: d["observations"][0].update(arm="Z"), "not registered"),
        (lambda d: d.update(schema_version="1.0"), "schema_version"),
        (lambda d: d.update(run_id="other-run"), "run_id"),
        (lambda d: d["observations"][0].update(value="1.0"), "finite number"),
    ],
)
async def test_ingest_rejects_invalid_files(settings, tmp_path, mutate, fragment):
    run = await locked_run(settings)
    path = write_result(run, tmp_path / "r.json", {("B", "acc"): [1.0, 2.0], ("A", "acc"): [0.0, 1.0]})
    doc = json.loads(path.read_text())
    mutate(doc)
    path.write_text(json.dumps(doc))
    with pytest.raises(IngestError, match=fragment):
        service.ingest(run, [path])


async def test_ingest_rejects_nan(settings, tmp_path):
    run = await locked_run(settings)
    path = write_result(run, tmp_path / "r.json", {("B", "acc"): [1.0, 2.0], ("A", "acc"): [0.0, 1.0]})
    path.write_text(path.read_text().replace("2.0", "NaN"))
    with pytest.raises(IngestError, match="strict"):
        service.ingest(run, [path])


async def test_results_require_a_lock(settings, tmp_path):
    run = service.init_run(settings, "t")
    await service.preregister(settings, run, draft=draft())
    path = tmp_path / "r.json"
    path.write_text(
        json.dumps({"schema_version": "2.0", "run_id": run.run_id, "prereg_digest": "x", "observations": []})
    )
    with pytest.raises(IngestError):
        service.ingest(run, [path])


async def test_unjournaled_and_modified_files_are_ignored(settings, tmp_path):
    run = await locked_run(settings)
    f = write_result(run, tmp_path / "r.json", {("B", "acc"): series(1.0, 13), ("A", "acc"): series(0.0, 13)})
    stored = service.ingest(run, [f])[0]["file"]
    # an unjournaled file dropped into the results folder is ignored
    rogue = write_result(run, run.path("stage3/results/rogue.json"), {("C", "acc"): series(5.0, 13)})
    ledger = service.score(settings, run)
    assert any("rogue.json" in p for p in ledger["ingest_problems"])
    assert rogue.exists()
    # modifying an ingested file removes it from the evidence
    target = run.path(stored)
    target.write_text(target.read_text().replace('"value": 1.0', '"value": 9.0', 1))
    ledger = service.score(settings, run)
    assert entry(ledger)["verdict"] == "missing"
    assert any("modified" in p for p in ledger["ingest_problems"])


async def test_first_journaled_observation_wins(settings, tmp_path):
    run = await locked_run(settings)
    first = write_result(
        run, tmp_path / "a.json", {("B", "acc"): series(0.1, 13), ("A", "acc"): series(0.0, 13)}
    )
    rerun = write_result(
        run, tmp_path / "b.json", {("B", "acc"): series(5.0, 13), ("A", "acc"): series(0.0, 13)}
    )
    service.ingest(run, [first, rerun])
    ledger = service.score(settings, run)
    assert entry(ledger)["verdict"] == "refuted"  # the favourable re-run cannot overwrite seeds
    assert any("already recorded" in p for p in ledger["ingest_problems"])


async def test_threshold_kill_criterion(settings, tmp_path):
    kills = [
        {"id": "K1", "description": "cost explodes", "arm": "B", "metric": "cost", "op": ">", "value": 10}
    ]
    run = await locked_run(settings, kill_criteria=kills)
    values = {("B", "acc"): series(1.0, 13), ("A", "acc"): series(0.0, 13), ("B", "cost"): series(20.0, 13)}
    service.ingest(run, [write_result(run, tmp_path / "r.json", values)])
    ledger = service.score(settings, run)
    assert ledger["kill_criteria"][0]["status"] == "tripped"
    assert ledger["outcome"] == "falsified"


async def test_ledger_is_deterministic(settings, tmp_path):
    run = await locked_run(settings)
    service.ingest(
        run,
        [
            write_result(
                run, tmp_path / "r.json", {("B", "acc"): series(1.0, 13), ("A", "acc"): series(0.0, 13)}
            )
        ],
    )
    first = service.score(settings, run)["digest"]
    assert service.score(settings, run)["digest"] == first

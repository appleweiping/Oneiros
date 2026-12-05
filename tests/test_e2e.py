from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from exante import service
from exante.config import RoleSpec, Settings
from exante.demo import run_demo
from exante.prereg.runner import RunnerError

from .conftest import locked_run, series, write_result

TOY = Path(__file__).resolve().parent.parent / "exante" / "demo" / "toy_experiment.py"


@pytest.fixture
async def demo(settings):
    return await run_demo(settings)


async def test_demo_end_to_end(settings, demo):
    assert demo["stage1"]["status"] == "ranked" and demo["stage1"]["selected"] == "h1"
    verdicts = {e["id"]: (e["verdict"], e["level"]) for e in demo["entries"]}
    assert verdicts == {"P1": ("corroborated", 1), "P2": ("refuted", 0), "P3": ("corroborated", 1)}
    assert demo["outcome"] == "falsified"
    assert demo["verify"]["ok"]
    assert demo["report"]["violations"] >= 1  # the scripted writer's over-claim was repaired
    run = service.workspace(settings).get(demo["run_id"])
    report = run.path("stage3/report/report.md").read_text()
    assert "SYNTHETIC DEMO" in report and "## 4. Negative and Inconclusive Results" in report
    assert "state-of-the-art" not in report.split("## 6. Discussion")[1]


async def test_verify_detects_tampering(settings, demo):
    run = service.workspace(settings).get(demo["run_id"])

    ledger_path = run.path("stage3/ledger.json")
    original = ledger_path.read_text()
    ledger_path.write_text(original.replace('"refuted"', '"corroborated"', 1))
    checks = {c["name"]: c["ok"] for c in service.verify(run)["checks"]}
    assert checks["ledger"] is False
    ledger_path.write_text(original)

    report_path = run.path("stage3/report/report.md")
    report_path.write_text(report_path.read_text() + "\nWe establish state-of-the-art results.\n")
    assert {c["name"]: c["ok"] for c in service.verify(run)["checks"]}["report"] is False

    result_path = next(run.path("stage3/results").glob("*.json"))
    result_path.write_text(result_path.read_text().replace("0.6", "0.9", 1))
    assert {c["name"]: c["ok"] for c in service.verify(run)["checks"]}["result_files"] is False


async def test_verify_fails_on_stale_report(settings, tmp_path):
    run = await locked_run(settings)
    first = {("B", "acc"): series(1.0, 13), ("A", "acc"): series(0.0, 13)}
    service.ingest(run, [write_result(run, tmp_path / "r1.json", first)])
    service.score(settings, run)
    await service.report(settings, run, offline=True)
    assert service.verify(run)["ok"]

    second = {("B", "acc"): series(0.0, 13), ("A", "acc"): series(0.0, 13)}
    service.ingest(run, [write_result(run, tmp_path / "r2.json", second, seed_offset=100)])
    service.score(settings, run)
    checks = {c["name"]: c["ok"] for c in service.verify(run)["checks"]}
    assert checks["ledger"] is True and checks["report"] is False

    await service.report(settings, run, offline=True)
    assert service.verify(run)["ok"]


async def test_runner_attests_and_refuses_reruns(settings, tmp_path):
    commands = [{"id": "toy", "argv": ["python", "toy_experiment.py"], "timeout_s": 60}]
    run = await locked_run(settings, commands=commands)
    project = tmp_path / "project"
    project.mkdir()
    # reuse the demo toy script with this fixture's arm/metric names
    script = (
        TOY.read_text().replace("rerank_adaptive", "B").replace("no_rerank", "A").replace("rerank_fixed", "C")
    )
    script = script.replace('"accuracy"', '"acc"').replace('"latency_ms"', '"cost"')
    (project / "toy_experiment.py").write_text(script)
    outcomes = service.run_experiments(run, project)
    assert outcomes[0]["ok"]
    files = list(run.path("stage3/results").glob("attested-*.json"))
    assert len(files) == 1
    assert json.loads(files[0].read_text())["attestation"]["runner"] == "exante"
    ledger = service.score(settings, run)
    assert ledger["entries"][0]["attested"] is True
    with pytest.raises(RunnerError, match="p-hacking"):
        service.run_experiments(run, project)


async def test_runner_records_failures(settings, tmp_path):
    commands = [{"id": "boom", "argv": ["python", "missing_script.py"], "timeout_s": 60}]
    run = await locked_run(settings, commands=commands)
    outcomes = service.run_experiments(run, tmp_path)
    assert not outcomes[0]["ok"]
    assert run.journal.find("run.failed")


async def test_fork_starts_new_run_from_survivor(settings, demo):
    run = service.workspace(settings).get(demo["run_id"])
    child = service.fork(settings, run, "h3")
    assert child.meta["parent_run"] == run.run_id and child.synthetic_demo
    with pytest.raises(service.ServiceError):
        service.fork(settings, run, "h2")  # killed hypotheses cannot be forked


def test_cross_family_rule(tmp_path):
    settings = Settings.scripted(tmp_path)
    settings.roles["adversary"] = RoleSpec("adversary", "openrouter", "anthropic/claude-sonnet-4-6")
    settings.roles["proposer"] = RoleSpec("proposer", "anthropic", "claude-sonnet-4-6")
    with pytest.raises(service.ServiceError, match="cross-family"):
        service.build_llms(settings)
    settings.allow_same_family = True
    assert set(service.build_llms(settings)) == {"proposer", "adversary", "judge", "writer"}


async def test_api_serves_run_artifacts(settings, demo, monkeypatch):
    from exante.api import app

    monkeypatch.setenv("EXANTE_HOME", str(settings.home))
    client = TestClient(app)
    rid = demo["run_id"]
    assert client.get("/api/status").json()["version"] == "2.0.0"
    assert client.get("/api/runs").json()[0]["run_id"] == rid
    assert client.get(f"/api/runs/{rid}").json()["stages"]["report"] is True
    assert client.get(f"/api/runs/{rid}/ledger").json()["outcome"] == "falsified"
    assert client.get(f"/api/runs/{rid}/prereg").json()["locked"]["prereg"]["seeds_per_arm"] == 63
    assert client.get(f"/api/runs/{rid}/verify").json()["ok"] is True
    assert client.get(f"/api/runs/{rid}/journal").json()[0]["event"] == "run.created"
    assert client.get("/api/runs/does-not-exist").status_code == 404
    assert client.get("/api/runs/..%2F..%2Fetc").status_code == 404


def test_cli_status_demo_verify(tmp_path, monkeypatch):
    from exante.cli import app

    monkeypatch.setenv("EXANTE_HOME", str(tmp_path / "runs"))
    runner = CliRunner()
    status = runner.invoke(app, ["status", "--json"])
    assert status.exit_code == 0 and "cross_family_ok" in status.output
    assert runner.invoke(app, ["demo"]).exit_code == 0
    rid = next((tmp_path / "runs").iterdir()).name
    assert runner.invoke(app, ["verify", rid]).exit_code == 0
    shutil.copy(TOY, tmp_path / "runs" / rid / "stage3" / "results" / "rogue.json")
    assert runner.invoke(app, ["verify", rid]).exit_code == 1
    assert runner.invoke(app, ["verify", "no-such-run"]).exit_code == 2

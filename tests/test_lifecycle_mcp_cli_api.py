"""End-to-end tests for W1–W7 pipeline, post-submission safety gates, MCP server, CLI, and FastAPI."""

from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from typer.testing import CliRunner

from oneiros.api import app as fastapi_app
from oneiros.cli import app as cli_app
from oneiros.mcp_server import handle_mcp_request
from oneiros.service import OneirosService, run_showcase_demo

FORBIDDEN_SYMBOLS = ("✓", "✔", "√", "✗", "✘", "×", "✅", "❌")


async def test_full_sleep_demo_and_post_submission_gates(tmp_path: Path) -> None:
    summary = await run_showcase_demo(live=False, home=tmp_path / "runs")
    assert summary["verification"]["ok"] is True
    assert summary["stage2"]["final_review_score"] > summary["stage2"]["initial_review_score"]
    assert summary["stage3"]["assurance_passed"] is True
    assert summary["stage3"]["rebuttal_passed"] is True
    assert summary["stage3"]["resubmit_passed"] is True
    assert summary["stage3"]["talk_slides"] == 4

    run_dir = Path(summary["run_dir"])
    showcase_html = (run_dir / "SHOWCASE.html").read_text(encoding="utf-8")
    slides_html = (run_dir / "stage3" / "lifecycle" / "slides.html").read_text(encoding="utf-8")
    for sym in FORBIDDEN_SYMBOLS:
        assert sym not in showcase_html
        assert sym not in slides_html

    # Verify tamper detection on raw result JSON
    ledger = json.loads((run_dir / "stage2" / "ledger.json").read_text(encoding="utf-8"))
    res_path = run_dir / ledger["result_file"]
    original = res_path.read_text(encoding="utf-8")
    res_path.write_text(original.replace("0.", "0.9", 1), encoding="utf-8")

    from oneiros.config import Settings

    svc = OneirosService(Settings.offline(tmp_path / "runs"))
    tampered_ver = svc.verify_run(svc.store.get_run(summary["run_id"]))
    assert tampered_ver["ok"] is False
    res_path.write_text(original, encoding="utf-8")
    assert svc.verify_run(svc.store.get_run(summary["run_id"]))["ok"] is True


def test_mcp_jsonrpc_server_protocol(offline_settings) -> None:
    init_resp = handle_mcp_request(
        {"jsonrpc": "2.0", "id": 1, "method": "initialize"}, settings=offline_settings
    )
    assert init_resp is not None and init_resp["result"]["serverInfo"]["name"] == "oneiros-mcp"

    list_resp = handle_mcp_request(
        {"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, settings=offline_settings
    )
    tool_names = {t["name"] for t in list_resp["result"]["tools"]}
    assert {"oneiros_status", "oneiros_wiki_query", "oneiros_audit_script", "oneiros_sleep_run"} <= tool_names

    audit_resp = handle_mcp_request(
        {
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "oneiros_audit_script", "arguments": {"code": "import subprocess\n"}},
        },
        settings=offline_settings,
    )
    payload = json.loads(audit_resp["result"]["content"][0]["text"])
    assert payload["passed"] is False


def test_cli_and_fastapi_endpoints(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    home = tmp_path / "cli_runs"
    monkeypatch.setenv("ONEIROS_HOME", str(home))
    runner = CliRunner()

    ver_out = runner.invoke(cli_app, ["version"])
    assert ver_out.exit_code == 0 and "1.0.0" in ver_out.stdout

    demo_out = runner.invoke(cli_app, ["demo", "--json"])
    assert demo_out.exit_code == 0
    demo_data = json.loads(demo_out.stdout)
    rid = demo_data["run_id"]

    audit_out = runner.invoke(cli_app, ["audit", rid])
    assert audit_out.exit_code == 0

    client = TestClient(fastapi_app)
    assert client.get("/api/status").json()["version"] == "1.0.0"
    runs_list = client.get("/api/runs").json()
    assert runs_list[0]["run_id"] == rid
    assert client.get(f"/api/runs/{rid}/gap-graph").status_code == 200
    assert client.get(f"/api/runs/{rid}/hypotheses").status_code == 200
    assert client.get(f"/api/runs/{rid}/experiments").json()["ledger"]["n_seeds"] == 8
    assert client.get(f"/api/runs/{rid}/reviews").json()["converged"] is True
    assert client.get(f"/api/runs/{rid}/manuscript").json()["figures"]
    assert client.get(f"/api/runs/{rid}/assurance").json()["verification"]["ok"] is True
    assert client.get(f"/api/runs/{rid}/lifecycle").json()["rebuttal"]["gates"]["all_passed"] is True
    assert client.get(f"/api/runs/{rid}/showcase").status_code == 200
    assert client.get("/api/runs/..%2F..%2Fetc").status_code == 404
    assert client.get("/api/unknown-endpoint").status_code == 404

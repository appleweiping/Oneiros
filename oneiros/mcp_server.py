"""Standard JSON-RPC 2.0 stdio MCP Server exposing Oneiros tools to Claude Code, Codex, Antigravity, and Cursor."""

from __future__ import annotations

import asyncio
import json
import sys
from pathlib import Path
from typing import Any

from . import __version__
from .assurance.eval_audit import static_ast_audit
from .config import Settings
from .core.redact import redact_obj, safe_error
from .service import OneirosService, run_showcase_demo

MCP_TOOLS: list[dict[str, Any]] = [
    {
        "name": "oneiros_status",
        "description": "Return Oneiros runtime readiness, role model families, Reviewer Independence state, and Research Wiki counts.",
        "inputSchema": {"type": "object", "properties": {}},
    },
    {
        "name": "oneiros_wiki_query",
        "description": "Query the persistent Oneiros Research Wiki (papers, ideas, dead_ends, experiments, claims) or check if an idea collides with a documented dead end.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "Optional candidate idea title to check against dead ends",
                },
                "method_summary": {"type": "string", "description": "Optional candidate method description"},
            },
        },
    },
    {
        "name": "oneiros_wiki_record_dead_end",
        "description": "Record a failed pilot or dead-end hypothesis into the Research Wiki so future runs steer around it.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "method_summary": {"type": "string"},
                "failure_reason": {"type": "string"},
                "stage": {"type": "string"},
            },
            "required": ["title", "method_summary", "failure_reason"],
        },
    },
    {
        "name": "oneiros_audit_script",
        "description": "Run Layer 1 deterministic AST evaluation-integrity checks (seed hygiene, forbidden imports, test-leakage detection) on Python code.",
        "inputSchema": {
            "type": "object",
            "properties": {"code": {"type": "string", "description": "Python experiment script source"}},
            "required": ["code"],
        },
    },
    {
        "name": "oneiros_sleep_run",
        "description": "Execute the full autonomous Oneiros research pipeline (W1 discovery -> W2 self-healing experiments -> W3 cold-thread review -> W4 paper & 4-layer assurance -> W5-W7 lifecycle).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string"},
                "venue": {"type": "string", "default": "ICLR"},
                "offline": {"type": "boolean", "default": False},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "oneiros_verify_run",
        "description": "Re-verify hash-chained event journal, script SHA-256, raw result provenance, and 4-layer assurance for a run.",
        "inputSchema": {
            "type": "object",
            "properties": {"run_id": {"type": "string"}},
            "required": ["run_id"],
        },
    },
]


async def dispatch_mcp_tool(
    name: str, arguments: dict[str, Any], settings: Settings | None = None
) -> dict[str, Any]:
    cfg = settings or Settings.from_env()
    svc = OneirosService(cfg)

    if name == "oneiros_status":
        return {"doctor": svc.doctor(), "wiki": svc.wiki.snapshot()["counts"]}

    if name == "oneiros_wiki_query":
        title = str(arguments.get("title") or "").strip()
        summary = str(arguments.get("method_summary") or "").strip()
        collision = {"blocked": False, "reason": ""}
        if title or summary:
            blocked, reason = svc.wiki.check_dead_end_collision(title, summary)
            collision = {"blocked": blocked, "reason": reason}
        return {
            "collision": collision,
            "snapshot": svc.wiki.snapshot(),
            "meta_diagnose": svc.wiki.meta_diagnose(),
        }

    if name == "oneiros_wiki_record_dead_end":
        rec = svc.wiki.record_dead_end(
            title=str(arguments["title"]),
            method_summary=str(arguments["method_summary"]),
            failure_reason=str(arguments["failure_reason"]),
            stage=str(arguments.get("stage") or "agent_reported"),
        )
        return {"recorded": rec}

    if name == "oneiros_audit_script":
        ok, issues = static_ast_audit(str(arguments.get("code") or ""))
        return {"passed": ok, "issues": issues}

    if name == "oneiros_sleep_run":
        if bool(arguments.get("offline", False)):
            return await run_showcase_demo(live=False, home=cfg.home)
        return await svc.run_sleep_pipeline(
            topic=str(arguments["topic"]),
            venue=str(arguments.get("venue") or "ICLR"),
        )

    if name == "oneiros_verify_run":
        run = svc.store.get_run(str(arguments["run_id"]))
        return svc.verify_run(run)

    raise ValueError(f"Unknown MCP tool: {name!r}")


def handle_mcp_request(req: dict[str, Any], settings: Settings | None = None) -> dict[str, Any] | None:
    method = req.get("method", "")
    req_id = req.get("id")
    if method == "notifications/initialized":
        return None
    if req_id is None:
        return None

    try:
        if method == "initialize":
            result: Any = {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "oneiros-mcp", "version": __version__},
            }
        elif method == "ping":
            result = {}
        elif method == "tools/list":
            result = {"tools": MCP_TOOLS}
        elif method == "tools/call":
            params = req.get("params") or {}
            tool_name = str(params.get("name") or "")
            tool_args = params.get("arguments") or {}
            out = asyncio.run(dispatch_mcp_tool(tool_name, tool_args, settings=settings))
            result = {
                "content": [
                    {"type": "text", "text": json.dumps(redact_obj(out), indent=2, ensure_ascii=False)}
                ],
                "isError": False,
            }
        else:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        return {"jsonrpc": "2.0", "id": req_id, "result": result}
    except Exception as exc:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "content": [{"type": "text", "text": f"Error: {safe_error(exc)}"}],
                "isError": True,
            },
        }


def run_stdio_mcp_server(home: Path | None = None) -> None:
    """Serve JSON-RPC 2.0 MCP requests over stdin/stdout."""
    cfg = Settings.from_env()
    if home is not None:
        cfg.home = home.resolve()
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_mcp_request(req, settings=cfg)
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()

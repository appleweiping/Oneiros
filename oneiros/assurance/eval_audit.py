"""Layer 1 Assurance (`experiment-audit`): AST static code integrity checks + Cold-Thread Cross-Family Audit."""

from __future__ import annotations

import ast

from ..core.models import AuditLayerResult
from ..llm.prompts import COLD_AUDIT_CODE_SYSTEM
from ..llm.router import LLMRouter

FORBIDDEN_IMPORTS = frozenset(
    {"subprocess", "socket", "http", "urllib", "httpx", "requests", "ftplib", "telnetlib", "pty"}
)
FORBIDDEN_CALLS = frozenset({"eval", "exec", "compile", "__import__", "system", "popen"})


def static_ast_audit(code: str) -> tuple[bool, list[str]]:
    """Deterministic Python AST analyzer blocking unsafe calls, TODO stubs, and obvious eval cheating."""
    issues: list[str] = []
    if not code or len(code.strip()) < 60:
        return (False, ["Script is empty or trivially short"])

    upper = code.upper()
    if "TODO:" in upper or "FIXME:" in upper or "NOTIMPLEMENTEDERROR" in upper:
        issues.append("Contains unfinished TODO/NotImplementedError placeholder stub")

    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return (False, [f"SyntaxError at line {exc.lineno}: {exc.msg}"])

    uses_random_seed = False
    writes_output = "ONEIROS_OUTPUT" in code or "ONEIROS_PILOT_OUTPUT" in code

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root_mod = alias.name.split(".")[0]
                if root_mod in FORBIDDEN_IMPORTS:
                    issues.append(f"Forbidden import {root_mod!r} in experiment sandbox")
        elif isinstance(node, ast.ImportFrom):
            root_mod = (node.module or "").split(".")[0]
            if root_mod in FORBIDDEN_IMPORTS:
                issues.append(f"Forbidden from-import {root_mod!r} in experiment sandbox")
        elif isinstance(node, ast.Call):
            if isinstance(node.func, ast.Name) and node.func.id in FORBIDDEN_CALLS:
                issues.append(f"Forbidden dynamic call {node.func.id}()")
            elif isinstance(node.func, ast.Attribute):
                if node.func.attr in {"system", "popen", "rmtree"}:
                    issues.append(f"Forbidden attribute call .{node.func.attr}()")
                if node.func.attr in {"Random", "seed"}:
                    uses_random_seed = True
        elif isinstance(node, ast.For):
            # Detect obvious test-set weight updates inside loops explicitly named *test*
            iter_src = ast.unparse(node.iter).lower() if hasattr(ast, "unparse") else ""
            if "test" in iter_src:
                body_src = (
                    "\n".join(ast.unparse(stmt) for stmt in node.body) if hasattr(ast, "unparse") else ""
                )
                if (
                    any(tok in body_src for tok in ("w[", "weights["))
                    and any(op in body_src for op in ("-= ", "+= "))
                    and "err" in body_src
                ):
                    issues.append(
                        "Suspected test-split label leakage: parameter update detected inside test loop"
                    )
        elif isinstance(node, ast.FunctionDef):
            fn_name = node.name.lower()
            if fn_name.startswith(("fit_", "train_", "calibrate_")) and hasattr(ast, "unparse"):
                fn_src = ast.unparse(node).lower()
                if "test_y" in fn_src or "y_test" in fn_src or "shifted_test_labels" in fn_src:
                    issues.append(
                        f"Suspected test-split label leakage: function {node.name}() references test labels during fitting"
                    )
        elif isinstance(node, ast.If) and hasattr(ast, "unparse"):
            cond_src = ast.unparse(node.test).lower()
            body_src = "\n".join(ast.unparse(s) for s in node.body).lower()
            if ("baseline" in cond_src or "!= treatment" in cond_src) and any(
                tok in body_src
                for tok in (".gauss(", ".normalvariate(", "noise_scale", "corrupt_baseline", "cripple")
            ):
                issues.append(
                    "Asymmetric baseline crippling: artificial corruption injected only into baseline branch"
                )
        elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div) and hasattr(ast, "unparse"):
            right_src = ast.unparse(node.right).lower()
            left_src = ast.unparse(node.left).lower()
            if (
                "max(" in right_src
                and any(tok in right_src for tok in ("own_scores", "raw_pred", "model_scores"))
                and "baseline" not in right_src
            ):
                issues.append(f"Self-normalized metric inflation detected ({left_src} / {right_src})")

    if not uses_random_seed:
        issues.append("Experiment script does not initialize deterministic random.Random / seed control")
    if not writes_output:
        issues.append("Experiment script does not write to ONEIROS_OUTPUT / ONEIROS_PILOT_OUTPUT")

    return (not issues, issues)


async def audit_experiment_script(
    router: LLMRouter,
    code: str,
    *,
    run_llm_audit: bool = True,
) -> AuditLayerResult:
    """Run deterministic AST check followed by stateless Cold-Thread Cross-Family Code Audit."""
    ast_ok, ast_issues = static_ast_audit(code)
    if not ast_ok:
        return AuditLayerResult(
            layer=1,
            name="experiment-audit",
            passed=False,
            summary=f"Static AST integrity audit blocked script ({len(ast_issues)} issue(s))",
            checked_count=1,
            findings=ast_issues,
        )

    if not run_llm_audit:
        return AuditLayerResult(
            layer=1,
            name="experiment-audit",
            passed=True,
            summary="Static AST integrity check passed (seed control, zero forbidden imports, zero test leakage)",
            checked_count=1,
        )

    res = await router.complete_json(
        "auditor",
        system=COLD_AUDIT_CODE_SYSTEM,
        user=f"Audit this Python experiment script for label leakage, hardcoded metrics, or baseline crippling:\n\n```python\n{code}\n```",
        temperature=0.0,
        cold_thread=True,
    )
    llm_passed = bool(res.data.get("passed", True))
    llm_issues = [str(x) for x in (res.data.get("issues") or []) if str(x).strip()]
    passed = ast_ok and llm_passed
    summary = str(res.data.get("summary") or "Cross-family cold-thread experiment code audit passed.")
    return AuditLayerResult(
        layer=1,
        name="experiment-audit",
        passed=passed,
        summary=f"[{res.model} · cold={res.cold_thread_nonce[:8]}] {summary}",
        checked_count=1,
        findings=llm_issues,
    )

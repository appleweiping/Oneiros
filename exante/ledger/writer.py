"""Ledger-compiled report (Markdown + LaTeX).

Only the abstract, introduction and discussion are written by the writer LLM, and every
sentence of those is linted against the ledger (``calibrator.lint_text``). Everything else —
the pre-registration summary, the results table, the forced *Negative and Inconclusive Results*
section, the *Deviations* section and the provenance appendix — is generated deterministically
from locked artifacts, so the numbers in the report can only come from the ledger.
"""

from __future__ import annotations

import re
from typing import Any

from ..core.canonical import digest, sha256_bytes
from ..core.models import Verdict
from ..core.workspace import Run
from ..llm.base import LLM, LLMError
from ..prereg.lock import load_current
from .calibrator import ALLOWED_VERBS, LEVEL_NAMES, Violation, lint_text, template_sentence


class ReportError(RuntimeError):
    pass


def _fmt(x: Any) -> str:
    if isinstance(x, float):
        return f"{x:.4g}"
    return "—" if x is None else str(x)


def _template_narrative(ledger: dict[str, Any]) -> dict[str, str]:
    entries = ledger["entries"]
    summary = " ".join(template_sentence(e) for e in entries)
    counts = ledger["verdict_counts"]
    demo = (
        " All data in this run are synthetic and exist only to illustrate the pipeline."
        if ledger.get("synthetic_demo")
        else ""
    )
    return {
        "abstract": (
            f"We pre-registered {len(entries)} predictions for hypothesis {ledger['hypothesis_id']} "
            f"(stated in Section 2) before any result existed. "
            f"The locked analysis records {counts['corroborated']} corroborated, {counts['refuted']} refuted, "
            f"{counts['inconclusive']} inconclusive and {counts['missing']} missing predictions.{demo} "
            f"{summary}"
        ),
        "introduction": (
            "This report was compiled by ExAnte from a pre-registration that was hash-locked before "
            "any result existed. Claim strength in every sentence is bounded by the evidence ledger."
        ),
        "discussion": summary,
    }


async def _narrative(
    writer: LLM | None, ledger: dict[str, Any], prereg: dict[str, Any]
) -> tuple[dict[str, str], str]:
    if writer is None:
        return _template_narrative(ledger), "template"
    payload = {
        "hypothesis": ledger["hypothesis"],
        "rationale": prereg.get("rationale", ""),
        "synthetic_demo": ledger.get("synthetic_demo", False),
        "outcome": ledger["outcome"],
        "entries": [
            {
                "id": e["prediction_id"],
                "statement": e["statement"],
                "verdict": e["verdict"],
                "level": e["level"],
                "allowed_verbs": ALLOWED_VERBS[int(e["level"])],
                "stats": e["stats"],
            }
            for e in ledger["entries"]
        ],
    }
    try:
        data = await writer.complete_json("write_narrative", payload)
    except LLMError:
        return _template_narrative(ledger), "template (writer unavailable)"
    sections = {k: str(data.get(k) or "").strip() for k in ("abstract", "introduction", "discussion")}
    if not all(sections.values()):
        fallback = _template_narrative(ledger)
        sections = {k: v or fallback[k] for k, v in sections.items()}
    return sections, f"writer:{writer.spec.provider}:{writer.spec.model}"


def _strip_tags(text: str) -> str:
    return re.sub(r"\s*\[\[([A-Za-z0-9_\-]+)\]\]", r" [\1]", text)


def _ledger_table(entries: list[dict[str, Any]]) -> list[str]:
    rows = [
        "| ID | Prediction | Verdict | Level | n (treat/comp) | Δ (directed) | CI | adj. p | g | Attested |",
        "|---|---|---|---|---|---|---|---|---|---|",
    ]
    for e in entries:
        s = e.get("stats") or {}
        n = "/".join(str(e["observed_n"].get(arm, 0)) for arm in (e["treatment"], e["comparator"]))
        ci = s.get("ci")
        rows.append(
            f"| {e['prediction_id']}{'' if e['confirmatory'] else ' (expl.)'} | {e['statement']} | "
            f"**{e['verdict']}** | {LEVEL_NAMES[int(e['level'])]} | {n} | {_fmt(s.get('directed_diff'))} | "
            f"{'[' + _fmt(ci[0]) + ', ' + _fmt(ci[1]) + ']' if ci else '—'} | {_fmt(s.get('p_adjusted'))} | "
            f"{_fmt(s.get('hedges_g'))} | {'yes' if e['attested'] else 'no'} |"
        )
    return rows


def render_markdown(
    run: Run,
    ledger: dict[str, Any],
    ledger_digest: str,
    prereg: dict[str, Any],
    narrative: dict[str, str],
    deviations: list[dict[str, Any]],
    source: str,
) -> str:
    entries = ledger["entries"]
    out: list[str] = [f"# {run.meta.get('title') or ledger['hypothesis']}", ""]
    if ledger.get("synthetic_demo"):
        out += [
            "> **SYNTHETIC DEMO.** Every paper, number and verdict below comes from generated data. "
            "It illustrates ExAnte's mechanics and is not a scientific finding.",
            "",
        ]
    out += [
        f"*Outcome: **{ledger['outcome']}** · pre-registration v{ledger['prereg_version']} "
        f"`{ledger['prereg_digest'][:23]}…` · ledger `{ledger_digest[:23]}…` · narrative: {source}*",
        "",
        "## Abstract",
        "",
        _strip_tags(narrative["abstract"]),
        "",
        "## 1. Introduction",
        "",
        _strip_tags(narrative["introduction"]),
        "",
        "## 2. Pre-registration",
        "",
        f"- **Hypothesis ({ledger['hypothesis_id']}):** {ledger['hypothesis']}",
        f"- **Treatment:** `{prereg['treatment']}` · **Baselines:** "
        + ", ".join(f"`{b}`" for b in prereg["baselines"]),
        f"- **Metrics:** {', '.join(prereg['metrics'])} · **Datasets:** {', '.join(prereg['datasets']) or '—'}",
        f"- **α = {prereg['alpha']}**, power = {prereg['power']}, seeds per arm = {prereg['seeds_per_arm']} "
        f"(power analysis: {prereg.get('power_analysis', {}).get('formula', 'see prereg file')})",
        "",
        "| ID | Statement | Metric | Direction | Min. effect | Confirmatory | Added in |",
        "|---|---|---|---|---|---|---|",
    ]
    for p in prereg["predictions"]:
        out.append(
            f"| {p['id']} | {p['statement']} | {p['metric']} | {p['treatment']} {'>' if p['direction'] == 'greater' else '<'} "
            f"{p['comparator']} | {p['min_effect']} | {'yes' if p['confirmatory'] else 'no'} | v{p['added_in_version']} |"
        )
    out += ["", "**Kill criteria**", ""]
    for k in ledger["kill_criteria"]:
        out.append(f"- `{k['id']}` — {k['description']} (rule: {k['rule']}) → **{k['status']}**")
    out += ["", "## 3. Results", "", *_ledger_table(entries), ""]
    for e in entries:
        out.append(f"- {_strip_tags(template_sentence(e))} *Level cap:* {'; '.join(e['level_reasons'])}.")
    out += ["", "## 4. Negative and Inconclusive Results", ""]
    negative = [e for e in entries if e["verdict"] != Verdict.CORROBORATED.value]
    tripped = [k for k in ledger["kill_criteria"] if k["status"] == "tripped"]
    if not negative and not tripped:
        out.append(
            "No pre-registered prediction was refuted, inconclusive or missing, and no kill criterion tripped."
        )
    for e in negative:
        out.append(f"- {_strip_tags(template_sentence(e))}")
    for k in tripped:
        out.append(f"- Kill criterion `{k['id']}` tripped: {k['description']}.")
    out += ["", "## 5. Deviations from the Pre-registration", ""]
    if not deviations:
        out.append("None. The analysis followed pre-registration v1 exactly.")
    for amendment in deviations:
        out.append(f"- **v{amendment['version']}** — reason: {amendment['reason']}")
        for d in amendment["deviations"]:
            detail = ", ".join(f"{k}={v}" for k, v in d.items() if k != "kind")
            out.append(f"  - `{d['kind']}` {detail}")
    if ledger.get("ingest_problems"):
        out += ["", "Rejected or ignored result files:", ""]
        out += [f"- {p}" for p in ledger["ingest_problems"]]
    out += ["", "## 6. Discussion", "", _strip_tags(narrative["discussion"]), ""]
    out += [
        "## Appendix A. Evidence provenance",
        "",
        "| File | SHA-256 | Attested | Prereg version | Provenance complete | Observations |",
        "|---|---|---|---|---|---|",
    ]
    for f in ledger["result_files"]:
        out.append(
            f"| `{f['file']}` | `{f['sha256'][:19]}…` | {'yes' if f['attested'] else 'no'} | v{f['prereg_version']} | "
            f"{'yes' if f['provenance_complete'] else 'no'} | {f['observations']} |"
        )
    out += [
        "",
        f"Journal head at compile time: `{run.journal.head()}`. Re-check everything with "
        f"`exante verify {run.run_id}`.",
        "",
    ]
    return "\n".join(out)


_TEX_ESCAPES = {
    "\\": r"\textbackslash{}",
    "&": r"\&",
    "%": r"\%",
    "$": r"\$",
    "#": r"\#",
    "_": r"\_",
    "{": r"\{",
    "}": r"\}",
    "~": r"\textasciitilde{}",
    "^": r"\textasciicircum{}",
}


def tex_escape(text: str) -> str:
    return "".join(_TEX_ESCAPES.get(c, c) for c in str(text))


def render_latex(ledger: dict[str, Any], narrative: dict[str, str], title: str) -> str:
    rows = []
    for e in ledger["entries"]:
        s = e.get("stats") or {}
        ci = s.get("ci")
        rows.append(
            " & ".join(
                tex_escape(x)
                for x in (
                    e["prediction_id"],
                    e["verdict"],
                    f"L{e['level']}",
                    _fmt(s.get("directed_diff")),
                    f"[{_fmt(ci[0])}, {_fmt(ci[1])}]" if ci else "--",
                    _fmt(s.get("p_adjusted")),
                )
            )
            + r" \\"
        )
    negative = [
        tex_escape(_strip_tags(template_sentence(e)))
        for e in ledger["entries"]
        if e["verdict"] != Verdict.CORROBORATED.value
    ]
    demo = (
        r"\noindent\fbox{\parbox{\linewidth}{\textbf{Synthetic demo.} All data are generated; "
        r"this is not a scientific finding.}}" + "\n\n"
        if ledger.get("synthetic_demo")
        else ""
    )
    return "\n".join(
        [
            r"\documentclass{article}",
            r"\usepackage[utf8]{inputenc}",
            r"\usepackage{booktabs}",
            rf"\title{{{tex_escape(title)}}}",
            r"\date{}",
            r"\begin{document}",
            r"\maketitle",
            demo + r"\begin{abstract}",
            tex_escape(_strip_tags(narrative["abstract"])),
            r"\end{abstract}",
            r"\section{Introduction}",
            tex_escape(_strip_tags(narrative["introduction"])),
            r"\section{Results}",
            r"\begin{tabular}{llllll}",
            r"\toprule",
            r"ID & Verdict & Level & $\Delta$ & CI & adj.\ $p$ \\",
            r"\midrule",
            *rows,
            r"\bottomrule",
            r"\end{tabular}",
            r"\section{Negative and Inconclusive Results}",
            ("\n\n".join(negative) if negative else "None."),
            r"\section{Discussion}",
            tex_escape(_strip_tags(narrative["discussion"])),
            r"\end{document}",
            "",
        ]
    )


async def compile_report(run: Run, writer: LLM | None) -> dict[str, Any]:
    ledger = run.read_json("stage3/ledger.json")
    if not ledger:
        raise ReportError("no ledger; run `exante score` first")
    ledger_digest = digest(ledger)
    built = run.journal.find("ledger.built")
    if not built or built[-1].payload.get("digest") != ledger_digest:
        raise ReportError(
            "stage3/ledger.json does not match the last journaled ledger; re-run `exante score`"
        )
    prereg, prereg_digest = load_current(run)
    if prereg_digest != ledger["prereg_digest"]:
        raise ReportError("the pre-registration was amended after scoring; re-run `exante score`")
    prereg_dict = prereg.to_dict()
    narrative, source = await _narrative(writer, ledger, prereg_dict)
    violations: list[Violation] = []
    for section in ("abstract", "introduction", "discussion"):
        narrative[section], found = lint_text(section, narrative[section], ledger["entries"])
        violations += found
        if not narrative[section].strip():
            narrative[section] = _template_narrative(ledger)[section]
    deviations = run.read_json("stage2/DEVIATIONS.json", []) or []
    md = render_markdown(run, ledger, ledger_digest, prereg_dict, narrative, deviations, source)
    tex = render_latex(ledger, narrative, run.meta.get("title") or ledger["hypothesis"])
    run.write_text("stage3/report/report.md", md)
    run.write_text("stage3/report/report.tex", tex)
    lint = {"narrative_source": source, "violations": [v.to_dict() for v in violations]}
    run.write_json("stage3/report/lint.json", lint)
    md_sha = sha256_bytes(run.path("stage3/report/report.md").read_bytes())
    tex_sha = sha256_bytes(run.path("stage3/report/report.tex").read_bytes())
    run.journal.append(
        "report.compiled",
        {
            "report_md": md_sha,
            "report_tex": tex_sha,
            "ledger_digest": ledger_digest,
            "narrative_source": source,
            "lint_violations_repaired": len(violations),
        },
    )
    run.set_status("reported")
    return {
        "report_md": "stage3/report/report.md",
        "report_tex": "stage3/report/report.tex",
        "sha256": md_sha,
        "violations": len(violations),
        "narrative_source": source,
    }

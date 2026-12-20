"""Workflow 4 (`W4`): Lineage-Locked Manuscript Writer (Markdown + LaTeX + BibTeX + Figures + 4-Layer Assurance)."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from typing import Any

from ..assurance.cascade import (
    audit_and_calibrate_prose,
    audit_citations,
    build_claim_lineage,
    run_full_assurance_cascade,
)
from ..core.models import HypothesisIdea, PaperRef, from_dict
from ..core.workspace import RunWorkspace
from ..llm.prompts import WRITER_MANUSCRIPT_SYSTEM
from ..llm.router import LLMRouter
from ..wiki.store import ResearchWiki
from .figures import generate_manuscript_figures

_UNICODE_LATEX_MAP = (
    ("p\u0302", r"$\hat{p}$"),
    ("\u03b1", r"$\alpha$"),
    ("\u03b2", r"$\beta$"),
    ("\u03b3", r"$\gamma$"),
    ("\u03c3", r"$\sigma$"),
    ("\u0394", r"$\Delta$"),
    ("\u2212", "-"),
    ("\u2013", "--"),
    ("\u2014", "---"),
    ("\u00b7", r"$\cdot$"),
    ("\u2016", r"$\|$"),
    ("\u00b2", r"$^2$"),
    ("\u2265", r"$\ge$"),
    ("\u2264", r"$\le$"),
    ("\u2248", r"$\approx$"),
)


def _replace_cite_match(match: re.Match[str]) -> str:
    raw_key = match.group(1)
    if raw_key.startswith("claim"):
        return match.group(0)
    clean_key = raw_key.replace(r"\_", "_")
    return rf"\cite{{{clean_key}}}"


def _latex_escape(text: str) -> str:
    out = text
    for ch, rep in (("&", r"\&"), ("%", r"\%"), ("#", r"\#"), ("_", r"\_")):
        out = out.replace(ch, rep)
    for uni, rep in _UNICODE_LATEX_MAP:
        out = out.replace(uni, rep)
    out = re.sub(r"\*\*([^*]+)\*\*", r"\\textbf{\1}", out)
    out = re.sub(r"\[(?:cite:)?([a-zA-Z0-9_.\\]+)\]", _replace_cite_match, out)
    return out


async def compile_manuscript_workflow(
    router: LLMRouter,
    run: RunWorkspace,
    wiki: ResearchWiki,
    *,
    venue: str = "ICLR",
) -> dict[str, Any]:
    """Generate figures, build claim lineage, draft narrative, enforce 4-layer assurance, and emit MD + LaTeX + BibTeX."""
    run.update_meta(status="w4_manuscript_running")
    corpus_raw = run.read_json("stage1/corpus.json") or []
    papers = [from_dict(PaperRef, p) for p in corpus_raw]
    for p in papers:
        if not p.bibtex_key:
            p.bibtex_key = p.id.replace(":", "_").replace(".", "_")

    stage1 = run.read_json("stage1/hypotheses.json") or {}
    sel_id = stage1.get("selected_idea_id") or run.meta.get("selected_idea_id")
    hyps = stage1.get("hypotheses", [])
    idea = from_dict(HypothesisIdea, next((h for h in hyps if h.get("id") == sel_id), hyps[0]))
    ledger = run.read_json("stage2/ledger.json")
    review_history = run.read_json("stage2/review_history.json")
    if not ledger:
        raise ValueError("Cannot compile manuscript before Stage 2 experiment ledger exists.")

    figures = generate_manuscript_figures(run, ledger, review_history)
    lineage = build_claim_lineage(ledger)
    run.write_json("stage3/claim_lineage.json", lineage)
    wiki.record_claims(lineage, run_id=run.run_id)

    writer_input = {
        "venue": venue,
        "title": idea.title,
        "hypothesis": {
            "problem_statement": idea.problem_statement,
            "mechanism": idea.mechanism,
            "method_design": idea.method_design,
            "key_equations": idea.key_equations,
            "falsification_test": idea.falsification_test,
        },
        "allowed_citations": [
            {"bibtex_key": p.bibtex_key, "title": p.title, "year": p.year, "venue": p.venue} for p in papers
        ],
        "claim_lineage": lineage,
        "review_refinements": (review_history or {}).get("refinement_notes", []),
    }
    draft_res = await router.complete_json(
        "writer",
        system=WRITER_MANUSCRIPT_SYSTEM,
        user=f"Draft the manuscript narrative grounded strictly in this lineage:\n{json.dumps(writer_input, ensure_ascii=False, indent=2)}",
        temperature=0.25,
        max_tokens=5000,
    )
    raw_sections = {
        k: str(draft_res.data.get(k) or "").strip()
        for k in ("abstract", "introduction", "method", "discussion", "limitations")
    }

    calibrated_sections, layer3, prose_repairs = audit_and_calibrate_prose(raw_sections, lineage)
    final_sections, bibtex_str, layer4 = audit_citations(calibrated_sections, papers)

    paper_md = _assemble_markdown_paper(
        idea=idea,
        venue=venue,
        sections=final_sections,
        ledger=ledger,
        lineage=lineage,
        figures=figures,
        papers=papers,
        execution_mode=str(run.meta.get("execution_mode", "live")),
    )
    paper_tex = _assemble_latex_paper(
        idea=idea,
        venue=venue,
        sections=final_sections,
        ledger=ledger,
        lineage=lineage,
    )

    run.write_text("stage3/manuscript/paper.md", paper_md)
    run.write_text("stage3/manuscript/paper.tex", paper_tex)
    run.write_text("stage3/manuscript/references.bib", bibtex_str)
    run.write_json("stage3/manuscript/prose_repairs.json", prose_repairs)

    pdf_compiled = _try_compile_pdf(run)
    assurance = run_full_assurance_cascade(
        run,
        ledger=ledger,
        lineage=lineage,
        layer3=layer3,
        layer4=layer4,
    )
    run.update_meta(status="w4_completed")
    run.journal.append(
        "w4.manuscript_compiled",
        {
            "venue": venue,
            "figures": len(figures),
            "claims": len(lineage),
            "prose_repairs": len(prose_repairs),
            "pdf_compiled": pdf_compiled,
            "assurance_passed": assurance["overall_passed"],
        },
    )
    return {
        "title": idea.title,
        "venue": venue,
        "paper_md": "stage3/manuscript/paper.md",
        "paper_tex": "stage3/manuscript/paper.tex",
        "references_bib": "stage3/manuscript/references.bib",
        "pdf_compiled": pdf_compiled,
        "figures": figures,
        "prose_repairs": prose_repairs,
        "assurance": assurance,
    }


def _assemble_markdown_paper(
    *,
    idea: HypothesisIdea,
    venue: str,
    sections: dict[str, str],
    ledger: dict[str, Any],
    lineage: list[dict[str, Any]],
    figures: list[dict[str, str]],
    papers: list[PaperRef],
    execution_mode: str,
) -> str:
    mode_note = (
        f"*Manuscript target: {venue} | Execution mode: {execution_mode} | "
        f"Source ledger digest: `{ledger['result_sha256'][:23]}...`*"
    )
    sec_metrics = ledger.get("secondary_metrics", [])
    header_cols = ["Arm", "Role", "Seeds", f"`{ledger['primary_metric']}` (mean +/- SD)"] + [
        f"`{m}` (mean +/- SD)" for m in sec_metrics
    ]
    table_lines = [
        "| " + " | ".join(header_cols) + " |",
        "| " + " | ".join(["---"] * len(header_cols)) + " |",
    ]
    for arm, info in ledger.get("arm_summaries", {}).items():
        pm = info["metrics"].get(ledger["primary_metric"], {"mean": 0.0, "sd": 0.0})
        row = [
            f"`{arm}`",
            info["role"],
            str(info["n_seeds"]),
            f"{pm['mean']:.4f} +/- {pm['sd']:.4f}",
        ]
        for sm in sec_metrics:
            mv = info["metrics"].get(sm, {"mean": 0.0, "sd": 0.0})
            row.append(f"{mv['mean']:.4f} +/- {mv['sd']:.4f}")
        table_lines.append("| " + " | ".join(row) + " |")

    comp_lines = [
        "| Claim ID | Comparison | Directed Delta | 95% Bootstrap CI | Holm p-value | Hedges g | Verdict |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for c in lineage:
        m = c["metrics"]
        comp_lines.append(
            f"| `{c['claim_id']}` | `{m['treatment']}` vs `{m['comparator']}` | "
            f"{m['directed_gain']:+.4f} | [{m['ci_95'][0]:+.4f}, {m['ci_95'][1]:+.4f}] | "
            f"{m['p_holm']:.4g} | {m['hedges_g']:.2f} | {c['verdict']} |"
        )

    fig_md = "\n\n".join(f"![{f['title']}](figures/{f['svg'].rsplit('/', 1)[-1]})" for f in figures)
    refs_md = "\n".join(
        f"- **[{p.bibtex_key}]** {', '.join(p.authors)} ({p.year}). *{p.title}*. {p.venue}. {p.url}"
        for p in papers
    )

    return (
        "\n\n".join(
            [
                f"# {idea.title}",
                mode_note,
                "## Abstract",
                sections["abstract"],
                "## 1. Introduction",
                sections["introduction"],
                "## 2. Method",
                sections["method"],
                f"**Formulation.**\n\n$${idea.key_equations}$$",
                "## 3. Experimental Setup and Lineage-Locked Results",
                f"Dataset & split protocol: {ledger.get('dataset_summary', '')}",
                "\n".join(table_lines),
                "### Statistical Claim–Evidence Matrix",
                "\n".join(comp_lines),
                fig_md,
                "## 4. Discussion and Ablation Analysis",
                sections["discussion"],
                "## 5. Limitations and Falsification Boundaries",
                sections["limitations"],
                f"- **Pre-specified falsification boundary**: {idea.falsification_test}",
                "## References",
                refs_md,
            ]
        )
        + "\n"
    )


def _assemble_latex_paper(
    *,
    idea: HypothesisIdea,
    venue: str,
    sections: dict[str, str],
    ledger: dict[str, Any],
    lineage: list[dict[str, Any]],
) -> str:
    rows_tex = []
    for arm, info in ledger.get("arm_summaries", {}).items():
        pm = info["metrics"].get(ledger["primary_metric"], {"mean": 0.0, "sd": 0.0})
        rows_tex.append(
            f"{_latex_escape(arm)} & {_latex_escape(info['role'])} & {info['n_seeds']} & ${pm['mean']:.4f} \\pm {pm['sd']:.4f}$ \\\\"
        )
    table_body = "\n".join(rows_tex)
    claims_tex = "\n".join(
        f"\\item \\textbf{{{c['claim_id']} ({_latex_escape(c['verdict'])})}}: {_latex_escape(c['statement'])}"
        for c in lineage
    )
    return rf"""\documentclass[11pt]{{article}}
\usepackage[margin=1in]{{geometry}}
\usepackage{{amsmath,amssymb,booktabs,hyperref}}
\title{{{_latex_escape(idea.title)}}}
\author{{Anonymous Authors ({_latex_escape(venue)} Submission)}}
\date{{}}
\begin{{document}}
\maketitle
\begin{{abstract}}
{_latex_escape(sections["abstract"])}
\end{{abstract}}

\section{{Introduction}}
{_latex_escape(sections["introduction"])}

\section{{Method}}
{_latex_escape(sections["method"])}
\begin{{equation}}
{idea.key_equations}
\end{{equation}}

\section{{Experiments and Statistical Lineage}}
\begin{{table}}[h]
\centering
\begin{{tabular}}{{llrr}}
\toprule
Arm & Role & Seeds & {_latex_escape(ledger["primary_metric"])} \\
\midrule
{table_body}
\bottomrule
\end{{tabular}}
\caption{{Recomputed multi-seed results linked to artifact \texttt{{{ledger["result_sha256"][:19]}}}.}}
\end{{table}}

\begin{{itemize}}
{claims_tex}
\end{{itemize}}

\section{{Discussion}}
{_latex_escape(sections["discussion"])}

\section{{Limitations}}
{_latex_escape(sections["limitations"])}

\bibliographystyle{{plain}}
\bibliography{{references}}
\end{{document}}
"""


def _try_compile_pdf(run: RunWorkspace) -> bool:
    pdflatex = shutil.which("pdflatex")
    if not pdflatex:
        return False
    mdir = run.path("stage3/manuscript")
    proc = subprocess.run(
        [pdflatex, "-interaction=nonstopmode", "-halt-on-error", "paper.tex"],
        cwd=mdir,
        capture_output=True,
        timeout=45,
        check=False,
    )
    return proc.returncode == 0 and (mdir / "paper.pdf").exists()

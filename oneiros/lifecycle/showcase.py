"""Single-file SHA-256 stamped HTML Showcase Renderer (`SHOWCASE.html`) — pure white academic layout, zero badges or check/cross symbols."""

from __future__ import annotations

import html

from ..core.workspace import RunWorkspace, sha256_text, utc_now


def render_showcase_html(run: RunWorkspace) -> str:
    """Render an end-to-end self-contained HTML inspection report with embedded vector figures and full provenance."""
    meta = run.meta
    gap_graph = run.read_json("stage1/gap_graph.json") or {}
    stage1 = run.read_json("stage1/hypotheses.json") or {}
    ledger = run.read_json("stage2/ledger.json") or {}
    repairs = run.read_json("stage2/repairs.json") or []
    review_hist = run.read_json("stage2/review_history.json") or {}
    assurance = run.read_json("stage3/assurance.json") or {}
    lineage = run.read_json("stage3/claim_lineage.json") or []
    prose_repairs = run.read_json("stage3/manuscript/prose_repairs.json") or []
    rebuttal = run.read_json("stage3/lifecycle/rebuttal_audit.json") or {}
    resubmit = run.read_json("stage3/lifecycle/resubmit_report.json") or {}
    figures_manifest = run.read_json("stage3/manuscript/figures/manifest.json") or []
    paper_md = run.read_text("stage3/manuscript/paper.md", "")

    embedded_svgs = []
    for f in figures_manifest:
        svg_text = run.read_text(f["svg"], "")
        if svg_text:
            embedded_svgs.append(f'<div class="fig-card">{svg_text}</div>')

    gaps_rows = "".join(
        f"<tr><td><code>{html.escape(str(g['id']))}</code></td>"
        f"<td>{html.escape(str(g['topic']))}</td>"
        f"<td>{html.escape(str(g['gap_type']))}</td>"
        f"<td>{float(g['severity']):.3f}</td>"
        f"<td>{html.escape(str(g['summary']))}</td></tr>"
        for g in gap_graph.get("gaps", [])
    )

    hyp_rows = ""
    for h in stage1.get("hypotheses", []):
        pilot = h.get("pilot") or {}
        p_str = (
            f"gain {float(pilot.get('pilot_gain', 0.0)):+.4f} (U={float(pilot.get('utility_score', 0.0)):+.2f})"
            if pilot
            else (
                h.get("wiki_conflict")
                or h.get("critic_verdict", {}).get("fatal_flaw")
                or "filtered pre-pilot"
            )
        )
        hyp_rows += (
            f"<tr><td><code>{html.escape(str(h['id']))}</code></td>"
            f"<td><strong>{html.escape(str(h['title']))}</strong><br/><span class='muted'>{html.escape(str(h['mechanism'])[:160])}</span></td>"
            f"<td><code>{html.escape(str(h['status']))}</code></td>"
            f"<td>{html.escape(str(p_str))}</td></tr>"
        )

    comp_rows = ""
    for c in lineage:
        m = c["metrics"]
        comp_rows += (
            f"<tr><td><code>{html.escape(str(c['claim_id']))}</code></td>"
            f"<td><code>{html.escape(str(m['treatment']))}</code> vs <code>{html.escape(str(m['comparator']))}</code></td>"
            f"<td>{float(m['treatment_mean']):.4f} vs {float(m['comparator_mean']):.4f}</td>"
            f"<td>{float(m['directed_gain']):+.4f}</td>"
            f"<td>[{float(m['ci_95'][0]):+.4f}, {float(m['ci_95'][1]):+.4f}]</td>"
            f"<td>{float(m['p_holm']):.4g}</td>"
            f"<td>{float(m['hedges_g']):.2f}</td>"
            f"<td><code>{html.escape(str(c['verdict']))}</code></td></tr>"
        )

    repair_rows = ""
    if repairs:
        for r in repairs:
            repair_rows += (
                f"<tr><td>Attempt {int(r['attempt'])}</td>"
                f"<td><code>{html.escape(str(r['error_class']))}</code></td>"
                f"<td>{html.escape(str(r['fix_summary']))}</td>"
                f"<td><code>{html.escape(str(r['repaired_sha256'])[:20])}...</code></td></tr>"
            )
    else:
        repair_rows = "<tr><td colspan='4' class='muted'>Zero runtime repairs required (clean first-pass M0 execution).</td></tr>"

    review_rows = ""
    for rnd in review_hist.get("rounds", []):
        review_rows += (
            f"<tr><td>Round {int(rnd['round_index'])}</td>"
            f"<td><code>{html.escape(str(rnd['reviewer_model']))}</code></td>"
            f"<td><code>{html.escape(str(rnd['cold_thread_nonce']))}</code></td>"
            f"<td><strong>{float(rnd['overall_score']):.2f} / 10</strong> ({html.escape(str(rnd['decision']))})</td>"
            f"<td>{html.escape('; '.join(rnd.get('actions_taken', [])) or 'Converged; no further edits needed.')}</td></tr>"
        )

    layer_rows = ""
    for lyr in assurance.get("layers", []):
        layer_rows += (
            f"<tr><td>Layer {int(lyr['layer'])}</td>"
            f"<td><code>{html.escape(str(lyr['name']))}</code></td>"
            f"<td><code>{'passed' if lyr['passed'] else 'failed'}</code></td>"
            f"<td>{html.escape(str(lyr['summary']))}</td></tr>"
        )

    prose_repair_html = ""
    if prose_repairs:
        items = "".join(
            f"<li>Section <code>{html.escape(r['section'])}</code>: narrowed "
            f'<em>"{html.escape(r["original_phrase"])}"</em> to '
            f'<strong>"{html.escape(r["repaired_phrase"])}"</strong> ({html.escape(r["reason"])})</li>'
            for r in prose_repairs
        )
        prose_repair_html = f"<h3>Layer 3 Prose Calibrations Applied</h3><ul>{items}</ul>"

    source_fingerprint = sha256_text(paper_md + str(ledger.get("result_sha256", "")))
    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Oneiros Research Trajectory — {html.escape(str(meta.get("title", run.run_id)))}</title>
<style>
  body {{ margin: 0; background: #ffffff; color: #18222c; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; line-height: 1.6; }}
  .wrap {{ max-width: 1120px; margin: 0 auto; padding: 36px 28px 64px; }}
  header {{ border-bottom: 2px solid #18222c; padding-bottom: 18px; margin-bottom: 28px; }}
  h1 {{ margin: 0 0 8px 0; font-size: 28px; letter-spacing: -0.02em; }}
  h2 {{ margin: 34px 0 12px 0; font-size: 20px; border-bottom: 1px solid #dde3e9; padding-bottom: 6px; }}
  h3 {{ margin: 20px 0 8px 0; font-size: 16px; }}
  .meta-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-top: 14px; font-size: 13px; }}
  .meta-box {{ border: 1px solid #d5dde5; border-radius: 6px; padding: 10px 14px; background: #fafbfc; }}
  .meta-box .k {{ color: #5b6773; font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.04em; }}
  .meta-box .v {{ font-family: monospace; font-size: 13px; margin-top: 3px; word-break: break-all; }}
  table {{ width: 100%; border-collapse: collapse; margin: 12px 0 20px; font-size: 13.5px; }}
  th, td {{ border: 1px solid #dce2e8; padding: 9px 11px; text-align: left; vertical-align: top; }}
  th {{ background: #f4f6f8; font-weight: 600; color: #22303d; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; background: #f3f5f7; padding: 1px 5px; border-radius: 3px; }}
  .muted {{ color: #5d6975; font-size: 12.5px; }}
  .fig-grid {{ display: grid; gap: 18px; margin: 16px 0; }}
  .fig-card {{ border: 1px solid #d5dde5; border-radius: 8px; padding: 12px; overflow-x: auto; background: #ffffff; }}
  pre.paper-src {{ border: 1px solid #d5dde5; border-radius: 6px; padding: 18px; background: #fbfcfd; white-space: pre-wrap; font-family: Georgia, "Times New Roman", serif; font-size: 14.5px; line-height: 1.7; }}
  footer {{ margin-top: 42px; padding-top: 14px; border-top: 1px solid #dde3e9; font-size: 12px; color: #5d6975; font-family: monospace; }}
</style>
</head>
<body>
<div class="wrap">
  <header>
    <h1>Oneiros Autonomous Research Report: {html.escape(str(meta.get("title", run.run_id)))}</h1>
    <div class="muted">Run ID: <code>{html.escape(run.run_id)}</code> | Execution Mode: <code>{html.escape(str(meta.get("execution_mode", "live")))}</code> | Journal Head: <code>{html.escape(run.journal.head()[:27])}...</code></div>
    <div class="meta-grid">
      <div class="meta-box"><div class="k">Selected Hypothesis</div><div class="v">{html.escape(str(stage1.get("selected_idea_id", "n/a")))}</div></div>
      <div class="meta-box"><div class="k">Experiment Seeds &amp; Backend</div><div class="v">{int(ledger.get("n_seeds", 0))} seeds ({html.escape(str(ledger.get("backend", "n/a")))})</div></div>
      <div class="meta-box"><div class="k">Cross-Family Review Score</div><div class="v">{html.escape(str(review_hist.get("initial_score", "n/a")))} -&gt; {html.escape(str(review_hist.get("final_score", "n/a")))} / 10</div></div>
      <div class="meta-box"><div class="k">4-Layer Assurance Status</div><div class="v">{"all layers passed" if assurance.get("overall_passed") else "attention required"}</div></div>
    </div>
  </header>

  <h2>Stage 1 (W1): Epistemic Gap Graph, Wiki Anti-Repetition &amp; Micro-Pilot Ratchet</h2>
  <table>
    <thead><tr><th>Gap ID</th><th>Topic</th><th>Type</th><th>Severity</th><th>Contradiction / Gap Summary</th></tr></thead>
    <tbody>{gaps_rows}</tbody>
  </table>
  <table>
    <thead><tr><th>Idea</th><th>Hypothesis &amp; Mechanism</th><th>Disposition</th><th>Empirical Micro-Pilot / Gate Signal</th></tr></thead>
    <tbody>{hyp_rows}</tbody>
  </table>

  <h2>Stage 2 (W2): Self-Healing Experiment Engine &amp; Recomputed Statistical Ledger</h2>
  <h3>Self-Healing Debugger Trace</h3>
  <table>
    <thead><tr><th>Attempt</th><th>Error Class</th><th>Applied Remediation</th><th>Repaired Script Digest</th></tr></thead>
    <tbody>{repair_rows}</tbody>
  </table>
  <h3>Multi-Seed Claim–Evidence Lineage Matrix</h3>
  <table>
    <thead><tr><th>Claim</th><th>Comparison</th><th>Means (Treat vs Comp)</th><th>Directed Gain</th><th>95% Bootstrap CI</th><th>Holm p</th><th>Hedges g</th><th>Verdict</th></tr></thead>
    <tbody>{comp_rows}</tbody>
  </table>

  <h2>Stage 2 (W3): Stateless Cold-Thread Cross-Family Adversarial Review Loop</h2>
  <table>
    <thead><tr><th>Round</th><th>Reviewer Model</th><th>Cold-Thread Nonce</th><th>Overall Score</th><th>Budget-Bounded Actions Executed</th></tr></thead>
    <tbody>{review_rows}</tbody>
  </table>

  <h2>Deterministic Vector Figures</h2>
  <div class="fig-grid">{"".join(embedded_svgs)}</div>

  <h2>Stage 3 (W4): 4-Layer Assurance Cascade &amp; Post-Submission Readiness (W5–W7)</h2>
  <table>
    <thead><tr><th>Layer</th><th>Audit Module</th><th>Status</th><th>Verification Summary</th></tr></thead>
    <tbody>{layer_rows}</tbody>
  </table>
  {prose_repair_html}
  <p class="muted">
    W5 Rebuttal safety gates: <code>{"passed" if rebuttal.get("gates", {}).get("all_passed") else "not_run"}</code>
    ({rebuttal.get("gates", {}).get("char_count", 0)} / {rebuttal.get("gates", {}).get("char_limit", 5000)} chars) |
    W6 Venue resubmit anonymity &amp; frozen-bib check: <code>{"passed" if resubmit.get("all_passed") else "not_run"}</code>
  </p>

  <h2>Compiled Manuscript Source (paper.md)</h2>
  <pre class="paper-src">{html.escape(paper_md)}</pre>

  <footer>
    Generated by Oneiros /render-html | Source fingerprint {source_fingerprint} | Timestamp {utc_now()}
  </footer>
</div>
</body>
</html>
"""
    run.write_text("SHOWCASE.html", doc)
    run.journal.append("showcase.rendered", {"fingerprint": source_fingerprint})
    return doc

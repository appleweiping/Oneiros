"""Deterministic academic SVG/PNG figure generator directly from measured experiment ledgers (zero badges or checkmark symbols)."""

from __future__ import annotations

import html
import shutil
import subprocess
from pathlib import Path
from typing import Any

from ..core.workspace import RunWorkspace


def _maybe_render_png(svg_path: Path) -> str:
    rsvg = shutil.which("rsvg-convert")
    if not rsvg:
        return ""
    png_path = svg_path.with_suffix(".png")
    proc = subprocess.run(
        [rsvg, "-z", "2", str(svg_path), "-o", str(png_path)],
        capture_output=True,
        timeout=20,
        check=False,
    )
    return png_path.name if proc.returncode == 0 and png_path.exists() else ""


def generate_manuscript_figures(
    run: RunWorkspace, ledger: dict[str, Any], review_history: dict[str, Any] | None
) -> list[dict[str, str]]:
    """Generate publication-style vector SVG (+ PNG when rsvg-convert is available) charts from raw ledger numbers."""
    fig_dir = run.path("stage3/manuscript/figures")
    fig_dir.mkdir(parents=True, exist_ok=True)
    manifest: list[dict[str, str]] = []

    svg1 = _render_primary_comparison_svg(ledger)
    p1 = fig_dir / "fig1_primary_comparison.svg"
    run.write_text("stage3/manuscript/figures/fig1_primary_comparison.svg", svg1, scrub=False)
    png1 = _maybe_render_png(p1)
    manifest.append(
        {
            "id": "fig1",
            "title": f"Multi-Seed Performance on {ledger['primary_metric']}",
            "svg": "stage3/manuscript/figures/fig1_primary_comparison.svg",
            "png": f"stage3/manuscript/figures/{png1}" if png1 else "",
        }
    )

    svg2 = _render_secondary_metrics_svg(ledger)
    if svg2:
        p2 = fig_dir / "fig2_calibration_risk.svg"
        run.write_text("stage3/manuscript/figures/fig2_calibration_risk.svg", svg2, scrub=False)
        png2 = _maybe_render_png(p2)
        manifest.append(
            {
                "id": "fig2",
                "title": "Risk-Coverage (AURC) and Calibration Error (ECE) Across Arms",
                "svg": "stage3/manuscript/figures/fig2_calibration_risk.svg",
                "png": f"stage3/manuscript/figures/{png2}" if png2 else "",
            }
        )

    if review_history and review_history.get("rounds"):
        svg3 = _render_review_trajectory_svg(review_history)
        p3 = fig_dir / "fig3_review_trajectory.svg"
        run.write_text("stage3/manuscript/figures/fig3_review_trajectory.svg", svg3, scrub=False)
        png3 = _maybe_render_png(p3)
        manifest.append(
            {
                "id": "fig3",
                "title": "Cold-Thread Cross-Family Adversarial Review Progression",
                "svg": "stage3/manuscript/figures/fig3_review_trajectory.svg",
                "png": f"stage3/manuscript/figures/{png3}" if png3 else "",
            }
        )

    run.write_json("stage3/manuscript/figures/manifest.json", manifest)
    return manifest


def _render_primary_comparison_svg(ledger: dict[str, Any]) -> str:
    metric = ledger["primary_metric"]
    arms_dict = ledger.get("arm_summaries", {})
    rows = []
    role_order = {"treatment": 0, "baseline": 1, "ablation": 2}
    for arm, info in arms_dict.items():
        m = info.get("metrics", {}).get(metric)
        if m:
            rows.append(
                (
                    role_order.get(info.get("role", "baseline"), 3),
                    arm,
                    info.get("role", "baseline"),
                    float(m["mean"]),
                    float(m["sd"]),
                )
            )
    rows.sort(key=lambda r: (r[0], -r[3] if ledger.get("higher_is_better", True) else r[3]))

    vals = [r[3] for r in rows] or [0.0, 1.0]
    sds = [r[4] for r in rows] or [0.02]
    vmin = max(0.0, min(v - 1.8 * s for v, s in zip(vals, sds, strict=False)) - 0.02)
    vmax = min(1.0, max(v + 1.8 * s for v, s in zip(vals, sds, strict=False)) + 0.02)
    if vmax - vmin < 0.05:
        vmax = vmin + 0.05

    width = 760
    row_h = 44
    top_pad = 66
    height = top_pad + len(rows) * row_h + 52
    left_x = 240
    chart_w = 430

    def x_pos(val: float) -> float:
        return left_x + ((val - vmin) / (vmax - vmin)) * chart_w

    colors = {"treatment": "#1b6ca8", "baseline": "#5c6b77", "ablation": "#c97a2b"}
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="24" y="30" font-family="Helvetica, Arial, sans-serif" font-size="16" font-weight="700" fill="#18222c">Empirical Comparison on {html.escape(metric)} (n = {ledger.get("n_seeds", 0)} seeds, mean +/- SD)</text>',
        '<text x="24" y="49" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="#5b6773">Blue: proposed method | Slate: baselines | Ochre: component ablations</text>',
    ]

    for i in range(5):
        gv = vmin + (vmax - vmin) * (i / 4.0)
        gx = x_pos(gv)
        lines.append(
            f'<line x1="{gx:.1f}" y1="{top_pad - 8}" x2="{gx:.1f}" y2="{top_pad + len(rows) * row_h}" stroke="#e6eaee" stroke-width="1"/>'
        )
        lines.append(
            f'<text x="{gx:.1f}" y="{top_pad + len(rows) * row_h + 20}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="11" fill="#5b6773">{gv:.3f}</text>'
        )

    for idx, (_, arm, role, mean_v, sd_v) in enumerate(rows):
        cy = top_pad + idx * row_h + 20
        bx = x_pos(mean_v)
        bar_w = max(2.0, bx - left_x)
        col = colors.get(role, "#5c6b77")
        lo_x = x_pos(max(vmin, mean_v - sd_v))
        hi_x = x_pos(min(vmax, mean_v + sd_v))
        lines.append(
            f'<text x="{left_x - 12}" y="{cy + 4}" text-anchor="end" font-family="monospace" font-size="12" fill="#1f2a35">{html.escape(arm)}</text>'
        )
        lines.append(
            f'<rect x="{left_x}" y="{cy - 11}" width="{bar_w:.1f}" height="22" rx="3" fill="{col}" fill-opacity="0.86"/>'
        )
        lines.append(
            f'<line x1="{lo_x:.1f}" y1="{cy}" x2="{hi_x:.1f}" y2="{cy}" stroke="#111820" stroke-width="1.8"/>'
        )
        lines.append(
            f'<line x1="{lo_x:.1f}" y1="{cy - 5}" x2="{lo_x:.1f}" y2="{cy + 5}" stroke="#111820" stroke-width="1.8"/>'
        )
        lines.append(
            f'<line x1="{hi_x:.1f}" y1="{cy - 5}" x2="{hi_x:.1f}" y2="{cy + 5}" stroke="#111820" stroke-width="1.8"/>'
        )
        lines.append(
            f'<text x="{hi_x + 8:.1f}" y="{cy + 4}" font-family="monospace" font-size="11.5" fill="#18222c">{mean_v:.4f}</text>'
        )

    lines.append("</svg>")
    return "\n".join(lines)


def _render_secondary_metrics_svg(ledger: dict[str, Any]) -> str:
    sec = ledger.get("secondary_metrics", [])
    if not sec:
        return ""
    m_name = sec[0]
    arms_dict = ledger.get("arm_summaries", {})
    rows = []
    for arm, info in arms_dict.items():
        if m_name in info.get("metrics", {}):
            rows.append((arm, info.get("role", "baseline"), float(info["metrics"][m_name]["mean"])))
    if not rows:
        return ""
    rows.sort(key=lambda r: r[2])
    vmax = max(r[2] for r in rows) * 1.18 or 0.2
    width, row_h, top_pad = 760, 40, 62
    height = top_pad + len(rows) * row_h + 44
    left_x, chart_w = 240, 430
    colors = {"treatment": "#1e7e6c", "baseline": "#6b7785", "ablation": "#b86b28"}

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        f'<text x="24" y="30" font-family="Helvetica, Arial, sans-serif" font-size="16" font-weight="700" fill="#18222c">Secondary Metric: {html.escape(m_name.upper())} Across Arms (lower is better)</text>',
        '<text x="24" y="48" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="#5b6773">Direct recomputation from multi-seed evaluation traces</text>',
    ]
    for idx, (arm, role, val) in enumerate(rows):
        cy = top_pad + idx * row_h + 18
        bw = max(3.0, (val / vmax) * chart_w)
        col = colors.get(role, "#6b7785")
        lines.append(
            f'<text x="{left_x - 12}" y="{cy + 4}" text-anchor="end" font-family="monospace" font-size="12" fill="#1f2a35">{html.escape(arm)}</text>'
        )
        lines.append(
            f'<rect x="{left_x}" y="{cy - 10}" width="{bw:.1f}" height="20" rx="3" fill="{col}" fill-opacity="0.85"/>'
        )
        lines.append(
            f'<text x="{left_x + bw + 8:.1f}" y="{cy + 4}" font-family="monospace" font-size="11.5" fill="#18222c">{val:.4f}</text>'
        )
    lines.append("</svg>")
    return "\n".join(lines)


def _render_review_trajectory_svg(review_history: dict[str, Any]) -> str:
    rounds = review_history.get("rounds", [])
    width, height = 760, 290
    left_x, top_y, plot_w, plot_h = 80, 58, 620, 175

    def y_pos(score: float) -> float:
        clamped = max(4.0, min(10.0, score))
        return top_y + plot_h - ((clamped - 4.0) / 6.0) * plot_h

    def x_pos(idx: int, total: int) -> float:
        if total <= 1:
            return left_x + plot_w / 2.0
        return left_x + (idx / (total - 1)) * plot_w

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<text x="24" y="28" font-family="Helvetica, Arial, sans-serif" font-size="16" font-weight="700" fill="#18222c">Stateless Cold-Thread Cross-Family Review Trajectory</text>',
        f'<text x="24" y="46" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="#5b6773">Reviewer: {html.escape(str(review_history.get("reviewer_model", "")))} | Target threshold: {review_history.get("target_score", 7.2)}</text>',
    ]
    for s in (5.0, 6.0, 7.0, 8.0, 9.0):
        yy = y_pos(s)
        lines.append(
            f'<line x1="{left_x}" y1="{yy:.1f}" x2="{left_x + plot_w}" y2="{yy:.1f}" stroke="#eaedf0" stroke-width="1"/>'
        )
        lines.append(
            f'<text x="{left_x - 10}" y="{yy + 4:.1f}" text-anchor="end" font-family="monospace" font-size="11" fill="#5b6773">{s:.1f}</text>'
        )

    ty = y_pos(float(review_history.get("target_score", 7.2)))
    lines.append(
        f'<line x1="{left_x}" y1="{ty:.1f}" x2="{left_x + plot_w}" y2="{ty:.1f}" stroke="#2b7a69" stroke-width="1.5" stroke-dasharray="6 4"/>'
    )

    pts = [(x_pos(i, len(rounds)), y_pos(float(r["overall_score"])), r) for i, r in enumerate(rounds)]
    if len(pts) >= 2:
        poly = " ".join(f"{px:.1f},{py:.1f}" for px, py, _ in pts)
        lines.append(f'<polyline fill="none" stroke="#1b6ca8" stroke-width="3" points="{poly}"/>')

    for px, py, r in pts:
        lines.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="5.5" fill="#1b6ca8"/>')
        lines.append(
            f'<text x="{px:.1f}" y="{py - 12:.1f}" text-anchor="middle" font-family="monospace" font-size="12" font-weight="700" fill="#18222c">{float(r["overall_score"]):.2f}/10</text>'
        )
        lines.append(
            f'<text x="{px:.1f}" y="{top_y + plot_h + 24:.1f}" text-anchor="middle" font-family="Helvetica, Arial, sans-serif" font-size="12" fill="#32404d">Round {r["round_index"]} (nonce {str(r["cold_thread_nonce"])[:6]})</text>'
        )

    lines.append("</svg>")
    return "\n".join(lines)

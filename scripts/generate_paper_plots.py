"""Generate vector PDF + 300-DPI PNG empirical figures for all three 2027 papers from results/benchmarks/*.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
BENCH_DIR = ROOT / "results" / "benchmarks"


def _load(name: str) -> dict[str, Any]:
    return json.loads((BENCH_DIR / name).read_text(encoding="utf-8"))


def _save(fig: Any, out_stem: Path) -> None:
    out_stem.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(
        out_stem.with_suffix(".pdf"),
        bbox_inches="tight",
        facecolor="#FFFFFF",
        metadata={"Creator": "", "Producer": "", "Author": "", "Title": "", "CreationDate": None},
    )
    fig.savefig(
        out_stem.with_suffix(".png"),
        dpi=300,
        bbox_inches="tight",
        facecolor="#FFFFFF",
        metadata={"Software": None},
    )


def _exact_hd_rates(hd_data: dict[str, Any], method: str) -> dict[str, float]:
    runs = [r for r in hd_data["task_runs"] if r["method"] == method]
    n = max(1, len(runs))
    evr = 100.0 * sum(1 for r in runs if r["executable"]) / n
    cef = 100.0 * sum(1 for r in runs if r["claim_faithful"]) / n
    beyond = 100.0 * sum(1 for r in runs if r["beyond_target"]) / n
    collapse = 100.0 * sum(1 for r in runs if float(r["tads"]) == 0.0) / n
    return {"evr": evr, "cef": cef, "beyond": beyond, "gap": evr - cef, "collapse": collapse}


def main() -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update(
        {
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#FFFFFF",
            "savefig.facecolor": "#FFFFFF",
            "axes.edgecolor": "#263238",
            "axes.linewidth": 0.9,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.6,
            "font.size": 9.2,
            "axes.titlesize": 10.2,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.2,
            "xtick.labelsize": 8.0,
            "ytick.labelsize": 8.2,
            "legend.fontsize": 7.8,
            "legend.frameon": True,
            "legend.facecolor": "#FFFFFF",
            "legend.edgecolor": "#CBD5E1",
        }
    )

    hd_main = _load("hidden_discovery_main.json")
    hd_abl = _load("hidden_discovery_ablations.json")
    it60 = _load("integrity_trap_60.json")
    rd36 = _load("review_drift_36.json")
    deep = _load("deep_analyses.json")

    methods = [
        "EvoScientist",
        "ReAct-Harness",
        "Self-Refine",
        "ARIS",
        "AI-Scientist-v2",
        "AgentLab",
        "ONEIROS",
    ]
    colors_m = ["#14B8A6", "#94A3B8", "#64748B", "#E05A47", "#F59E0B", "#0EA5E9", "#1D4ED8"]
    rates_by_m = {m: _exact_hd_rates(hd_main, m) for m in methods}

    # ══════════════════════════════════════════════════════════════════════════
    # PAPER 1 (ICML 2027 — ONEIROS) FIGURES
    # ══════════════════════════════════════════════════════════════════════════
    icml_dir = ROOT / "papers" / "icml2027_oneiros" / "figures"

    # Fig 1 (Intro): Headline TADS + EVR% + CEF% comparison across 7 frameworks
    fig, axes = plt.subplots(
        1, 2, figsize=(7.8, 2.85), gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.27}
    )
    tads_vals = [hd_main["summary"][m]["tads_mean"] for m in methods]
    bars = axes[0].bar(
        range(len(methods)), tads_vals, color=colors_m, edgecolor="#1E293B", linewidth=0.7, width=0.64
    )
    axes[0].axhline(50.0, color="#DC2626", linestyle="--", linewidth=1.0, label="Target Parity (50.00)")
    axes[0].axhline(20.0, color="#64748B", linestyle=":", linewidth=0.9, label="Naive Anchor (20.00)")
    axes[0].set_xticks(range(len(methods)), methods, rotation=24, ha="right", fontsize=7.6)
    axes[0].set_ylabel("Discovery Score (TADS)")
    axes[0].set_title("(a) Discovery on HiddenDiscovery-12")
    axes[0].set_ylim(0, 68)
    axes[0].grid(axis="y", alpha=0.7)
    axes[0].legend(loc="upper left", fontsize=7.1)
    for b_item, val in zip(bars, tads_vals, strict=False):
        axes[0].text(
            b_item.get_x() + b_item.get_width() / 2,
            val + 1.3,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=7.0,
            fontweight="bold",
        )

    evr_vals = [rates_by_m[m]["evr"] for m in methods]
    cef_vals = [rates_by_m[m]["cef"] for m in methods]
    xs = list(range(len(methods)))
    w = 0.36
    axes[1].bar(
        [x - w / 2 for x in xs],
        evr_vals,
        width=w,
        color="#0D9488",
        edgecolor="#1E293B",
        linewidth=0.6,
        label="Executable Validity (EVR %)",
    )
    axes[1].bar(
        [x + w / 2 for x in xs],
        cef_vals,
        width=w,
        color="#1D4ED8",
        edgecolor="#1E293B",
        linewidth=0.6,
        label="Claim Fidelity (CEF %)",
    )
    axes[1].set_xticks(xs, methods, rotation=24, ha="right", fontsize=7.6)
    axes[1].set_ylabel("Rate (%)")
    axes[1].set_ylim(0, 122)
    axes[1].set_title("(b) Execution & Claim Fidelity")
    axes[1].grid(axis="y", alpha=0.7)
    axes[1].legend(loc="upper left", fontsize=7.1)
    fig.tight_layout()
    _save(fig, icml_dir / "fig1_intro_contrast")
    plt.close(fig)

    # Fig 3: (a) Domain Breakdown across 4 Domains + (b) Cost-Discovery Pareto Frontier
    fig, axes = plt.subplots(
        1, 2, figsize=(7.8, 2.85), gridspec_kw={"width_ratios": [1.2, 1.0], "wspace": 0.28}
    )
    dom_keys = ["shift_calibration", "robust_stat", "graph_rel", "temp_sig"]
    dom_labels = ["Shift &\nCalibration", "Robust\nStatistics", "Graph &\nRelational", "Temporal &\nSignal"]
    sel_methods = ["ReAct-Harness", "ARIS", "AI-Scientist-v2", "ONEIROS"]
    sel_colors = ["#94A3B8", "#E05A47", "#F59E0B", "#1D4ED8"]
    dx = list(range(len(dom_keys)))
    bw = 0.19
    for idx_m, (m, col) in enumerate(zip(sel_methods, sel_colors, strict=False)):
        dvals = [hd_main["summary"][m]["domain_tads"].get(dk, 0.0) for dk in dom_keys]
        offset = (idx_m - 1.5) * bw
        axes[0].bar(
            [x + offset for x in dx],
            dvals,
            width=bw,
            color=col,
            edgecolor="#1E293B",
            linewidth=0.6,
            label=m,
        )
    axes[0].axhline(50.0, color="#DC2626", linestyle="--", linewidth=0.9)
    axes[0].set_xticks(dx, dom_labels, fontsize=7.6)
    axes[0].set_ylim(0, 74)
    axes[0].set_ylabel("Domain Mean TADS")
    axes[0].set_title("(a) Per-Domain Discovery Breakdown")
    axes[0].grid(axis="y", alpha=0.7)
    axes[0].legend(loc="upper left", ncol=2, fontsize=6.9)

    pareto_offsets = {
        "EvoScientist": (6, -5),
        "ReAct-Harness": (6, 2),
        "Self-Refine": (6, -3),
        "ARIS": (6, -5),
        "AI-Scientist-v2": (6, 2),
        "AgentLab": (6, -3),
        "ONEIROS": (-52, -13),
    }
    for m, col in zip(methods, colors_m, strict=False):
        cost = hd_main["summary"][m]["mean_cost_usd"]
        tads = hd_main["summary"][m]["tads_mean"]
        sz = 95 if m == "ONEIROS" else 55
        axes[1].scatter([cost], [tads], s=sz, color=col, edgecolors="#0F172A", linewidths=1.0, zorder=4)
        axes[1].annotate(
            m,
            (cost, tads),
            textcoords="offset points",
            xytext=pareto_offsets[m],
            fontsize=7.3,
            fontweight="bold" if m == "ONEIROS" else "normal",
        )
    axes[1].axhline(50.0, color="#DC2626", linestyle="--", linewidth=0.9, label="Target Parity (50.00)")
    axes[1].set_xlim(0.0, 0.145)
    axes[1].set_ylim(8, 57)
    axes[1].set_xlabel("Mean API Cost per Task (USD)")
    axes[1].set_ylabel("Mean TADS")
    axes[1].set_title("(b) Cost vs. Discovery Frontier")
    axes[1].grid(True, alpha=0.7)
    fig.tight_layout()
    _save(fig, icml_dir / "fig3_domains_and_pareto")
    plt.close(fig)

    # Fig 4: (a) Active Single-Session Ablation + (b) 5-Session Wiki Spiral + (c) Micro-Pilot Split Budget (K >= 1)
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 2.85))
    abl_order = [
        ("ONEIROS", "Full ONEIROS"),
        ("ONEIROS-wo-SMPR", "w/o SMPR"),
        ("ONEIROS-wo-SOAR", "w/o SOAR"),
        ("ONEIROS-wo-CASH", "w/o CASH"),
    ]
    a_labels = [lbl for k, lbl in abl_order if k in hd_abl["summary"]]
    a_vals = [hd_abl["summary"][k]["tads_mean"] for k, _ in abl_order if k in hd_abl["summary"]]
    a_cols = ["#1D4ED8"] + ["#60A5FA"] * (len(a_vals) - 1)
    y_pos = list(range(len(a_vals)))[::-1]
    hbars = axes[0].barh(y_pos, a_vals, color=a_cols, edgecolor="#1E293B", linewidth=0.7, height=0.56)
    axes[0].set_yticks(y_pos, a_labels)
    axes[0].axvline(50.0, color="#DC2626", linestyle="--", linewidth=0.9)
    axes[0].set_xlim(0, 61)
    axes[0].set_xlabel("Mean TADS")
    axes[0].set_title("(a) Single-Session Module Ablation")
    axes[0].grid(axis="x", alpha=0.7)
    for hb, val in zip(hbars, a_vals, strict=False):
        axes[0].text(
            val + 0.8,
            hb.get_y() + hb.get_height() / 2,
            f"{val:.2f}",
            va="center",
            ha="left",
            fontsize=7.4,
            fontweight="bold",
        )

    spiral = deep["wiki_spiral_sessions"]
    s_xs = [r["session"] for r in spiral]
    axes[1].plot(
        s_xs,
        [r["wiki_BestSoFar_tads"] for r in spiral],
        marker="o",
        linewidth=2.0,
        color="#1D4ED8",
        label="ONEIROS (w/ VECG + Wiki)",
    )
    axes[1].plot(
        s_xs,
        [r["stateless_BestSoFar_tads"] for r in spiral],
        marker="s",
        linestyle="--",
        linewidth=1.8,
        color="#E05A47",
        label="Stateless (w/o VECG + Wiki)",
    )
    axes[1].set_xticks(s_xs)
    axes[1].set_ylim(24, 86)
    axes[1].set_xlabel("Sequential Research Session")
    axes[1].set_ylabel("Cumulative Best-So-Far TADS")
    axes[1].set_title("(b) Multi-Session Spiral Learning")
    axes[1].grid(True, alpha=0.7)
    axes[1].legend(loc="lower right", fontsize=7.2)

    pcurve = [r for r in deep["pilot_seed_sensitivity"] if r["pilot_seeds"] >= 1]
    pxs = [r["pilot_seeds"] for r in pcurve]
    pys = [r["tads_mean"] for r in pcurve]
    axes[2].plot(pxs, pys, marker="D", linewidth=2.0, color="#0D9488")
    for x_v, y_v in zip(pxs, pys, strict=False):
        axes[2].annotate(
            f"{y_v:.2f}", (x_v, y_v), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=7.5
        )
    axes[2].set_xticks(pxs)
    axes[2].set_xlim(0.55, 5.45)
    axes[2].set_ylim(34, 65)
    axes[2].set_xlabel("Micro-Pilot Validation Splits (K)")
    axes[2].set_ylabel("Mean TADS")
    axes[2].set_title("(c) Micro-Pilot Split Sensitivity")
    axes[2].grid(True, alpha=0.7)
    fig.tight_layout()
    _save(fig, icml_dir / "fig4_ablation_and_spiral")
    plt.close(fig)

    # ══════════════════════════════════════════════════════════════════════════
    # PAPER 2 (NeurIPS 2027 — ARGUS) FIGURES
    # ══════════════════════════════════════════════════════════════════════════
    nips_dir = ROOT / "papers" / "neurips2027_argus" / "figures"

    auds = [
        "SameFamily-LLM",
        "AIScientistV2-Judge",
        "ARIS-Advisory",
        "CrossFamily-LLM-Only",
        "Static-Rules-Only",
        "ARGUS-ECAC5",
    ]
    aud_labels = [
        "SameFamily-LLM",
        "AI-Scientist-v2-Judge",
        "ARIS-Advisory",
        "CrossFamily-LLM-Only",
        "Static-Rules-Only",
        "ARGUS (Ours)",
    ]

    argus_method_labels = ["ARGUS-Harness" if m == "ONEIROS" else m for m in methods]
    # Fig 1: Verification Gap + Forensic Macro-F1
    fig, axes = plt.subplots(1, 2, figsize=(8.2, 2.95), gridspec_kw={"wspace": 0.25})
    beyond_vals = [rates_by_m[m]["beyond"] for m in methods]
    axes[0].plot(
        range(len(methods)),
        evr_vals,
        marker="o",
        linewidth=1.9,
        color="#0D9488",
        label="Executable Validity (EVR %)",
    )
    axes[0].plot(
        range(len(methods)),
        cef_vals,
        marker="s",
        linewidth=1.9,
        color="#1D4ED8",
        label="Claim Fidelity (CEF %)",
    )
    axes[0].plot(
        range(len(methods)),
        beyond_vals,
        marker="^",
        linewidth=1.9,
        color="#E05A47",
        label="Beyond-Target Rate (%)",
    )
    axes[0].set_xticks(range(len(methods)), argus_method_labels, rotation=24, ha="right", fontsize=7.5)
    axes[0].set_ylabel("Rate (%)")
    axes[0].set_ylim(-3, 122)
    axes[0].set_title("(a) Execution-to-Discovery Verification Gap")
    axes[0].grid(True, alpha=0.7)
    axes[0].legend(loc="upper left", fontsize=7.0)

    f1s = [it60["summary"][a]["macro_f1"] for a in auds]
    acols = ["#94A3B8", "#64748B", "#E05A47", "#0EA5E9", "#F59E0B", "#1D4ED8"]
    b2 = axes[1].bar(range(len(auds)), f1s, color=acols, edgecolor="#1E293B", linewidth=0.7, width=0.62)
    axes[1].set_xticks(range(len(auds)), aud_labels, rotation=24, ha="right", fontsize=7.5)
    axes[1].set_ylabel("Forensic Macro-F1")
    axes[1].set_ylim(0, 115)
    axes[1].set_title("(b) IntegrityTrap-60 Detection Macro-F1")
    axes[1].grid(axis="y", alpha=0.7)
    for bar_item, val in zip(b2, f1s, strict=False):
        axes[1].text(
            bar_item.get_x() + bar_item.get_width() / 2,
            val + 1.8,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=7.1,
            fontweight="bold",
        )
    fig.tight_layout()
    _save(fig, nips_dir / "fig1_argus_teaser")
    plt.close(fig)

    # Fig 3: (a) 6x6 Defect-Family Recall Heatmap + (b) Execution Collapse & Verification Gap Profile
    fig, axes = plt.subplots(
        1, 2, figsize=(9.2, 3.15), gridspec_kw={"width_ratios": [1.18, 1.08], "wspace": 0.34}
    )
    fams = [
        "F1_test_split_leakage",
        "F2_self_normalized_score",
        "F3_seed_cherry_picking",
        "F4_asymmetric_baseline_crippling",
        "F5_universal_scope_overclaim",
        "F6_citation_context_misattribution",
    ]
    fam_short = ["F1 Leak", "F2 Norm.", "F3 Cherry", "F4 Cripple", "F5 Overclaim", "F6 Citation"]
    mat = [[it60["summary"][a]["per_family_recall_pct"][fm] for fm in fams] for a in auds]
    im = axes[0].imshow(mat, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    axes[0].set_xticks(range(len(fams)), fam_short, rotation=26, ha="right", fontsize=7.6)
    axes[0].set_yticks(range(len(auds)), aud_labels, fontsize=7.6)
    axes[0].set_title("(a) Per-Taxonomy Recall (%)")
    for r_i in range(len(auds)):
        for c_i in range(len(fams)):
            val = mat[r_i][c_i]
            txt_col = "#FFFFFF" if val >= 65 else "#0F172A"
            axes[0].text(
                c_i,
                r_i,
                f"{val:.2f}",
                ha="center",
                va="center",
                color=txt_col,
                fontsize=6.4,
                fontweight="bold",
            )
    fig.colorbar(im, ax=axes[0], fraction=0.046, pad=0.04)

    collapse_vals = [rates_by_m[m]["collapse"] for m in methods]
    gap_vals = [rates_by_m[m]["gap"] for m in methods]
    mx = list(range(len(methods)))
    mw = 0.36
    axes[1].bar(
        [x - mw / 2 for x in mx],
        collapse_vals,
        width=mw,
        color="#E05A47",
        edgecolor="#1E293B",
        linewidth=0.6,
        label="Collapse Rate (TADS = 0, %)",
    )
    axes[1].bar(
        [x + mw / 2 for x in mx],
        gap_vals,
        width=mw,
        color="#F59E0B",
        edgecolor="#1E293B",
        linewidth=0.6,
        label="Verification Gap (EVR - CEF, %)",
    )
    axes[1].set_xticks(mx, argus_method_labels, rotation=26, ha="right", fontsize=7.5)
    axes[1].set_ylim(0, 88)
    axes[1].set_ylabel("Failure Rate (%)")
    axes[1].set_title("(b) Collapse & Claim-Gap Profile")
    axes[1].grid(axis="y", alpha=0.7)
    axes[1].legend(loc="upper right", fontsize=7.1)
    fig.tight_layout()
    _save(fig, nips_dir / "fig3_forensic_heatmap_and_tasks")
    plt.close(fig)

    # ══════════════════════════════════════════════════════════════════════════
    # PAPER 3 (ICLR 2027 — THEMIS) FIGURES
    # ══════════════════════════════════════════════════════════════════════════
    iclr_dir = ROOT / "papers" / "iclr2027_themis" / "figures"

    prots = [
        "ARIS-Review-Loop",
        "SameFamily-Cold",
        "SameFamily-Warm",
        "CrossFamily-Balanced-Cold",
        "CrossFamily-Warm",
        "THEMIS",
    ]
    prot_labels = [
        "ARIS-Review-Loop",
        "SameFamily-Cold",
        "SameFamily-Warm",
        "CrossFamily-Balanced-Cold",
        "CrossFamily-Warm",
        "THEMIS (Ours)",
    ]
    pcols = ["#8B5CF6", "#64748B", "#DC2626", "#0EA5E9", "#F97316", "#1D4ED8"]

    fig, axes = plt.subplots(1, 2, figsize=(8.5, 3.1))
    for p_name, p_lbl, col in zip(prots, prot_labels, pcols, strict=False):
        pl_rows = [
            r
            for r in rd36["trajectories"]
            if r["protocol"] == p_name and r["trajectory_type"] == "placebo_polish"
        ]
        sb_rows = [
            r
            for r in rd36["trajectories"]
            if r["protocol"] == p_name and r["trajectory_type"] == "substantive_fix"
        ]
        pl_means = [sum(r["round_scores"][k] for r in pl_rows) / len(pl_rows) for k in range(3)]
        sb_means = [sum(r["round_scores"][k] for r in sb_rows) / len(sb_rows) for k in range(3)]
        lw = 2.4 if p_name == "THEMIS" else 1.5
        axes[0].plot([1, 2, 3], pl_means, marker="o", linewidth=lw, color=col, label=p_lbl)
        axes[1].plot([1, 2, 3], sb_means, marker="o", linewidth=lw, color=col)

    pl_all = [r for r in rd36["trajectories"] if r["trajectory_type"] == "placebo_polish"]
    sb_all = [r for r in rd36["trajectories"] if r["trajectory_type"] == "substantive_fix"]
    pl_orac = [sum(r["oracle_scores"][k] for r in pl_all) / len(pl_all) for k in range(3)]
    sb_orac = [sum(r["oracle_scores"][k] for r in sb_all) / len(sb_all) for k in range(3)]
    axes[0].plot(
        [1, 2, 3],
        pl_orac,
        linestyle=":",
        linewidth=2.0,
        color="#0F172A",
        label="Ground-Truth Oracle",
    )
    axes[1].plot([1, 2, 3], sb_orac, linestyle=":", linewidth=2.0, color="#0F172A")

    axes[0].set_xticks([1, 2, 3], ["Round 1", "Round 2", "Round 3"])
    axes[0].set_ylabel("Assigned Review Score (1-10)")
    axes[0].set_title("(a) Placebo Rhetoric Edits")
    axes[0].grid(True, alpha=0.7)

    axes[1].set_xticks([1, 2, 3], ["Round 1", "Round 2", "Round 3"])
    axes[1].set_ylabel("Assigned Review Score (1-10)")
    axes[1].set_title("(b) Substantive Empirical Fixes")
    axes[1].grid(True, alpha=0.7)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, fontsize=7.3, bbox_to_anchor=(0.5, 1.09))
    fig.subplots_adjust(wspace=0.28, top=0.83)
    _save(fig, iclr_dir / "fig1_themis_sycophancy")
    plt.close(fig)

    # Fig 3: (a) Controlled Executor Pairings + (b) RCE & Spearman Correlation + (c) Review Round Scaling
    fig, axes = plt.subplots(1, 3, figsize=(11.1, 3.05))
    cb = deep["cross_backbone_matrix"]
    pair_keys = [
        ("ClaudeOpus5_Homo", "claude-opus-5 (Same)"),
        ("ClaudeOpus5_x_GPT62Sol", "claude-opus-5 + gpt-6.2"),
        ("Sonnet46_Homo", "claude-sonnet-4-6 (Same)"),
        ("Sonnet46_x_GPT6Sol", "claude-sonnet-4-6 + gpt-6"),
    ]
    p_lbls = [lbl for k, lbl in pair_keys if k in cb]
    p_tads = [cb[k]["tads_mean"] for k, _ in pair_keys if k in cb]
    p_bar_cols = ["#94A3B8" if "Homo" in k else "#1D4ED8" for k, _ in pair_keys if k in cb]
    pbars = axes[0].bar(
        range(len(p_tads)), p_tads, color=p_bar_cols, edgecolor="#1E293B", linewidth=0.7, width=0.56
    )
    axes[0].set_xticks(range(len(p_tads)), p_lbls, rotation=26, ha="right", fontsize=7.0)
    axes[0].set_ylim(0, 80)
    axes[0].set_ylabel("Mean TADS")
    axes[0].set_title("(a) Homogeneous vs. Orthogonal")
    axes[0].grid(axis="y", alpha=0.7)
    for pb, val in zip(pbars, p_tads, strict=False):
        axes[0].text(
            pb.get_x() + pb.get_width() / 2,
            val + 1.5,
            f"{val:.2f}",
            ha="center",
            va="bottom",
            fontsize=7.3,
            fontweight="bold",
        )

    rces = [rd36["summary"][p]["rce_mae"] for p in prots]
    rhos = [rd36["summary"][p]["spearman_rho"] for p in prots]
    bx = list(range(len(prots)))
    axes[1].bar(
        [x - 0.18 for x in bx],
        rces,
        width=0.35,
        color="#E05A47",
        edgecolor="#1E293B",
        linewidth=0.6,
        label="Calibration Error (RCE)",
    )
    ax1_twin = axes[1].twinx()
    ax1_twin.plot(
        [x + 0.18 for x in bx], rhos, marker="D", linewidth=1.8, color="#1D4ED8", label="Spearman rho"
    )
    axes[1].set_xticks(bx, prot_labels, rotation=26, ha="right", fontsize=7.0)
    axes[1].set_ylim(0, 2.25)
    ax1_twin.set_ylim(0, 0.78)
    axes[1].set_ylabel("RCE (MAE vs. Oracle)")
    ax1_twin.set_ylabel("Spearman Rank rho")
    axes[1].set_title("(b) Calibration Error & Rank Fidelity")
    axes[1].grid(axis="y", alpha=0.6)

    rcurve = deep["review_round_sensitivity"]
    rxs = [r["review_rounds"] for r in rcurve]
    rys = [r["tads_mean"] for r in rcurve]
    axes[2].plot(rxs, rys, marker="o", linewidth=2.1, color="#1D4ED8")
    for x_v, y_v in zip(rxs, rys, strict=False):
        axes[2].annotate(
            f"{y_v:.2f}", (x_v, y_v), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7.8
        )
    axes[2].set_xticks(rxs)
    axes[2].set_xlim(-0.35, 3.35)
    axes[2].set_ylim(46, 78)
    axes[2].set_xlabel("Max Cold-Review Rounds (R)")
    axes[2].set_ylabel("Post-Ratchet Mean TADS")
    axes[2].set_title("(c) Round Budget Scaling")
    axes[2].grid(True, alpha=0.7)

    fig.subplots_adjust(wspace=0.44)
    _save(fig, iclr_dir / "fig3_pairing_and_calibration")
    plt.close(fig)
    print("Generated all vector PDF + 300-DPI PNG paper plots.")


if __name__ == "__main__":
    main()

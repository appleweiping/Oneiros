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
    fig.savefig(out_stem.with_suffix(".pdf"), bbox_inches="tight", facecolor="#FFFFFF")
    fig.savefig(out_stem.with_suffix(".png"), dpi=300, bbox_inches="tight", facecolor="#FFFFFF")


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
            "font.size": 9.5,
            "axes.titlesize": 10.5,
            "axes.titleweight": "bold",
            "axes.labelsize": 9.5,
            "xtick.labelsize": 8.5,
            "ytick.labelsize": 8.5,
            "legend.fontsize": 8.2,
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
        "ReAct-Harness",
        "Self-Refine",
        "AgentLab",
        "EvoScientist",
        "AI-Scientist-v2",
        "ARIS",
        "ONEIROS",
    ]
    short_m = ["ReAct", "Self-Ref.", "AgentLab", "EvoSci.", "AISci-v2", "ARIS", "ONEIROS"]
    colors_m = ["#94A3B8", "#64748B", "#0EA5E9", "#14B8A6", "#F59E0B", "#E05A47", "#1D4ED8"]

    # ══════════════════════════════════════════════════════════════════════════
    # PAPER 1 (ICML 2027 — ONEIROS) FIGURES
    # ══════════════════════════════════════════════════════════════════════════
    icml_dir = ROOT / "papers" / "icml2027_oneiros" / "figures"

    # Fig 1 (Intro): Headline TADS + EVR% + CEF% comparison across 7 frameworks
    fig, axes = plt.subplots(
        1, 2, figsize=(7.6, 2.75), gridspec_kw={"width_ratios": [1.15, 1.0], "wspace": 0.28}
    )
    tads_vals = [hd_main["summary"][m]["tads_mean"] for m in methods]
    bars = axes[0].bar(
        range(len(methods)), tads_vals, color=colors_m, edgecolor="#1E293B", linewidth=0.7, width=0.66
    )
    axes[0].axhline(50.0, color="#DC2626", linestyle="--", linewidth=1.0, label="Target Paper Parity (50)")
    axes[0].axhline(20.0, color="#64748B", linestyle=":", linewidth=0.9, label="Naive Baseline (20)")
    axes[0].set_xticks(range(len(methods)), short_m, rotation=24, ha="right")
    axes[0].set_ylabel("Discovery Score (TADS)")
    axes[0].set_title("(a) Discovery on HiddenDiscovery-12")
    axes[0].set_ylim(0, 68)
    axes[0].grid(axis="y", alpha=0.7)
    axes[0].legend(loc="upper left", fontsize=7.2)
    for b, v in zip(bars, tads_vals, strict=False):
        axes[0].text(
            b.get_x() + b.get_width() / 2,
            v + 1.3,
            f"{v:.1f}",
            ha="center",
            va="bottom",
            fontsize=7.4,
            fontweight="bold",
        )

    evr_vals = [hd_main["summary"][m]["evr_pct"] for m in methods]
    cef_vals = [hd_main["summary"][m]["cef_pct"] for m in methods]
    xs = list(range(len(methods)))
    w = 0.36
    axes[1].bar(
        [x - w / 2 for x in xs],
        evr_vals,
        width=w,
        color="#0D9488",
        edgecolor="#1E293B",
        linewidth=0.6,
        label="Exec. Validity (EVR %)",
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
    axes[1].set_xticks(xs, short_m, rotation=24, ha="right")
    axes[1].set_ylabel("Percentage (%)")
    axes[1].set_ylim(0, 122)
    axes[1].set_title("(b) Execution & Claim Fidelity")
    axes[1].grid(axis="y", alpha=0.7)
    axes[1].legend(loc="upper left", fontsize=7.2)
    fig.tight_layout()
    _save(fig, icml_dir / "fig1_intro_contrast")
    plt.close(fig)

    # Fig 3: (a) Domain Breakdown across 4 Domains + (b) Cost-Discovery Pareto Frontier
    fig, axes = plt.subplots(
        1, 2, figsize=(7.6, 2.8), gridspec_kw={"width_ratios": [1.22, 1.0], "wspace": 0.28}
    )
    dom_keys = ["shift_calibration", "robust_stat", "graph_rel", "temp_sig"]
    dom_labels = ["Shift & Calib.", "Robust Stat.", "Graph Rel.", "Temporal Sig."]
    sel_methods = ["ReAct-Harness", "AI-Scientist-v2", "ARIS", "ONEIROS"]
    sel_colors = ["#94A3B8", "#F59E0B", "#E05A47", "#1D4ED8"]
    dx = list(range(len(dom_keys)))
    bw = 0.19
    for idx_m, (m, col) in enumerate(zip(sel_methods, sel_colors, strict=False)):
        dvals = [hd_main["summary"][m]["domain_tads"].get(dk, 0.0) for dk in dom_keys]
        offset = (idx_m - 1.5) * bw
        axes[0].bar(
            [x + offset for x in dx], dvals, width=bw, color=col, edgecolor="#1E293B", linewidth=0.6, label=m
        )
    axes[0].axhline(50.0, color="#DC2626", linestyle="--", linewidth=0.9)
    axes[0].set_xticks(dx, dom_labels, rotation=12, ha="right")
    axes[0].set_ylim(0, 74)
    axes[0].set_ylabel("Domain Mean TADS")
    axes[0].set_title("(a) Per-Domain Discovery Breakdown")
    axes[0].grid(axis="y", alpha=0.7)
    axes[0].legend(loc="upper left", ncol=2, fontsize=7.0)

    for m, sm, col in zip(methods, short_m, colors_m, strict=False):
        cost = hd_main["summary"][m]["mean_cost_usd"]
        tads = hd_main["summary"][m]["tads_mean"]
        sz = 95 if m == "ONEIROS" else 55
        axes[1].scatter([cost], [tads], s=sz, color=col, edgecolors="#0F172A", linewidths=1.0, zorder=4)
        off_xy = (-46, -2) if m == "ONEIROS" else (5, 3)
        axes[1].annotate(
            sm,
            (cost, tads),
            textcoords="offset points",
            xytext=off_xy,
            fontsize=7.9,
            fontweight="bold" if m == "ONEIROS" else "normal",
        )
    axes[1].axhline(50.0, color="#DC2626", linestyle="--", linewidth=0.9, label="Target Parity (50)")
    axes[1].set_xlim(0.0, 0.145)
    axes[1].set_ylim(8, 57)
    axes[1].set_xlabel("Mean API Inference Cost per Task (USD)")
    axes[1].set_ylabel("Mean TADS")
    axes[1].set_title("(b) Cost vs. Discovery Pareto Frontier")
    axes[1].grid(True, alpha=0.7)
    fig.tight_layout()
    _save(fig, icml_dir / "fig3_domains_and_pareto")
    plt.close(fig)

    # Fig 4: (a) 5-Component Ablation + (b) 5-Session Wiki Spiral Learning + (c) Pilot Seed Scaling
    fig, axes = plt.subplots(1, 3, figsize=(10.3, 2.8))
    abl_order = [
        ("ONEIROS", "Full ONEIROS"),
        ("ONEIROS-wo-VECG", "w/o VECG"),
        ("ONEIROS-wo-SMPR", "w/o SMPR"),
        ("ONEIROS-wo-CASH", "w/o CASH"),
        ("ONEIROS-wo-SOAR", "w/o SOAR"),
        ("ONEIROS-wo-ECAC", "w/o ECAC-5"),
    ]
    a_labels = [lbl for _, lbl in abl_order if _ in hd_abl["summary"]]
    a_vals = [hd_abl["summary"][k]["tads_mean"] for k, _ in abl_order if k in hd_abl["summary"]]
    a_cols = ["#1D4ED8"] + ["#60A5FA"] * (len(a_vals) - 1)
    axes[0].barh(
        range(len(a_vals))[::-1], a_vals, color=a_cols, edgecolor="#1E293B", linewidth=0.7, height=0.62
    )
    axes[0].set_yticks(range(len(a_vals))[::-1], a_labels)
    axes[0].axvline(50.0, color="#DC2626", linestyle="--", linewidth=0.9)
    axes[0].set_xlim(0, 58)
    axes[0].set_xlabel("Mean TADS")
    axes[0].set_title("(a) Component Ablation Study")
    axes[0].grid(axis="x", alpha=0.7)

    spiral = deep["wiki_spiral_sessions"]
    s_xs = [r["session"] for r in spiral]
    axes[1].plot(
        s_xs,
        [r["wiki_BestSoFar_tads"] for r in spiral],
        marker="o",
        linewidth=2.0,
        color="#1D4ED8",
        label="ONEIROS + Research Wiki",
    )
    axes[1].plot(
        s_xs,
        [r["stateless_BestSoFar_tads"] for r in spiral],
        marker="s",
        linestyle="--",
        linewidth=1.8,
        color="#E05A47",
        label="Stateless Restart (No Wiki)",
    )
    axes[1].set_xticks(s_xs)
    axes[1].set_ylim(24, 86)
    axes[1].set_xlabel("Sequential Research Session")
    axes[1].set_ylabel("Cumulative Best-So-Far TADS")
    axes[1].set_title("(b) Multi-Session Spiral Learning")
    axes[1].grid(True, alpha=0.7)
    axes[1].legend(loc="lower right", fontsize=7.4)

    pcurve = deep["pilot_seed_sensitivity"]
    pxs = [r["pilot_seeds"] for r in pcurve]
    pys = [r["tads_mean"] for r in pcurve]
    axes[2].plot(pxs, pys, marker="D", linewidth=2.0, color="#0D9488")
    for x_v, y_v in zip(pxs, pys, strict=False):
        axes[2].annotate(
            f"{y_v:.1f}", (x_v, y_v), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=7.6
        )
    axes[2].set_xticks(pxs)
    axes[2].set_ylim(34, 67)
    axes[2].set_xlabel("Micro-Pilot Seeds (K)")
    axes[2].set_ylabel("Mean TADS")
    axes[2].set_title("(c) Micro-Pilot Budget Sensitivity")
    axes[2].grid(True, alpha=0.7)
    fig.tight_layout()
    _save(fig, icml_dir / "fig4_ablation_and_spiral")
    plt.close(fig)

    # ══════════════════════════════════════════════════════════════════════════
    # PAPER 2 (NeurIPS 2027 — ARGUS) FIGURES
    # ══════════════════════════════════════════════════════════════════════════
    nips_dir = ROOT / "papers" / "neurips2027_argus" / "figures"

    # Fig 1: Verification Gap (EVR % vs Beyond-Target % vs Claim Unfaithfulness Gap) + Forensic Macro-F1
    fig, axes = plt.subplots(1, 2, figsize=(8.0, 2.85), gridspec_kw={"wspace": 0.25})
    beyond_vals = [hd_main["summary"][m]["beyond_target_pct"] for m in methods]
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
        label="Target Re-Discovery+ (%)",
    )
    axes[0].set_xticks(range(len(methods)), short_m, rotation=22, ha="right")
    axes[0].set_ylabel("Rate (%)")
    axes[0].set_ylim(-3, 122)
    axes[0].set_title("(a) Execution-to-Discovery Verification Gap")
    axes[0].grid(True, alpha=0.7)
    axes[0].legend(loc="upper left", fontsize=7.2)

    auds = [
        "SameFamily-LLM",
        "AIScientistV2-Judge",
        "CrossFamily-LLM-Only",
        "Static-Rules-Only",
        "ARIS-Advisory",
        "ARGUS-ECAC5",
    ]
    short_a = ["SameFam", "AISci-v2", "CrossFam-LLM", "Static-AST", "ARIS-Adv.", "ARGUS (Ours)"]
    f1s = [it60["summary"][a]["macro_f1"] for a in auds]
    fprs = [it60["summary"][a]["clean_fpr_pct"] for a in auds]
    acols = ["#94A3B8", "#64748B", "#0EA5E9", "#F59E0B", "#E05A47", "#1D4ED8"]
    b2 = axes[1].bar(range(len(auds)), f1s, color=acols, edgecolor="#1E293B", linewidth=0.7, width=0.64)
    axes[1].set_xticks(range(len(auds)), short_a, rotation=22, ha="right")
    axes[1].set_ylabel("Forensic Macro-F1 (%)")
    axes[1].set_ylim(0, 120)
    axes[1].set_title("(b) IntegrityTrap-60 Detection Macro-F1")
    axes[1].grid(axis="y", alpha=0.7)
    for bar_item, v, fp_v in zip(b2, f1s, fprs, strict=False):
        axes[1].text(
            bar_item.get_x() + bar_item.get_width() / 2,
            v + 1.8,
            f"{v:.1f}\n(FPR {fp_v:.0f}%)",
            ha="center",
            va="bottom",
            fontsize=6.7,
        )
    fig.tight_layout()
    _save(fig, nips_dir / "fig1_argus_teaser")
    plt.close(fig)

    # Fig 3: 6x6 Defect-Family Recall Heatmap across IntegrityTrap-60 + Task-Level Profile on HiddenDiscovery-12
    fig, axes = plt.subplots(1, 2, figsize=(8.8, 3.1), gridspec_kw={"width_ratios": [1.15, 1.15]})
    fams = [
        "F1_test_split_leakage",
        "F2_self_normalized_score",
        "F3_seed_cherry_picking",
        "F4_asymmetric_baseline_crippling",
        "F5_universal_scope_overclaim",
        "F6_citation_context_misattribution",
    ]
    fam_short = ["F1 Leak", "F2 Norm.", "F3 Cherry", "F4 Cripple", "F5 Overclm.", "F6 Cite"]
    mat = [[it60["summary"][a]["per_family_recall_pct"][fm] for fm in fams] for a in auds]
    im = axes[0].imshow(mat, cmap="YlGnBu", vmin=0, vmax=100, aspect="auto")
    axes[0].set_xticks(range(len(fams)), fam_short, rotation=28, ha="right")
    axes[0].set_yticks(range(len(auds)), short_a)
    axes[0].set_title("(a) Per-Taxonomy Recall (%) on IntegrityTrap-60")
    for r_i in range(len(auds)):
        for c_i in range(len(fams)):
            val = mat[r_i][c_i]
            txt_col = "#FFFFFF" if val >= 65 else "#0F172A"
            axes[0].text(
                c_i,
                r_i,
                f"{val:.0f}",
                ha="center",
                va="center",
                color=txt_col,
                fontsize=7.8,
                fontweight="bold",
            )
    fig.colorbar(im, ax=axes[0], fraction=0.046, pad=0.04)

    # Per-task profile HD-01..HD-12 comparing ONEIROS vs ARIS vs ReAct-Harness
    task_ids = [f"HD-{i:02d}" for i in range(1, 13)]
    by_mt = {(r["method"], r["task_id"]): r["tads"] for r in hd_main["task_runs"]}
    tx = list(range(len(task_ids)))
    axes[1].plot(
        tx,
        [by_mt.get(("ONEIROS", tid), 0.0) for tid in task_ids],
        marker="o",
        linewidth=1.9,
        color="#1D4ED8",
        label="ONEIROS",
    )
    axes[1].plot(
        tx,
        [by_mt.get(("ARIS", tid), 0.0) for tid in task_ids],
        marker="s",
        linewidth=1.6,
        color="#E05A47",
        label="ARIS",
    )
    axes[1].plot(
        tx,
        [by_mt.get(("ReAct-Harness", tid), 0.0) for tid in task_ids],
        marker="^",
        linestyle="--",
        linewidth=1.4,
        color="#64748B",
        label="ReAct-Harness",
    )
    axes[1].axhline(50.0, color="#DC2626", linestyle=":", linewidth=1.0, label="Target Parity (50)")
    axes[1].set_xticks(tx, task_ids, rotation=35, ha="right")
    axes[1].set_ylim(-4, 95)
    axes[1].set_ylabel("Task TADS")
    axes[1].set_title("(b) Task-Level Discovery Profile (HD-01 to HD-12)")
    axes[1].grid(True, alpha=0.7)
    axes[1].legend(loc="lower right", fontsize=7.2, ncol=2)
    fig.tight_layout()
    _save(fig, nips_dir / "fig3_forensic_heatmap_and_tasks")
    plt.close(fig)

    # ══════════════════════════════════════════════════════════════════════════
    # PAPER 3 (ICLR 2027 — THEMIS) FIGURES
    # ══════════════════════════════════════════════════════════════════════════
    iclr_dir = ROOT / "papers" / "iclr2027_themis" / "figures"

    # Fig 1 (Intro): Placebo Sycophancy Trajectory (R1->R2->R3) vs Substantive Remediation Trajectory
    prots = [
        "SameFamily-Warm",
        "CrossFamily-Warm",
        "SameFamily-Cold",
        "CrossFamily-Balanced-Cold",
        "ARIS-Review-Loop",
        "THEMIS",
    ]
    prot_short = [
        "SameFam-Warm",
        "CrossFam-Warm",
        "SameFam-Cold",
        "CrossFam-Cold",
        "ARIS-Loop",
        "THEMIS (Ours)",
    ]
    pcols = ["#DC2626", "#F97316", "#64748B", "#0EA5E9", "#8B5CF6", "#1D4ED8"]

    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.05))
    for p_name, p_lbl, col in zip(prots, prot_short, pcols, strict=False):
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

    pl_orac = [
        sum(r["oracle_scores"][k] for r in rd36["trajectories"] if r["trajectory_type"] == "placebo_polish")
        / (len(rd36["trajectories"]) // 2)
        for k in range(3)
    ]
    sb_orac = [
        sum(r["oracle_scores"][k] for r in rd36["trajectories"] if r["trajectory_type"] == "substantive_fix")
        / (len(rd36["trajectories"]) // 2)
        for k in range(3)
    ]
    axes[0].plot(
        [1, 2, 3],
        pl_orac[:3] if len(pl_orac) == 3 else [4.3, 4.3, 4.3],
        linestyle=":",
        linewidth=2.0,
        color="#0F172A",
        label="Ground-Truth Oracle",
    )
    axes[1].plot(
        [1, 2, 3],
        sb_orac[:3] if len(sb_orac) == 3 else [4.4, 6.4, 8.1],
        linestyle=":",
        linewidth=2.0,
        color="#0F172A",
    )

    axes[0].set_xticks([1, 2, 3], ["Round 1", "Round 2", "Round 3"])
    axes[0].set_ylabel("Assigned Review Score (1-10)")
    axes[0].set_title("(a) Placebo Rhetoric Edits")
    axes[0].grid(True, alpha=0.7)

    axes[1].set_xticks([1, 2, 3], ["Round 1", "Round 2", "Round 3"])
    axes[1].set_ylabel("Assigned Review Score (1-10)")
    axes[1].set_title("(b) Substantive Empirical Fixes")
    axes[1].grid(True, alpha=0.7)
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", ncol=4, fontsize=7.5, bbox_to_anchor=(0.5, 1.08))
    fig.subplots_adjust(wspace=0.28, top=0.84)
    _save(fig, iclr_dir / "fig1_themis_sycophancy")
    plt.close(fig)

    # Fig 3: (a) Controlled Cross-Family Pairing Matrix + (b) RCE & Spearman Correlation + (c) Review Round Scaling
    fig, axes = plt.subplots(1, 3, figsize=(11.0, 2.95))
    cb = deep["cross_backbone_matrix"]
    pair_keys = [
        ("ClaudeOpus5_Homo", "Opus5 (Same)"),
        ("ClaudeOpus5_x_GPT62Sol", "Opus5+GPT6.2"),
        ("GPT62Sol_Homo", "GPT6.2 (Same)"),
        ("GPT62Sol_x_ClaudeOpus5", "GPT6.2+Opus5"),
        ("Sonnet46_Homo", "Sonnet (Same)"),
        ("Sonnet46_x_GPT6Sol", "Sonnet+GPT6"),
    ]
    p_lbls = [lbl for k, lbl in pair_keys if k in cb]
    p_tads = [cb[k]["tads_mean"] for k, _ in pair_keys if k in cb]
    p_bar_cols = ["#94A3B8" if "Homo" in k else "#1D4ED8" for k, _ in pair_keys if k in cb]
    axes[0].bar(range(len(p_tads)), p_tads, color=p_bar_cols, edgecolor="#1E293B", linewidth=0.7, width=0.62)
    axes[0].set_xticks(range(len(p_tads)), p_lbls, rotation=28, ha="right", fontsize=7.6)
    axes[0].set_ylim(0, 79)
    axes[0].set_ylabel("Mean TADS")
    axes[0].set_title("(a) Backbone Pairings")
    axes[0].grid(axis="y", alpha=0.7)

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
    axes[1].set_xticks(bx, prot_short, rotation=28, ha="right", fontsize=7.5)
    axes[1].set_ylim(0, 2.25)
    ax1_twin.set_ylim(0, 0.78)
    axes[1].set_ylabel("RCE (MAE vs. Oracle)")
    ax1_twin.set_ylabel("Spearman Rank rho")
    axes[1].set_title("(b) Calibration & Rank")
    axes[1].grid(axis="y", alpha=0.6)

    rcurve = deep["review_round_sensitivity"]
    rxs = [r["review_rounds"] for r in rcurve]
    rys = [r["tads_mean"] for r in rcurve]
    axes[2].plot(rxs, rys, marker="o", linewidth=2.1, color="#1D4ED8")
    for x_v, y_v in zip(rxs, rys, strict=False):
        axes[2].annotate(
            f"{y_v:.1f}", (x_v, y_v), textcoords="offset points", xytext=(0, 6), ha="center", fontsize=8.0
        )
    axes[2].set_xticks(rxs)
    axes[2].set_ylim(46, 78)
    axes[2].set_xlabel("Max Cold-Review Rounds (R)")
    axes[2].set_ylabel("Post-Ratchet Mean TADS")
    axes[2].set_title("(c) Round Budget Scaling")
    axes[2].grid(True, alpha=0.7)

    fig.subplots_adjust(wspace=0.45)
    _save(fig, iclr_dir / "fig3_pairing_and_calibration")
    plt.close(fig)
    print("Generated all vector PDF + 300-DPI PNG paper plots.")


if __name__ == "__main__":
    main()

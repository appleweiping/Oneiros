"""Native 1344x756 vector SVG builders for Plate 15b (NeurIPS ARGUS) and Plate 15c (ICLR THEMIS)."""

from __future__ import annotations

from svg_primitives import (
    INK,
    MUTED_BORDER,
    arrow_h,
    arrow_line,
    cel_card,
    curved_arrow,
    dashed_box,
    outer_dashed_frame,
    pill,
    solid_box,
    stage_card,
    svg_ast_tree,
    svg_brain_chip,
    svg_brain_hexagon,
    svg_brick_wall,
    svg_chat_bubbles,
    svg_cylinder,
    svg_document,
    svg_evidence_matrix,
    svg_folded_doc,
    svg_iso_brick_wall,
    svg_iso_polyhedron,
    svg_magnifying_glass,
    svg_nautical_anchor,
    svg_open_padlock_doc,
    svg_paper_thumb_15c,
    svg_radar_triangle,
    svg_snowflake,
    svg_staircase_plot,
    svg_target_bullseye,
    svg_venn_overlap,
)


def _svg_hash_chain_15b(x: float, y: float) -> str:
    """3 chained slate-teal hash blocks H1 =o=o= H2 =o=o= H3."""
    bw, bh, gap = 38.0, 34.0, 39.0
    s = "<g>"
    for i in range(3):
        bx = x + i * (bw + gap)
        s += (
            f'<clipPath id="hc15b-{i}"><rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="4.5"/></clipPath>'
            f'<g clip-path="url(#hc15b-{i})">'
            f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" fill="#b7d1d3"/>'
            f'<rect x="{bx}" y="{y}" width="{bw}" height="5.5" fill="#cfe3e5"/>'
            "</g>"
            f'<line x1="{bx}" y1="{y + 5.5}" x2="{bx + bw}" y2="{y + 5.5}" stroke="{INK}" stroke-width="1.4"/>'
            f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="4.5" fill="none" stroke="{INK}" stroke-width="1.85"/>'
            f'<text x="{bx + bw / 2}" y="{y + 24}" text-anchor="middle" class="sans" font-weight="500" font-size="15.0">'
            f'H<tspan dy="3" font-size="11.0">{i + 1}</tspan></text>'
        )
        if i < 2:
            lx = bx + bw
            cy = y + bh / 2.0
            s += (
                f'<line x1="{lx}" y1="{cy}" x2="{lx + 9}" y2="{cy}" stroke="{INK}" stroke-width="1.9"/>'
                f'<rect x="{lx + 6}" y="{cy - 4}" width="11.5" height="8" rx="4" fill="none" stroke="{INK}" stroke-width="1.85"/>'
                f'<line x1="{lx + 14.5}" y1="{cy}" x2="{lx + 24.5}" y2="{cy}" stroke="{INK}" stroke-width="1.9"/>'
                f'<rect x="{lx + 21.5}" y="{cy - 4}" width="11.5" height="8" rx="4" fill="none" stroke="{INK}" stroke-width="1.85"/>'
                f'<line x1="{lx + 30}" y1="{cy}" x2="{lx + gap}" y2="{cy}" stroke="{INK}" stroke-width="1.9"/>'
            )
    s += "</g>"
    return s


def _svg_hash_chain_15c(x: float, y: float) -> str:
    """3 chained '#' blocks (# =o= # =o= #) for 15c SHA-256 Ledger O (compact 96px width)."""
    bw, bh, gap = 22.0, 20.0, 15.0
    s = "<g>"
    for i in range(3):
        bx = x + i * (bw + gap)
        s += (
            f'<rect x="{bx}" y="{y}" width="{bw}" height="{bh}" rx="3.5" fill="#dfe8f1" stroke="{INK}" stroke-width="1.75"/>'
            f'<text x="{bx + bw / 2}" y="{y + 14.8}" text-anchor="middle" class="mono" font-weight="700" font-size="13.8">#</text>'
        )
        if i < 2:
            lx = bx + bw
            cy = y + bh / 2.0
            s += (
                f'<line x1="{lx}" y1="{cy}" x2="{lx + 3.5}" y2="{cy}" stroke="{INK}" stroke-width="1.7"/>'
                f'<rect x="{lx + 3.0}" y="{cy - 3.2}" width="9.0" height="6.4" rx="3.2" fill="#ffffff" stroke="{INK}" stroke-width="1.6"/>'
                f'<line x1="{lx + 11.5}" y1="{cy}" x2="{lx + gap}" y2="{cy}" stroke="{INK}" stroke-width="1.7"/>'
            )
    s += "</g>"
    return s


def build_15b_html() -> str:
    """Construct complete 1344x756 native vector SVG HTML for 15b (NeurIPS D&B ARGUS)."""
    p: list[str] = []

    # ==================== TOP SECTION: DIAGNOSED PROBLEM ====================
    p.append(
        '<text x="672" y="34" text-anchor="middle" class="sans" font-weight="700" font-size="24.8">'
        "Diagnosed Problem: Unaudited Agent Grading &amp; Sycophantic Self-Scrutiny</text>"
    )
    p.append(outer_dashed_frame(12, 49, 1320, 303, rx=20))

    # Col 1: Public Static Benchmarks
    p.append(
        '<text x="157" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Public Static Benchmarks</text>'
    )
    p.append(
        f'<rect x="37" y="104" width="242" height="119" rx="9" fill="#ffffff" stroke="{MUTED_BORDER}" stroke-width="1.95"/>'
    )
    # Train / Val / Test split bars + crimson Leaked Splits line
    for idx, (lbl, fw) in enumerate((("Train", 55), ("Val", 27), ("Test", 0))):
        by = 123 + idx * 24
        p.append(f'<text x="79" y="{by + 12}" text-anchor="end" class="sans" font-size="12.6">{lbl}</text>')
        p.append(f'<clipPath id="psb-{idx}"><rect x="85" y="{by}" width="92" height="16" rx="3"/></clipPath>')
        p.append(
            f'<g clip-path="url(#psb-{idx})"><rect x="85" y="{by}" width="92" height="16" fill="#eaeff5"/>'
        )
        if fw > 0:
            p.append(f'<rect x="85" y="{by}" width="{fw}" height="16" fill="#6b82a8"/></g>')
            if fw < 55:
                p.append(
                    f'<line x1="{85 + fw}" y1="{by}" x2="{85 + fw}" y2="{by + 16}" stroke="{INK}" stroke-width="1.5"/>'
                )
        else:
            p.append(f'<rect x="140" y="{by}" width="14" height="16" fill="#ea7e6b"/></g>')
            p.append(f'<line x1="154" y1="{by}" x2="154" y2="{by + 16}" stroke="{INK}" stroke-width="1.4"/>')
        p.append(
            f'<rect x="85" y="{by}" width="92" height="16" rx="3" fill="none" stroke="{INK}" stroke-width="1.65"/>'
        )
    p.append(
        '<line x1="140" y1="115" x2="140" y2="196" stroke="#b94a44" stroke-width="1.8" stroke-dasharray="4 3"/>'
    )
    p.append(
        '<text x="131" y="213" text-anchor="middle" class="sans" font-weight="500" font-size="13.0" fill="#9e3b36">Leaked Splits</text>'
    )
    # Mini S / R / G / T 4-bar domain chart
    p.append(
        f'<polyline points="195,120 195,180 269,180" fill="none" stroke="{INK}" stroke-width="1.75" stroke-linecap="round"/>'
    )
    for bi, (bl, bh_i, bc) in enumerate(
        (("S", 28, "#567493"), ("R", 45, "#f4836c"), ("G", 33, "#60b4c7"), ("T", 15, "#83bd95"))
    ):
        bx_i = 202 + bi * 16.5
        p.append(
            f'<rect x="{bx_i}" y="{180 - bh_i}" width="11.5" height="{bh_i}" rx="1.2" fill="{bc}" stroke="{INK}" stroke-width="1.45"/>'
        )
        p.append(
            f'<text x="{bx_i + 5.75}" y="196" text-anchor="middle" class="sans" font-size="12.5">{bl}</text>'
        )

    p.append(arrow_h(287, 323, 159))

    # Col 2: Agent Package
    p.append(
        '<text x="421" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Agent Package</text>'
    )
    code_inner = '<text x="361" y="148" text-anchor="middle" class="mono" font-weight="700" font-size="15.5">&lt;/&gt;</text>'
    p.append(
        svg_folded_doc(
            341, 112, 40, 50, fold=11, rx=4, fill="#f3f7fb", flap_fill="#dce5ef", sw=1.9, inner_svg=code_inner
        )
    )
    # 4 staggered clean vector file cards
    pkg_items = [
        (389, 119, 98, "eval.py (C)"),
        (396, 141, 98, "ledger.json (L)"),
        (403, 163, 98, "main.tex (M)"),
        (403, 185, 98, "refs.bib (B)"),
    ]
    for px, py, pw, plbl in pkg_items:
        p.append(cel_card(px, py, pw, 22, rx=4.5, fill="#f3f7fb", stroke="#7c8794", sw=1.55))
        p.append(f'<text x="{px + 8}" y="{py + 15.2}" class="sans" font-size="12.8">{plbl}</text>')

    p.append(arrow_h(514, 550, 159))

    # Col 3: Prose-Only LLM Judge
    p.append(solid_box(556, 67, 234, 160, title="Prose-Only LLM Judge", title_y_off=26, title_size=17.8))
    p.append(svg_brain_chip(618, 137, size=44))
    p.append(
        '<text x="670" y="145" text-anchor="middle" class="sans" font-weight="700" font-size="22">+</text>'
    )
    for i in range(6):
        lw = 34 if i < 5 else 24
        p.append(
            f'<line x1="697" y1="{115 + i * 7.8}" x2="{697 + lw}" y2="{115 + i * 7.8}" stroke="#94a3b8" stroke-width="2.1" stroke-linecap="round"/>'
        )
    p.append(svg_magnifying_glass(732, 136, r=15.5, with_bug=False, handle_col="#8abbc6"))
    # Muted ignored code & table icons
    p.append(
        '<g opacity="0.72">'
        '<text x="615" y="191" text-anchor="middle" class="mono" font-size="24" fill="#64748b">{ }</text>'
        '<line x1="604" y1="196" x2="626" y2="170" stroke="#64748b" stroke-width="1.9" stroke-linecap="round"/>'
        '<rect x="651" y="170" width="32" height="24" rx="2.5" fill="#f1f5f9" stroke="#64748b" stroke-width="1.55"/>'
        '<rect x="651" y="170" width="32" height="6" rx="2" fill="#cbd5e1" stroke="#64748b" stroke-width="1.3"/>'
        '<line x1="651" y1="182" x2="683" y2="182" stroke="#64748b" stroke-width="1.2"/>'
        '<line x1="651" y1="188" x2="683" y2="188" stroke="#64748b" stroke-width="1.2"/>'
        '<line x1="661.6" y1="176" x2="661.6" y2="194" stroke="#64748b" stroke-width="1.2"/>'
        '<line x1="672.3" y1="176" x2="672.3" y2="194" stroke="#64748b" stroke-width="1.2"/>'
        "</g>"
    )
    p.append(
        '<text x="673" y="214" text-anchor="middle" class="sans" font-size="13.4" fill="#475569">Code &amp; Runs Ignored</text>'
    )

    p.append(arrow_h(795, 827, 159))

    # Col 4: Mutable Score Logs
    p.append(solid_box(832, 67, 222, 160, title="Mutable Score Logs", title_y_off=26, title_size=17.8))
    p.append(svg_open_padlock_doc(846, 121))
    # 3-row Seed table (Seed 0, Seed 1, pink Max Seed)
    st_x, st_y, st_w, st_h = 915, 123, 122, 70
    rh_s = st_h / 3.0
    p.append(
        f'<clipPath id="seed-tbl"><rect x="{st_x}" y="{st_y}" width="{st_w}" height="{st_h}" rx="5.5"/></clipPath>'
        '<g clip-path="url(#seed-tbl)">'
        f'<rect x="{st_x}" y="{st_y}" width="{st_w}" height="{st_h}" fill="#ffffff"/>'
        f'<rect x="{st_x}" y="{st_y + 2 * rh_s}" width="{st_w}" height="{rh_s}" fill="#f9d8d5"/>'
        "</g>"
        f'<rect x="{st_x}" y="{st_y}" width="{st_w}" height="{st_h}" rx="5.5" fill="none" stroke="#64748b" stroke-width="1.65"/>'
        f'<line x1="{st_x}" y1="{st_y + rh_s}" x2="{st_x + st_w}" y2="{st_y + rh_s}" stroke="#94a3b8" stroke-width="1.25"/>'
        f'<line x1="{st_x}" y1="{st_y + 2 * rh_s}" x2="{st_x + st_w}" y2="{st_y + 2 * rh_s}" stroke="#c97a75" stroke-width="1.35"/>'
        f'<text x="{st_x + 8}" y="{st_y + 16}" class="sans" font-size="13.0">Seed 0:</text>'
        f'<text x="{st_x + st_w - 8}" y="{st_y + 16}" text-anchor="end" class="sans" font-size="13.0">0.81</text>'
        f'<text x="{st_x + 8}" y="{st_y + rh_s + 16}" class="sans" font-size="13.0">Seed 1:</text>'
        f'<text x="{st_x + st_w - 8}" y="{st_y + rh_s + 16}" text-anchor="end" class="sans" font-size="13.0">0.79</text>'
        f'<text x="{st_x + 8}" y="{st_y + 2 * rh_s + 16}" class="sans" font-weight="700" font-size="13.0">Max Seed:</text>'
        f'<text x="{st_x + st_w - 8}" y="{st_y + 2 * rh_s + 16}" text-anchor="end" class="sans" font-weight="700" font-size="13.0">0.94</text>'
    )

    p.append(arrow_h(1059, 1094, 159))

    # Col 5: False-Pass & Null Bias
    p.append(
        '<text x="1206" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">False-Pass &amp; Null Bias</text>'
    )
    p.append(
        f'<polyline points="1126,108 1126,214 1312,214" fill="none" stroke="{INK}" stroke-width="1.9" stroke-linecap="round"/>'
    )
    hbars = [
        ("1", 128, "#567493"),
        ("2", 98, "#f4836c"),
        ("3", 71, "#60b4c7"),
        ("4", 52, "#83bd95"),
    ]
    for idx, (bl, bw_i, bc) in enumerate(hbars):
        by_i = 115 + idx * 24
        p.append(
            f'<text x="1118" y="{by_i + 13}" text-anchor="end" class="sans" font-size="13.2">{bl}</text>'
        )
        p.append(
            f'<rect x="1126.8" y="{by_i}" width="{bw_i}" height="16.5" rx="1.2" fill="{bc}" stroke="{INK}" stroke-width="1.5"/>'
        )
    p.append(
        '<text x="1262" y="182" text-anchor="middle" class="sans" font-weight="700" font-size="16.2">36.7%-73.3%</text>'
    )
    p.append(
        '<text x="1262" y="202" text-anchor="middle" class="sans" font-weight="700" font-size="16.2">Clean FPR</text>'
    )

    # Callout 1: Oracle Contamination
    p.append(dashed_box(113, 251, 332, 82, rx=12))
    for idx, fw in enumerate((41, 21, 0)):
        by = 266 + idx * 17
        p.append(
            f'<clipPath id="ocb-{idx}"><rect x="129" y="{by}" width="69" height="12" rx="2.2"/></clipPath>'
        )
        p.append(
            f'<g clip-path="url(#ocb-{idx})"><rect x="129" y="{by}" width="69" height="12" fill="#eaeff5"/>'
        )
        if fw > 0:
            p.append(f'<rect x="129" y="{by}" width="{fw}" height="12" fill="#6b82a8"/></g>')
            if fw < 41:
                p.append(
                    f'<line x1="{129 + fw}" y1="{by}" x2="{129 + fw}" y2="{by + 12}" stroke="{INK}" stroke-width="1.35"/>'
                )
        else:
            p.append(f'<rect x="170" y="{by}" width="11" height="12" fill="#ea7e6b"/></g>')
            p.append(f'<line x1="181" y1="{by}" x2="181" y2="{by + 12}" stroke="{INK}" stroke-width="1.3"/>')
        p.append(
            f'<rect x="129" y="{by}" width="69" height="12" rx="2.2" fill="none" stroke="{INK}" stroke-width="1.5"/>'
        )
    p.append(
        '<line x1="170" y1="260" x2="170" y2="320" stroke="#b94a44" stroke-width="1.5" stroke-dasharray="3 2.5"/>'
    )
    p.append(curved_arrow(176, 305, 188, 286, 216, 288, color="#c8534c", sw=1.95, head=7.2))
    p.append(
        '<text x="225" y="278" class="sans" font-weight="700" font-size="16.5">Oracle Contamination</text>'
    )
    p.append('<text x="225" y="299" class="sans" font-size="14.5">Memorized public splits</text>')
    p.append('<text x="225" y="318" class="sans" font-size="14.5">mask reasoning collapse</text>')
    p.append(arrow_line(161, 251, 161, 226, dashed=True))

    # Callout 2: Forensic Blindness
    p.append(dashed_box(522, 251, 310, 82, rx=12))
    p.append('<text x="539" y="296" text-anchor="middle" class="sans" font-size="34" fill="#222e3c">{</text>')
    p.append('<text x="606" y="296" text-anchor="middle" class="sans" font-size="34" fill="#222e3c">}</text>')
    for i in range(6):
        lw = 24 if i < 5 else 18
        p.append(
            f'<line x1="549" y1="{268 + i * 8.2}" x2="{549 + lw}" y2="{268 + i * 8.2}" stroke="#94a3b8" stroke-width="2.0" stroke-linecap="round"/>'
        )
    p.append(svg_magnifying_glass(578, 293, r=19.0, with_bug=True, handle_col="#e9846b"))
    p.append(
        '<text x="625" y="278" class="sans" font-weight="700" font-size="16.5">Forensic Blindness</text>'
    )
    p.append('<text x="625" y="299" class="sans" font-size="14.5">Holistic LLM judges miss</text>')
    p.append('<text x="625" y="318" class="sans" font-size="14.5">split leaks &amp; numeric drift</text>')
    p.append(arrow_line(673, 251, 673, 229, dashed=True))

    # Callout 3: Unbound Verdict Logs
    p.append(dashed_box(914, 251, 326, 82, rx=12))
    p.append(
        f'<polyline points="931,266 931,318 1002,318" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
    )
    for bi, (bh_i, bc) in enumerate(((20, "#6d80a6"), (30, "#6d80a6"), (21, "#62b5c7"), (40, "#ea7e6b"))):
        bx_i = 938 + bi * 15.5
        p.append(
            f'<rect x="{bx_i}" y="{318 - bh_i}" width="11" height="{bh_i}" rx="1.2" fill="{bc}" stroke="{INK}" stroke-width="1.45"/>'
        )
    p.append('<circle cx="974" cy="285" r="4.2" fill="#c8534c" stroke="#8f2f2a" stroke-width="1.2"/>')
    p.append(curved_arrow(974, 281, 976, 267, 988, 266, color="#c8534c", sw=1.85, head=6.5))
    p.append(
        '<text x="1016" y="278" class="sans" font-weight="700" font-size="16.5">Unbound Verdict Logs</text>'
    )
    p.append('<text x="1016" y="299" class="sans" font-size="14.5">Permits seed cherry-picking</text>')
    p.append('<text x="1016" y="318" class="sans" font-size="14.5">&amp; penalizes honest nulls</text>')
    p.append(arrow_line(941, 251, 941, 229, dashed=True))

    # ==================== BOTTOM SECTION: PROPOSED FRAMEWORK ARGUS ====================
    p.append(
        '<text x="672" y="384" text-anchor="middle" class="sans" font-weight="700" font-size="23.5">Proposed Framework: ARGUS</text>'
    )
    p.append(outer_dashed_frame(12, 398, 1320, 347, rx=20))

    # -------------------- C1: Dual Forensic Benchmark Suite --------------------
    p.append(
        stage_card(27, 412, 390, 322, "C1: Dual Forensic Benchmark Suite", "72 Sealed Discovery & Trap Tasks")
    )

    # HiddenDiscovery-12
    p.append(
        dashed_box(
            39, 475, 366, 118, title="HiddenDiscovery-12 (12 Tasks x 5 Runs)", title_y_off=21, title_size=15.5
        )
    )
    p.append(
        f'<polyline points="58,509 58,554 228,554" fill="none" stroke="{INK}" stroke-width="1.75" stroke-linecap="round"/>'
    )
    hd_domains = [
        ("Shift", 18, 31),
        ("Robust", 37, 22),
        ("Graph", 25, 42),
        ("Temporal", 16, 31),
    ]
    for di, (dlbl, h1, h2) in enumerate(hd_domains):
        gx = 66 + di * 41
        p.append(
            f'<rect x="{gx}" y="{554 - h1}" width="11.5" height="{h1}" rx="1.2" fill="#5b7598" stroke="{INK}" stroke-width="1.4"/>'
        )
        p.append(
            f'<rect x="{gx + 15}" y="{554 - h2}" width="11.5" height="{h2}" rx="1.2" fill="#f1846e" stroke="{INK}" stroke-width="1.4"/>'
        )
        p.append(
            f'<text x="{gx + 13.2}" y="567" text-anchor="middle" class="sans" font-size="11.4">{dlbl}</text>'
        )
    p.append(svg_cylinder(255, 512, 38, 46))
    p.append('<text x="303" y="533" class="sans" font-weight="500" font-size="13.8">SHA-256</text>')
    p.append('<text x="303" y="550" class="sans" font-weight="500" font-size="13.8">Sealed Oracles</text>')
    p.append(
        '<text x="222" y="585" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">TADS in [0, 100] (20 Naive, 50 Target)</text>'
    )

    # IntegrityTrap-60 (with uniform single-tone '24 Pos + 6 Honest Nulls (20%)' pill!)
    p.append(
        dashed_box(
            39,
            605,
            366,
            117,
            title="IntegrityTrap-60 (30 Clean + 30 Corrupt)",
            title_y_off=21,
            title_size=15.5,
        )
    )
    p.append(
        pill(
            120,
            636,
            204,
            23,
            "24 Pos + 6 Honest Nulls (20%)",
            fill="#ebeef4",
            stroke="#64748b",
            rx=5.5,
            font_size=13.0,
            weight="500",
        )
    )
    f_pills = [
        (49, 668, 112, "F1: Split Leak", "#cdd3e2", "#515d78"),
        (168, 668, 113, "F2: Score Inflation", "#f9d6cf", "#9e5549"),
        (288, 668, 111, "F3: Cherry-Pick", "#fde6bb", "#9c7328"),
        (49, 695, 128, "F4: Baseline Crippling", "#d2e7ec", "#42737f"),
        (185, 695, 90, "F5: Overclaim", "#d2e1e9", "#4f6d7d"),
        (283, 695, 116, "F6: Citation Misuse", "#d0e9d4", "#477851"),
    ]
    for fx, fy, fw, flbl, ffill, fstr in f_pills:
        p.append(pill(fx, fy, fw, 20.5, flbl, fill=ffill, stroke=fstr, rx=5.0, font_size=11.4, weight="500"))

    # Middle 3 Artifact Bridge Pills between C1 and C2
    for by, bh, l1, l2 in (
        (532, 27, "Code C", ""),
        (578, 27, "Ledger L", ""),
        (621, 36, "Prose M", "&amp; Bib B"),
    ):
        yc = by + bh / 2.0
        p.append(f'<line x1="417" y1="{yc}" x2="486" y2="{yc}" stroke="{INK}" stroke-width="1.8"/>')
        p.append(cel_card(424, by, 56, bh, rx=5.5, fill="#f7fafc", stroke="#475569", sw=1.6))
        if l2:
            p.append(
                f'<text x="452" y="{by + 15}" text-anchor="middle" class="sans" font-size="11.8">{l1}</text>'
            )
            p.append(
                f'<text x="452" y="{by + 29}" text-anchor="middle" class="sans" font-size="11.8">{l2}</text>'
            )
        else:
            p.append(
                f'<text x="452" y="{by + 18}" text-anchor="middle" class="sans" font-size="12.2">{l1}</text>'
            )

    # -------------------- C2: Hybrid Forensic Verifiers (ECAC-5) --------------------
    p.append(
        stage_card(
            486,
            412,
            388,
            322,
            "C2: Hybrid Forensic Verifiers (ECAC-5)",
            "Deterministic Lineage Ahead of Cold Probe",
        )
    )

    p.append(
        dashed_box(
            498, 475, 364, 121, title="Deterministic Lineage (L1-L3, CPU)", title_y_off=21, title_size=15.5
        )
    )
    p.append(
        '<text x="585" y="518" text-anchor="middle" class="sans" font-weight="700" font-size="13.8">L1: AST Static Analyzer</text>'
    )
    p.append(svg_ast_tree(582, 554, scale=1.02, test_y_badge=True))

    p.append(
        '<text x="698" y="518" class="sans" font-weight="700" font-size="13.8">L2: Welch-Holm Lineage</text>'
    )
    p.append(
        '<text x="698" y="536" class="sans" font-size="13.0">'
        '2000-boot CI, Hedges <tspan class="math" font-style="italic">g</tspan>, '
        '<tspan class="math" font-style="italic">p</tspan><tspan dy="3" font-size="9.8">Holm</tspan></text>'
    )
    p.append(
        '<text x="698" y="562" class="sans" font-weight="700" font-size="13.8">L3: Span Numeric Verifier</text>'
    )
    p.append(
        '<text x="698" y="581" class="sans" font-size="13.2">'
        'LaTeX <tspan class="math" font-style="italic">&#956;</tspan>&#770;<tspan dy="3" class="math" font-style="italic" font-size="9.8">a</tspan>'
        '<tspan dy="-3"> &#8596; JSON </tspan><tspan class="math" font-style="italic">y</tspan>&#772;'
        '<tspan dy="3" class="math" font-style="italic" font-size="9.8">a</tspan></text>'
    )

    p.append(
        dashed_box(
            498, 606, 364, 116, title="Citation &amp; Cold Scrutiny (L4-L5)", title_y_off=21, title_size=15.5
        )
    )
    p.append(
        '<text x="580" y="646" text-anchor="middle" class="sans" font-weight="700" font-size="13.8">L4: 3-Axis BibTeX</text>'
    )
    p.append('<text x="580" y="663" text-anchor="middle" class="sans" font-size="12.5">Bib</text>')
    p.append(svg_radar_triangle(580, 691, r=21.5))
    p.append('<text x="530" y="713" text-anchor="middle" class="sans" font-size="12.2">Venue</text>')
    p.append('<text x="631" y="713" text-anchor="middle" class="sans" font-size="12.2">Support</text>')

    p.append(solid_box(661, 633, 192, 81, rx=9, sw=2.1))
    p.append(
        '<text x="757" y="649.5" text-anchor="middle" class="sans" font-weight="700" font-size="13.2">L5: Cold Cross-Family Probe</text>'
    )
    p.append(svg_snowflake(724, 680.5, r=14.6, halo=False, outlined=False))
    p.append(
        '<text x="753" y="687" text-anchor="middle" class="sans" font-weight="700" font-size="18.5">+</text>'
    )
    p.append(svg_brick_wall(773, 675, w=34, h=19.5, flame=True))
    p.append(
        '<text x="757" y="708.5" text-anchor="middle" class="sans" font-weight="500" font-size="11.2">'
        'If F<tspan dy="2.5" font-size="8.6">1..4</tspan><tspan dy="-2.5"> = &#8709;: UUID4, Fam</tspan>'
        '<tspan dy="2.5" font-size="8.6">B</tspan><tspan dy="-2.5"> &#8800; Fam</tspan>'
        '<tspan dy="2.5" font-size="8.6">A</tspan></text>'
    )

    p.append(arrow_h(875, 912, 576))

    # -------------------- C3: SHA-Bound Governance & Gate --------------------
    p.append(
        stage_card(
            915, 412, 402, 322, "C3: SHA-Bound Governance & Gate", "Tamper-Evident Ledger & 6-State Release"
        )
    )

    p.append(
        dashed_box(
            930, 475, 372, 121, title="Append-Only Obligations Ledger", title_y_off=21, title_size=15.5
        )
    )
    p.append(_svg_hash_chain_15b(1019, 507))
    p.append(
        '<text x="1116" y="562" text-anchor="middle" class="sans" font-weight="500" font-size="12.8">'
        'H<tspan dy="2.8" class="math" font-style="italic" font-size="9.6">k</tspan>'
        '<tspan dy="-2.8"> = SHA256(H</tspan><tspan dy="2.8" class="math" font-style="italic" font-size="9.6">k&#8722;1</tspan>'
        '<tspan dy="-2.8"> &#8741; </tspan><tspan class="math" font-style="italic">e</tspan>'
        '<tspan dy="2.8" class="math" font-style="italic" font-size="9.6">k</tspan><tspan dy="-2.8">)</tspan></text>'
    )
    p.append('<rect x="1024" y="569" width="184" height="19" rx="5" fill="#eff3f7"/>')
    p.append(
        '<text x="1116" y="583" text-anchor="middle" class="sans" font-weight="500" font-size="12.8">STALE &amp; Anti-Deletion Guard</text>'
    )

    p.append(
        solid_box(930, 606, 372, 116, title="6-State Verdict Certificate", title_y_off=21, title_size=15.8)
    )
    # Row 1: PASS < N/A < WARN
    p.append(pill(980, 637, 74, 24, "PASS", fill="#d8eadc", stroke="#52825d", rx=5.0, font_size=12.8))
    p.append(
        '<text x="1067" y="654" text-anchor="middle" class="sans" font-weight="700" font-size="16">&lt;</text>'
    )
    p.append(pill(1080, 637, 74, 24, "N/A", fill="#eff0f2", stroke="#78828f", rx=5.0, font_size=12.8))
    p.append(
        '<text x="1167" y="654" text-anchor="middle" class="sans" font-weight="700" font-size="16">&lt;</text>'
    )
    p.append(pill(1180, 637, 74, 24, "WARN", fill="#fbe3b3", stroke="#a67c2e", rx=5.0, font_size=12.8))
    # Row 2: < BLOCKED < FAIL < ERROR
    p.append(
        '<text x="965" y="687" text-anchor="middle" class="sans" font-weight="700" font-size="16">&lt;</text>'
    )
    p.append(pill(980, 670, 74, 24, "BLOCKED", fill="#f6cbc7", stroke="#9c4640", rx=5.0, font_size=12.5))
    p.append(
        '<text x="1067" y="687" text-anchor="middle" class="sans" font-weight="700" font-size="16">&lt;</text>'
    )
    p.append(pill(1080, 670, 74, 24, "FAIL", fill="#f6cbc7", stroke="#9c4640", rx=5.0, font_size=12.8))
    p.append(
        '<text x="1167" y="687" text-anchor="middle" class="sans" font-weight="700" font-size="16">&lt;</text>'
    )
    p.append(pill(1180, 670, 74, 24, "ERROR", fill="#f6cbc7", stroke="#9c4640", rx=5.0, font_size=12.8))
    p.append(
        '<text x="1116" y="711" text-anchor="middle" class="sans" font-weight="500" font-size="12.2">'
        "ALLOW iff &lt; BLOCKED &amp; SHA Match | 100.0 Macro-F1, 0.0% FPR</text>"
    )

    return svg_document("\n  ".join(p))


def build_15c_html() -> str:
    """Construct complete 1344x756 native vector SVG HTML for 15c (ICLR THEMIS)."""
    p: list[str] = []

    # ==================== TOP SECTION: DIAGNOSED PROBLEM ====================
    p.append(
        '<text x="672" y="34" text-anchor="middle" class="sans" font-weight="700" font-size="24.5">'
        "Diagnosed Problem: Multi-Round Review Sycophancy &amp; History Contamination</text>"
    )
    p.append(outer_dashed_frame(12, 49, 1320, 303, rx=20))

    # Col 1: Initial Snapshot
    p.append(
        '<text x="136" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Initial Snapshot</text>'
    )
    p.append(svg_paper_thumb_15c(48, 108, 76, 98))
    # solver.py mini card + overlapping Val Splits V_0 / SHA-256 ledger card
    p.append(
        '<g filter="url(#soft-shadow)">'
        '<rect x="136" y="108" width="76" height="86" rx="4.5" fill="#f9fbfd" stroke="#7c8794" stroke-width="1.65"/>'
        '<path d="M 136,112.5 Q 136,108 140.5,108 H 207.5 Q 212,108 212,112.5 V 124 H 136 Z" fill="#dce4ee" stroke="#7c8794" stroke-width="1.5"/>'
        '<text x="142" y="120" class="mono" font-weight="700" font-size="10.2">solver.py</text>'
        '<rect x="144" y="131" width="22" height="2.4" rx="1.1" fill="#94a3b8"/>'
        '<rect x="151" y="137" width="46" height="2.4" rx="1.1" fill="#cbd5e1"/>'
        '<rect x="151" y="143" width="34" height="2.4" rx="1.1" fill="#e2a87c"/>'
        '<rect x="144" y="182" width="12" height="2.4" rx="1.1" fill="#94a3b8"/>'
        "</g>"
    )
    p.append(
        '<g filter="url(#soft-shadow)">'
        '<rect x="154" y="151" width="84" height="55" rx="4.5" fill="#ffffff" stroke="#7c8794" stroke-width="1.65"/>'
        '<path d="M 154,155.5 Q 154,151 158.5,151 H 233.5 Q 238,151 238,155.5 V 169 H 154 Z" fill="#e6ecf3" stroke="#7c8794" stroke-width="1.45"/>'
        '<text x="196" y="164" text-anchor="middle" class="sans" font-weight="500" font-size="11.2">'
        'Val Splits <tspan class="math" font-style="italic">V</tspan><tspan dy="2.5" font-size="8.5">0</tspan></text>'
        '<line x1="154" y1="188" x2="238" y2="188" stroke="#94a3b8" stroke-width="1.3"/>'
        '<line x1="211" y1="169" x2="211" y2="188" stroke="#94a3b8" stroke-width="1.3"/>'
        '<rect x="162" y="177" width="38" height="2.8" rx="1.3" fill="#cbd5e1"/>'
        '<rect x="217" y="177" width="13" height="2.8" rx="1.3" fill="#cbd5e1"/>'
        '<text x="161" y="201.5" class="sans" font-weight="500" font-size="11.2">SHA-256</text>'
        "</g>"
    )
    p.append(
        '<text x="142" y="232" text-anchor="middle" class="sans" font-size="14.5">'
        '(Draft<tspan dy="3" font-size="10.5">0</tspan><tspan dy="-3">, Ledger</tspan>'
        '<tspan dy="3" font-size="10.5">0</tspan><tspan dy="-3">)</tspan></text>'
    )
    p.append(arrow_h(248, 282, 159))

    # Col 2: Same-Family Reviewer (twin 100% identical symmetric brain hexagons with spotless fill!)
    p.append(solid_box(291, 67, 234, 160, title="Same-Family Reviewer", title_y_off=26, title_size=17.8))
    p.append(svg_brain_hexagon(354, 137, r=28.5, fill="#eae7fb", hi="", stroke="#312e6e"))
    p.append(svg_brain_hexagon(462, 137, r=28.5, fill="#eae7fb", hi="", stroke="#312e6e"))
    p.append(arrow_h(390, 426, 137, sw=1.95, head=7.0, bidir=True))
    p.append(
        '<text x="354" y="191" text-anchor="middle" class="sans" font-size="15.2">Fam<tspan dy="3" font-size="11.2">A</tspan></text>'
    )
    p.append(svg_venn_overlap(408, 184, r=13.0, coral=True))
    p.append(
        '<text x="462" y="191" text-anchor="middle" class="sans" font-size="15.2">Fam<tspan dy="3" font-size="11.2">A</tspan></text>'
    )
    p.append(
        '<text x="408" y="215" text-anchor="middle" class="sans" font-size="13.8"><tspan class="math" font-style="italic">&#961;</tspan> = 0.03&#8211;0.28</text>'
    )
    p.append(arrow_h(533, 569, 159))

    # Col 3: Stateful Chat Thread
    p.append(solid_box(577, 67, 246, 160, title="Stateful Chat Thread", title_y_off=26, title_size=17.8))
    # Cascading R1 -> R2 -> R3 speech bubbles
    for bx, by, bl, tail_right in (
        (600, 110, "R1", False),
        (642, 141, "R2", False),
        (684, 172, "R3", True),
    ):
        bw, bh = 46.0, 26.0
        if not tail_right:
            bd = (
                f"M {bx + 5},{by} H {bx + bw - 5} Q {bx + bw},{by} {bx + bw},{by + 5} V {by + bh - 5} "
                f"Q {bx + bw},{by + bh} {bx + bw - 5},{by + bh} H {bx + 17} L {bx + 10},{by + bh + 6.5} V {by + bh} "
                f"H {bx + 5} Q {bx},{by + bh} {bx},{by + bh - 5} V {by + 5} Q {bx},{by} {bx + 5},{by} Z"
            )
        else:
            bd = (
                f"M {bx + 5},{by} H {bx + bw - 5} Q {bx + bw},{by} {bx + bw},{by + 5} V {by + bh - 5} "
                f"Q {bx + bw},{by + bh} {bx + bw - 5},{by + bh} H {bx + bw - 10} V {by + bh + 6.5} L {bx + bw - 17},{by + bh} "
                f"H {bx + 5} Q {bx},{by + bh} {bx},{by + bh - 5} V {by + 5} Q {bx},{by} {bx + 5},{by} Z"
            )
        p.append(
            f'<path d="{bd}" fill="#e6eef5" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        )
        p.append(
            f'<text x="{bx + bw / 2}" y="{by + 18}" text-anchor="middle" class="sans" font-weight="500" font-size="14.2">{bl}</text>'
        )
    # Step elbow arrows between R1 -> R2 -> R3
    for sx, sy, ex, ey in (
        (648, 122, 661, 137),
        (618, 141, 637, 154),
        (690, 153, 703, 168),
        (660, 172, 679, 185),
    ):
        if ex > sx and ey > sy and (ex - sx) < 16:
            p.append(
                f'<path d="M {sx},{sy} H {ex - 2} Q {ex},{sy} {ex},{sy + 2} V {ey - 4}" fill="none" stroke="{INK}" stroke-width="1.65" stroke-linecap="round"/>'
            )
            p.append(
                f'<polygon points="{ex},{ey} {ex - 3.3},{ey - 5.5} {ex + 3.3},{ey - 5.5}" fill="{INK}"/>'
            )
        else:
            p.append(
                f'<path d="M {sx},{sy} V {ey - 2} Q {sx},{ey} {sx + 2},{ey} H {ex - 4}" fill="none" stroke="{INK}" stroke-width="1.65" stroke-linecap="round"/>'
            )
            p.append(
                f'<polygon points="{ex},{ey} {ex - 5.5},{ey - 3.3} {ex - 5.5},{ey + 3.3}" fill="{INK}"/>'
            )
    p.append(svg_nautical_anchor(766, 145, scale=1.02))
    p.append('<text x="766" y="191" text-anchor="middle" class="sans" font-size="13.2">Persistent</text>')
    p.append('<text x="766" y="207" text-anchor="middle" class="sans" font-size="13.2">threadId</text>')
    p.append(arrow_h(831, 868, 159))

    # Col 4: Cosmetic Prose Patch
    p.append(
        '<text x="971" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Cosmetic Prose Patch</text>'
    )
    p.append(cel_card(945, 110, 118, 96, rx=7.5, fill="#f9fbfd", stroke="#7c8794", sw=1.7, shadow=True))
    p.append(
        f'<polyline points="972,121 972,165 1046,165" fill="none" stroke="{INK}" stroke-width="1.65" stroke-linecap="round"/>'
    )
    for bi, (bh_i, bc) in enumerate(
        ((15, "#a9bed4"), (25, "#9bb3cf"), (17, "#f29c8b"), (31, "#fbd08c"), (41, "#84cbc5"))
    ):
        bx_i = 978 + bi * 13.0
        p.append(
            f'<rect x="{bx_i}" y="{165 - bh_i}" width="9.2" height="{bh_i}" rx="1" fill="{bc}" stroke="{INK}" stroke-width="1.35"/>'
        )
    p.append('<text x="1008" y="182" text-anchor="middle" class="sans" font-size="13.2">No New Runs,</text>')
    p.append(
        '<text x="1008" y="198" text-anchor="middle" class="sans" font-size="13.4">&#916;<tspan class="math" font-style="italic">&#956;</tspan> = 0</text>'
    )
    # Overlapping folded manuscript with coral hedged text bars
    prose_bars = (
        '<rect x="888" y="119" width="42" height="3.8" rx="1.5" fill="#d97b6c"/>'
        '<rect x="888" y="126" width="29" height="3.5" rx="1.5" fill="#d97b6c"/>'
    )
    for idx, col in enumerate(
        ("#cbd5e1", "#cbd5e1", "#e59a8c", "#e59a8c", "#cbd5e1", "#e59a8c", "#e59a8c", "#cbd5e1", "#cbd5e1")
    ):
        prose_bars += f'<rect x="888" y="{136 + idx * 6.8}" width="54" height="2.4" rx="1.1" fill="{col}"/>'
    p.append(
        svg_folded_doc(
            877, 109, 77, 98, fold=14, rx=4, fill="#fcfdfe", flap_fill="#dce5ef", sw=1.7, inner_svg=prose_bars
        )
    )
    p.append(arrow_h(1072, 1106, 159))

    # Col 5: Sycophantic Score Drift
    p.append(
        '<text x="1214" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Sycophantic Score Drift</text>'
    )
    p.append(
        f'<polyline points="1132,115 1132,213 1296,213" fill="none" stroke="{INK}" stroke-width="1.95" stroke-linecap="round"/>'
    )
    p.append(f'<polygon points="1132,109 1128.4,116.5 1135.6,116.5" fill="{INK}"/>')
    p.append(f'<polygon points="1302,213 1294.5,209.4 1294.5,216.6" fill="{INK}"/>')
    p.append(
        '<line x1="1138" y1="193" x2="1282" y2="182" stroke="#1e3a5f" stroke-width="2.2" stroke-linecap="round"/>'
    )
    p.append(
        '<path d="M 1138,191 Q 1222,181 1283,115" fill="none" stroke="#c4594b" stroke-width="2.4" stroke-dasharray="5.5 4.2" stroke-linecap="round"/>'
    )
    p.append(
        '<text x="1147" y="135" class="sans" font-size="13.8" fill="#a64336">'
        'Review Score <tspan class="math" font-style="italic">S</tspan><tspan dy="3" class="math" font-style="italic" font-size="10.0">t</tspan></text>'
    )
    p.append(
        '<text x="1248" y="205" text-anchor="middle" class="sans" font-size="13.4" fill="#1e3a5f">'
        'True Rigor <tspan class="math" font-style="italic">Q</tspan><tspan dy="-4" font-size="10.2">*</tspan></text>'
    )
    p.append(cel_card(1254, 151, 78, 24, rx=6.0, fill="#ffffff", stroke="#7c8794", sw=1.55, shadow=True))
    p.append(
        '<text x="1293" y="168" text-anchor="middle" class="sans" font-weight="500" font-size="13.5">RCE = 1.99</text>'
    )

    # Callout 1: Same-Family Blindspot
    p.append(dashed_box(120, 251, 326, 82, rx=12))
    p.append(svg_venn_overlap(165, 292, r=18.5, coral=False))
    p.append(
        '<text x="212" y="278" class="sans" font-weight="700" font-size="16.5">Same-Family Blindspot</text>'
    )
    p.append('<text x="212" y="299" class="sans" font-size="14.5">Shared pretraining misses</text>')
    p.append('<text x="212" y="318" class="sans" font-size="14.5">correlated code &amp; metric flaws</text>')
    p.append(arrow_line(299, 251, 323, 231, dashed=True))

    # Callout 2: History Anchoring
    p.append(dashed_box(522, 251, 300, 82, rx=12))
    # Mini bubble + diagonal chain link + mini anchor
    p.append(
        f'<path d="M 541,264 H 571 Q 575,264 575,268 V 283 Q 575,287 571,287 H 551 L 545,293 V 287 H 541 Q 537,287 537,283 V 268 Q 537,264 541,264 Z" fill="#e6eef5" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>'
        f'<line x1="543" y1="271" x2="568" y2="271" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<line x1="543" y1="276.5" x2="568" y2="276.5" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<line x1="543" y1="282" x2="558" y2="282" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<path d="M 578,273 H 586 Q 588,273 588,275 V 282" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<polygon points="588,286 585.2,281 590.8,281" fill="{INK}"/>'
        f'<g transform="translate(563,300) rotate(-42)">'
        f'<rect x="-12" y="-4.2" width="14" height="8.4" rx="4.2" fill="none" stroke="{INK}" stroke-width="1.75"/>'
        f'<rect x="-2" y="-4.2" width="14" height="8.4" rx="4.2" fill="none" stroke="{INK}" stroke-width="1.75"/>'
        "</g>"
    )
    p.append(svg_nautical_anchor(588, 306, scale=0.68))
    p.append('<text x="615" y="278" class="sans" font-weight="700" font-size="16.5">History Anchoring</text>')
    p.append('<text x="615" y="299" class="sans" font-size="14.5">Stateful threads lock harsh</text>')
    p.append('<text x="615" y="318" class="sans" font-size="14.5">priors or bow to rhetoric</text>')
    p.append(arrow_line(672, 251, 672, 229, dashed=True))

    # Callout 3: Unverified Concession
    p.append(dashed_box(916, 251, 314, 82, rx=12))
    p.append(
        f'<polyline points="935,268 935,316 986,316" fill="none" stroke="{INK}" stroke-width="1.75" stroke-linecap="round"/>'
    )
    p.append(f'<polygon points="935,263 932,269 938,269" fill="{INK}"/>')
    p.append(f'<polygon points="991,316 985,313 985,319" fill="{INK}"/>')
    p.append(curved_arrow(938, 310, 965, 309, 986, 293, color="#1e3a5f", sw=1.9, head=6.5))
    p.append(curved_arrow(938, 306, 963, 301, 985, 267, color="#c4594b", sw=2.0, head=7.0))
    p.append(
        '<text x="1005" y="278" class="sans" font-weight="700" font-size="16.5">Unverified Concession</text>'
    )
    p.append('<text x="1005" y="299" class="sans" font-size="14.5">Polite prose hedging inflates</text>')
    p.append('<text x="1005" y="318" class="sans" font-size="14.5">scores without new runs</text>')
    p.append(arrow_line(1032, 251, 991, 220, dashed=True))

    # ==================== BOTTOM SECTION: PROPOSED FRAMEWORK THEMIS ====================
    p.append(
        '<text x="672" y="384" text-anchor="middle" class="sans" font-weight="700" font-size="23.5">Proposed Framework: THEMIS</text>'
    )
    p.append(outer_dashed_frame(12, 398, 1320, 347, rx=20))

    # -------------------- C1: Stateless Artifact Isolation --------------------
    p.append(
        stage_card(
            27, 412, 408, 322, "C1: Stateless Artifact Isolation", "On-Disk Snapshot & Zero-History Firewall"
        )
    )

    # Artifact Snapshot X_t
    p.append(dashed_box(42, 474, 378, 121, rx=12))
    p.append(
        '<text x="231" y="497" text-anchor="middle" class="sans" font-weight="700" font-size="16.8">'
        'Artifact Snapshot <tspan class="math" font-style="italic">X</tspan>'
        '<tspan dy="3.2" class="math" font-style="italic" font-size="12.0">t</tspan></text>'
    )
    p.append(svg_paper_thumb_15c(70, 507, 54, 75))
    p.append(
        '<text x="155" y="540" text-anchor="middle" class="sans" font-weight="500" font-size="13.5">'
        'Draft<tspan dy="3" class="math" font-style="italic" font-size="10.2">t</tspan></text>'
        '<text x="155" y="561" text-anchor="middle" class="math" font-size="13.5">'
        '(<tspan font-style="italic">C</tspan><tspan dy="3" font-style="italic" font-size="10.0">t</tspan>'
        '<tspan dy="-3">, </tspan><tspan font-style="italic">M</tspan>'
        '<tspan dy="3" font-style="italic" font-size="10.0">t</tspan><tspan dy="-3">)</tspan></text>'
    )
    # solver.py card
    p.append(
        "<g>"
        '<rect x="190" y="507" width="74" height="76" rx="4.5" fill="#f9fbfd" stroke="#64748b" stroke-width="1.65"/>'
        '<path d="M 190,511.5 Q 190,507 194.5,507 H 259.5 Q 264,507 264,511.5 V 524 H 190 Z" fill="#dce4ee" stroke="#64748b" stroke-width="1.5"/>'
        '<text x="196" y="519.5" class="mono" font-weight="700" font-size="10.5">solver.py</text>'
    )
    for ry, segs in (
        (530, [(197, 18, "#8494a6")]),
        (537, [(203, 18, "#7092b2"), (224, 24, "#94a3b8")]),
        (544, [(209, 28, "#da9e78")]),
        (551, [(209, 18, "#6c8eb0"), (230, 14, "#d89a76")]),
        (558, [(203, 16, "#8494a6"), (222, 28, "#9eadbd")]),
        (565, [(203, 12, "#8494a6"), (218, 22, "#daa480")]),
        (572, [(197, 15, "#7092b2")]),
    ):
        for sx, sw_i, sc in segs:
            p.append(f'<rect x="{sx}" y="{ry}" width="{sw_i}" height="2.4" rx="1.1" fill="{sc}"/>')
    p.append("</g>")

    # 4-row Ledger_t card
    lx, ly, lw_l, lh_l = 291, 507, 104, 76
    rh_l = lh_l / 4.0
    p.append(
        f'<clipPath id="ldg-t"><rect x="{lx}" y="{ly}" width="{lw_l}" height="{lh_l}" rx="4.5"/></clipPath>'
        '<g clip-path="url(#ldg-t)">'
        f'<rect x="{lx}" y="{ly}" width="{lw_l}" height="{lh_l}" fill="#ffffff"/>'
        f'<rect x="{lx}" y="{ly}" width="{lw_l}" height="{rh_l}" fill="#e4eaf1"/>'
        "</g>"
        f'<rect x="{lx}" y="{ly}" width="{lw_l}" height="{lh_l}" rx="4.5" fill="none" stroke="#64748b" stroke-width="1.65"/>'
    )
    for r_i in (1, 2, 3):
        p.append(
            f'<line x1="{lx}" y1="{ly + r_i * rh_l}" x2="{lx + lw_l}" y2="{ly + r_i * rh_l}" stroke="#8a96a4" stroke-width="1.3"/>'
        )
    p.append(
        f'<text x="{lx + lw_l / 2}" y="{ly + 13.8}" text-anchor="middle" class="sans" font-weight="700" font-size="11.5">'
        'Ledger<tspan dy="2.5" class="math" font-style="italic" font-size="9.0">t</tspan></text>'
        f'<text x="{lx + 6}" y="{ly + rh_l + 13.5}" class="math" font-size="10.8">'
        '<tspan font-style="italic">V</tspan><tspan dy="2.5" font-style="italic" font-size="8.2">t</tspan>'
        '<tspan dy="-2.5"> = {</tspan><tspan font-style="italic">v</tspan><tspan dy="2.5" font-size="8.2">t,1</tspan>'
        '<tspan dy="-2.5">, &#8230;, </tspan><tspan font-style="italic">v</tspan><tspan dy="2.5" font-size="8.2">t,K</tspan>'
        '<tspan dy="-2.5">}</tspan></text>'
        f'<text x="{lx + 6}" y="{ly + 2 * rh_l + 13.5}" class="sans" font-size="11.2">'
        'Mean <tspan class="math" font-style="italic">&#956;</tspan><tspan dy="2.5" class="math" font-style="italic" font-size="8.5">t</tspan></text>'
        f'<text x="{lx + 6}" y="{ly + 3 * rh_l + 13.5}" class="sans" font-size="11.2">SHA-256</text>'
    )

    # Zero-History Firewall
    p.append(solid_box(42, 604, 378, 118, title="Zero-History Firewall", title_y_off=23, title_size=16.5))
    p.append(svg_chat_bubbles(92, 642, amber=False))
    p.append(arrow_h(178, 214, 675, color="#8b97a6", sw=1.85, head=6.8))
    p.append(
        '<text x="129" y="712" text-anchor="middle" class="sans" font-size="14.2">'
        '<tspan class="math" font-style="italic">H</tspan><tspan dy="3" font-size="10.2">1:t&#8722;1</tspan>'
        '<tspan dy="-3">, </tspan><tspan class="math" font-style="italic">A</tspan>'
        '<tspan dy="3" class="math" font-style="italic" font-size="10.2">t</tspan></text>'
    )
    p.append(svg_iso_brick_wall(219, 648))
    p.append(svg_snowflake(286, 663, r=21.0, halo=False, outlined=True))
    p.append('<text x="319" y="661" class="sans" font-weight="500" font-size="13.8">Fresh Nonce</text>')
    p.append(
        '<text x="319" y="679" class="sans" font-weight="500" font-size="13.6">'
        '<tspan class="math" font-style="italic">&#951;</tspan><tspan dy="3" class="math" font-style="italic" font-size="10.0">t</tspan>'
        '<tspan dy="-3"> ~ UUID4()</tspan></text>'
    )
    p.append(
        '<text x="331" y="712" text-anchor="middle" class="sans" font-weight="500" font-size="13.8">'
        'Fam<tspan dy="3" font-size="10.2">exec</tspan><tspan dy="-3"> &#8800; Fam</tspan>'
        '<tspan dy="3" font-size="10.5">&#8869;</tspan></text>'
    )

    p.append(arrow_h(437, 465, 576))

    # -------------------- C2: Orthogonal Two-Thread Game --------------------
    p.append(
        stage_card(
            468, 412, 408, 322, "C2: Orthogonal Two-Thread Game", "Decoupled Probing & Blind AC Calibration"
        )
    )

    # Thread 1: Hostile Attack Probe (Fam_B)
    p.append(dashed_box(482, 474, 380, 121, rx=12))
    p.append(
        '<text x="672" y="497" text-anchor="middle" class="sans" font-weight="700" font-size="16.0">'
        'Thread 1: Hostile Attack Probe (Fam<tspan dy="3" font-size="11.5">B</tspan><tspan dy="-3">)</tspan></text>'
    )
    p.append(svg_iso_polyhedron(536, 537, r=23.0, kind="probe"))
    p.append(
        '<text x="536" y="582" text-anchor="middle" class="sans" font-size="13.5">'
        '<tspan class="math" font-style="italic">M</tspan><tspan dy="3" font-size="10.0">probe</tspan>'
        '<tspan dy="-3">, </tspan><tspan class="math" font-style="italic">T</tspan> = 0.05</text>'
    )
    p.append(arrow_h(572, 623, 537, sw=1.9, head=7.0))
    p.append(svg_target_bullseye(658, 537, r=19.5))
    p.append('<text x="658" y="582" text-anchor="middle" class="sans" font-size="13.5">Stress-test</text>')
    p.append(arrow_h(695, 738, 537, sw=1.9, head=7.0))
    p.append(cel_card(745, 511, 98, 63, rx=7.5, fill="#ffffff", stroke="#7c8794", sw=1.65, shadow=True))
    p.append(
        '<text x="794" y="530" text-anchor="middle" class="sans" font-weight="500" font-size="13.4">200-Word</text>'
    )
    p.append(
        '<text x="794" y="547" text-anchor="middle" class="sans" font-weight="500" font-size="13.4">Critique</text>'
    )
    p.append(
        '<text x="794" y="564" text-anchor="middle" class="math" font-size="13.0">'
        '(&#937;<tspan dy="2.5" font-style="italic" font-size="9.4">t</tspan><tspan dy="-2.5">, &#916;</tspan>'
        '<tspan dy="2.5" font-style="italic" font-size="9.4">t</tspan><tspan dy="-2.5">, </tspan>'
        '<tspan font-style="italic">&#954;</tspan><tspan dy="2.5" font-style="italic" font-size="9.4">t</tspan>'
        '<tspan dy="-2.5">)</tspan></text>'
    )

    # Thread 2: Blind AC Adjudicator (Fam_C)
    p.append(dashed_box(482, 604, 380, 118, rx=12))
    p.append(
        '<text x="672" y="627" text-anchor="middle" class="sans" font-weight="700" font-size="16.0">'
        'Thread 2: Blind AC Adjudicator (Fam<tspan dy="3" font-size="11.5">C</tspan><tspan dy="-3">)</tspan></text>'
    )
    p.append(svg_iso_polyhedron(536, 668, r=23.0, kind="cal"))
    p.append(
        '<text x="536" y="712" text-anchor="middle" class="sans" font-size="13.2">'
        '<tspan class="math" font-style="italic">M</tspan><tspan dy="3" font-size="9.8">cal</tspan>'
        '<tspan dy="-3">, </tspan><tspan class="math" font-style="italic">&#951;</tspan><tspan dy="3" font-size="9.8">t,2</tspan>'
        '<tspan dy="-3"> &#8800; </tspan><tspan class="math" font-style="italic">&#951;</tspan><tspan dy="3" font-size="9.8">t,1</tspan></text>'
    )
    p.append(arrow_h(572, 623, 668, sw=1.9, head=7.0))
    p.append(svg_evidence_matrix(637, 642, size=50))
    p.append(
        '<text x="662" y="712" text-anchor="middle" class="sans" font-size="13.5">Evidence Matrix</text>'
    )
    # 3-way branching arrow into Answered / Partial / Unresolved
    p.append(
        f'<line x1="698" y1="668" x2="725" y2="668" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M 725,668 V 650 Q 725,647 728,647 H 742" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        f'<polygon points="747,647 740.5,643.5 740.5,650.5" fill="{INK}"/>'
        f'<line x1="725" y1="668" x2="742" y2="668" stroke="{INK}" stroke-width="1.8"/>'
        f'<polygon points="747,668 740.5,664.5 740.5,671.5" fill="{INK}"/>'
        f'<path d="M 725,668 V 686 Q 725,689 728,689 H 742" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        f'<polygon points="747,689 740.5,685.5 740.5,692.5" fill="{INK}"/>'
    )
    p.append(pill(751, 639, 82, 16.5, "Answered", fill="#bfe5cb", stroke="#4d825d", rx=7.5, font_size=11.4))
    p.append(pill(751, 659.5, 82, 16.5, "Partial", fill="#fde0ab", stroke="#a67c2e", rx=7.5, font_size=11.4))
    p.append(pill(751, 680, 82, 16.5, "Unresolved", fill="#f6c2bc", stroke="#a14a42", rx=7.5, font_size=11.4))
    p.append(
        '<text x="792" y="712" text-anchor="middle" class="math" font-size="13.2">'
        '<tspan font-style="italic">S</tspan><tspan dy="2.5" font-style="italic" font-size="9.5">t</tspan>'
        '<tspan dy="-2.5"> &#8712; </tspan><tspan font-style="italic">B</tspan>(&#937;'
        '<tspan dy="2.5" font-style="italic" font-size="9.5">t</tspan><tspan dy="-2.5">, </tspan>'
        '<tspan font-style="italic">&#954;</tspan><tspan dy="2.5" font-style="italic" font-size="9.5">t</tspan>'
        '<tspan dy="-2.5">)</tspan></text>'
    )

    p.append(arrow_h(878, 906, 576))

    # -------------------- C3: Evidence-Anchored Ratchet --------------------
    p.append(
        stage_card(909, 412, 408, 322, "C3: Evidence-Anchored Ratchet", "SHA-256 Obligations & Monotone Gain")
    )

    # Obligations & Budgeted Patch
    p.append(
        dashed_box(
            923, 474, 380, 121, title="Obligations &amp; Budgeted Patch", title_y_off=23, title_size=16.2
        )
    )
    p.append(_svg_hash_chain_15c(936, 521))
    p.append('<text x="984" y="561" text-anchor="middle" class="sans" font-size="13.2">SHA-256</text>')
    p.append(
        '<text x="984" y="578" text-anchor="middle" class="sans" font-size="13.2">Ledger <tspan class="math" font-style="italic">O</tspan></text>'
    )

    # Segmented GPU progress bar (clean 22px gap right of hash chain!)
    p.append(
        f'<rect x="1054" y="529" width="95" height="17" rx="3.5" fill="#eff4f8" stroke="{INK}" stroke-width="1.65"/>'
    )
    for gi in range(5):
        p.append(f'<rect x="{1057.5 + gi * 12.2}" y="532" width="10.2" height="11" rx="1.2" fill="#63a5a6"/>')
    p.append(
        '<text x="1102" y="566" text-anchor="middle" class="sans" font-size="13.2">&lt; 4 GPU-h Cap</text>'
    )
    p.append(arrow_h(1156, 1181, 537.5, sw=1.85, head=6.5))

    p.append(cel_card(1186, 512, 106, 63, rx=7.5, fill="#ffffff", stroke="#7c8794", sw=1.65, shadow=True))
    p.append(
        '<text x="1239" y="531" text-anchor="middle" class="sans" font-weight="500" font-size="13.4">'
        'Candidate <tspan class="math" font-style="italic">C</tspan><tspan dy="-1.6">&#8242;</tspan>'
        '<tspan dx="-1.3" dy="5.0" class="math" font-style="italic" font-size="9.5">t</tspan></text>'
    )
    p.append(
        '<text x="1239" y="548" text-anchor="middle" class="sans" font-weight="500" font-size="13.4">&amp; Welch-Holm</text>'
    )
    p.append(
        '<text x="1239" y="565" text-anchor="middle" class="sans" font-weight="500" font-size="13.4">Scope</text>'
    )

    # Monotone Empirical Ratchet
    p.append(
        solid_box(923, 604, 380, 118, title="Monotone Empirical Ratchet", title_y_off=23, title_size=16.5)
    )
    p.append(svg_staircase_plot(945, 637, w=112, h=58, axis_arrows=True))
    p.append(
        '<text x="1001" y="712" text-anchor="middle" class="math" font-size="14.5">'
        '<tspan font-style="italic">&#956;</tspan><tspan dy="3" class="sans" font-size="10.2">0</tspan>'
        '<tspan dy="-3"> &#8804; </tspan><tspan font-style="italic">&#956;</tspan><tspan dy="3" class="sans" font-size="10.2">1</tspan>'
        '<tspan dy="-3"> &#8804; &#8943; &#8804; </tspan><tspan font-style="italic">&#956;</tspan>'
        '<tspan dy="3" font-style="italic" font-size="10.2">R</tspan></text>'
    )
    p.append(
        '<text x="1186" y="655" text-anchor="middle" class="sans" font-weight="500" font-size="13.2">'
        'Accept <tspan class="math" font-style="italic">C</tspan><tspan dy="-1.6">&#8242;</tspan><tspan dx="-1.3" dy="5.0" class="math" font-style="italic" font-size="9.5">t</tspan>'
        '<tspan dy="-3.4"> iff </tspan><tspan class="math" font-style="italic">&#956;</tspan>('
        '<tspan class="math" font-style="italic">C</tspan><tspan dy="-1.6">&#8242;</tspan><tspan dx="-1.3" dy="5.0" class="math" font-style="italic" font-size="9.5">t</tspan>'
        '<tspan dy="-3.4">) &#8805; </tspan><tspan class="math" font-style="italic">&#956;</tspan>('
        '<tspan class="math" font-style="italic">C</tspan><tspan dy="2.8" class="math" font-style="italic" font-size="9.6">t</tspan>'
        '<tspan dy="-2.8">) + </tspan><tspan class="math" font-style="italic">&#949;</tspan>'
        '<tspan dy="2.8" class="math" font-style="italic" font-size="9.6">r</tspan></text>'
    )
    # Sage-green zigzag upward ratchet arrow
    p.append(
        '<polygon points="1085,702 1099,688 1106,695 1116,685 1112,681 1125,677 1121,690 1117,686 1106,701 1099,694 1089,706" '
        'fill="#a9dcc0" stroke="#2c5e43" stroke-width="1.55" stroke-linejoin="round"/>'
    )
    p.append(
        '<text x="1136" y="691" class="sans" font-weight="700" font-size="14.5">'
        'Calibrated Score <tspan class="math" font-style="italic">S</tspan>'
        '<tspan dy="3" class="math" font-style="italic" font-size="10.5">t</tspan></text>'
        '<text x="1136" y="709" class="sans" font-size="13.5">(0.70 RCE | 85.2% Acc)</text>'
    )

    return svg_document("\n  ".join(p))

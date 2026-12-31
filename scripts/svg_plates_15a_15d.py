"""Native 1344x756 vector SVG builders for Plate 15a (ICML ONEIROS) and Plate 15d (GitHub W1-W7)."""

from __future__ import annotations

from svg_primitives import (
    INK,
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
    svg_auditor_gear,
    svg_bicolor_diamond,
    svg_bipartite_net,
    svg_brain_chip,
    svg_brain_hexagon,
    svg_brick_wall,
    svg_chat_bubbles,
    svg_circle_arrow_badge,
    svg_claim_circle,
    svg_code_window,
    svg_cycle_nodes,
    svg_cylinder,
    svg_dead_end_tree,
    svg_diamond_quad,
    svg_document,
    svg_folded_doc,
    svg_funnel,
    svg_gear_wrench,
    svg_hardcover_book,
    svg_horiz_ci_plot,
    svg_iso_polyhedron,
    svg_padlock,
    svg_plain_hexagon,
    svg_run_val_table,
    svg_snowflake,
    svg_stacked_corpus_15a,
    svg_stacked_corpus_15d,
    svg_stacked_folded_docs,
    svg_staircase_plot,
    svg_vert_ci_plot,
)


def _svg_train_val_test_stack_15a(x: float, y: float, w: float = 62.0, h: float = 86.0) -> str:
    """3-row rounded split card (Train / shaded Val / Test) in 15a Top-Left."""
    cid = f"tvt-{int(x)}"
    rh = h / 3.0
    s = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7.5"/></clipPath>'
    s += f'<g clip-path="url(#{cid})">'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f7fafc"/>'
    s += f'<rect x="{x}" y="{y + rh}" width="{w}" height="{rh}" fill="#dde5ee"/>'
    s += "</g>"
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7.5" fill="none" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<line x1="{x}" y1="{y + rh}" x2="{x + w}" y2="{y + rh}" stroke="{INK}" stroke-width="1.65"/>'
    s += f'<line x1="{x}" y1="{y + 2 * rh}" x2="{x + w}" y2="{y + 2 * rh}" stroke="{INK}" stroke-width="1.65"/>'
    for idx, lbl in enumerate(("Train", "Val", "Test")):
        s += f'<text x="{x + w / 2}" y="{y + (idx + 0.5) * rh + 4.8}" text-anchor="middle" class="sans" font-weight="500" font-size="13.8">{lbl}</text>'
    return s


def _svg_train_val_test_cols_15d(x: float, y: float, w: float = 80.0, h: float = 42.0) -> str:
    """3-column cel-shaded split table icon under cylinder in 15d Top-Left."""
    cid = f"tvtc-{int(x)}"
    cw = w / 3.0
    hh = 11.0
    s = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5.5"/></clipPath>'
    s += f'<g clip-path="url(#{cid})">'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f7fafc"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{hh}" fill="#cad6e3"/>'
    s += "</g>"
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5.5" fill="none" stroke="{INK}" stroke-width="1.9"/>'
    s += f'<line x1="{x}" y1="{y + hh}" x2="{x + w}" y2="{y + hh}" stroke="{INK}" stroke-width="1.55"/>'
    for c_i in (1, 2):
        s += f'<line x1="{x + c_i * cw}" y1="{y}" x2="{x + c_i * cw}" y2="{y + h}" stroke="{INK}" stroke-width="1.55"/>'
    for c_i in range(3):
        for r_i in range(4):
            lw = cw - 11.0 if r_i < 3 else cw - 15.0
            s += f'<rect x="{x + c_i * cw + 5.5}" y="{y + hh + 5.2 + r_i * 6.0}" width="{lw}" height="2.2" rx="1" fill="#94a3b8"/>'
    return s


def build_15a_html() -> str:
    """Construct complete 1344x756 native vector SVG HTML for 15a (ICML ONEIROS)."""
    p: list[str] = []

    # ==================== TOP SECTION: DIAGNOSED PROBLEM ====================
    p.append(
        '<text x="672" y="34" text-anchor="middle" class="sans" font-weight="700" font-size="25.5">'
        "Diagnosed Problem: Epistemic &amp; Verification Drift in Research Agents</text>"
    )
    p.append(outer_dashed_frame(12, 49, 1320, 305, rx=20))

    # Col 1: Topic, Literature & Splits
    p.append(
        '<text x="148" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.2">Topic, Literature &amp; Splits</text>'
    )
    p.append(svg_stacked_corpus_15a(46, 113))
    p.append(
        '<text x="86" y="233" text-anchor="middle" class="sans" font-size="15.2">'
        'Corpus <tspan class="math" font-style="italic" font-size="16.5">C</tspan>'
        '<tspan dy="3.5" font-size="11.2">lit</tspan></text>'
    )
    p.append(svg_cylinder(147, 137, 41, 51))
    p.append(_svg_train_val_test_stack_15a(201, 114, 62, 86))
    p.append(
        '<text x="228" y="233" text-anchor="middle" class="math" font-size="16.2">'
        '(<tspan font-style="italic">D</tspan><tspan dy="3.5" class="sans" font-size="11.2">train</tspan>'
        '<tspan dy="-3.5">, </tspan><tspan font-style="italic">D</tspan>'
        '<tspan dy="3.5" class="sans" font-size="11.2">val</tspan><tspan dy="-3.5">)</tspan></text>'
    )
    p.append(arrow_h(276, 311, 159))

    # Col 2: Single-Pass Ideation
    p.append(solid_box(319, 67, 232, 160, title="Single-Pass Ideation", title_y_off=27, title_size=18.0))
    p.append(svg_brain_chip(368, 151, size=48))
    p.append(
        '<text x="368" y="207" text-anchor="middle" class="sans" font-size="15.5">'
        'Fam<tspan dy="3.5" font-size="11.5">A</tspan></text>'
    )
    p.append(
        '<text x="419" y="159" text-anchor="middle" class="sans" font-weight="700" font-size="24">+</text>'
    )
    p.append(svg_dead_end_tree(486, 150, scale=0.98, dashed_modes=(False, True, False, True)))
    p.append('<text x="486" y="207" text-anchor="middle" class="sans" font-size="14.8">Dead-End</text>')
    p.append(arrow_h(558, 595, 159))

    # Col 3: Unaudited Trial Script
    p.append(
        '<text x="688" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.2">Unaudited Trial Script</text>'
    )
    p.append(svg_code_window(606, 108, 165, 108, filename="train_eval.py", variant="15a"))
    p.append(arrow_h(780, 816, 159))

    # Col 4: Warm Self-Review
    p.append(solid_box(825, 67, 282, 160, title="Warm Self-Review", title_y_off=27, title_size=18.0))
    p.append(svg_brain_chip(871, 151, size=48))
    p.append(svg_brain_chip(960, 151, size=48))
    p.append(curved_arrow(893, 118, 915.5, 105, 938, 118))
    p.append(curved_arrow(938, 184, 915.5, 197, 893, 184))
    p.append(
        '<text x="871" y="207" text-anchor="middle" class="sans" font-size="15.5">Fam<tspan dy="3.5" font-size="11.5">A</tspan></text>'
    )
    p.append(
        '<text x="960" y="207" text-anchor="middle" class="sans" font-size="15.5">Fam<tspan dy="3.5" font-size="11.5">A</tspan></text>'
    )
    p.append(
        '<text x="1010" y="159" text-anchor="middle" class="sans" font-weight="700" font-size="24">+</text>'
    )
    p.append(svg_chat_bubbles(1028, 120, amber=True))
    p.append('<text x="1054" y="191" text-anchor="middle" class="sans" font-size="14.5">Shared</text>')
    p.append('<text x="1054" y="209" text-anchor="middle" class="sans" font-size="14.5">Thread</text>')
    p.append(arrow_h(1115, 1152, 159))

    # Col 5: Drifted Manuscript
    p.append(
        '<text x="1226" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.2">Drifted Manuscript</text>'
    )
    p.append(
        svg_stacked_folded_docs(
            1168, 121, 94, 91, ["#1 Claim", "#2 Table", "#3 BibTeX"], fold=16, font_size=14.8
        )
    )
    p.append(svg_circle_arrow_badge(1269, 210, 20.5, direction="down"))

    # Callout 1: Dead-End Amnesia
    p.append(dashed_box(111, 257, 342, 82, rx=12))
    p.append(svg_cycle_nodes(150, 298, r=18.5))
    p.append(svg_hardcover_book(202, 274, w=34, h=45))
    p.append('<text x="257" y="284" class="sans" font-weight="700" font-size="16.5">Dead-End Amnesia</text>')
    p.append('<text x="257" y="305" class="sans" font-size="14.5">Repeats failed branches</text>')
    p.append('<text x="257" y="324" class="sans" font-size="14.5">&amp; skips validation pilots</text>')
    p.append(arrow_line(347, 257, 365, 232, dashed=True))

    # Callout 2: Silent Eval Leakage
    p.append(dashed_box(501, 257, 338, 82, rx=12))
    # Train split bar + coral siphon elbow arrow into Test pill
    p.append(
        "<g>"
        '<clipPath id="sel-bar-a"><rect x="516" y="271" width="128" height="17" rx="3.5"/></clipPath>'
        '<g clip-path="url(#sel-bar-a)">'
        '<rect x="516" y="271" width="128" height="17" fill="#eaeff5"/>'
        '<rect x="516" y="271" width="85" height="17" fill="#5173a2"/>'
        "</g>"
        f'<line x1="601" y1="271" x2="601" y2="288" stroke="{INK}" stroke-width="1.65"/>'
        f'<rect x="516" y="271" width="128" height="17" rx="3.5" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        '<text x="558" y="284" text-anchor="middle" class="sans" font-weight="500" font-size="12.2" fill="#ffffff">Train</text>'
        '<path d="M 584,288 V 296 Q 584,298 586,298 H 620 Q 622,298 622,300 V 304" fill="none" stroke="#d9655c" stroke-width="2.0" stroke-linecap="round"/>'
        '<polygon points="622,309 618.2,302.5 625.8,302.5" fill="#d9655c"/>'
        f'<rect x="597" y="310" width="48" height="17.5" rx="3.5" fill="#ea7e78" stroke="{INK}" stroke-width="1.75"/>'
        '<text x="621" y="323" text-anchor="middle" class="sans" font-weight="500" font-size="12.2" fill="#ffffff">Test</text>'
        "</g>"
    )
    p.append(
        '<text x="661" y="284" class="sans" font-weight="700" font-size="16.5">Silent Eval Leakage</text>'
    )
    p.append('<text x="661" y="305" class="sans" font-size="14.5">Test-split peeking &amp;</text>')
    p.append('<text x="661" y="324" class="sans" font-size="14.5">single-run variance</text>')
    p.append(arrow_line(671, 257, 671, 223, dashed=True))

    # Callout 3: Artifact-Claim Drift
    p.append(dashed_box(893, 257, 388, 82, rx=12))
    p.append(svg_run_val_table(906, 273, 57, 53))
    p.append(curved_arrow(965, 296, 982, 294, 998, 285, sw=1.85, head=6.8))
    p.append(curved_arrow(965, 302, 982, 304, 998, 314, sw=1.85, head=6.8))
    doc_lines_15a = "".join(
        f'<rect x="{1004 + 7}" y="{271 + 15 + i * 6.5}" width="{28 if i < 4 else 17}" height="2.4" rx="1.1" fill="#94a3b8"/>'
        for i in range(5)
    )
    p.append(
        svg_folded_doc(
            1004,
            271,
            42,
            56,
            fold=11,
            rx=4,
            fill="#f4f8fc",
            flap_fill="#dce5ef",
            sw=1.9,
            inner_svg=doc_lines_15a,
        )
    )
    p.append(
        '<text x="1061" y="284" class="sans" font-weight="700" font-size="16.5">Artifact-Claim Drift</text>'
    )
    p.append('<text x="1061" y="305" class="sans" font-size="14.5">Warm sycophancy detaches</text>')
    p.append('<text x="1061" y="324" class="sans" font-size="14.5">prose from raw runs</text>')
    p.append(arrow_line(983, 257, 962, 232, dashed=True))

    # ==================== BOTTOM SECTION: PROPOSED FRAMEWORK ONEIROS ====================
    p.append(
        '<text x="672" y="386" text-anchor="middle" class="sans" font-weight="700" font-size="23.5">Proposed Framework: ONEIROS</text>'
    )
    p.append(outer_dashed_frame(12, 398, 1320, 347, rx=20))

    # -------------------- C1: Epistemic Discovery (Stage 1) --------------------
    p.append(
        stage_card(
            27, 412, 411, 322, "C1: Epistemic Discovery (Stage 1)", "(VECG Conflict Graph & SMPR Pilot)"
        )
    )

    # VECG Conflict Graph
    p.append(dashed_box(42, 481, 383, 112, title="VECG Conflict Graph", title_y_off=23, title_size=16.8))
    p.append(
        '<text x="79" y="531" text-anchor="middle" class="sans" font-size="16.5">'
        '<tspan class="math" font-style="italic" font-size="18.2">C</tspan>'
        '<tspan dy="3.5" font-size="11.8">lit</tspan><tspan dy="-3.5"> &amp;</tspan></text>'
        '<text x="79" y="553" text-anchor="middle" class="sans" font-size="16.2">'
        'Wiki <tspan class="math" font-style="italic" font-size="17.5">W</tspan></text>'
    )
    p.append(arrow_h(118, 145, 537, sw=1.95, head=7.5))
    p.append(svg_claim_circle(169, 537, 17.5, "+1", positive=True))
    p.append('<text x="169" y="574" text-anchor="middle" class="sans" font-size="13.5">Claim</text>')
    p.append(arrow_h(192, 252, 537, sw=1.95, head=7.5, bidir=True))
    p.append(
        '<text x="222" y="523" text-anchor="middle" class="math" font-size="16.0">'
        '<tspan font-style="italic">S</tspan><tspan dy="3.5" class="sans" font-size="11.0">gap</tspan>'
        '<tspan dy="-3.5">(</tspan><tspan font-style="italic">g</tspan>)</text>'
    )
    p.append(svg_claim_circle(275, 537, 17.5, "-1", positive=False))
    p.append('<text x="275" y="574" text-anchor="middle" class="sans" font-size="13.5">Claim</text>')
    p.append(arrow_h(301, 329, 537, sw=1.95, head=7.5))
    p.append(svg_funnel(367, 519, w=36, h=33))
    p.append(
        '<text x="367" y="556" text-anchor="middle" class="sans" font-size="13.2">Wiki Banlist Gate</text>'
    )
    p.append(
        '<text x="367" y="574" text-anchor="middle" class="sans" font-size="13.2">(TF-IDF &#8804; 0.55)</text>'
    )

    # SMPR Multi-Split Pilot
    p.append(dashed_box(42, 604, 383, 116, title="SMPR Multi-Split Pilot", title_y_off=23, title_size=16.8))
    p.append(svg_bipartite_net(79, 657, scale=1.0))
    p.append('<text x="79" y="693" text-anchor="middle" class="sans" font-size="13.2">Cold Critic</text>')
    p.append(
        '<text x="79" y="710" text-anchor="middle" class="sans" font-size="13.2">Nov<tspan dy="3" font-size="10.2">&#8869;</tspan></text>'
    )
    p.append(
        '<text x="119" y="665" text-anchor="middle" class="sans" font-weight="700" font-size="21">+</text>'
    )
    p.append(svg_horiz_ci_plot(136, 639, 53, 37))
    p.append(
        '<text x="163" y="693" text-anchor="middle" class="sans" font-size="13.5"><tspan class="math" font-style="italic">K</tspan> &#8805; 2</text>'
    )
    p.append('<text x="163" y="710" text-anchor="middle" class="sans" font-size="13.2">Val Splits</text>')
    p.append(
        '<text x="206" y="665" text-anchor="middle" class="sans" font-weight="700" font-size="21">+</text>'
    )
    # Fraction equation U(h_m) = \Delta_pilot / (\hat{\sigma}_pilot + \epsilon_0) + \gamma Nov_\perp - C
    p.append(
        '<text x="223" y="667" class="math" font-size="15.2">'
        '<tspan font-style="italic">U</tspan>(<tspan font-style="italic">h</tspan>'
        '<tspan dy="3" font-size="11.0" font-style="italic">m</tspan><tspan dy="-3">) =</tspan></text>'
        '<text x="304" y="652" text-anchor="middle" class="math" font-size="14.5">'
        '&#916;<tspan dy="3" class="sans" font-size="10.2">pilot</tspan></text>'
        f'<line x1="278" y1="661.5" x2="331" y2="661.5" stroke="{INK}" stroke-width="1.35"/>'
        '<text x="304" y="677" text-anchor="middle" class="math" font-size="14.2">'
        '<tspan font-style="italic">&#963;</tspan>&#770;<tspan dy="3" class="sans" font-size="10.0">pilot</tspan>'
        '<tspan dy="-3"> + </tspan><tspan font-style="italic">&#949;</tspan><tspan dy="3" font-size="10.0">0</tspan></text>'
        '<text x="336" y="667" class="math" font-size="15.0">+ <tspan font-style="italic">&#947;</tspan>'
        '<tspan class="sans" font-size="13.8">Nov</tspan><tspan dy="3" font-size="10.2">&#8869;</tspan>'
        '<tspan dy="-3"> &#8722; </tspan><tspan font-style="italic">C</tspan></text>'
    )

    p.append(arrow_h(439, 464, 576))

    # -------------------- C2: Closed-Loop Execution (Stage 2) --------------------
    p.append(
        stage_card(
            467, 412, 410, 322, "C2: Closed-Loop Execution (Stage 2)", "(CASH Self-Healing & SOAR Ratchet)"
        )
    )

    # CASH Self-Healing Engine
    p.append(solid_box(478, 481, 389, 112, title="CASH Self-Healing Engine", title_y_off=23, title_size=16.8))
    p.append(svg_ast_tree(532, 538, scale=0.95, test_y_badge=False))
    p.append('<text x="532" y="576" text-anchor="middle" class="sans" font-size="13.8">AST Hygiene</text>')
    p.append(arrow_h(564, 588, 537, sw=1.85, head=7.0))
    # M0 Probe (3s) mini window card
    p.append(
        "<g>"
        f'<rect x="595" y="514" width="68" height="45" rx="6" fill="#f3f7fb" stroke="{INK}" stroke-width="1.85"/>'
        f'<path d="M 595,520 Q 595,514 601,514 H 657 Q 663,514 663,520 V 521 H 595 Z" fill="#b8c6d4" stroke="{INK}" stroke-width="1.6"/>'
        '<text x="629" y="536" text-anchor="middle" class="sans" font-weight="500" font-size="13.2">M0 Probe</text>'
        '<text x="629" y="552" text-anchor="middle" class="sans" font-weight="500" font-size="13.2">(3s)</text>'
        "</g>"
    )
    p.append(arrow_h(670, 696, 537, sw=1.85, head=7.0))
    p.append(svg_diamond_quad(729, 537, r=20.5))
    p.append('<text x="729" y="576" text-anchor="middle" class="sans" font-size="13.8">Cold Audit</text>')
    p.append(arrow_h(760, 786, 537, sw=1.85, head=7.0))
    p.append(svg_gear_wrench(816, 531, r=18.5))
    p.append('<text x="816" y="566" text-anchor="middle" class="sans" font-size="13.4">Repair</text>')
    p.append(
        '<text x="816" y="582" text-anchor="middle" class="math" font-size="14.2">'
        '<tspan font-style="italic">T</tspan><tspan dy="3" class="sans" font-size="10.2">rep</tspan>'
        '<tspan dy="-3"> = 3</tspan></text>'
    )

    # SOAR Orthogonal Review
    p.append(dashed_box(478, 604, 389, 116, title="SOAR Orthogonal Review", title_y_off=23, title_size=16.8))
    p.append(svg_plain_hexagon(514, 658, r=19.5))
    p.append(arrow_h(538, 563, 658, sw=1.85, head=6.8))
    p.append(svg_brick_wall(570, 643, w=38, h=28, flame=False))
    p.append(svg_snowflake(604, 667, r=11.0, halo=True, outlined=False))
    p.append(arrow_h(619, 642, 658, sw=1.85, head=6.8))
    p.append(svg_bicolor_diamond(669, 658, r=19.5))
    p.append(arrow_h(694, 718, 658, sw=1.85, head=6.8))
    p.append(svg_staircase_plot(724, 639, w=45, h=36, axis_arrows=False))
    p.append(arrow_h(775, 799, 658, sw=1.85, head=6.8))
    p.append(svg_cylinder(806, 637, 29, 39))
    p.append(svg_padlock(826, 651, 18, 26))

    # 5 uniform SOAR bottom labels
    p.append(
        '<text x="514" y="694" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">Executor</text>'
    )
    p.append(
        '<text x="514" y="711" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">Fam<tspan dy="3" font-size="9.6">A</tspan></text>'
    )

    p.append(
        '<text x="591" y="694" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">Fresh</text>'
    )
    p.append(
        '<text x="591" y="711" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">Nonce <tspan class="math" font-style="italic">&#951;</tspan><tspan dy="3" class="math" font-style="italic" font-size="9.6">t</tspan></text>'
    )

    p.append(
        '<text x="669" y="694" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">Cold Reviewer</text>'
    )
    p.append(
        '<text x="669" y="711" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">Fam<tspan dy="3" font-size="9.6">B</tspan></text>'
    )

    p.append(
        '<text x="748" y="694" text-anchor="middle" class="math" font-size="12.6"><tspan font-style="italic">v</tspan>&#772;(<tspan font-style="italic">f</tspan><tspan dy="-1.6">&#8242;</tspan><tspan dx="-1.2" dy="5.0" font-style="italic" font-size="9.3">t</tspan><tspan dy="-3.4">) &#8805;</tspan></text>'
    )
    p.append(
        '<text x="748" y="711" text-anchor="middle" class="math" font-size="12.3"><tspan font-style="italic">v</tspan>&#772;(<tspan font-style="italic">f</tspan><tspan dy="3" font-style="italic" font-size="9.2">t&#8722;1</tspan><tspan dy="-3">) + </tspan><tspan font-style="italic">&#949;</tspan><tspan dy="3" font-style="italic" font-size="9.2">r</tspan></text>'
    )

    p.append(
        '<text x="822" y="694" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">Frozen S-Run</text>'
    )
    p.append(
        '<text x="822" y="711" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">Ledger <tspan class="math" font-style="italic">L</tspan></text>'
    )

    p.append(arrow_h(878, 904, 576))

    # -------------------- C3: Assurance & Synthesis (Stage 3) --------------------
    p.append(
        stage_card(
            907, 412, 410, 322, "C3: Assurance & Synthesis (Stage 3)", "(5-Layer ECAC-5 & Lineage Closure)"
        )
    )

    # ECAC-5 Assurance Cascade
    p.append(dashed_box(921, 481, 210, 239, rx=12))
    p.append(
        '<text x="1026" y="503" text-anchor="middle" class="sans" font-weight="700" font-size="16.8">ECAC-5</text>'
    )
    p.append(
        '<text x="1026" y="523" text-anchor="middle" class="sans" font-weight="700" font-size="16.8">Assurance Cascade</text>'
    )
    layers_15a = [
        ("L1: Eval Integrity", "#4f74a4", "#2c4669"),
        ("L2: Welch-Holm Lineage", "#e77c76", "#8c3d39"),
        ("L3: Scope Calibration", "#48b2c7", "#236270"),
        ("L4: 3-Axis BibTeX", "#f3ae54", "#8a5a1c"),
        ("L5: Kill-Adjudicator", "#80b88b", "#3a6944"),
    ]
    for idx, (lbl, fc, sc) in enumerate(layers_15a):
        p.append(
            pill(
                934,
                534 + idx * 35.5,
                184,
                27.5,
                lbl,
                fill=fc,
                stroke=sc,
                text_color="#ffffff",
                rx=5.5,
                font_size=13.4,
                weight="500",
                hi_opacity=0.22,
                align="start",
                pad_x=11.0,
            )
        )

    # Lineage-Locked Output
    p.append(solid_box(1145, 481, 159, 239, rx=13))
    p.append(
        '<text x="1224.5" y="504" text-anchor="middle" class="sans" font-weight="700" font-size="16.8">Lineage-Locked</text>'
    )
    p.append(
        '<text x="1224.5" y="524" text-anchor="middle" class="sans" font-weight="700" font-size="16.8">Output</text>'
    )
    p.append(
        svg_stacked_folded_docs(
            1165,
            558,
            106,
            104,
            ["Paper W4", "Rebuttal W5", "Port W6", "Slides W7"],
            fold=16,
            font_size=14.4,
        )
    )
    p.append(svg_circle_arrow_badge(1273, 658, 20.5, direction="up"))
    p.append(
        '<text x="1224.5" y="694" text-anchor="middle" class="sans" font-size="12.6">SHA-256 Verified |</text>'
    )
    p.append(
        '<text x="1224.5" y="710" text-anchor="middle" class="sans" font-size="12.6">100% EVR &amp; CEF</text>'
    )

    return svg_document("\n  ".join(p))


def build_15d_html() -> str:
    """Construct complete 1344x756 native vector SVG HTML for 15d (GitHub W1-W7 Lifecycle)."""
    p: list[str] = []

    # ==================== TOP SECTION: DIAGNOSED PROBLEM ====================
    p.append(
        '<text x="672" y="34" text-anchor="middle" class="sans" font-weight="700" font-size="24.5">'
        "Diagnosed Problem: Overnight Drift &amp; Lifecycle Disconnect in Research Agents</text>"
    )
    p.append(outer_dashed_frame(12, 49, 1320, 303, rx=20))

    # Col 1: Topic, Corpus & Splits
    p.append(
        '<text x="155" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Topic, Corpus &amp; Splits</text>'
    )
    p.append(svg_stacked_corpus_15d(36, 118))
    p.append(
        '<text x="98" y="226" text-anchor="middle" class="sans" font-size="13.8">OpenAlex / arXiv / S2</text>'
    )
    p.append(svg_cylinder(200, 108, 39, 47))
    p.append(_svg_train_val_test_cols_15d(178, 162, 79, 42))
    p.append(
        '<text x="217" y="226" text-anchor="middle" class="sans" font-size="13.8">Train / Val / Test</text>'
    )
    p.append(arrow_h(268, 307, 154))

    # Col 2: Unpiloted Ideation
    p.append(solid_box(314, 68, 230, 154, title="Unpiloted Ideation", title_y_off=26, title_size=17.8))
    p.append(svg_brain_chip(363, 145, size=47))
    p.append(
        '<text x="363" y="201" text-anchor="middle" class="sans" font-size="15.0">Fam<tspan dy="3.2" font-size="11.2">A</tspan></text>'
    )
    p.append(
        '<text x="415" y="153" text-anchor="middle" class="sans" font-weight="700" font-size="23">+</text>'
    )
    p.append(svg_dead_end_tree(480, 143, scale=0.96, dashed_modes=(False, False, True, True)))
    p.append('<text x="480" y="201" text-anchor="middle" class="sans" font-size="14.5">Dead-End</text>')
    p.append(arrow_h(552, 590, 154))

    # Col 3: Unaudited Eval Script
    p.append(
        '<text x="673" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Unaudited Eval Script</text>'
    )
    p.append(svg_code_window(598, 105, 150, 99, filename="run_exp.py", variant="15d"))
    p.append(arrow_h(756, 792, 154))

    # Col 4: Stateful / Homogeneous Loop
    p.append(
        solid_box(800, 68, 267, 154, title="Stateful / Homogeneous Loop", title_y_off=26, title_size=17.4)
    )
    p.append(svg_brain_hexagon(853, 141, r=29.5, fill="#8c92db", hi="#b1b6ed", stroke="#242954"))
    p.append(svg_brain_hexagon(1013, 141, r=29.5, fill="#8c92db", hi="#b1b6ed", stroke="#242954"))
    p.append(curved_arrow(884, 121, 933, 101, 982, 121))
    p.append(curved_arrow(982, 160, 933, 179, 884, 160))
    p.append(
        '<text x="933" y="146" text-anchor="middle" class="sans" font-size="13.8">'
        'Fam<tspan dy="3" font-size="10.2">A</tspan><tspan dy="-3"> &#8596; Fam</tspan>'
        '<tspan dy="3" font-size="10.2">A</tspan></text>'
    )
    # Bottom stateful threadId feedback bracket
    p.append(
        f'<path d="M 1013,177 V 192 Q 1013,196 1009,196 H 965" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<path d="M 901,196 H 857 Q 853,196 853,192 V 181" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<polygon points="853,175 849.4,182 856.6,182" fill="{INK}"/>'
        '<line x1="914" y1="184" x2="952" y2="184" stroke="#94a3b8" stroke-width="1.8" stroke-linecap="round"/>'
        '<line x1="914" y1="190" x2="952" y2="190" stroke="#94a3b8" stroke-width="1.8" stroke-linecap="round"/>'
        '<line x1="914" y1="196" x2="938" y2="196" stroke="#94a3b8" stroke-width="1.8" stroke-linecap="round"/>'
        '<text x="933" y="212" text-anchor="middle" class="sans" font-size="13.4">threadId</text>'
    )
    p.append(arrow_h(1077, 1146, 154))

    # Col 5: Decoupled Paper & Claims
    p.append(
        '<text x="1224" y="88" text-anchor="middle" class="sans" font-weight="700" font-size="18.0">Decoupled Paper &amp; Claims</text>'
    )
    p.append(
        svg_stacked_folded_docs(
            1156, 121, 90, 84, ["#1 Claim", "#2 Table", "#3 BibTeX"], fold=15, font_size=14.4
        )
    )
    p.append(svg_circle_arrow_badge(1251, 200, 16.5, direction="down"))

    # Callout 1: Dead-End Amnesia
    p.append(dashed_box(88, 252, 353, 83, rx=12))
    p.append(svg_cycle_nodes(129, 294, r=18.5))
    p.append(svg_hardcover_book(186, 270, w=34, h=45))
    p.append('<text x="243" y="279" class="sans" font-weight="700" font-size="16.5">Dead-End Amnesia</text>')
    p.append('<text x="243" y="300" class="sans" font-size="14.5">Repeats failed branches</text>')
    p.append('<text x="243" y="319" class="sans" font-size="14.5">&amp; skips multi-split pilots</text>')
    p.append(arrow_line(276, 252, 311, 224, dashed=True))

    # Callout 2: Silent Eval Corruption
    p.append(dashed_box(504, 252, 338, 83, rx=12))
    p.append(
        "<g>"
        '<clipPath id="sec-bar-d"><rect x="518" y="266" width="115" height="19" rx="4"/></clipPath>'
        '<g clip-path="url(#sec-bar-d)">'
        '<rect x="518" y="266" width="115" height="19" fill="#eef3f8"/>'
        '<rect x="518" y="266" width="82" height="19" fill="#8bb0d4"/>'
        "</g>"
        f'<line x1="600" y1="266" x2="600" y2="285" stroke="{INK}" stroke-width="1.65"/>'
        f'<rect x="518" y="266" width="115" height="19" rx="4" fill="none" stroke="{INK}" stroke-width="1.8"/>'
        '<text x="559" y="280" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">Train</text>'
        '<line x1="600" y1="285" x2="587" y2="302" stroke="#475569" stroke-width="1.3" stroke-dasharray="2.5 2.2"/>'
        # Coral thick L-arrow into Test pill
        f'<path d="M 557,291 H 562 V 307 H 574 V 303.5 L 583,309.5 L 574,315.5 V 312 H 561 Q 557,312 557,308 Z" fill="#f19c8e" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<rect x="586" y="301" width="48" height="20" rx="4" fill="#f19c8e" stroke="{INK}" stroke-width="1.75"/>'
        '<text x="610" y="315" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">Test</text>'
        "</g>"
    )
    p.append(
        '<text x="649" y="279" class="sans" font-weight="700" font-size="16.5">Silent Eval Corruption</text>'
    )
    p.append('<text x="649" y="300" class="sans" font-size="14.5">Test-split peeking &amp;</text>')
    p.append('<text x="649" y="319" class="sans" font-size="14.5">stateful review drift</text>')
    p.append(arrow_line(673, 252, 673, 213, dashed=True))

    # Callout 3: Post-Compute Claim Drift (clean vector folded doc + diverging dual arrow, zero foam!)
    p.append(dashed_box(904, 252, 372, 83, rx=12))
    p.append(svg_run_val_table(918, 272, 44, 45))
    p.append(arrow_h(966, 984, 294, sw=1.8, head=6.5))
    bif_inner = (
        '<rect x="997" y="273" width="23" height="2.2" rx="1" fill="#94a3b8"/>'
        '<rect x="997" y="279" width="23" height="2.2" rx="1" fill="#94a3b8"/>'
        '<rect x="997" y="285" width="16" height="2.2" rx="1" fill="#94a3b8"/>'
        f'<path d="M 997,298 H 1007 C 1015,298 1018,288 1028,288" fill="none" stroke="{INK}" stroke-width="1.85" stroke-linecap="round"/>'
        f'<polygon points="1032,288 1026,284.6 1026,291.4" fill="{INK}"/>'
        f'<path d="M 1005,298 C 1015,298 1018,309 1028,309" fill="none" stroke="{INK}" stroke-width="1.85" stroke-linecap="round"/>'
        f'<polygon points="1032,309 1026,305.6 1026,312.4" fill="{INK}"/>'
        '<rect x="997" y="309" width="14" height="2.2" rx="1" fill="#94a3b8"/>'
        '<rect x="997" y="315" width="14" height="2.2" rx="1" fill="#94a3b8"/>'
    )
    p.append(
        svg_folded_doc(
            990, 264, 47, 59, fold=12, rx=4, fill="#f4f8fc", flap_fill="#dce5ef", sw=1.9, inner_svg=bif_inner
        )
    )
    p.append(
        '<text x="1052" y="279" class="sans" font-weight="700" font-size="16.5">Post-Compute Claim Drift</text>'
    )
    p.append('<text x="1052" y="300" class="sans" font-size="14.5">Cherry-picked prose &amp;</text>')
    p.append('<text x="1052" y="319" class="sans" font-size="14.5">citations detach from runs</text>')
    p.append(arrow_line(1010, 252, 980, 224, dashed=True))

    # ==================== BOTTOM SECTION: PROPOSED SYSTEM W1-W7 ====================
    p.append(
        '<text x="672" y="384" text-anchor="middle" class="sans" font-weight="700" font-size="23.0">'
        "Proposed System: ONEIROS End-to-End Lifecycle (W1 - W7)</text>"
    )
    p.append(outer_dashed_frame(12, 398, 1320, 347, rx=20))

    # -------------------- C1: Epistemic Discovery (W1) --------------------
    p.append(
        stage_card(
            27, 412, 411, 322, "C1: Epistemic Discovery (W1)", "VECG Conflict Graph, Wiki & SMPR Pilot"
        )
    )

    p.append(dashed_box(42, 477, 381, 121, title="VECG &amp; Research Wiki", title_y_off=23, title_size=16.5))
    p.append(svg_claim_circle(85, 537, 17.5, "+1", positive=True))
    p.append('<text x="85" y="574" text-anchor="middle" class="sans" font-size="13.5">Claim</text>')
    p.append(arrow_h(108, 182, 537, sw=1.95, head=7.5, bidir=True))
    p.append(
        '<text x="145" y="523" text-anchor="middle" class="math" font-size="15.8">'
        '<tspan font-style="italic">S</tspan><tspan dy="3.5" class="sans" font-size="10.8">gap</tspan>'
        '<tspan dy="-3.5">(</tspan><tspan font-style="italic">g</tspan>)</text>'
        '<text x="145" y="556" text-anchor="middle" class="sans" font-size="12.8">Conflict</text>'
    )
    p.append(svg_claim_circle(205, 537, 17.5, "-1", positive=False))
    p.append('<text x="205" y="574" text-anchor="middle" class="sans" font-size="13.5">Claim</text>')
    p.append(arrow_h(238, 286, 537, sw=1.95, head=7.5))
    p.append(svg_funnel(344, 520, w=38, h=35))
    p.append(
        '<text x="344" y="564" text-anchor="middle" class="sans" font-size="13.4">TF-IDF Wiki Banlist</text>'
    )
    p.append(
        '<text x="344" y="582" text-anchor="middle" class="sans" font-size="13.4">(<tspan class="math" font-style="italic">&#964;</tspan> = 0.55)</text>'
    )

    p.append(dashed_box(42, 608, 381, 113, title="SMPR Pilot Ratchet", title_y_off=23, title_size=16.5))
    p.append(svg_iso_polyhedron(83, 658, r=20.5, kind="cal"))
    p.append('<text x="83" y="694" text-anchor="middle" class="sans" font-size="13.2">Cold Critic</text>')
    p.append(
        '<text x="83" y="711" text-anchor="middle" class="sans" font-size="13.2">Nov<tspan dy="3" font-size="10.2">&#8869;</tspan></text>'
    )
    p.append(
        '<text x="131" y="667" text-anchor="middle" class="sans" font-weight="700" font-size="21">+</text>'
    )
    p.append(svg_vert_ci_plot(151, 637, 45, 42))
    p.append('<text x="174" y="694" text-anchor="middle" class="sans" font-size="13.2">K &#8805; 2</text>')
    p.append('<text x="174" y="711" text-anchor="middle" class="sans" font-size="13.2">Val Splits</text>')
    p.append(
        '<text x="218" y="667" text-anchor="middle" class="sans" font-weight="700" font-size="21">+</text>'
    )
    p.append(
        '<text x="234" y="669" class="math" font-size="15.5">'
        '<tspan font-style="italic">U</tspan>(<tspan font-style="italic">h</tspan>) =</text>'
        '<text x="307" y="655" text-anchor="middle" class="math" font-size="15.0">&#916;</text>'
        f'<line x1="286" y1="664" x2="328" y2="664" stroke="{INK}" stroke-width="1.35"/>'
        '<text x="307" y="679" text-anchor="middle" class="math" font-size="14.2">'
        '<tspan font-style="italic">&#963;</tspan>&#770; + <tspan font-style="italic">&#949;</tspan><tspan dy="3" font-size="10.0">0</tspan></text>'
        '<text x="334" y="669" class="math" font-size="15.2">+ <tspan font-style="italic">&#947;</tspan>'
        '<tspan class="sans" font-size="14.0">Nov</tspan><tspan dy="3" font-size="10.2">&#8869;</tspan>'
        '<tspan dy="-3"> &#8722; </tspan><tspan font-style="italic">C</tspan></text>'
    )

    p.append(arrow_h(439, 464, 578))

    # -------------------- C2: Execution & Cold Review (W2 - W3) --------------------
    p.append(
        stage_card(
            467, 412, 410, 322, "C2: Execution & Cold Review (W2 - W3)", "CASH Self-Healing & THEMIS Ratchet"
        )
    )

    p.append(solid_box(482, 477, 381, 118, title="CASH Self-Healing (W2)", title_y_off=23, title_size=16.5))
    p.append(svg_ast_tree(530, 535, scale=0.98, test_y_badge=False))
    p.append('<text x="530" y="577" text-anchor="middle" class="sans" font-size="13.8">AST Hygiene</text>')
    p.append(arrow_h(564, 586, 535, sw=1.85, head=6.8))
    p.append(cel_card(590, 514, 70, 40, rx=6.5, fill="#f2f6fa"))
    p.append(
        '<text x="625" y="531" text-anchor="middle" class="sans" font-weight="500" font-size="12.8">M0 Probe</text>'
    )
    p.append(
        '<text x="625" y="547" text-anchor="middle" class="sans" font-weight="500" font-size="12.8">(3s)</text>'
    )
    p.append(arrow_h(664, 686, 535, sw=1.85, head=6.8))
    p.append(svg_auditor_gear(710, 536))
    p.append('<text x="710" y="571" text-anchor="middle" class="sans" font-size="13.4">Cold Auditor</text>')
    p.append(arrow_h(734, 756, 535, sw=1.85, head=6.8))
    p.append(cel_card(760, 514, 98, 40, rx=6.5, fill="#f2f6fa"))
    p.append(
        '<text x="809" y="531" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">Sandbox / SSH</text>'
    )
    p.append(
        '<text x="809" y="547" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">GPU Multi-Run</text>'
    )

    p.append(
        dashed_box(482, 608, 381, 113, title="THEMIS 2-Thread Review (W3)", title_y_off=23, title_size=16.5)
    )
    p.append(svg_brick_wall(500, 654, w=36, h=24, flame=True))
    p.append(
        '<text x="548" y="669" text-anchor="middle" class="sans" font-weight="700" font-size="20">+</text>'
    )
    p.append(svg_snowflake(577, 662, r=19.0, halo=False, outlined=False))
    p.append(
        '<text x="548" y="696" text-anchor="middle" class="sans" font-weight="500" font-size="12.8">UUID4,</text>'
    )
    p.append(
        '<text x="548" y="712" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">'
        'Fam<tspan dy="3" font-size="9.8">&#8869;</tspan><tspan dy="-3"> &#8800; Fam</tspan>'
        '<tspan dy="3" font-size="9.8">exec</tspan></text>'
    )
    p.append(arrow_h(606, 634, 668, sw=1.85, head=6.8))
    p.append(
        '<text x="683" y="655" text-anchor="middle" class="sans" font-weight="500" font-size="13.0">T1 Hostile Probe</text>'
    )
    p.append(
        '<text x="683" y="671" text-anchor="middle" class="sans" font-weight="700" font-size="13.0">+</text>'
    )
    p.append(
        '<text x="683" y="687" text-anchor="middle" class="sans" font-weight="500" font-size="13.0">T2 Blind AC</text>'
    )
    p.append(
        '<text x="683" y="703" text-anchor="middle" class="sans" font-weight="500" font-size="13.0">(&lt; 4 GPU-h)</text>'
    )
    p.append(arrow_h(732, 758, 668, sw=1.85, head=6.8))
    p.append(svg_staircase_plot(768, 637, w=82, h=55, axis_arrows=True))
    p.append(
        '<text x="807" y="708" text-anchor="middle" class="sans" font-weight="500" font-size="12.5">'
        'val<tspan dy="3" class="math" font-style="italic" font-size="9.8">t</tspan>'
        '<tspan dy="-3"> &#8805; val</tspan><tspan dy="3" class="math" font-style="italic" font-size="9.6">t&#8722;1</tspan>'
        '<tspan dy="-3"> + 1e-4</tspan></text>'
    )

    p.append(arrow_h(878, 904, 578))

    # -------------------- C3: Assurance & Lifecycle (W4 - W7) --------------------
    p.append(
        stage_card(
            907, 412, 410, 322, "C3: Assurance & Lifecycle (W4 - W7)", "ARGUS / ECAC-5 & Dual-Surface Studio"
        )
    )

    p.append(dashed_box(922, 469, 381, 138, title="ARGUS / ECAC-5 Cascade", title_y_off=23, title_size=16.5))
    layers_15d = [
        ("L1: Eval Integrity", "#375578", "#1d314a", "#ffffff"),
        ("L2: Welch-Holm Lineage", "#f49682", "#8f4335", INK),
        ("L3: Span Numeric Parity", "#8ccad6", "#376d78", INK),
        ("L4: 3-Axis Citation", "#f9c675", "#8c611e", INK),
        ("L5: 2-Thread Kill & Ledger", "#a1cbab", "#436e4d", INK),
    ]
    for idx, (lbl, fc, sc, tc) in enumerate(layers_15d):
        p.append(
            pill(
                998,
                500 + idx * 20.5,
                228,
                17.2,
                lbl,
                fill=fc,
                stroke=sc,
                text_color=tc,
                rx=4.2,
                font_size=12.0,
                weight="500",
                hi_opacity=0.22,
                align="middle",
            )
        )

    # Lineage-Locked Delivery & Harness (W4 -> W5 -> W6 -> W7 + zero white foam!)
    p.append(
        solid_box(
            922, 618, 381, 99, title="Lineage-Locked Delivery &amp; Harness", title_y_off=22, title_size=16.5
        )
    )
    w_cards = [
        (938, "W4:", "LaTeX"),
        (1033, "W5:", "Rebuttal"),
        (1128, "W6:", "Port"),
        (1223, "W7:", "Talk"),
    ]
    for idx, (wx, l1, l2) in enumerate(w_cards):
        p.append(cel_card(wx, 650, 67, 39, rx=6.0, fill="#f1f5f9"))
        p.append(
            f'<text x="{wx + 33.5}" y="666" text-anchor="middle" class="sans" font-weight="700" font-size="12.6">{l1}</text>'
        )
        p.append(
            f'<text x="{wx + 33.5}" y="681" text-anchor="middle" class="sans" font-weight="400" font-size="12.4">{l2}</text>'
        )
        if idx < 3:
            p.append(arrow_h(wx + 69, wx + 93, 669.5, sw=1.8, head=6.5))
    p.append(svg_circle_arrow_badge(1289, 649, 12.0, direction="up"))
    p.append(
        '<text x="1112.5" y="707" text-anchor="middle" class="sans" font-weight="500" font-size="12.6">CLI | SSE Studio | 14 SKILL.md | MCP</text>'
    )

    return svg_document("\n  ".join(p))

"""Shared 2-tone cel-shaded vector SVG primitives & editorial typography for ONEIROS (15a-15d).

All coordinates operate in the logical 1344 x 756 (16:9) design grid, rendered by Chrome Skia at
device_scale_factor=4 to 5376 x 3024 (600 DPI) PNGs and true infinite-resolution vector PDFs.
Every gray, off-white, and pastel surface uses pure vector fills with crisp 2-tone cel highlights,
eliminating all raster upscaling blur, Lanczos white-foam halos, and twin-icon asymmetry.
"""

from __future__ import annotations

import html
import math

INK = "#18212f"
INK_SOFT = "#334155"
MUTED_BORDER = "#7c8794"
DASH_OUTER = "#8b95a1"
CARD_GRAY = "#f2f6fa"
CARD_GRAY_HI = "#ffffff"
CARD_GRAY_SH = "#e3ebf3"
CARD_BORDER = "#243041"


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def svg_document(body: str, extra_defs: str = "") -> str:
    """Wrap 1344x756 SVG content in a print-exact HTML document for Chrome Skia 4x + Vector PDF."""
    return f"""<!doctype html>
<html>
<head>
<meta charset="utf-8"/>
<style>
  @page {{
    size: 8.96in 5.04in;
    margin: 0;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  html, body {{
    margin: 0;
    padding: 0;
    width: 1344px;
    height: 756px;
    overflow: hidden;
    background: #ffffff;
  }}
  svg {{
    width: 1344px;
    height: 756px;
    display: block;
    shape-rendering: geometricPrecision;
    text-rendering: geometricPrecision;
  }}
  .sans {{
    font-family: 'Roboto Condensed', 'Roboto', 'Liberation Sans', sans-serif;
  }}
  .sans-wide {{
    font-family: 'Roboto', 'Liberation Sans', sans-serif;
  }}
  .mono {{
    font-family: 'DejaVu Sans Mono', 'Liberation Mono', monospace;
  }}
  .math {{
    font-family: 'STIXGeneral', 'STIX', 'Latin Modern Roman', 'Liberation Serif', serif;
  }}
</style>
</head>
<body>
<svg viewBox="0 0 1344 756" width="1344" height="756" fill="{INK}" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="soft-shadow" x="-8%" y="-8%" width="118%" height="122%">
      <feDropShadow dx="0" dy="1.8" stdDeviation="1.8" flood-color="#0f172a" flood-opacity="0.08"/>
    </filter>
    {svg_shared_defs()}
    {extra_defs}
  </defs>
  <rect x="0" y="0" width="1344" height="756" fill="#ffffff"/>
  {body}
</svg>
</body>
</html>"""


def svg_shared_defs() -> str:
    """Reusable markers and bilaterally symmetric vector brain symbol."""
    # Symmetrical left/right brain hemisphere paths centered at (0, 0) with clean central fissure
    left_hemi = (
        '<path d="M -1.75,-14.8 '
        "C -7.6,-16.8 -13.6,-13.4 -14.3,-8.0 "
        "C -17.9,-6.0 -18.5,-0.5 -15.6,3.1 "
        "C -17.6,7.5 -15.2,13.1 -10.3,14.5 "
        'C -8.1,17.3 -2.5,17.1 -1.75,13.5 Z" '
        f'fill="#f2f6fc" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>'
        # Crisp anatomical gyri folds (smooth vector arcs with generous internal clearance)
        f'<path d="M -14.0,-7.8 C -10.3,-7.5 -8.0,-5.6 -6.2,-3.6" fill="none" stroke="{INK}" stroke-width="1.55" stroke-linecap="round"/>'
        f'<path d="M -15.3,2.9 C -11.3,2.7 -8.6,1.1 -5.8,1.7" fill="none" stroke="{INK}" stroke-width="1.55" stroke-linecap="round"/>'
        f'<path d="M -8.8,-11.5 C -6.5,-9.8 -5.9,-7.4 -7.5,-5.5" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
        f'<path d="M -9.9,10.3 C -7.2,9.5 -5.6,7.4 -6.9,5.1" fill="none" stroke="{INK}" stroke-width="1.5" stroke-linecap="round"/>'
    )
    return f"""
    <g id="brain-core">
      {left_hemi}
      <g transform="scale(-1, 1)">
        {left_hemi}
      </g>
    </g>
    """


# ---------------------------------------------------------------------------
# Containers, Frames, Pills, Typography & Arrows
# ---------------------------------------------------------------------------


def outer_dashed_frame(x: float, y: float, w: float, h: float, rx: float = 20) -> str:
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="none" stroke="{DASH_OUTER}" stroke-width="2.2" '
        'stroke-dasharray="10 7" stroke-linecap="round"/>'
    )


def stage_card(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    subtitle: str,
    rx: float = 18,
    title_size: float = 19.5,
    sub_size: float = 15.8,
) -> str:
    cx = x + w / 2.0
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="#ffffff" stroke="{MUTED_BORDER}" stroke-width="2.3"/>'
        f'<text x="{cx}" y="{y + 27}" text-anchor="middle" class="sans" font-weight="700" font-size="{title_size}">{esc(title)}</text>'
        f'<text x="{cx}" y="{y + 48}" text-anchor="middle" class="sans" font-weight="400" font-size="{sub_size}">{esc(subtitle)}</text>'
    )


def solid_box(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str = "",
    rx: float = 13,
    stroke: str = "#111827",
    sw: float = 2.6,
    fill: str = "#ffffff",
    title_y_off: float = 25,
    title_size: float = 17.5,
    shadow: bool = False,
) -> str:
    flt = ' filter="url(#soft-shadow)"' if shadow else ""
    t_svg = (
        f'<text x="{x + w / 2.0}" y="{y + title_y_off}" text-anchor="middle" class="sans" '
        f'font-weight="700" font-size="{title_size}">{title}</text>'
        if title
        else ""
    )
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{flt}/>{t_svg}'
    )


def dashed_box(
    x: float,
    y: float,
    w: float,
    h: float,
    title: str = "",
    rx: float = 12,
    stroke: str = "#222e3c",
    sw: float = 1.85,
    dash: str = "6.5 4.8",
    title_y_off: float = 23,
    title_size: float = 16.8,
) -> str:
    t_svg = (
        f'<text x="{x + w / 2.0}" y="{y + title_y_off}" text-anchor="middle" class="sans" '
        f'font-weight="700" font-size="{title_size}">{title}</text>'
        if title
        else ""
    )
    return (
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" '
        f'fill="#ffffff" stroke="{stroke}" stroke-width="{sw}" '
        f'stroke-dasharray="{dash}" stroke-linecap="round"/>{t_svg}'
    )


def cel_card(
    x: float,
    y: float,
    w: float,
    h: float,
    rx: float = 8,
    fill: str = "#eff4f9",
    hi: str = "#ffffff",
    stroke: str = INK,
    sw: float = 1.85,
    shadow: bool = False,
) -> str:
    """Clean uniform single-tone vector card with zero white foam, blotches, or color bands."""
    _ = hi
    flt = ' filter="url(#soft-shadow)"' if shadow else ""
    return (
        f"<g{flt}>"
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
        "</g>"
    )


def pill(
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    fill: str,
    stroke: str,
    text_color: str = INK,
    rx: float = 6.5,
    font_size: float = 13.5,
    weight: str = "500",
    hi_opacity: float = 0.0,
    align: str = "middle",
    pad_x: float = 12.0,
) -> str:
    _ = hi_opacity
    tx = (x + w / 2.0) if align == "middle" else (x + pad_x)
    return (
        "<g>"
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="1.65"/>'
        f'<text x="{tx}" y="{y + h / 2.0 + font_size * 0.35}" text-anchor="{align}" class="sans" font-weight="{weight}" font-size="{font_size}" fill="{text_color}">{label}</text>'
        "</g>"
    )


def arrow_h(
    x1: float,
    x2: float,
    y: float,
    color: str = INK,
    sw: float = 2.3,
    head: float = 8.5,
    bidir: bool = False,
) -> str:
    d = 1.0 if x2 >= x1 else -1.0
    lx2 = x2 - d * (head * 0.78)
    lx1 = (x1 + d * (head * 0.78)) if bidir else x1
    p_end = f"{x2},{y} {x2 - d * head},{y - head * 0.62} {x2 - d * head},{y + head * 0.62}"
    s = f'<line x1="{lx1}" y1="{y}" x2="{lx2}" y2="{y}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
    s += f'<polygon points="{p_end}" fill="{color}"/>'
    if bidir:
        p_start = f"{x1},{y} {x1 + d * head},{y - head * 0.62} {x1 + d * head},{y + head * 0.62}"
        s += f'<polygon points="{p_start}" fill="{color}"/>'
    return s


def arrow_line(
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    color: str = "#2a3748",
    sw: float = 2.0,
    head: float = 8.0,
    dashed: bool = False,
) -> str:
    ang = math.atan2(y2 - y1, x2 - x1)
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    lx2, ly2 = x2 - ux * head * 0.75, y2 - uy * head * 0.75
    bx, by = x2 - ux * head, y2 - uy * head
    hw = head * 0.62
    pts = f"{x2:.2f},{y2:.2f} {bx + nx * hw:.2f},{by + ny * hw:.2f} {bx - nx * hw:.2f},{by - ny * hw:.2f}"
    d_attr = ' stroke-dasharray="4.5 3.8"' if dashed else ""
    return (
        f'<line x1="{x1}" y1="{y1}" x2="{lx2:.2f}" y2="{ly2:.2f}" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{d_attr}/>'
        f'<polygon points="{pts}" fill="{color}"/>'
    )


def curved_arrow(
    x1: float,
    y1: float,
    cx: float,
    cy: float,
    x2: float,
    y2: float,
    color: str = "#243242",
    sw: float = 2.2,
    head: float = 8.2,
) -> str:
    ang = math.atan2(y2 - cy, x2 - cx)
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    px2, py2 = x2 - ux * head * 0.68, y2 - uy * head * 0.68
    bx, by = x2 - ux * head, y2 - uy * head
    hw = head * 0.60
    pts = f"{x2:.2f},{y2:.2f} {bx + nx * hw:.2f},{by + ny * hw:.2f} {bx - nx * hw:.2f},{by - ny * hw:.2f}"
    return (
        f'<path d="M {x1},{y1} Q {cx},{cy} {px2:.2f},{py2:.2f}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"/>'
        f'<polygon points="{pts}" fill="{color}"/>'
    )


# ---------------------------------------------------------------------------
# Bespoke 2-Tone Cel-Shaded Editorial SVG Icons
# ---------------------------------------------------------------------------


def svg_folded_doc(
    x: float,
    y: float,
    w: float,
    h: float,
    fold: float = 15.0,
    rx: float = 5.5,
    fill: str = "#f3f7fb",
    flap_fill: str = "#d9e3ee",
    stroke: str = INK,
    sw: float = 2.0,
    inner_svg: str = "",
) -> str:
    """Geometrically exact folded-corner document sheet with uniform spotless fill."""
    x1, y1 = x + w, y + h
    fx, fy = x1 - fold, y + fold
    fr = min(3.8, fold * 0.28)
    body_path = (
        f"M {x + rx},{y} H {fx} L {x1},{fy} V {y1 - rx} "
        f"Q {x1},{y1} {x1 - rx},{y1} H {x + rx} "
        f"Q {x},{y1} {x},{y1 - rx} V {y + rx} Q {x},{y} {x + rx},{y} Z"
    )
    flap_path = f"M {fx},{y} V {fy - fr} Q {fx},{fy} {fx + fr},{fy} H {x1} Z"
    return (
        "<g>"
        f'<path d="{body_path}" fill="{fill}"/>'
        f"{inner_svg}"
        f'<path d="{body_path}" fill="none" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        f'<path d="{flap_path}" fill="{flap_fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"/>'
        "</g>"
    )


def svg_stacked_folded_docs(
    x: float,
    y: float,
    w: float,
    h: float,
    lines: list[str],
    fold: float = 16.0,
    font_size: float = 14.8,
) -> str:
    """3-sheet stacked folded-corner manuscript bundle (#1 Claim.. or Paper W4..) + zero foam."""
    dx, dy = 7.5, 7.5
    s = svg_folded_doc(x + 2 * dx, y - 2 * dy, w, h, fold=fold, fill="#dfe7f0", flap_fill="#cbd6e3", sw=1.85)
    s += svg_folded_doc(x + dx, y - dy, w, h, fold=fold, fill="#e8eff6", flap_fill="#d2dde9", sw=1.9)
    txt = ""
    line_step = (h - 28.0) / max(1, len(lines))
    y_start = y + 23.0 + (4.0 if len(lines) == 3 else 0.0)
    for idx, lbl in enumerate(lines):
        ly = y_start + idx * line_step
        txt += (
            f'<text x="{x + 11.5}" y="{ly:.1f}" class="sans" font-weight="500" '
            f'font-size="{font_size}">{esc(lbl)}</text>'
        )
    s += svg_folded_doc(x, y, w, h, fold=fold, fill="#f4f8fc", flap_fill="#dce5ef", sw=2.05, inner_svg=txt)
    return s


def svg_circle_arrow_badge(cx: float, cy: float, r: float, direction: str = "down") -> str:
    """Cel-shaded coral-red (down) or sage-green (up) circular arrow badge."""
    if direction == "down":
        fill, hi = "#ea7e78", "#f6aba6"
        pts = (
            f"{cx - 3.6},{cy - 8.5} {cx + 3.6},{cy - 8.5} {cx + 3.6},{cy + 1.0} "
            f"{cx + 7.8},{cy + 1.0} {cx},{cy + 9.4} {cx - 7.8},{cy + 1.0} {cx - 3.6},{cy + 1.0}"
        )
    else:
        fill, hi = "#86bf96", "#b2dbb8"
        pts = (
            f"{cx},{cy - 9.4} {cx + 7.8},{cy - 1.0} {cx + 3.6},{cy - 1.0} "
            f"{cx + 3.6},{cy + 8.5} {cx - 3.6},{cy + 8.5} {cx - 3.6},{cy - 1.0} {cx - 7.8},{cy - 1.0}"
        )
    return (
        "<g>"
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="2.05"/>'
        f'<path d="M {cx - r * 0.68},{cy - r * 0.25} A {r * 0.74},{r * 0.74} 0 0 1 {cx + r * 0.45},{cy - r * 0.62}" '
        'fill="none" stroke="' + hi + '" stroke-width="2.4" stroke-linecap="round"/>'
        f'<polygon points="{pts}" fill="#ffffff" stroke="{INK}" stroke-width="1.85" stroke-linejoin="round"/>'
        "</g>"
    )


def svg_stacked_corpus_15a(x: float, y: float) -> str:
    """15a top-left stacked 3-sheet academic paper thumbnail with crisp vector mini line plots."""
    w, h = 72.0, 96.0
    s = ""
    for k, bg in ((2, "#e1e8f0"), (1, "#ebf0f6")):
        ox, oy = x + k * 6.0, y - k * 5.5
        s += f'<rect x="{ox}" y="{oy}" width="{w}" height="{h}" rx="3" fill="{bg}" stroke="{INK}" stroke-width="1.85"/>'
    # Front sheet
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#f8fafc" stroke="{INK}" stroke-width="2.0"/>'
    s += f'<rect x="{x + 8}" y="{y + 9}" width="55" height="4.2" rx="1.8" fill="#64748b"/>'
    s += f'<rect x="{x + 8}" y="{y + 16}" width="44" height="3.4" rx="1.5" fill="#94a3b8"/>'
    # Left column lines + crisp bottom-left framed mini dual-curve plot
    for i, lw in enumerate((25, 25, 25, 16, 25, 25)):
        s += f'<rect x="{x + 8}" y="{y + 26 + i * 5.5}" width="{lw}" height="2.4" rx="1.1" fill="#94a3b8"/>'
    px, py, pw, ph = x + 8, y + 61, 26, 21
    s += f'<rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="2.2" fill="#eef3f8" stroke="#94a3b8" stroke-width="1.1"/>'
    s += f'<polyline points="{px + 3},{py + 16} {px + 9},{py + 11} {px + 15},{py + 8} {px + 20},{py + 12} {px + 23},{py + 5}" fill="none" stroke="#dc6b5a" stroke-width="1.35" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<polyline points="{px + 3},{py + 17} {px + 9},{py + 13} {px + 15},{py + 14} {px + 20},{py + 9} {px + 23},{py + 6}" fill="none" stroke="#3b5b82" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>'
    # Right column lines + crisp mini axes & 3-node trend line
    for i in range(3):
        s += f'<rect x="{x + 39}" y="{y + 26 + i * 5.5}" width="25" height="2.4" rx="1.1" fill="#94a3b8"/>'
    gx, gy = x + 40, y + 46
    s += f'<polyline points="{gx},{gy} {gx},{gy + 20} {gx + 24},{gy + 20}" fill="none" stroke="#475569" stroke-width="1.35" stroke-linecap="round"/>'
    s += f'<polyline points="{gx + 3},{gy + 16} {gx + 9},{gy + 9} {gx + 15},{gy + 14} {gx + 22},{gy + 4}" fill="none" stroke="#334155" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<circle cx="{gx + 22}" cy="{gy + 4}" r="1.7" fill="#ffffff" stroke="#334155" stroke-width="1.2"/>'
    for i in range(3):
        s += f'<rect x="{x + 39}" y="{y + 71 + i * 5.5}" width="{25 if i < 2 else 18}" height="2.4" rx="1.1" fill="#94a3b8"/>'
    return s


def svg_stacked_corpus_15d(x: float, y: float) -> str:
    """15d top-left 4-sheet OpenAlex/arXiv/S2 literature fan with razor-sharp mini line & bar charts."""
    s = ""
    # Back-left tilted sheet
    s += (
        f'<g transform="rotate(-4.5 {x + 26} {y + 50})">'
        f'<rect x="{x - 8}" y="{y - 10}" width="54" height="82" rx="3" fill="#edf2f7" stroke="#475569" stroke-width="1.7"/>'
        f'<rect x="{x - 1}" y="{y - 2}" width="36" height="3.5" rx="1.5" fill="#94a3b8"/>'
        f'<rect x="{x - 1}" y="{y + 5}" width="26" height="2.6" rx="1.2" fill="#cbd5e1"/>'
        "</g>"
    )
    # Back-right upright sheet
    bx, by = x + 44, y - 12
    s += f'<rect x="{bx}" y="{by}" width="54" height="80" rx="3" fill="#edf2f7" stroke="#475569" stroke-width="1.7"/>'
    for i in range(4):
        s += f'<rect x="{bx + 7}" y="{by + 8 + i * 5.5}" width="40" height="2.6" rx="1.2" fill="#94a3b8"/>'

    # Front-left sheet: title + square framed upward line chart + crisp math L(theta) <= tau + text lines
    flx, fly, flw, flh = x + 2, y + 6, 55.0, 82.0
    s += f'<rect x="{flx}" y="{fly}" width="{flw}" height="{flh}" rx="3" fill="#f8fafc" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<rect x="{flx + 6}" y="{fly + 7}" width="42" height="3.6" rx="1.5" fill="#64748b"/>'
    s += f'<rect x="{flx + 6}" y="{fly + 13}" width="32" height="2.6" rx="1.2" fill="#94a3b8"/>'
    # Mini framed chart top-left
    cx0, cy0, cw, ch = flx + 6, fly + 21, 18.5, 18.5
    s += f'<rect x="{cx0}" y="{cy0}" width="{cw}" height="{ch}" rx="2" fill="#e6eef6" stroke="#334155" stroke-width="1.35"/>'
    s += f'<polyline points="{cx0 + 2.5},{cy0 + 14.5} {cx0 + 7.2},{cy0 + 9.5} {cx0 + 11.2},{cy0 + 12.0} {cx0 + 15.8},{cy0 + 4.5}" fill="none" stroke="{INK}" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<polygon points="{cx0 + 16.6},{cy0 + 3.4} {cx0 + 13.6},{cy0 + 4.6} {cx0 + 15.9},{cy0 + 6.5}" fill="{INK}"/>'
    # Right-column lines + crisp L(theta) <= tau equation
    for i in range(4):
        s += (
            f'<rect x="{flx + 28}" y="{fly + 21.5 + i * 4.8}" width="21" height="2.2" rx="1" fill="#94a3b8"/>'
        )
    s += (
        f'<text x="{flx + 38.5}" y="{fly + 50.5}" text-anchor="middle" class="math" '
        'font-style="italic" font-size="7.6" fill="#1e293b">L(&#952;) &#8804; &#964;</text>'
    )
    for i in range(6):
        s += f'<rect x="{flx + 6}" y="{fly + 44 + i * 5.4}" width="18" height="2.2" rx="1" fill="#94a3b8"/>'
    for i in range(4):
        s += (
            f'<rect x="{flx + 28}" y="{fly + 55.2 + i * 5.4}" width="21" height="2.2" rx="1" fill="#94a3b8"/>'
        )

    # Front-right sheet: title + razor-sharp mini L-axis line plot + razor-sharp 3-color bar chart + bottom lines
    frx, fry, frw, frh = x + 63, y + 6, 56.0, 82.0
    s += f'<rect x="{frx}" y="{fry}" width="{frw}" height="{frh}" rx="3" fill="#f8fafc" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<rect x="{frx + 6}" y="{fry + 7}" width="44" height="3.4" rx="1.5" fill="#64748b"/>'
    for i in range(3):
        s += f'<rect x="{frx + 6}" y="{fry + 13.5 + i * 4.8}" width="44" height="2.2" rx="1" fill="#94a3b8"/>'
    # Left mini line chart
    lx, ly = frx + 6.5, fry + 31.0
    s += f'<polyline points="{lx},{ly} {lx},{ly + 19} {lx + 19},{ly + 19}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<polyline points="{lx + 2.2},{ly + 16.2} {lx + 7.5},{ly + 10.5} {lx + 11.5},{ly + 12.6} {lx + 17.2},{ly + 4.2}" fill="none" stroke="#2c5282" stroke-width="1.55" stroke-linecap="round" stroke-linejoin="round"/>'
    s += f'<polygon points="{lx + 18.0},{ly + 3.0} {lx + 15.0},{ly + 4.4} {lx + 17.5},{ly + 6.2}" fill="#2c5282"/>'
    # Right mini 3-bar chart (teal, coral, amber — crisp vector rectangles with dark ink borders!)
    bx0, by0 = frx + 30.0, fry + 31.0
    s += f'<polyline points="{bx0},{by0} {bx0},{by0 + 19} {bx0 + 20.5},{by0 + 19}" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"/>'
    for bi, (bh_i, bcol) in enumerate(((8.5, "#69b7b9"), (12.8, "#e97d77"), (16.5, "#f3b462"))):
        rx_i = bx0 + 2.5 + bi * 5.8
        ry_i = by0 + 19.0 - bh_i
        s += f'<rect x="{rx_i}" y="{ry_i}" width="4.2" height="{bh_i}" rx="0.8" fill="{bcol}" stroke="{INK}" stroke-width="1.15"/>'
    # Bottom 2-column abstract lines
    for i in range(4):
        s += f'<rect x="{frx + 6}" y="{fry + 56 + i * 5.4}" width="19" height="2.2" rx="1" fill="#94a3b8"/>'
        s += f'<rect x="{frx + 29}" y="{fry + 56 + i * 5.4}" width="21" height="2.2" rx="1" fill="#94a3b8"/>'
    return s


def svg_paper_thumb_15c(x: float, y: float, w: float, h: float) -> str:
    """15c miniature two-column LaTeX paper page with crisp vector title & section bars."""
    s = f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="3" fill="#f9fbfd" stroke="#64748b" stroke-width="1.75" filter="url(#soft-shadow)"/>'
    cx = x + w / 2.0
    s += f'<rect x="{cx - w * 0.36}" y="{y + h * 0.08}" width="{w * 0.72}" height="3.4" rx="1.5" fill="#2d3a4c"/>'
    s += f'<rect x="{cx - w * 0.27}" y="{y + h * 0.145}" width="{w * 0.54}" height="2.8" rx="1.3" fill="#475569"/>'
    s += f'<rect x="{cx - w * 0.32}" y="{y + h * 0.21}" width="{w * 0.64}" height="2.0" rx="1" fill="#94a3b8"/>'
    col_w = w * 0.37
    lx, rx_c = x + w * 0.09, x + w * 0.54
    # Left column header + lines + subheader + lines
    s += f'<rect x="{lx}" y="{y + h * 0.30}" width="{col_w * 0.55}" height="2.5" rx="1.1" fill="#334155"/>'
    for i in range(6):
        s += f'<rect x="{lx}" y="{y + h * 0.355 + i * (h * 0.043)}" width="{col_w}" height="1.8" rx="0.8" fill="#cbd5e1"/>'
    s += f'<rect x="{lx}" y="{y + h * 0.64}" width="{col_w * 0.62}" height="2.5" rx="1.1" fill="#334155"/>'
    for i in range(5):
        s += f'<rect x="{lx}" y="{y + h * 0.695 + i * (h * 0.043)}" width="{col_w}" height="1.8" rx="0.8" fill="#cbd5e1"/>'
    # Right column lines + subheader + lines
    for i in range(6):
        s += f'<rect x="{rx_c}" y="{y + h * 0.30 + i * (h * 0.043)}" width="{col_w}" height="1.8" rx="0.8" fill="#cbd5e1"/>'
    s += f'<rect x="{rx_c}" y="{y + h * 0.59}" width="{col_w * 0.62}" height="2.5" rx="1.1" fill="#334155"/>'
    for i in range(6):
        s += f'<rect x="{rx_c}" y="{y + h * 0.645 + i * (h * 0.043)}" width="{col_w}" height="1.8" rx="0.8" fill="#cbd5e1"/>'
    return s


def svg_cylinder(x: float, y: float, w: float, h: float) -> str:
    """3-tier cel-shaded slate-blue database cylinder with 3 crisp indicator pills."""
    ry = h * 0.145
    cx = x + w / 2.0
    by0 = y + ry
    by1 = y + h - ry
    th = (by1 - by0) / 3.0
    cid = f"cyl-{int(x * 10)}-{int(y * 10)}"
    body_d = (
        f"M {x},{by0} V {by1} A {w / 2.0},{ry} 0 0 0 {x + w},{by1} V {by0} A {w / 2.0},{ry} 0 0 0 {x},{by0} Z"
    )
    s = f'<clipPath id="{cid}"><path d="{body_d}"/></clipPath>'
    s += f'<g clip-path="url(#{cid})">'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#9eb2c4"/>'
    s += f'<rect x="{x + w * 0.09}" y="{y}" width="{w * 0.16}" height="{h}" fill="#bcccd9"/>'
    s += f'<rect x="{x + w * 0.81}" y="{y}" width="{w * 0.19}" height="{h}" fill="#859bb0"/>'
    s += "</g>"
    # Outer bottom & vertical outlines
    s += f'<path d="M {x},{by0} V {by1} A {w / 2.0},{ry} 0 0 0 {x + w},{by1} V {by0}" fill="none" stroke="{INK}" stroke-width="1.95"/>'
    # Two intermediate tier rings
    for ti in (1, 2):
        yc = by0 + ti * th
        s += f'<path d="M {x},{yc} A {w / 2.0},{ry * 0.88} 0 0 0 {x + w},{yc}" fill="none" stroke="{INK}" stroke-width="1.75"/>'
    # Top lid + specular arc
    s += f'<ellipse cx="{cx}" cy="{by0}" rx="{w / 2.0}" ry="{ry}" fill="#d1dde7" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<path d="M {x + w * 0.16},{by0 - ry * 0.18} A {w * 0.34},{ry * 0.58} 0 0 1 {x + w * 0.82},{by0 - ry * 0.22}" fill="none" stroke="#f1f6fa" stroke-width="1.4" stroke-linecap="round"/>'
    # 3 crisp indicator pills
    dx = x + w * 0.77
    for ti in range(3):
        dy = by0 + (ti + 0.52) * th + ry * 0.38
        s += f'<rect x="{dx - 2.4}" y="{dy - 1.35}" width="4.8" height="2.7" rx="1.35" fill="{INK}"/>'
    return s


def svg_brain_chip(cx: float, cy: float, size: float = 52.0) -> str:
    """16-pin cel-shaded indigo neural IC chip with symmetric vector brain-core."""
    hs = size / 2.0
    pin_len = 7.5
    s = "<g>"
    # 4 pins on each of 4 sides
    offsets = [-0.58 * hs, -0.19 * hs, 0.19 * hs, 0.58 * hs]
    for off in offsets:
        s += f'<line x1="{cx + off}" y1="{cy - hs - pin_len}" x2="{cx + off}" y2="{cy - hs}" stroke="{INK}" stroke-width="2.15" stroke-linecap="round"/>'
        s += f'<line x1="{cx + off}" y1="{cy + hs}" x2="{cx + off}" y2="{cy + hs + pin_len}" stroke="{INK}" stroke-width="2.15" stroke-linecap="round"/>'
        s += f'<line x1="{cx - hs - pin_len}" y1="{cy + off}" x2="{cx - hs}" y2="{cy + off}" stroke="{INK}" stroke-width="2.15" stroke-linecap="round"/>'
        s += f'<line x1="{cx + hs}" y1="{cy + off}" x2="{cx + hs + pin_len}" y2="{cy + off}" stroke="{INK}" stroke-width="2.15" stroke-linecap="round"/>'
    # Chip housing with 2-tone cel highlight & shade
    s += f'<rect x="{cx - hs}" y="{cy - hs}" width="{size}" height="{size}" rx="8.5" fill="#757ecd"/>'
    s += f'<path d="M {cx - hs + 2},{cy + hs - 9} V {cy - hs + 7.5} Q {cx - hs + 2},{cy - hs + 2} {cx - hs + 7.5},{cy - hs + 2} H {cx + hs - 8}" fill="none" stroke="#9ea6e7" stroke-width="3.2" stroke-linecap="round"/>'
    s += f'<rect x="{cx - hs}" y="{cy - hs}" width="{size}" height="{size}" rx="8.5" fill="none" stroke="{INK}" stroke-width="2.2"/>'
    sc = (size / 52.0) * 0.96
    s += f'<use href="#brain-core" transform="translate({cx},{cy}) scale({sc:.3f})"/>'
    s += "</g>"
    return s


def svg_brain_hexagon(
    cx: float,
    cy: float,
    r: float = 31.0,
    fill: str = "#8a91dc",
    hi: str = "#aeb4ec",
    stroke: str = "#242954",
) -> str:
    """Pointy-top hexagon with identical bilaterally symmetric vector brain-core."""
    pts = []
    in_pts = []
    for k in range(6):
        ang = -math.pi / 2.0 + k * (math.pi / 3.0)
        pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
        in_pts.append((cx + (r - 3.2) * math.cos(ang), cy + (r - 3.2) * math.sin(ang)))
    p_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
    hi_svg = (
        f'<path d="M {in_pts[4][0]:.2f},{in_pts[4][1]:.2f} L {in_pts[5][0]:.2f},{in_pts[5][1]:.2f} '
        f'L {in_pts[0][0]:.2f},{in_pts[0][1]:.2f} L {in_pts[1][0]:.2f},{in_pts[1][1]:.2f}" '
        f'fill="none" stroke="{hi}" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
        if hi
        else ""
    )
    sc = (r / 31.0) * 0.95
    return (
        "<g>"
        f'<polygon points="{p_str}" fill="{fill}"/>'
        f"{hi_svg}"
        f'<polygon points="{p_str}" fill="none" stroke="{stroke}" stroke-width="2.15" stroke-linejoin="round"/>'
        f'<use href="#brain-core" transform="translate({cx},{cy}) scale({sc:.3f})"/>'
        "</g>"
    )


def svg_plain_hexagon(cx: float, cy: float, r: float = 22.0) -> str:
    """15a SOAR Executor Fam_A double-ring cel-shaded indigo hexagon emblem."""
    pts_out = " ".join(
        f"{cx + r * math.cos(-math.pi / 2 + k * math.pi / 3):.2f},{cy + r * math.sin(-math.pi / 2 + k * math.pi / 3):.2f}"
        for k in range(6)
    )
    ri = r * 0.56
    pts_in = " ".join(
        f"{cx + ri * math.cos(-math.pi / 2 + k * math.pi / 3):.2f},{cy + ri * math.sin(-math.pi / 2 + k * math.pi / 3):.2f}"
        for k in range(6)
    )
    return (
        "<g>"
        f'<polygon points="{pts_out}" fill="#767fd0" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
        f'<polygon points="{pts_in}" fill="#eef3fb" stroke="#4c549c" stroke-width="1.5" stroke-linejoin="round"/>'
        "</g>"
    )


def svg_dead_end_tree(
    cx: float,
    cy: float,
    scale: float = 1.0,
    dashed_modes: tuple[bool, bool, bool, bool] = (False, True, False, True),
) -> str:
    """Binary search tree with cel-shaded teal nodes and dashed coral dead-end leaf circles."""
    top = (cx, cy - 28 * scale)
    l1 = (cx - 21 * scale, cy - 2 * scale)
    r1 = (cx + 21 * scale, cy - 2 * scale)
    leaves = [
        (cx - 34 * scale, cy + 25 * scale, l1, dashed_modes[0]),
        (cx - 10 * scale, cy + 25 * scale, l1, dashed_modes[1]),
        (cx + 10 * scale, cy + 25 * scale, r1, dashed_modes[2]),
        (cx + 34 * scale, cy + 25 * scale, r1, dashed_modes[3]),
    ]
    rn = 8.4 * scale
    s = "<g>"
    for ch_x, ch_y in (l1, r1):
        s += f'<line x1="{top[0]}" y1="{top[1]}" x2="{ch_x}" y2="{ch_y}" stroke="{INK}" stroke-width="2.1"/>'
    for lx, ly, par, is_dead in leaves:
        col = "#c65a54" if is_dead else INK
        da = ' stroke-dasharray="3.5 2.8"' if is_dead else ""
        s += f'<line x1="{par[0]}" y1="{par[1]}" x2="{lx}" y2="{ly}" stroke="{col}" stroke-width="2.0"{da}/>'
    for nx, ny in (top, l1, r1):
        s += f'<circle cx="{nx}" cy="{ny}" r="{rn}" fill="#6ab7b9" stroke="{INK}" stroke-width="2.0"/>'
        s += f'<circle cx="{nx - rn * 0.28}" cy="{ny - rn * 0.28}" r="{rn * 0.34}" fill="#aee0e2"/>'
    for lx, ly, _par, is_dead in leaves:
        if is_dead:
            s += f'<circle cx="{lx}" cy="{ly}" r="{rn}" fill="#ffffff" stroke="#c65a54" stroke-width="2.0" stroke-dasharray="3.6 2.6"/>'
        else:
            s += f'<circle cx="{lx}" cy="{ly}" r="{rn}" fill="#6ab7b9" stroke="{INK}" stroke-width="2.0"/>'
            s += f'<circle cx="{lx - rn * 0.28}" cy="{ly - rn * 0.28}" r="{rn * 0.34}" fill="#aee0e2"/>'
    s += "</g>"
    return s


def svg_ast_tree(cx: float, cy: float, scale: float = 1.0, test_y_badge: bool = False) -> str:
    """CASH / L1 AST Static Analyzer tree with optional pink 'test_y' flagged node."""
    top = (cx, cy - 22 * scale)
    l1 = (cx - 18 * scale, cy - 2 * scale)
    r1 = (cx + 18 * scale, cy - 2 * scale)
    ll = (cx - 28 * scale, cy + 19 * scale)
    lr = (cx - 9 * scale, cy + 19 * scale)
    rl = (cx + 9 * scale, cy + 19 * scale)
    rr = (cx + 28 * scale, cy + 19 * scale)
    rn = 6.5 * scale
    s = "<g>"
    s += f'<line x1="{top[0]}" y1="{top[1]}" x2="{l1[0]}" y2="{l1[1]}" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<line x1="{top[0]}" y1="{top[1]}" x2="{r1[0]}" y2="{r1[1]}" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<line x1="{l1[0]}" y1="{l1[1]}" x2="{ll[0]}" y2="{ll[1]}" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<line x1="{l1[0]}" y1="{l1[1]}" x2="{lr[0]}" y2="{lr[1]}" stroke="{INK}" stroke-width="1.95"/>'
    if test_y_badge:
        s += f'<line x1="{r1[0]}" y1="{r1[1]}" x2="{r1[0] - 6 * scale}" y2="{cy + 14 * scale}" stroke="{INK}" stroke-width="1.95"/>'
        s += f'<line x1="{r1[0]}" y1="{r1[1]}" x2="{r1[0] + 6 * scale}" y2="{cy + 14 * scale}" stroke="{INK}" stroke-width="1.95"/>'
    else:
        s += f'<line x1="{r1[0]}" y1="{r1[1]}" x2="{rl[0]}" y2="{rl[1]}" stroke="{INK}" stroke-width="1.95"/>'
        s += f'<line x1="{r1[0]}" y1="{r1[1]}" x2="{rr[0]}" y2="{rr[1]}" stroke="{INK}" stroke-width="1.95"/>'
    nodes = [top, l1, r1, ll, lr] if test_y_badge else [top, l1, r1, ll, lr, rl, rr]
    for nx, ny in nodes:
        fill = "#5f8bb6" if (nx, ny) == top and not test_y_badge else "#9ed2d4"
        s += f'<circle cx="{nx}" cy="{ny}" r="{rn}" fill="{fill}" stroke="{INK}" stroke-width="1.9"/>'
        s += f'<circle cx="{nx - rn * 0.28}" cy="{ny - rn * 0.28}" r="{rn * 0.3}" fill="#ffffff" opacity="0.65"/>'
    if test_y_badge:
        bx, by, bw, bh = r1[0] - 19 * scale, cy + 12 * scale, 42 * scale, 16.5 * scale
        s += f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" rx="3.8" fill="#fae2e0" stroke="#b95652" stroke-width="1.6"/>'
        s += f'<text x="{bx + bw / 2}" y="{by + bh * 0.73}" text-anchor="middle" class="mono" font-weight="700" font-size="{10.2 * scale}">test_y</text>'
    s += "</g>"
    return s


def svg_code_window(
    x: float,
    y: float,
    w: float,
    h: float,
    filename: str = "train_eval.py",
    variant: str = "15a",
) -> str:
    """Crisp IDE editor window with traffic lights, numbered gutter, and test_y Peek highlight."""
    cid = f"cw-{variant}-{int(x)}"
    hdr_h = 15.0
    title_h = 17.5
    top_fill = "#576a7e" if variant == "15a" else "#cfd8e3"
    s = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7.5"/></clipPath>'
    s += f'<g clip-path="url(#{cid})">'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#f6f9fc"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{hdr_h}" fill="{top_fill}"/>'
    s += f'<line x1="{x}" y1="{y + hdr_h}" x2="{x + w}" y2="{y + hdr_h}" stroke="{INK}" stroke-width="1.6"/>'
    for idx, dc in enumerate(("#e46d64", "#eab854", "#66bc83")):
        s += f'<circle cx="{x + 9.5 + idx * 9.0}" cy="{y + hdr_h / 2}" r="2.8" fill="{dc}"/>'
    s += f'<text x="{x + 10}" y="{y + hdr_h + 13.0}" class="mono" font-weight="700" font-size="11.0">{esc(filename)}</text>'

    gy0 = y + hdr_h + title_h
    gx = x + 16.5
    if variant == "15a":
        # Alert pink band on line 5
        step = 8.7
        ly5 = gy0 + 4 * step
        s += f'<rect x="{x}" y="{ly5 - 5.6}" width="{w}" height="14.2" fill="#f9d7d5"/>'
        s += (
            f'<line x1="{gx}" y1="{gy0 - 4}" x2="{gx}" y2="{y + h - 5}" stroke="#cbd5e1" stroke-width="1.2"/>'
        )
        rows = [
            (1, [(0, 19, "#94a3b8")]),
            (2, [(0, 29, "#89a4c7"), (33, 41, "#d99b6c"), (78, 24, "#d99b6c"), (106, 18, "#82b99a")]),
            (3, [(11, 22, "#89a4c7"), (36, 22, "#64748b"), (61, 6, "#5bb5be"), (70, 14, "#82b99a")]),
            (4, [(15, 11, "#89a4c7")]),
            (5, []),
            (6, [(11, 24, "#89a4c7"), (39, 5, "#64748b"), (48, 5, "#94a3b8")]),
            (7, [(11, 24, "#89a4c7"), (39, 5, "#64748b"), (48, 26, "#d99b6c")]),
            (8, [(0, 19, "#94a3b8")]),
        ]
        for idx, (ln, segs) in enumerate(rows):
            ry = gy0 + idx * step + (3.0 if idx >= 5 else 0.0)
            if ln == 5:
                ry = ly5 + 1.4
            lcol = "#b44642" if ln == 5 else "#64748b"
            s += f'<text x="{x + 8.5}" y="{ry + 2.3}" text-anchor="middle" class="mono" font-weight="700" font-size="6.4" fill="{lcol}">{ln}</text>'
            for sx, sw_i, scol in segs:
                s += f'<rect x="{gx + 6 + sx}" y="{ry - 1.5}" width="{sw_i}" height="3.1" rx="1.5" fill="{scol}"/>'
        # Line 5 red left arrow + test_y Peek
        ay = ly5 + 1.4
        s += arrow_h(x + 69, x + 31, ay, color="#c8534c", sw=1.9, head=6.5)
        s += f'<text x="{x + 74}" y="{ay + 4.0}" class="sans" font-weight="600" font-size="12.0" fill="{INK}">test_y Peek</text>'
    else:
        # 15d run_exp.py: 6 lines, line 3 pink alert, L-arrow to test_y Peek
        ly3 = gy0 + 2 * 10.2
        s += f'<rect x="{x}" y="{ly3 - 5.2}" width="{w}" height="11.5" fill="#f9d7d5"/>'
        s += (
            f'<line x1="{gx}" y1="{gy0 - 4}" x2="{gx}" y2="{y + h - 6}" stroke="#cbd5e1" stroke-width="1.2"/>'
        )
        rows_d = [
            (1, [(0, 19, "#94a3b8")]),
            (2, [(8, 22, "#94a3b8"), (34, 15, "#94a3b8"), (53, 24, "#94a3b8"), (81, 8, "#94a3b8")]),
            (3, [(15, 30, "#c85b54"), (51, 11, "#c85b54"), (65, 11, "#c85b54")]),
            (4, [(15, 36, "#8fa4bd"), (55, 11, "#94a3b8"), (70, 5, "#94a3b8"), (79, 5, "#94a3b8")]),
            (5, [(8, 19, "#94a3b8")]),
            (6, [(0, 14, "#94a3b8")]),
        ]
        for idx, (ln, segs) in enumerate(rows_d):
            ry = gy0 + idx * 10.2
            lcol = "#b44642" if ln == 3 else "#64748b"
            s += f'<text x="{x + 8.5}" y="{ry + 2.4}" text-anchor="middle" class="mono" font-weight="700" font-size="6.4" fill="{lcol}">{ln}</text>'
            for sx, sw_i, scol in segs:
                s += f'<rect x="{gx + 6 + sx}" y="{ry - 1.5}" width="{sw_i}" height="3.1" rx="1.5" fill="{scol}"/>'
        # Crisp L-shaped arrow pointing right to 'test_y Peek'
        lx_a = x + 60.0
        ly_a = gy0 + 4.9 * 10.2 + 2.0
        s += f'<polyline points="{lx_a},{gy0 + 3.6 * 10.2} {lx_a},{ly_a} {lx_a + 18},{ly_a}" fill="none" stroke="{INK}" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round"/>'
        s += f'<polygon points="{lx_a + 23},{ly_a} {lx_a + 16.5},{ly_a - 3.6} {lx_a + 16.5},{ly_a + 3.6}" fill="{INK}"/>'
        s += f'<text x="{lx_a + 27}" y="{ly_a + 4.0}" class="sans" font-weight="500" font-size="11.8">test_y Peek</text>'
    s += "</g>"
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="7.5" fill="none" stroke="{INK}" stroke-width="1.95"/>'
    return s


def svg_cycle_nodes(cx: float, cy: float, r: float = 19.0) -> str:
    """4 coral nodes arranged on a clockwise loop with crisp arrowheads (Dead-End Amnesia)."""
    s = "<g>"
    for k in range(4):
        a1 = -math.pi / 2 + k * (math.pi / 2) + 0.34
        a2 = -math.pi / 2 + (k + 1) * (math.pi / 2) - 0.38
        x1, y1 = cx + r * math.cos(a1), cy + r * math.sin(a1)
        x2, y2 = cx + r * math.cos(a2), cy + r * math.sin(a2)
        s += f'<path d="M {x1:.2f},{y1:.2f} A {r},{r} 0 0 1 {x2:.2f},{y2:.2f}" fill="none" stroke="{INK}" stroke-width="1.85" stroke-linecap="round"/>'
        if k in (0, 2):
            tx, ty = -math.sin(a2), math.cos(a2)
            nx, ny = -ty, tx
            tip_x, tip_y = x2 + tx * 2.5, y2 + ty * 2.5
            bx, by = tip_x - tx * 5.8, tip_y - ty * 5.8
            s += f'<polygon points="{tip_x:.2f},{tip_y:.2f} {bx + nx * 3.5:.2f},{by + ny * 3.5:.2f} {bx - nx * 3.5:.2f},{by - ny * 3.5:.2f}" fill="{INK}"/>'
    for a in (-math.pi / 2, 0.0, math.pi / 2, math.pi):
        nx, ny = cx + r * math.cos(a), cy + r * math.sin(a)
        s += f'<circle cx="{nx:.2f}" cy="{ny:.2f}" r="5.3" fill="#ea7e78" stroke="{INK}" stroke-width="1.8"/>'
        s += f'<circle cx="{nx - 1.5:.2f}" cy="{ny - 1.5:.2f}" r="1.7" fill="#f7b2ad"/>'
    s += "</g>"
    return s


def svg_hardcover_book(x: float, y: float, w: float = 34.0, h: float = 44.0) -> str:
    """Cel-shaded slate hardcover book with white title plate and coral ribbon bookmark."""
    bh = h - 7.5
    return (
        "<g>"
        f'<rect x="{x}" y="{y}" width="{w}" height="{bh}" rx="3.2" fill="#8ea1b2" stroke="{INK}" stroke-width="1.95"/>'
        f'<rect x="{x + 3.5}" y="{y + 2}" width="3.5" height="{bh - 4}" fill="#abc0d2" opacity="0.65"/>'
        f'<rect x="{x + 9.5}" y="{y + 8}" width="{w - 15.5}" height="9.5" rx="1.5" fill="#f8fafc" stroke="{INK}" stroke-width="1.55"/>'
        # Pages block at bottom
        f'<path d="M {x + 3},{y + bh} H {x + w} V {y + h - 1.5} H {x + 4} A 3.5,3.5 0 0 1 {x},{y + bh + 2.5} V {y + bh - 1.5} Q {x},{y + bh} {x + 3},{y + bh} Z" fill="#ffffff" stroke="{INK}" stroke-width="1.85" stroke-linejoin="round"/>'
        f'<line x1="{x + 5}" y1="{y + bh + 3.0}" x2="{x + w - 2}" y2="{y + bh + 3.0}" stroke="#94a3b8" stroke-width="1.2"/>'
        # Coral bookmark ribbon
        f'<polygon points="{x + 8},{y + bh + 1} {x + 14.5},{y + bh + 1} {x + 14.5},{y + h + 4.5} {x + 11.25},{y + h + 1.8} {x + 8},{y + h + 4.5}" fill="#ea7e78" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
        "</g>"
    )


def svg_chat_bubbles(x: float, y: float, amber: bool = True) -> str:
    """Overlapping cel-shaded speech bubbles (Warm Self-Review / Zero-History Firewall)."""
    c_back = "#f0b467" if amber else "#dbe3ec"
    c_front = "#f6cf98" if amber else "#eef3f8"
    st = INK if amber else "#8b97a6"
    lc = INK if amber else "#94a3b8"
    return (
        "<g>"
        # Back right bubble
        f'<path d="M {x + 16},{y + 12} H {x + 44} Q {x + 48},{y + 12} {x + 48},{y + 16} V {y + 33} '
        f"Q {x + 48},{y + 37} {x + 44},{y + 37} H {x + 41} V {y + 44} L {x + 33},{y + 37} H {x + 20} "
        f'Q {x + 16},{y + 37} {x + 16},{y + 33} Z" fill="{c_back}" stroke="{st}" stroke-width="1.9" stroke-linejoin="round"/>'
        # Front left bubble
        f'<path d="M {x + 4},{y} H {x + 34} Q {x + 38},{y} {x + 38},{y + 4} V {y + 21} '
        f"Q {x + 38},{y + 25} {x + 34},{y + 25} H {x + 17} L {x + 9},{y + 32} V {y + 25} H {x + 4} "
        f'Q {x},{y + 25} {x},{y + 21} V {y + 4} Q {x},{y} {x + 4},{y} Z" fill="{c_front}" stroke="{st}" stroke-width="1.95" stroke-linejoin="round"/>'
        f'<line x1="{x + 7.5}" y1="{y + 8.5}" x2="{x + 29.5}" y2="{y + 8.5}" stroke="{lc}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<line x1="{x + 7.5}" y1="{y + 14.5}" x2="{x + 23.5}" y2="{y + 14.5}" stroke="{lc}" stroke-width="1.8" stroke-linecap="round"/>'
        "</g>"
    )


def svg_run_val_table(x: float, y: float, w: float = 48.0, h: float = 46.0) -> str:
    """3-row 'Run | Val' cel-shaded metric table."""
    cid = f"rvt-{int(x)}-{int(y)}"
    xm = x + w * 0.47
    rh = h / 4.0
    s = f'<clipPath id="{cid}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4.5"/></clipPath>'
    s += f'<g clip-path="url(#{cid})">'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#ffffff"/>'
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{rh}" fill="#e3eaf1"/>'
    s += "</g>"
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="4.5" fill="none" stroke="{INK}" stroke-width="1.75"/>'
    s += f'<line x1="{xm}" y1="{y}" x2="{xm}" y2="{y + h}" stroke="#475569" stroke-width="1.3"/>'
    for i in (1, 2, 3):
        s += f'<line x1="{x}" y1="{y + i * rh}" x2="{x + w}" y2="{y + i * rh}" stroke="#475569" stroke-width="1.3"/>'
    s += f'<text x="{(x + xm) / 2}" y="{y + rh * 0.73}" text-anchor="middle" class="sans" font-weight="700" font-size="7.8">Run</text>'
    s += f'<text x="{(xm + x + w) / 2}" y="{y + rh * 0.73}" text-anchor="middle" class="sans" font-weight="700" font-size="7.8">Val</text>'
    for idx, col in enumerate(("#da5e52", "#4c72a2", "#909eae")):
        yc = y + (idx + 1.5) * rh
        s += f'<text x="{(x + xm) / 2}" y="{yc + 2.7}" text-anchor="middle" class="sans" font-size="7.8">{idx + 1}</text>'
        s += f'<rect x="{xm + 5.0}" y="{yc - 1.3}" width="{w - (xm - x) - 10.0}" height="2.6" rx="1.3" fill="{col}"/>'
    return s


def svg_claim_circle(cx: float, cy: float, r: float, label: str, positive: bool = True) -> str:
    fill = "#5e7bbd" if positive else "#eb7874"
    hi = "#92aae0" if positive else "#f6aba8"
    return (
        "<g>"
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{INK}" stroke-width="1.95"/>'
        f'<path d="M {cx - r * 0.65},{cy - r * 0.25} A {r * 0.72},{r * 0.72} 0 0 1 {cx + r * 0.42},{cy - r * 0.62}" fill="none" stroke="{hi}" stroke-width="2.3" stroke-linecap="round"/>'
        f'<text x="{cx}" y="{cy + 5.2}" text-anchor="middle" class="sans" font-weight="700" font-size="15.5" fill="#ffffff">{esc(label)}</text>'
        "</g>"
    )


def svg_funnel(cx: float, cy: float, w: float = 34.0, h: float = 34.0) -> str:
    """Cel-shaded amber-gold filter funnel (Wiki Banlist Gate)."""
    ty = cy - h * 0.42
    by = cy + h * 0.50
    ny = cy + h * 0.08
    nw = 7.6
    return (
        "<g>"
        f'<polygon points="{cx - w / 2},{ty} {cx + w / 2},{ty} {cx + nw / 2},{ny} {cx + nw / 2},{by - 3.5} {cx - nw / 2},{by} {cx - nw / 2},{ny}" '
        f'fill="#f3b864" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>'
        f'<polygon points="{cx - w / 2 + 3.5},{ty + 2} {cx - 2},{ty + 2} {cx - 1.5},{ny} {cx - nw / 2 + 1.5},{ny}" fill="#fad69b" opacity="0.75"/>'
        f'<ellipse cx="{cx}" cy="{ty}" rx="{w / 2}" ry="4.0" fill="#fbd79e" stroke="{INK}" stroke-width="1.9"/>'
        "</g>"
    )


def svg_bipartite_net(cx: float, cy: float, scale: float = 1.0) -> str:
    """2 -> 3 -> 2 cel-shaded Cold Critic bipartite graph."""
    l1 = [(cx - 16 * scale, cy - 8 * scale), (cx - 16 * scale, cy + 8 * scale)]
    l2 = [(cx, cy - 16 * scale), (cx, cy), (cx, cy + 16 * scale)]
    l3 = [(cx + 16 * scale, cy - 8 * scale), (cx + 16 * scale, cy + 8 * scale)]
    s = "<g>"
    for ax, ay in l1:
        for bx, by in l2:
            s += f'<line x1="{ax}" y1="{ay}" x2="{bx}" y2="{by}" stroke="{INK}" stroke-width="1.55"/>'
    for bx, by in l2:
        for dx, dy in l3:
            s += f'<line x1="{bx}" y1="{by}" x2="{dx}" y2="{dy}" stroke="{INK}" stroke-width="1.55"/>'
    rn = 5.4 * scale
    for nodes, fill, hi in (
        (l1, "#6cbcc2", "#a8e0e4"),
        (l2, "#62b2c0", "#9edae2"),
        (l3, "#e67c6b", "#f6aea2"),
    ):
        for nx, ny in nodes:
            s += f'<circle cx="{nx}" cy="{ny}" r="{rn}" fill="{fill}" stroke="{INK}" stroke-width="1.65"/>'
            s += f'<circle cx="{nx - rn * 0.28}" cy="{ny - rn * 0.28}" r="{rn * 0.34}" fill="{hi}"/>'
    s += "</g>"
    return s


def svg_horiz_ci_plot(x: float, y: float, w: float = 54.0, h: float = 38.0) -> str:
    """15a K >= 2 Val Splits L-axis + 3 horizontal confidence-interval bars."""
    ax_x, ax_y = x + 4.0, y + h - 3.0
    s = f'<polyline points="{ax_x},{y + 2} {ax_x},{ax_y} {x + w - 2},{ax_y}" fill="none" stroke="{INK}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"/>'
    for fxa, fxb, fxm, fy in ((0.36, 0.86, 0.61, 0.23), (0.16, 0.58, 0.37, 0.50), (0.44, 0.90, 0.67, 0.76)):
        xa, xb, xm, yc = x + fxa * w, x + fxb * w, x + fxm * w, y + fy * h
        s += f'<line x1="{xa}" y1="{yc}" x2="{xb}" y2="{yc}" stroke="#2d3e52" stroke-width="1.55"/>'
        s += f'<line x1="{xa}" y1="{yc - 3.0}" x2="{xa}" y2="{yc + 3.0}" stroke="#2d3e52" stroke-width="1.55"/>'
        s += f'<line x1="{xb}" y1="{yc - 3.0}" x2="{xb}" y2="{yc + 3.0}" stroke="#2d3e52" stroke-width="1.55"/>'
        s += f'<circle cx="{xm}" cy="{yc}" r="2.9" fill="#4876a8" stroke="{INK}" stroke-width="1.35"/>'
    return s


def svg_vert_ci_plot(x: float, y: float, w: float = 44.0, h: float = 42.0) -> str:
    """15d K >= 2 Val Splits 3 vertical confidence-interval bars."""
    s = "<g>"
    for fx, fyt, fyb, fym in ((0.18, 0.28, 0.90, 0.59), (0.50, 0.16, 0.72, 0.44), (0.82, 0.06, 0.84, 0.36)):
        xc, yt, yb, ym = x + fx * w, y + fyt * h, y + fyb * h, y + fym * h
        s += f'<line x1="{xc}" y1="{yt}" x2="{xc}" y2="{yb}" stroke="{INK}" stroke-width="1.65"/>'
        s += f'<line x1="{xc - 4.0}" y1="{yt}" x2="{xc + 4.0}" y2="{yt}" stroke="{INK}" stroke-width="1.65"/>'
        s += f'<line x1="{xc - 4.0}" y1="{yb}" x2="{xc + 4.0}" y2="{yb}" stroke="{INK}" stroke-width="1.65"/>'
        s += f'<circle cx="{xc}" cy="{ym}" r="3.5" fill="#426690" stroke="{INK}" stroke-width="1.45"/>'
    s += "</g>"
    return s


def svg_diamond_quad(cx: float, cy: float, r: float = 21.0) -> str:
    """15a Cold Audit diamond graph with inner teal diamond + 4 perimeter nodes."""
    ri = r * 0.52
    s = "<g>"
    s += f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r} {cx - r},{cy}" fill="none" stroke="{INK}" stroke-width="1.9"/>'
    s += f'<polygon points="{cx},{cy - ri} {cx + ri},{cy} {cx},{cy + ri} {cx - ri},{cy}" fill="#6ab7b9" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
    for nx, ny in ((cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)):
        s += f'<circle cx="{nx}" cy="{ny}" r="3.8" fill="#6ab7b9" stroke="{INK}" stroke-width="1.7"/>'
    s += "</g>"
    return s


def svg_gear_wrench(cx: float, cy: float, r: float = 19.5) -> str:
    """15a Repair T_rep=3 cel-shaded slate gear + diagonal spanner wrench."""
    pts = []
    n = 8
    rm, ri = r * 0.76, r * 0.40
    for i in range(n):
        a0 = 2 * math.pi * i / n
        da = 2 * math.pi / (n * 4.0)
        for mult, rad in ((-1.35, rm), (-0.80, r), (0.80, r), (1.35, rm)):
            pts.append(
                f"{cx - 2 + rad * math.cos(a0 + mult * da):.2f},{cy - 2 + rad * math.sin(a0 + mult * da):.2f}"
            )
    s = "<g>"
    s += f'<polygon points="{" ".join(pts)}" fill="#b8c7d6" stroke="{INK}" stroke-width="1.85" stroke-linejoin="round"/>'
    s += f'<circle cx="{cx - 2}" cy="{cy - 2}" r="{ri}" fill="#ffffff" stroke="{INK}" stroke-width="1.8"/>'
    # Diagonal wrench overlaid at -42 deg
    s += (
        f'<g transform="translate({cx + 4},{cy + 4}) rotate(-44)">'
        f'<rect x="-15" y="-3.2" width="22" height="6.4" rx="3.0" fill="#cbd7e3" stroke="{INK}" stroke-width="1.75"/>'
        f'<path d="M 5,-6.8 A 7.0,7.0 0 1 1 5,6.8 L 5,3.0 L 10.5,3.0 L 10.5,-3.0 L 5,-3.0 Z" fill="#cbd7e3" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        "</g>"
    )
    s += "</g>"
    return s


def svg_auditor_gear(cx: float, cy: float) -> str:
    """15d Cold Auditor teal avatar + 8-tooth gear badge."""
    pts = []
    gx, gy, ro, rm, ri = cx + 12.0, cy + 12.5, 10.0, 7.4, 3.6
    for i in range(8):
        a0 = 2 * math.pi * i / 8.0
        da = 2 * math.pi / 32.0
        for mult, rad in ((-1.35, rm), (-0.80, ro), (0.80, ro), (1.35, rm)):
            pts.append(f"{gx + rad * math.cos(a0 + mult * da):.2f},{gy + rad * math.sin(a0 + mult * da):.2f}")
    return (
        "<g>"
        f'<path d="M {cx - 20},{cy + 19} A 17.5,17.5 0 0 1 {cx + 15},{cy + 19} Z" fill="#92ced6" stroke="{INK}" stroke-width="1.95" stroke-linejoin="round"/>'
        f'<polygon points="{cx - 6},{cy + 2.5} {cx - 2.5},{cy + 9} {cx + 1},{cy + 2.5}" fill="#daf2f5" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<ellipse cx="{cx - 2.5}" cy="{cy - 9.5}" rx="10.2" ry="11.0" fill="#b6e2e8" stroke="{INK}" stroke-width="1.95"/>'
        f'<path d="M {cx - 12.4},{cy - 11.5} A 10.2,9.5 0 0 1 {cx + 7.4},{cy - 11.5} Q {cx - 2.5},{cy - 7.5} {cx - 12.4},{cy - 11.5} Z" fill="#7cbec8" stroke="{INK}" stroke-width="1.7"/>'
        f'<circle cx="{gx}" cy="{gy}" r="{ro + 1.8}" fill="#ffffff"/>'
        f'<polygon points="{" ".join(pts)}" fill="#92ced6" stroke="{INK}" stroke-width="1.65" stroke-linejoin="round"/>'
        f'<circle cx="{gx}" cy="{gy}" r="{ri}" fill="#ffffff" stroke="{INK}" stroke-width="1.6"/>'
        "</g>"
    )


def svg_brick_wall(x: float, y: float, w: float = 36.0, h: float = 28.0, flame: bool = False) -> str:
    """Cel-shaded terracotta brick firewall with optional top flame."""
    s = "<g>"
    if flame:
        cx = x + w / 2.0
        s += (
            f'<path d="M {cx - 10},{y} C {cx - 12},{y - 9} {cx - 5},{y - 14} {cx - 4},{y - 18} '
            f"C {cx - 1},{y - 14} {cx + 1},{y - 12} {cx + 2},{y - 20} "
            f'C {cx + 7},{y - 14} {cx + 12},{y - 8} {cx + 10},{y} Z" '
            f'fill="#f29b76" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
            f'<path d="M {cx - 5},{y} C {cx - 5},{y - 6} {cx - 1},{y - 9} {cx},{y - 12} '
            f'C {cx + 2},{y - 8} {cx + 5},{y - 6} {cx + 5},{y} Z" fill="#fbd2a6"/>'
        )
    s += f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="#df8c78" stroke="{INK}" stroke-width="1.9"/>'
    rh = h / 3.0
    for r_i in (1, 2):
        s += f'<line x1="{x}" y1="{y + r_i * rh}" x2="{x + w}" y2="{y + r_i * rh}" stroke="{INK}" stroke-width="1.6"/>'
    for r_i, splits in ((0, (0.34, 0.68)), (1, (0.50,)), (2, (0.34, 0.68))):
        for sf in splits:
            s += f'<line x1="{x + sf * w}" y1="{y + r_i * rh}" x2="{x + sf * w}" y2="{y + (r_i + 1) * rh}" stroke="{INK}" stroke-width="1.6"/>'
    s += "</g>"
    return s


def svg_iso_brick_wall(x: float, y: float) -> str:
    """15c Zero-History Firewall tall 3D isometric terracotta brick wall."""
    fw, fh, dx, dy = 13.0, 62.0, 10.5, -9.5
    s = "<g>"
    # Top face
    s += f'<polygon points="{x},{y} {x + dx},{y + dy} {x + fw + dx},{y + dy} {x + fw},{y}" fill="#f1b199" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
    # Front face
    s += f'<rect x="{x}" y="{y}" width="{fw}" height="{fh}" fill="#df8c78" stroke="{INK}" stroke-width="1.85"/>'
    # Right isometric face
    s += f'<polygon points="{x + fw},{y} {x + fw + dx},{y + dy} {x + fw + dx},{y + fh + dy} {x + fw},{y + fh}" fill="#c97460" stroke="{INK}" stroke-width="1.85" stroke-linejoin="round"/>'
    rows = 5
    rh = fh / rows
    for i in range(1, rows):
        yi = y + i * rh
        s += f'<line x1="{x}" y1="{yi}" x2="{x + fw}" y2="{yi}" stroke="{INK}" stroke-width="1.45"/>'
        s += f'<line x1="{x + fw}" y1="{yi}" x2="{x + fw + dx}" y2="{yi + dy}" stroke="{INK}" stroke-width="1.45"/>'
        if i % 2 == 1:
            s += f'<line x1="{x + fw * 0.52}" y1="{yi - rh}" x2="{x + fw * 0.52}" y2="{yi}" stroke="{INK}" stroke-width="1.35"/>'
        else:
            mx = x + fw + dx * 0.5
            s += f'<line x1="{mx}" y1="{yi - rh + dy * 0.5}" x2="{mx}" y2="{yi + dy * 0.5}" stroke="{INK}" stroke-width="1.35"/>'
    s += "</g>"
    return s


def svg_snowflake(cx: float, cy: float, r: float = 16.0, halo: bool = False, outlined: bool = False) -> str:
    """6-fold symmetric vector snowflake (optional white circular halo or dark-outlined ice crystal)."""
    s = "<g>"
    if halo:
        s += f'<circle cx="{cx}" cy="{cy}" r="{r + 2.8}" fill="#ffffff"/>'

    def arms(col: str, wm: float, wb: float) -> str:
        out = ""
        for k in range(6):
            ang = -math.pi / 2 + k * (math.pi / 3)
            ux, uy = math.cos(ang), math.sin(ang)
            ex, ey = cx + r * ux, cy + r * uy
            out += f'<line x1="{cx}" y1="{cy}" x2="{ex:.2f}" y2="{ey:.2f}" stroke="{col}" stroke-width="{wm}" stroke-linecap="round"/>'
            for frac, blen in ((0.46, 0.31), (0.73, 0.24)):
                bx, by = cx + frac * r * ux, cy + frac * r * uy
                for side in (-1.0, 1.0):
                    ba = ang + side * (math.pi / 3.2)
                    tx, ty = bx + blen * r * math.cos(ba), by + blen * r * math.sin(ba)
                    out += f'<line x1="{bx:.2f}" y1="{by:.2f}" x2="{tx:.2f}" y2="{ty:.2f}" stroke="{col}" stroke-width="{wb}" stroke-linecap="round"/>'
        out += f'<circle cx="{cx}" cy="{cy}" r="{wm * 0.7}" fill="{col}"/>'
        return out

    if outlined:
        s += arms("#1a3048", r * 0.21, r * 0.18)
        s += arms("#b2e0f8", r * 0.10, r * 0.085)
    else:
        s += arms("#4c98d0", max(2.1, r * 0.13), max(1.7, r * 0.105))
    s += "</g>"
    return s


def svg_bicolor_diamond(cx: float, cy: float, r: float = 22.0) -> str:
    """15a SOAR Cold Reviewer Fam_B split teal/coral diamond with inner white diamond."""
    ri = r * 0.44
    return (
        "<g>"
        f'<polygon points="{cx},{cy - r} {cx},{cy + r} {cx - r},{cy}" fill="#6ab7b9" stroke="{INK}" stroke-width="1.95" stroke-linejoin="round"/>'
        f'<polygon points="{cx},{cy - r} {cx + r},{cy} {cx},{cy + r}" fill="#ea7e78" stroke="{INK}" stroke-width="1.95" stroke-linejoin="round"/>'
        f'<polygon points="{cx},{cy - ri} {cx + ri},{cy} {cx},{cy + ri} {cx - ri},{cy}" fill="#ffffff" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        "</g>"
    )


def svg_staircase_plot(
    x: float, y: float, w: float = 48.0, h: float = 36.0, axis_arrows: bool = False
) -> str:
    """Monotonic empirical validation ratchet staircase plot."""
    ax_x, ax_y = x + 3.0, y + h - 3.0
    s = f'<polyline points="{ax_x},{y + 3} {ax_x},{ax_y} {x + w - 3},{ax_y}" fill="none" stroke="{INK}" stroke-width="1.85" stroke-linecap="round" stroke-linejoin="round"/>'
    if axis_arrows:
        s += f'<polygon points="{ax_x},{y} {ax_x - 3.2},{y + 5.8} {ax_x + 3.2},{y + 5.8}" fill="{INK}"/>'
        s += f'<polygon points="{x + w},{ax_y} {x + w - 5.8},{ax_y - 3.2} {x + w - 5.8},{ax_y + 3.2}" fill="{INK}"/>'
    steps = 5
    sx_w = (w - 11.0) / steps
    sy_h = (h - 10.0) / steps
    pts = [f"{ax_x + 2.0:.1f},{ax_y - 3.5:.1f}"]
    cur_x, cur_y = ax_x + 2.0, ax_y - 3.5
    for i in range(steps):
        nx = cur_x + sx_w
        pts.append(f"{nx:.1f},{cur_y:.1f}")
        if i < steps - 1:
            cur_y -= sy_h
            pts.append(f"{nx:.1f},{cur_y:.1f}")
        cur_x = nx
    s += f'<polyline points="{" ".join(pts)}" fill="none" stroke="#1f3a5c" stroke-width="2.0" stroke-linecap="round" stroke-linejoin="round"/>'
    return s


def svg_padlock(x: float, y: float, w: float = 20.0, h: float = 28.0) -> str:
    """Cel-shaded amber-gold closed padlock overlaid on Frozen S-Run Ledger."""
    cx = x + w / 2.0
    by = y + h * 0.40
    bh = h * 0.58
    sr = w * 0.30
    return (
        "<g>"
        f'<rect x="{x - 1.5}" y="{by - 1.5}" width="{w + 3}" height="{bh + 3}" rx="4" fill="#ffffff"/>'
        f'<path d="M {cx - sr},{by} V {y + sr + 1.5} A {sr},{sr} 0 0 1 {cx + sr},{y + sr + 1.5} V {by}" fill="none" stroke="{INK}" stroke-width="4.2"/>'
        f'<path d="M {cx - sr},{by} V {y + sr + 1.5} A {sr},{sr} 0 0 1 {cx + sr},{y + sr + 1.5} V {by}" fill="none" stroke="#d5dde6" stroke-width="1.8"/>'
        f'<rect x="{x}" y="{by}" width="{w}" height="{bh}" rx="3.2" fill="#f3b452" stroke="{INK}" stroke-width="1.85"/>'
        f'<rect x="{x + 2.0}" y="{by + 2.0}" width="{w - 4.0}" height="3.2" rx="1.2" fill="#fcd88e"/>'
        f'<circle cx="{cx}" cy="{by + bh * 0.42}" r="1.8" fill="{INK}"/>'
        f'<polygon points="{cx - 1.0},{by + bh * 0.45} {cx + 1.0},{by + bh * 0.45} {cx + 1.5},{by + bh * 0.78} {cx - 1.5},{by + bh * 0.78}" fill="{INK}"/>'
        "</g>"
    )


def svg_open_padlock_doc(x: float, y: float) -> str:
    """15b Mutable Score Logs unlocked slate padlock + overlapping crisp folded document."""
    s = "<g>"
    # Open shackle on left
    cx, by = x + 15.0, y + 21.0
    s += f'<path d="M {cx - 8.5},{by} V {y + 10.0} A 8.5,8.5 0 0 1 {cx + 8.5},{y + 10.0} V {y + 13.5}" fill="none" stroke="{INK}" stroke-width="4.8" stroke-linecap="round"/>'
    s += f'<path d="M {cx - 8.5},{by} V {y + 10.0} A 8.5,8.5 0 0 1 {cx + 8.5},{y + 10.0} V {y + 13.5}" fill="none" stroke="#cbd5e1" stroke-width="2.1" stroke-linecap="round"/>'
    s += f'<rect x="{x}" y="{by}" width="30" height="24" rx="4.2" fill="#c0ccd8" stroke="{INK}" stroke-width="1.95"/>'
    s += f'<circle cx="{cx}" cy="{by + 9.5}" r="2.7" fill="#334155" stroke="{INK}" stroke-width="1.2"/>'
    s += f'<polygon points="{cx - 1.5},{by + 11} {cx + 1.5},{by + 11} {cx + 2.2},{by + 18.5} {cx - 2.2},{by + 18.5}" fill="#334155" stroke="{INK}" stroke-width="1.1"/>'
    # Overlapping folded document on right
    dx, dy = x + 23.0, y + 25.0
    inner = "".join(
        f'<rect x="{dx + 5.5}" y="{dy + 12 + i * 5.2}" width="{17 if i < 3 else 12}" height="2.2" rx="1" fill="#94a3b8"/>'
        for i in range(4)
    )
    s += svg_folded_doc(
        dx, dy, 28.0, 34.0, fold=8.5, rx=3.5, fill="#f5f8fc", flap_fill="#dce5ef", sw=1.9, inner_svg=inner
    )
    s += "</g>"
    return s


def svg_magnifying_glass(
    cx: float, cy: float, r: float = 16.0, with_bug: bool = False, handle_col: str = "#8abbc6"
) -> str:
    """Cel-shaded magnifying glass over code/prose lines, optionally containing concentric coral beetle."""
    ang = math.radians(43)
    ux, uy = math.cos(ang), math.sin(ang)
    nx, ny = -uy, ux
    hx0, hy0 = cx + r * ux, cy + r * uy
    hx1, hy1 = cx + (r + 16.5) * ux, cy + (r + 16.5) * uy
    s = "<g>"
    # Handle
    s += f'<line x1="{hx0:.2f}" y1="{hy0:.2f}" x2="{cx + (r + 4.5) * ux:.2f}" y2="{cy + (r + 4.5) * uy:.2f}" stroke="{INK}" stroke-width="2.4"/>'
    hw = 3.2
    pts_h = (
        f"{cx + (r + 4) * ux + nx * hw:.2f},{cy + (r + 4) * uy + ny * hw:.2f} "
        f"{hx1 + nx * hw:.2f},{hy1 + ny * hw:.2f} "
        f"{hx1 - nx * hw:.2f},{hy1 - ny * hw:.2f} "
        f"{cx + (r + 4) * ux - nx * hw:.2f},{cy + (r + 4) * uy - ny * hw:.2f}"
    )
    s += f'<polygon points="{pts_h}" fill="{handle_col}" stroke="{INK}" stroke-width="1.85" stroke-linejoin="round"/>'
    # Outer metallic rim + pale ice lens
    s += f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#c9dae6" stroke="{INK}" stroke-width="1.95"/>'
    ri = r - 3.0
    s += f'<circle cx="{cx}" cy="{cy}" r="{ri}" fill="#ebf4fa" stroke="{INK}" stroke-width="1.5"/>'
    s += f'<path d="M {cx - ri * 0.68},{cy - ri * 0.30} A {ri * 0.75},{ri * 0.75} 0 0 1 {cx - ri * 0.20},{cy - ri * 0.72}" fill="none" stroke="#ffffff" stroke-width="2.0" stroke-linecap="round"/>'
    if with_bug:
        # Concentric symmetric coral beetle
        for sy, xo, yo in ((-0.22, 0.58, -0.44), (0.04, 0.66, 0.04), (0.28, 0.56, 0.48)):
            for side in (-1.0, 1.0):
                s += (
                    f'<polyline points="{cx + side * ri * 0.20:.2f},{cy + ri * sy:.2f} '
                    f"{cx + side * ri * xo * 0.72:.2f},{cy + ri * (sy + (yo - sy) * 0.48):.2f} "
                    f'{cx + side * ri * xo:.2f},{cy + ri * yo:.2f}" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'
                )
        for side in (-1.0, 1.0):
            s += f'<polyline points="{cx + side * ri * 0.10:.2f},{cy - ri * 0.36:.2f} {cx + side * ri * 0.26:.2f},{cy - ri * 0.58:.2f}" fill="none" stroke="{INK}" stroke-width="1.2" stroke-linecap="round"/>'
        s += f'<ellipse cx="{cx}" cy="{cy - ri * 0.31}" rx="{ri * 0.20}" ry="{ri * 0.16}" fill="{INK}"/>'
        s += f'<ellipse cx="{cx}" cy="{cy + ri * 0.08}" rx="{ri * 0.33}" ry="{ri * 0.41}" fill="#e56c56" stroke="{INK}" stroke-width="1.35"/>'
        s += f'<line x1="{cx}" y1="{cy - ri * 0.32}" x2="{cx}" y2="{cy + ri * 0.48}" stroke="{INK}" stroke-width="1.15"/>'
    else:
        for i, lw in enumerate((12, 15, 11)):
            ly = cy - 4.5 + i * 4.5
            s += f'<line x1="{cx - lw / 2}" y1="{ly}" x2="{cx + lw / 2}" y2="{ly}" stroke="#94a3b8" stroke-width="1.5" stroke-linecap="round"/>'
    s += "</g>"
    return s


def svg_radar_triangle(cx: float, cy: float, r: float = 22.0) -> str:
    """15b L4 3-Axis BibTeX equilateral radar chart."""
    v_top = (cx, cy - r)
    v_br = (cx + r * 0.92, cy + r * 0.72)
    v_bl = (cx - r * 0.92, cy + r * 0.72)
    outer = [v_top, v_br, v_bl]
    o_str = " ".join(f"{vx:.2f},{vy:.2f}" for vx, vy in outer)
    i_str = " ".join(f"{cx + 0.52 * (vx - cx):.2f},{cy + 0.52 * (vy - cy):.2f}" for vx, vy in outer)
    v_pts = [
        (cx + sc * (vx - cx), cy + sc * (vy - cy))
        for (vx, vy), sc in zip(outer, (0.62, 0.58, 0.64), strict=True)
    ]
    v_str = " ".join(f"{vx:.2f},{vy:.2f}" for vx, vy in v_pts)
    s = "<g>"
    s += f'<polygon points="{o_str}" fill="#f6f9fc" stroke="#687686" stroke-width="1.45" stroke-linejoin="round"/>'
    s += f'<polygon points="{i_str}" fill="none" stroke="#aeb9c6" stroke-width="1.0"/>'
    for vx, vy in outer:
        s += f'<line x1="{cx}" y1="{cy}" x2="{vx:.2f}" y2="{vy:.2f}" stroke="#8c9aaa" stroke-width="1.1"/>'
    s += f'<polygon points="{v_str}" fill="#bfd5e8" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
    for vx, vy in v_pts:
        s += f'<circle cx="{vx:.2f}" cy="{vy:.2f}" r="1.6" fill="{INK}"/>'
    s += "</g>"
    return s


def svg_nautical_anchor(cx: float, cy: float, scale: float = 1.0) -> str:
    """15c Stateful Chat Thread / History Anchoring cel-shaded steel-blue anchor."""
    s = f'<g transform="translate({cx},{cy}) scale({scale})">'
    # Ring + crossbar + shaft + curved fluke arms
    s += f'<circle cx="0" cy="-19" r="5.2" fill="#9fb2c4" stroke="{INK}" stroke-width="1.9"/>'
    s += f'<circle cx="0" cy="-19" r="2.1" fill="#ffffff" stroke="{INK}" stroke-width="1.4"/>'
    s += (
        '<path d="M -2.4,-13.8 H 2.4 V -9.5 H 10.5 A 2.0,2.0 0 0 1 10.5,-5.5 H 2.4 V 14.5 '
        "C 7.5,13.5 11.8,9.8 13.4,5.2 L 10.6,5.8 L 15.8,0.0 L 18.8,7.4 L 16.2,6.4 "
        "C 13.8,13.8 7.5,18.8 0.0,20.8 "
        "C -7.5,18.8 -13.8,13.8 -16.2,6.4 L -18.8,7.4 L -15.8,0.0 L -10.6,5.8 L -13.4,5.2 "
        'C -11.8,9.8 -7.5,13.5 -2.4,14.5 V -5.5 H -10.5 A 2.0,2.0 0 0 1 -10.5,-9.5 H -2.4 Z" '
        f'fill="#9eb1c4" stroke="{INK}" stroke-width="1.85" stroke-linejoin="round"/>'
    )
    s += '<line x1="-0.8" y1="-12" x2="-0.8" y2="15" stroke="#cad7e4" stroke-width="1.3" stroke-linecap="round"/>'
    s += "</g>"
    return s


def svg_venn_overlap(cx: float, cy: float, r: float = 13.5, coral: bool = True) -> str:
    """Overlapping twin circles with hatched correlated-blindspot lens (15c)."""
    dx = r * 0.60
    c_fill = "#f6d2ca" if coral else "#e5edf5"
    c_str = "#b45748" if coral else INK
    h_col = "#b45748" if coral else "#4a6b8c"
    cid = f"venn-{int(cx * 10)}-{int(cy * 10)}"
    s = (
        f'<clipPath id="{cid}-l"><circle cx="{cx - dx}" cy="{cy}" r="{r}"/></clipPath>'
        f'<clipPath id="{cid}-r" clip-path="url(#{cid}-l)"><circle cx="{cx + dx}" cy="{cy}" r="{r}"/></clipPath>'
        "<g>"
        f'<circle cx="{cx - dx}" cy="{cy}" r="{r}" fill="{c_fill}"/>'
        f'<circle cx="{cx + dx}" cy="{cy}" r="{r}" fill="{c_fill}"/>'
        f'<g clip-path="url(#{cid}-r)">'
        f'<rect x="{cx - r}" y="{cy - r}" width="{2 * r}" height="{2 * r}" fill="{"#efb2a6" if coral else "#bfd2e4"}"/>'
    )
    for off in range(-24, 28, 4):
        s += f'<line x1="{cx + off - 12}" y1="{cy + 14}" x2="{cx + off + 12}" y2="{cy - 14}" stroke="{h_col}" stroke-width="1.3"/>'
    s += (
        "</g>"
        f'<circle cx="{cx - dx}" cy="{cy}" r="{r}" fill="none" stroke="{c_str}" stroke-width="1.75"/>'
        f'<circle cx="{cx + dx}" cy="{cy}" r="{r}" fill="none" stroke="{c_str}" stroke-width="1.75"/>'
        "</g>"
    )
    return s


def svg_iso_polyhedron(cx: float, cy: float, r: float = 22.0, kind: str = "probe") -> str:
    """15c / 15d cel-shaded orange attack hexahedron ('probe') or teal gem octahedron ('cal')."""
    if kind == "probe":
        pts = [
            (
                cx + r * math.cos(-math.pi / 2 + k * math.pi / 3),
                cy + r * math.sin(-math.pi / 2 + k * math.pi / 3),
            )
            for k in range(6)
        ]
        ri = r * 0.48
        ipts = [
            (
                cx + ri * math.cos(-math.pi / 2 + k * math.pi / 3),
                cy + ri * math.sin(-math.pi / 2 + k * math.pi / 3),
            )
            for k in range(6)
        ]
        o_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in pts)
        i_str = " ".join(f"{px:.2f},{py:.2f}" for px, py in ipts)
        s = "<g>"
        s += f'<polygon points="{o_str}" fill="#f5a66d" stroke="#7a3519" stroke-width="1.85" stroke-linejoin="round"/>'
        s += f'<polygon points="{pts[5][0]:.2f},{pts[5][1]:.2f} {pts[0][0]:.2f},{pts[0][1]:.2f} {pts[1][0]:.2f},{pts[1][1]:.2f} {ipts[1][0]:.2f},{ipts[1][1]:.2f} {ipts[0][0]:.2f},{ipts[0][1]:.2f} {ipts[5][0]:.2f},{ipts[5][1]:.2f}" fill="#fbc496"/>'
        s += f'<polygon points="{i_str}" fill="#fcd6b2" stroke="#7a3519" stroke-width="1.5" stroke-linejoin="round"/>'
        for (ox, oy), (ix, iy) in zip(pts, ipts, strict=True):
            s += f'<line x1="{ox:.2f}" y1="{oy:.2f}" x2="{ix:.2f}" y2="{iy:.2f}" stroke="#7a3519" stroke-width="1.5"/>'
        s += f'<polygon points="{o_str}" fill="none" stroke="#7a3519" stroke-width="1.85" stroke-linejoin="round"/>'
        s += "</g>"
        return s
    # Teal gem octahedron / bipyramid
    top, bot, left, right = (cx, cy - r), (cx, cy + r), (cx - r * 0.92, cy + 2), (cx + r * 0.92, cy + 2)
    mid_l, mid_r = (cx - r * 0.34, cy + 5), (cx + r * 0.34, cy + 5)
    return (
        "<g>"
        f'<polygon points="{top[0]},{top[1]} {left[0]},{left[1]} {mid_l[0]},{mid_l[1]}" fill="#addede" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        f'<polygon points="{top[0]},{top[1]} {mid_l[0]},{mid_l[1]} {mid_r[0]},{mid_r[1]}" fill="#8cd0d1" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        f'<polygon points="{top[0]},{top[1]} {mid_r[0]},{mid_r[1]} {right[0]},{right[1]}" fill="#6bb9bc" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        f'<polygon points="{bot[0]},{bot[1]} {left[0]},{left[1]} {mid_l[0]},{mid_l[1]}" fill="#7fc4c6" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        f'<polygon points="{bot[0]},{bot[1]} {mid_l[0]},{mid_l[1]} {mid_r[0]},{mid_r[1]}" fill="#68b5b8" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        f'<polygon points="{bot[0]},{bot[1]} {mid_r[0]},{mid_r[1]} {right[0]},{right[1]}" fill="#539fa3" stroke="{INK}" stroke-width="1.75" stroke-linejoin="round"/>'
        "</g>"
    )


def svg_target_bullseye(cx: float, cy: float, r: float = 19.5) -> str:
    """15c Thread 1 Stress-test bullseye target with coral dart."""
    return (
        "<g>"
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="#ffffff" stroke="{INK}" stroke-width="2.0"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * 0.64}" fill="#f4f8fc" stroke="{INK}" stroke-width="1.85"/>'
        f'<circle cx="{cx}" cy="{cy}" r="{r * 0.28}" fill="#e67c6b" stroke="{INK}" stroke-width="1.6"/>'
        f'<line x1="{cx - r - 3}" y1="{cy}" x2="{cx - r * 0.42}" y2="{cy}" stroke="{INK}" stroke-width="1.7" stroke-linecap="round"/>'
        f'<line x1="{cx + r * 0.42}" y1="{cy}" x2="{cx + r + 3}" y2="{cy}" stroke="{INK}" stroke-width="1.7" stroke-linecap="round"/>'
        f'<line x1="{cx}" y1="{cy - r - 3}" x2="{cx}" y2="{cy - r * 0.42}" stroke="{INK}" stroke-width="1.7" stroke-linecap="round"/>'
        f'<line x1="{cx}" y1="{cy + r * 0.42}" x2="{cx}" y2="{cy + r + 3}" stroke="{INK}" stroke-width="1.7" stroke-linecap="round"/>'
        # Dart hitting center from top-right
        f'<line x1="{cx + 1.5}" y1="{cy - 1.5}" x2="{cx + r * 0.95}" y2="{cy - r * 0.95}" stroke="{INK}" stroke-width="2.0" stroke-linecap="round"/>'
        f'<polygon points="{cx + r * 0.72},{cy - r * 0.72} {cx + r * 0.80},{cy - r * 1.12} {cx + r * 1.10},{cy - r * 1.05} {cx + r * 1.05},{cy - r * 0.78} {cx + r * 1.12},{cy - r * 0.72}" '
        f'fill="#e67c6b" stroke="{INK}" stroke-width="1.45" stroke-linejoin="round"/>'
        "</g>"
    )


def svg_evidence_matrix(x: float, y: float, size: float = 42.0) -> str:
    """15c Thread 2 4x4 Evidence Matrix grid with highlighted cel-shaded cells."""
    c = size / 4.0
    fills = {
        (0, 0): "#cad8e6",
        (0, 1): "#dce6f0",
        (0, 3): "#dce6f0",
        (1, 0): "#e3ebf3",
        (2, 1): "#dbe4ee",
        (2, 2): "#fbd59b",
        (2, 3): "#fbd59b",
        (3, 1): "#eef3f8",
        (3, 3): "#cad8e6",
    }
    s = f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="#ffffff" stroke="{INK}" stroke-width="1.85"/>'
    for r_i in range(4):
        for c_i in range(4):
            fc = fills.get((r_i, c_i))
            if fc:
                s += f'<rect x="{x + c_i * c + 0.8}" y="{y + r_i * c + 0.8}" width="{c - 1.6}" height="{c - 1.6}" fill="{fc}"/>'
    for i in (1, 2, 3):
        s += f'<line x1="{x + i * c}" y1="{y}" x2="{x + i * c}" y2="{y + size}" stroke="{INK}" stroke-width="1.4"/>'
        s += f'<line x1="{x}" y1="{y + i * c}" x2="{x + size}" y2="{y + i * c}" stroke="{INK}" stroke-width="1.4"/>'
    s += f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2.5" fill="none" stroke="{INK}" stroke-width="1.85"/>'
    return s

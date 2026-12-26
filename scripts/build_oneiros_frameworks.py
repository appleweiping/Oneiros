#!/usr/bin/env python3
r"""Surgical 300-DPI super-resolution & pure-white VERIAS-style polisher for all 4 ONEIROS suite
framework figures (2752 x 1536 px):
- 15a: papers/icml2027_oneiros/figures/oneiros_method.{png,pdf}
- 15b: papers/neurips2027_argus/figures/argus_method.{png,pdf}
- 15c: papers/iclr2027_themis/figures/themis_method.{png,pdf}
- 15d: docs/assets/framework.png
"""

from __future__ import annotations

import io
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageFilter
import pikepdf
import pymupdf


REPO = Path(__file__).resolve().parents[1]
ASSETS_STAGE = REPO / "docs" / "assets" / "base_plates"

C_INK = "#111827"
C_OUTER_DASH = "#7A828C"


def scrub_pdf(pdf_path: Path) -> None:
    doc = pymupdf.open(pdf_path)
    doc.set_metadata(
        {
            k: ""
            for k in (
                "format",
                "title",
                "author",
                "subject",
                "keywords",
                "creator",
                "producer",
                "creationDate",
                "modDate",
                "trapped",
            )
        }
    )
    doc.del_xml_metadata()
    tmp1 = pdf_path.with_suffix(".tmp1.pdf")
    doc.save(str(tmp1), garbage=4, deflate=True, clean=False)
    doc.close()
    tmp2 = pdf_path.with_suffix(".tmp2.pdf")
    with pikepdf.open(tmp1) as pdf:
        for obj in pdf.objects:
            try:
                if isinstance(obj, pikepdf.Dictionary) and "/PTEX.Fullbanner" in obj:
                    del obj["/PTEX.Fullbanner"]
            except Exception:
                pass
        with pdf.open_metadata(set_pikepdf_as_editor=False) as meta:
            meta.clear()
        if "/Metadata" in pdf.Root:
            del pdf.Root["/Metadata"]
        for k in list(pdf.docinfo.keys()):
            del pdf.docinfo[k]
        pdf.save(str(tmp2), deterministic_id=True)
    tmp1.unlink(missing_ok=True)
    tmp2.replace(pdf_path)


def draw_phase_locked_dashed_rbox(
    ax: plt.Axes,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    r_px: float,
    ec: str,
    lw_pt: float,
    target_period_px: float,
    dash_frac: float = 0.58,
    zorder: int = 5,
) -> None:
    top_len = max(0.0, (x1 - r_px) - (x0 + r_px))
    right_len = max(0.0, (y1 - r_px) - (y0 + r_px))
    arc_len = 0.5 * math.pi * r_px
    perim = 2.0 * (top_len + right_len) + 4.0 * arc_len
    segs = [
        ("arc", (x0 + r_px, y0 + r_px), math.pi, 1.5 * math.pi, arc_len),
        ("line", (x0 + r_px, y0), (x1 - r_px, y0), 0.0, top_len),
        ("arc", (x1 - r_px, y0 + r_px), 1.5 * math.pi, 2.0 * math.pi, arc_len),
        ("line", (x1, y0 + r_px), (x1, y1 - r_px), 0.0, right_len),
        ("arc", (x1 - r_px, y1 - r_px), 0.0, 0.5 * math.pi, arc_len),
        ("line", (x1 - r_px, y1), (x0 + r_px, y1), 0.0, top_len),
        ("arc", (x0 + r_px, y1 - r_px), 0.5 * math.pi, math.pi, arc_len),
        ("line", (x0, y1 - r_px), (x0, y0 + r_px), 0.0, right_len),
    ]

    def point_at_s(s_val: float) -> tuple[float, float]:
        s_mod = s_val % perim
        acc = 0.0
        for kind, p_a, p_b, p_c, slen in segs:
            if slen <= 1e-9:
                continue
            if s_mod <= acc + slen + 1e-7:
                t = max(0.0, min(1.0, (s_mod - acc) / slen))
                if kind == "line":
                    return (p_a[0] + t * (p_b[0] - p_a[0]), p_a[1] + t * (p_b[1] - p_a[1]))
                ang = p_b + t * (p_c - p_b)
                return (p_a[0] + r_px * math.cos(ang), p_a[1] + r_px * math.sin(ang))
            acc += slen
        return (x0, y0 + r_px)

    n_dashes = max(8, int(round(perim / target_period_px)))
    period = perim / n_dashes
    dash_len = period * dash_frac
    s_offset = 0.5 * arc_len - 0.5 * dash_len

    for i in range(n_dashes):
        s0 = s_offset + i * period
        s1 = s0 + dash_len
        n_pts = max(6, int(math.ceil(dash_len / 2.0)) + 1)
        pts = [point_at_s(s0 + (s1 - s0) * (k / (n_pts - 1))) for k in range(n_pts)]
        ax.plot(
            [p[0] for p in pts],
            [p[1] for p in pts],
            color=ec,
            linewidth=lw_pt,
            solid_capstyle="round",
            solid_joinstyle="round",
            zorder=zorder,
        )


def render_plate(
    src_path: Path,
    out_png: Path,
    out_pdf: Path | None,
    kind: str,
) -> None:
    W, H = 2752, 1536
    dpi = 300.0

    raw_im = Image.open(src_path).convert("RGB")
    rw, rh = raw_im.size
    arr = np.array(raw_im)

    # Snap any faint off-white container tint to pure #FFFFFF
    mx = arr.max(axis=2).astype(np.int32)
    mn = arr.min(axis=2).astype(np.int32)
    arr[(mn >= 242) & ((mx - mn) <= 6)] = 255
    orig_clean = arr.copy()

    if kind == "15a":
        # Fix 'Family 8' -> 'Family B' in Stage 2 Bottom (raw x=645..700, y=664..678, strictly above y=680 dashed border)
        arr[664:678, 645:700] = 255
    elif kind == "15b":
        # Erase both old outer dashed frames + inside band titles completely, then typeset razor-sharp vector band titles OUTSIDE & ABOVE!
        # Top module headers ('Public Static Benchmarks', etc.) start at y=110; callouts end at y=382.
        # Bottom Stage solid boxes span x=48..1296, y=455..727.
        arr[0:105, :] = 255
        arr[50:405, 0:42] = 255
        arr[50:405, 1302:rw] = 255
        arr[387:453, :] = 255
        arr[435:rh, 0:42] = 255
        arr[435:rh, 1302:rw] = 255
        arr[733:rh, :] = 255
    elif kind == "15c":
        # 1) Erase extra top super-title + old outer frames + inside band titles, and typeset vector band titles OUTSIDE & ABOVE!
        # Top cards span y=143..281, callouts end at y=378; Stage boxes span x=50..1294, y=450..720.
        arr[0:139, :] = 255
        arr[95:402, 0:46] = 255
        arr[95:402, 1298:rw] = 255
        arr[384:448, :] = 255
        arr[435:rh, 0:46] = 255
        arr[435:rh, 1298:rw] = 255
        arr[726:rh, :] = 255
        # 2) Fix 'LaTgX' -> 'LaTeX' strictly inside document icon (leaving document top border at y<=185 & first rule at y>=201 intact!)
        arr[186:200, 88:119] = 255
        arr[566:579, 86:116] = 255
        # 3) Replace '(simple vulnerability' -> '(3-axis stress)' strictly above y=583 dashed border
        arr[569:582, 618:725] = 255
        # 4) Erase mottled gray-white R1/R2/R3 speech bubbles inside 'Stateful Chat Thread' (x=580..763, y=180..273)
        arr[180:273, 580:763] = 255
        #    Also snap the 4 mini rounded rectangles inside Callout 2 ('History Anchoring') to pure #FFFFFF
        for hx0, hy0, hx1, hy1 in [(594, 330, 613, 340), (619, 344, 638, 354), (594, 359, 613, 369), (570, 344, 589, 354)]:
            sub = arr[hy0:hy1, hx0:hx1]
            sub[sub.min(axis=2) >= 215] = 255
        # 5) Erase mottled chat bubbles (x=272..336) & mangled '\eta_t' octagon (x=364..414, y=571..622, strictly right of arrow tip x=361!)
        arr[552:648, 272:336] = 255
        arr[571:622, 364:414] = 255
        # 6) Erase mottled gray-white boxes in Stage 3 using exact measured pixel bounds (leaving all incoming arrows & outer borders untouched!)
        arr[520:563, 1136:1267] = 255
        arr[532:551, 1062:1094] = 255  # clean right empty slot of '< 4 GPU-h Cap' bar strictly inside y=530..552, x<=1095
        arr[625:668, 1078:1160] = 255
        arr[625:668, 1192:1267] = 255
    elif kind == "15d":
        # Erase 'L3: Scope Callbration' strictly below 'g' descender of L2 (y=534..550) and align to L2's 'L' left edge
        l2_x = int(np.where(orig_clean[518:528, 930:975].min(axis=2) < 140)[1].min()) + 930
        arr[534:550, l2_x - 1 : 1078] = 255

    S = min(W / float(rw), H / float(rh))
    sw, sh = int(round(rw * S)), int(round(rh * S))
    up_im = Image.fromarray(arr).resize((sw, sh), Image.Resampling.LANCZOS)
    up_im = up_im.filter(ImageFilter.UnsharpMask(radius=1.05, percent=88, threshold=3))
    up = np.array(up_im, dtype=np.uint8)
    mx_u = up.max(axis=2).astype(np.int32)
    mn_u = up.min(axis=2).astype(np.int32)
    up[(mn_u >= 250) & ((mx_u - mn_u) <= 4)] = 255

    canvas = np.full((H, W, 3), 255, dtype=np.uint8)
    dx, dy = (W - sw) // 2, (H - sh) // 2
    canvas[dy : dy + sh, dx : dx + sw] = up

    def m_pt(xr: float, yr: float) -> tuple[float, float]:
        return (dx + xr * S, dy + yr * S)

    def pt(px: float) -> float:
        return px * 72.0 / dpi

    fig = plt.figure(figsize=(W / dpi, H / dpi), dpi=dpi, facecolor="#FFFFFF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], frameon=False, facecolor="#FFFFFF")
    ax.set_xlim(0.0, float(W))
    ax.set_ylim(float(H), 0.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.imshow(canvas, extent=(0.0, float(W), float(H), 0.0), interpolation="antialiased", zorder=1)

    if kind == "15a":
        ax.text(
            *m_pt(671.5, 670.5),
            "Family B",
            fontsize=pt(20.0),
            family="sans-serif",
            color=C_INK,
            ha="center",
            va="center",
            zorder=9,
        )
    elif kind == "15b":
        ax.text(
            *m_pt(672.0, 42.0),
            "Diagnosed Problem: Unaudited Agent Grading & Sycophantic Self-Scrutiny",
            fontsize=pt(34.0),
            family="sans-serif",
            fontweight="bold",
            color=C_INK,
            ha="center",
            va="center",
            zorder=9,
        )
        ax.text(
            *m_pt(672.0, 414.0),
            "Proposed Framework: ARGUS",
            fontsize=pt(34.0),
            family="sans-serif",
            fontweight="bold",
            color=C_INK,
            ha="center",
            va="center",
            zorder=9,
        )
        draw_phase_locked_dashed_rbox(
            ax,
            *m_pt(28.0, 68.0),
            *m_pt(1316.0, 390.0),
            r_px=14.0 * S,
            ec=C_OUTER_DASH,
            lw_pt=pt(3.3),
            target_period_px=24.0,
            dash_frac=0.58,
            zorder=5,
        )
        draw_phase_locked_dashed_rbox(
            ax,
            *m_pt(28.0, 437.0),
            *m_pt(1316.0, 741.0),
            r_px=14.0 * S,
            ec=C_OUTER_DASH,
            lw_pt=pt(3.3),
            target_period_px=24.0,
            dash_frac=0.58,
            zorder=5,
        )
    elif kind == "15c":
        ax.text(
            *m_pt(672.0, 82.0),
            "Diagnosed Problem: Multi-Round Review Sycophancy & History Contamination",
            fontsize=pt(33.5),
            family="sans-serif",
            fontweight="bold",
            color=C_INK,
            ha="center",
            va="center",
            zorder=9,
        )
        ax.text(
            *m_pt(672.0, 413.0),
            "Proposed Framework: THEMIS (History-Free Cross-Family Scrutiny)",
            fontsize=pt(33.5),
            family="sans-serif",
            fontweight="bold",
            color=C_INK,
            ha="center",
            va="center",
            zorder=9,
        )
        draw_phase_locked_dashed_rbox(
            ax,
            *m_pt(35.0, 108.0),
            *m_pt(1309.0, 389.0),
            r_px=14.0 * S,
            ec=C_OUTER_DASH,
            lw_pt=pt(3.3),
            target_period_px=24.0,
            dash_frac=0.58,
            zorder=5,
        )
        draw_phase_locked_dashed_rbox(
            ax,
            *m_pt(35.0, 436.0),
            *m_pt(1309.0, 734.0),
            r_px=14.0 * S,
            ec=C_OUTER_DASH,
            lw_pt=pt(3.3),
            target_period_px=24.0,
            dash_frac=0.58,
            zorder=5,
        )
        ax.text(*m_pt(103.5, 192.5), "LaTeX", fontsize=pt(13.5), family="sans-serif", fontweight="bold", color=C_INK, ha="center", va="center", zorder=9)
        ax.text(*m_pt(101.0, 572.2), "LaTeX", fontsize=pt(13.5), family="sans-serif", fontweight="bold", color=C_INK, ha="center", va="center", zorder=9)
        ax.text(*m_pt(670.0, 575.5), "(3-axis stress)", fontsize=pt(15.0), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)

        # 4) Redraw R1 -> R2 -> R3 speech bubbles inside 'Stateful Chat Thread' with 100% pure #FFFFFF white interiors!
        def draw_speech_bubble(
            bx0: float,
            by0: float,
            bx1: float,
            by1: float,
            tail_left: bool,
            ec: str = C_INK,
            lw_p: float = 2.4,
            r_raw: float = 5.5,
        ) -> None:
            # Smooth rounded speech-bubble polygon with integrated bottom pointer tail (single closed path, pure #FFFFFF fill!)
            rr = r_raw
            pts_raw: list[tuple[float, float]] = []
            # Top-left arc (180 -> 270 deg)
            for a in np.linspace(math.pi, 1.5 * math.pi, 7):
                pts_raw.append((bx0 + rr + rr * math.cos(a), by0 + rr + rr * math.sin(a)))
            # Top-right arc (270 -> 360 deg)
            for a in np.linspace(1.5 * math.pi, 2.0 * math.pi, 7):
                pts_raw.append((bx1 - rr + rr * math.cos(a), by0 + rr + rr * math.sin(a)))
            # Bottom-right arc (0 -> 90 deg)
            for a in np.linspace(0.0, 0.5 * math.pi, 7):
                pts_raw.append((bx1 - rr + rr * math.cos(a), by1 - rr + rr * math.sin(a)))
            # Bottom edge with integrated tail
            if not tail_left:
                pts_raw.extend([(bx1 - 9.0, by1), (bx1 - 9.0, by1 + 7.5), (bx1 - 17.5, by1)])
            else:
                pts_raw.extend([(bx0 + 17.5, by1), (bx0 + 9.0, by1 + 7.5), (bx0 + 9.0, by1)])
            # Bottom-left arc (90 -> 180 deg)
            for a in np.linspace(0.5 * math.pi, math.pi, 7):
                pts_raw.append((bx0 + rr + rr * math.cos(a), by1 - rr + rr * math.sin(a)))
            ax.add_patch(
                Polygon(
                    [m_pt(px, py) for px, py in pts_raw],
                    closed=True,
                    facecolor="#FFFFFF",
                    edgecolor=ec,
                    linewidth=pt(lw_p),
                    joinstyle="round",
                    zorder=8,
                )
            )

        r_bubbles = [
            (585.0, 184.0, 631.0, 212.0, True, "R1"),
            (645.0, 210.0, 692.0, 238.0, True, "R2"),
            (706.0, 235.0, 753.0, 263.0, False, "R3"),
        ]
        for bx0, by0, bx1, by1, t_left, lbl in r_bubbles:
            draw_speech_bubble(bx0, by0, bx1, by1, tail_left=t_left, ec=C_INK, lw_p=2.5, r_raw=5.5)
            ax.text(
                *m_pt(0.5 * (bx0 + bx1), 0.5 * (by0 + by1) + 0.5),
                lbl,
                fontsize=pt(24.0),
                family="sans-serif",
                color=C_INK,
                ha="center",
                va="center",
                zorder=9,
            )
        # L-shaped connector arrows R1 -> R2 and R2 -> R3
        for lx, ly0, ly1, rx_end in [(615.0, 212.5, 224.0, 643.5), (675.0, 238.5, 249.5, 704.5)]:
            p_a, p_b, p_c = m_pt(lx, ly0), m_pt(lx, ly1), m_pt(rx_end, ly1)
            ax.plot([p_a[0], p_b[0], p_c[0] - 5.0], [p_a[1], p_b[1], p_c[1]], color=C_INK, linewidth=pt(2.3), solid_joinstyle="round", zorder=7)
            ax.add_patch(
                FancyArrowPatch(
                    (p_c[0] - 9.0, p_c[1]),
                    p_c,
                    arrowstyle="->,head_length=5.5,head_width=3.8",
                    linewidth=pt(2.3),
                    color=C_INK,
                    zorder=8,
                )
            )

        # 5) Stage 1 Right ('History Firewall'): 3 pure #FFFFFF chat bubbles + crisp vector 'Fresh Nonce \eta_t' octagon!
        fw_bubbles = [
            (276.0, 556.0, 316.0, 580.0, True, "#64748B"),
            (295.0, 586.0, 332.0, 606.0, False, C_INK),
            (276.0, 615.0, 316.0, 639.0, True, "#64748B"),
        ]
        for bx0, by0, bx1, by1, t_left, b_ec in fw_bubbles:
            draw_speech_bubble(bx0, by0, bx1, by1, tail_left=t_left, ec=b_ec, lw_p=2.0, r_raw=4.5)
            n_lines = 2 if (by1 - by0) < 22 else 3
            for li in range(n_lines):
                ly_l = by0 + 6.5 + li * 5.5
                lx_end = (bx1 - 6.0) if li < n_lines - 1 else (bx0 + 0.62 * (bx1 - bx0))
                ax.plot(
                    [m_pt(bx0 + 6.0, ly_l)[0], m_pt(lx_end, ly_l)[0]],
                    [m_pt(bx0 + 6.0, ly_l)[1], m_pt(lx_end, ly_l)[1]],
                    color="#94A3B8" if b_ec == "#64748B" else "#475569",
                    linewidth=pt(2.2),
                    solid_capstyle="round",
                    zorder=9,
                )

        # Crisp vector octagon for 'Fresh Nonce \eta_t' (exact center=(388.5, 596.0), pure smooth fill + razor-sharp \eta_t!)
        ocx, ocy, orad = 388.5, 596.0, 24.4
        oct_pts = [
            m_pt(
                ocx + orad * math.cos(math.pi / 8.0 + k * math.pi / 4.0),
                ocy + orad * math.sin(math.pi / 8.0 + k * math.pi / 4.0),
            )
            for k in range(8)
        ]
        ax.add_patch(
            Polygon(
                oct_pts,
                closed=True,
                facecolor="#E2F0EF",
                edgecolor="#2C5E61",
                linewidth=pt(2.3),
                joinstyle="round",
                zorder=8,
            )
        )
        ax.text(*m_pt(ocx, ocy - 11.5), "Fresh", fontsize=pt(17.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)
        ax.text(*m_pt(ocx, ocy + 0.0), "Nonce", fontsize=pt(17.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)
        ax.text(*m_pt(ocx, ocy + 12.2), r"$\eta_t$", fontsize=pt(19.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)

        # 6) Stage 3 pure #FFFFFF white rounded cards ('Multi-Run Expansion & Scope Calibration', 'Accept iff', 'Calibrated Score S_t')
        def draw_pure_white_card(cx0: float, cy0: float, cx1: float, cy1: float) -> None:
            p0 = m_pt(cx0, cy0)
            p1 = m_pt(cx1, cy1)
            ax.add_patch(
                FancyBboxPatch(
                    p0,
                    p1[0] - p0[0],
                    p1[1] - p0[1],
                    boxstyle=f"round,pad=0,rounding_size={5.5 * S}",
                    facecolor="#FFFFFF",
                    edgecolor="#525E6E",
                    linewidth=pt(2.2),
                    zorder=8,
                )
            )

        # Image 6: 'Multi-Run Expansion & Scope Calibration' (exact bounds 1138..1264, 522..561)
        draw_pure_white_card(1138.0, 522.0, 1264.0, 561.0)
        ax.text(*m_pt(1201.0, 534.2), "Multi-Run Expansion", fontsize=pt(16.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)
        ax.text(*m_pt(1201.0, 548.8), "& Scope Calibration", fontsize=pt(16.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)

        # Image 7: 'Accept iff \mu(t) \geq \mu(t-1)' (1080..1157.5, 627..666) and 'Calibrated Score S_t' (1194..1264.5, 627..666)
        draw_pure_white_card(1080.0, 627.0, 1157.5, 666.0)
        ax.text(*m_pt(1118.75, 639.2), "Accept iff", fontsize=pt(16.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)
        ax.text(*m_pt(1118.75, 654.2), r"$\mu(t) \geq \mu(t-1)$", fontsize=pt(16.0), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)

        draw_pure_white_card(1194.0, 627.0, 1264.5, 666.0)
        ax.text(*m_pt(1229.25, 639.2), "Calibrated", fontsize=pt(16.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)
        ax.text(*m_pt(1229.25, 654.2), "Score " + r"$S_t$", fontsize=pt(16.5), family="sans-serif", color=C_INK, ha="center", va="center", zorder=9)
    elif kind == "15d":
        ax.text(*m_pt(float(l2_x), 541.8), "L3: Scope Calibration", fontsize=pt(21.5), family="sans-serif", color=C_INK, ha="left", va="center", zorder=9)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=dpi, facecolor="#FFFFFF", edgecolor="none", pil_kwargs={"pnginfo": None})
    buf.seek(0)
    final_im = Image.open(buf).convert("RGB")
    if final_im.size != (W, H):
        final_im = final_im.resize((W, H), Image.Resampling.LANCZOS)
    Image.fromarray(np.asarray(final_im)).save(out_png, format="PNG", optimize=True)

    if out_pdf is not None:
        fig.savefig(
            out_pdf,
            format="pdf",
            dpi=dpi,
            facecolor="#FFFFFF",
            edgecolor="none",
            metadata={"Creator": None, "Producer": None, "Title": None, "Author": None, "CreationDate": None},
        )
        plt.close(fig)
        scrub_pdf(out_pdf)
    else:
        plt.close(fig)

    print(f"[SAVED PURE-WHITE ONEIROS {kind}] {out_png} ({W}x{H})")


def main() -> int:
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans", "Arial", "Helvetica"]
    plt.rcParams["mathtext.fontset"] = "stixsans"
    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42

    jobs = [
        (
            "15a",
            ASSETS_STAGE / "oneiros_15a_base.png",
            REPO / "papers" / "icml2027_oneiros" / "figures" / "oneiros_method.png",
            REPO / "papers" / "icml2027_oneiros" / "figures" / "oneiros_method.pdf",
        ),
        (
            "15b",
            ASSETS_STAGE / "argus_15b_base.png",
            REPO / "papers" / "neurips2027_argus" / "figures" / "argus_method.png",
            REPO / "papers" / "neurips2027_argus" / "figures" / "argus_method.pdf",
        ),
        (
            "15c",
            ASSETS_STAGE / "themis_15c_base.png",
            REPO / "papers" / "iclr2027_themis" / "figures" / "themis_method.png",
            REPO / "papers" / "iclr2027_themis" / "figures" / "themis_method.pdf",
        ),
        (
            "15d",
            ASSETS_STAGE / "oneiros_15d_base.png",
            REPO / "docs" / "assets" / "framework.png",
            None,
        ),
    ]
    for kind, src, opng, opdf in jobs:
        render_plate(src, opng, opdf, kind)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
r"""Build publication-ready 300-DPI `oneiros_method.{png,pdf}` (`15a_ONEIROS` ICML 2027)
from the native AI-generated diagram (`papers/icml2027_oneiros/figures/oneiros_native_image_base.jpg`),
applying only the 2 zoomed-audit surgical fixes:
1. Re-aiming the 3 Top-Band dashed callout arrows cleanly to their true failure targets (`Single-Pass Ideation`,
   `Unaudited Trial Script`, and `Drifted Manuscript`) instead of double-converging on `Warm Self-Review`.
2. Crisp white exclamation mark `!` inside the tiny orange warning triangle of Stage 2 `Error-Class Debugger`.
All clean boxes, dashed borders, Stage 1-3 icons, and formulas remain 100% untouched.
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


REPO = Path(__file__).resolve().parents[1]
FIG_DIR = REPO / "papers" / "icml2027_oneiros" / "figures"
BASE_IMG = FIG_DIR / "oneiros_native_image_base.jpg"


def _draw_dashed_arrow(
    canvas: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: tuple[int, int, int] = (54, 65, 80),
    width_px: float = 2.1,
    head_len: float = 7.6,
    head_hw: float = 4.6,
    dash_len: float = 6.8,
    gap_len: float = 4.8,
) -> None:
    aa = 4
    pad = 12
    x0 = max(0, int(min(p0[0], p1[0])) - pad)
    y0 = max(0, int(min(p0[1], p1[1])) - pad)
    x1 = min(canvas.width, int(max(p0[0], p1[0])) + pad)
    y1 = min(canvas.height, int(max(p0[1], p1[1])) + pad)
    pw, ph = x1 - x0, y1 - y0

    mask_hi = Image.new("L", (pw * aa, ph * aa), 0)
    mdraw = ImageDraw.Draw(mask_hi)
    sx, sy = (p0[0] - x0) * aa, (p0[1] - y0) * aa
    tx, ty = (p1[0] - x0) * aa, (p1[1] - y0) * aa
    dx, dy = tx - sx, ty - sy
    dist = math.hypot(dx, dy)
    ux, uy = dx / dist, dy / dist
    nx, ny = -uy, ux
    hl, hw = head_len * aa, head_hw * aa
    end_s = max(0.0, dist - hl * 0.72)

    cur = 0.0
    dl, gl = dash_len * aa, gap_len * aa
    while cur < end_s:
        nxt = min(end_s, cur + dl)
        mdraw.line([(sx + ux * cur, sy + uy * cur), (sx + ux * nxt, sy + uy * nxt)], fill=255, width=int(width_px * aa))
        cur += dl + gl

    bx, by = tx - ux * hl, ty - uy * hl
    mdraw.polygon([(tx, ty), (bx + nx * hw, by + ny * hw), (bx - nx * hw, by - ny * hw)], fill=255)

    mask = mask_hi.resize((pw, ph), Image.Resampling.LANCZOS)
    sub = canvas.crop((x0, y0, x1, y1))
    sub = Image.composite(Image.new("RGB", (pw, ph), color), sub, mask)
    canvas.paste(sub, (x0, y0))


def main() -> int:
    if not BASE_IMG.exists():
        raise FileNotFoundError(f"Missing native base image: {BASE_IMG}")

    raw_im = Image.open(BASE_IMG).convert("RGB")
    raw = np.asarray(raw_im)
    arr = raw.copy()
    mx = arr.max(axis=2).astype(np.int32)
    mn = arr.min(axis=2).astype(np.int32)
    arr[(mn >= 249) & ((mx - mn) <= 4)] = 255

    # 1a. Erase the 3 old floating/mis-aimed diagonal dashed arrows strictly in the white gap
    #     above the callout pills (`y <= 242`, callout top border is `y=245`) and outside the upper boxes (`y >= 218` or side gaps):
    #     - Old arrow 1 (`x=245..318` in gap between `Topic & Literature` `x<=236` and `Single-Pass Ideation` `x>=321`):
    arr[184:243, 244:318] = 255
    #     - Old arrow 2 (`x=773..851` in gap between `Unaudited Trial Script` `x<=771` and `Warm Self-Review` `x>=854`):
    arr[184:243, 773:851] = 255
    #     - Old arrow 3 (`x=1052..1115` in gap between `Warm Self-Review` `x<=1047` and `Drifted Manuscript` `x>=1129`):
    arr[184:243, 1052:1115] = 255

    canvas = Image.fromarray(arr)

    # 1b. Draw 3 properly attributed dashed callout arrows:
    #     - `Dead-End Amnesia` (`x=99..434`) -> bottom of `Single-Pass Ideation` (`x=321..514, y_bot=216`)
    _draw_dashed_arrow(canvas, (305.0, 242.0), (368.0, 220.0))
    #     - `Silent Eval Leakage` (`x=503..840`) -> bottom of `Unaudited Trial Script` (`x=595..771, y_bot=215`)
    _draw_dashed_arrow(canvas, (666.0, 242.0), (684.0, 219.0))
    #     - `Artifact-Claim Drift` (`x=910..1245`) -> bottom of `Drifted Manuscript` (`x=1129..1289, y_bot=215`)
    _draw_dashed_arrow(canvas, (1105.0, 242.0), (1168.0, 219.0))

    # 2. Fix tiny white exclamation mark `!` inside Stage 2 `Error-Class Debugger` orange warning triangle (`bbox: 678..693, 531..544`)
    aa = 4
    tx0, ty0, tx1, ty1 = 680, 533, 691, 543
    tpw, tph = tx1 - tx0, ty1 - ty0
    tri_sub = canvas.crop((tx0, ty0, tx1, ty1)).resize((tpw * aa, tph * aa), Image.Resampling.LANCZOS)
    tdraw = ImageDraw.Draw(tri_sub)
    # Cover internal white `A`-wishbone completely with exact coral-orange triangle fill `(216, 104, 79)` leaving dark triangle border untouched
    tdraw.polygon([(5.5 * aa, 1.0 * aa), (1.8 * aa, 8.6 * aa), (9.2 * aa, 8.6 * aa)], fill=(216, 104, 79))
    # Crisp white `!` stem + dot
    tdraw.rounded_rectangle([4.9 * aa, 2.2 * aa, 6.1 * aa, 6.1 * aa], radius=2, fill=(255, 255, 255))
    tdraw.ellipse([4.85 * aa, 7.0 * aa, 6.15 * aa, 8.3 * aa], fill=(255, 255, 255))
    canvas.paste(tri_sub.resize((tpw, tph), Image.Resampling.LANCZOS), (tx0, ty0))

    # Clean 2x publication upscale (2688 x 1512 @ 300 DPI)
    out_w, out_h = canvas.width * 2, canvas.height * 2
    hi_im = canvas.resize((out_w, out_h), Image.Resampling.LANCZOS)
    hi_im = hi_im.filter(ImageFilter.UnsharpMask(radius=0.9, percent=75, threshold=3))

    hi_arr = np.asarray(hi_im).copy()
    mx = hi_arr.max(axis=2).astype(np.int32)
    mn = hi_arr.min(axis=2).astype(np.int32)
    hi_arr[(mn >= 250) & ((mx - mn) <= 4)] = 255
    final_im = Image.fromarray(hi_arr)

    dpi = 300
    FIG_DIR.mkdir(parents=True, exist_ok=True)
    out_png = FIG_DIR / "oneiros_method.png"
    out_pdf = FIG_DIR / "oneiros_method.pdf"
    final_im.save(out_png, format="PNG", optimize=True, dpi=(dpi, dpi))
    final_im.save(out_pdf, format="PDF", resolution=float(dpi))
    print(f"Saved & synced polished native ONEIROS 15a framework: {out_png} ({final_im.size} @ {dpi} DPI)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

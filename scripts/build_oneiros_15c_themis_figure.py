#!/usr/bin/env python3
r"""Build publication-ready 300-DPI `themis_method.{png,pdf}` (`15c_ONEIROS-THEMIS` ICLR 2027)
from the native AI-generated diagram (`papers/iclr2027_themis/figures/themis_native_image_base.jpg`),
applying only the 4 zoomed-audit surgical fixes while keeping Stage 2, Stage 3, and all dashed borders untouched:
1. Clean Top-Band `Stateful Chat Thread` redundant bottom-left L-arrows and place crisp `R1` label beside Bubble 1.
2. Re-aim Top-Band `History Anchoring` dashed callout arrow directly up to `Stateful Chat Thread` (`1-to-1` causal attribution).
3. Re-render Stage 1 `(Draft_t, Ledger_t)` cleanly with crisp italic subscript `t`.
4. Remove the floating `->` horizontal stub sprouting from the vertical dashed firewall line inside Stage 1 `Zero-History Firewall`.
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


REPO = Path(__file__).resolve().parents[1]
FIG_DIR = REPO / "papers" / "iclr2027_themis" / "figures"
BASE_IMG = FIG_DIR / "themis_native_image_base.jpg"


def _draw_dashed_arrow(
    canvas: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: tuple[int, int, int] = (54, 65, 80),
    width_px: float = 2.1,
    head_len: float = 7.4,
    head_hw: float = 4.5,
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

    # 1. Clean Top-Band `Stateful Chat Thread`:
    #    Preserve Bubble 1's speech pointer (`x=594..606, y=139..148`) while erasing `R1` (`y=151..173, x=590..609`)
    #    and both redundant bottom-left L-arrows (`y=140..173, x=609..630` and `y=179..205, x=653..673`)
    r1_glyph = raw[153:172, 591:609].copy()
    arr[151:173, 590:609] = 255
    arr[142:173, 609:631] = 255
    arr[179:205, 652:673] = 255
    #    Place `R1` cleanly beside Bubble 1 (`x=568..586, y=114..133`)
    r1_mask = r1_glyph.min(axis=2) < 245
    arr[114:133, 568:586][r1_mask] = r1_glyph[r1_mask]

    # 2. Erase old rightward diagonal `History Anchoring` dashed arrow (`y=181..242, x=754..835`; top dash is at y=243..245)
    arr[181:242, 754:835] = 255

    # 4. Erase Stage 1 `Zero-History Firewall` floating `->` stub (`y=583..603, x=321..346`)
    arr[583:603, 321:346] = 255

    canvas = Image.fromarray(arr)

    # 2b. Draw crisp upward `History Anchoring` dashed arrow pointing straight up to `Stateful Chat Thread` (`(666, 239) -> (680, 212)`)
    _draw_dashed_arrow(canvas, (666.0, 239.0), (680.0, 212.0))

    # 3. Re-render Stage 1 `(Draft_t, Ledger_t)` cleanly at `(70, 632, 180, 660)`
    aa = 4
    bx0, by0, bx1, by1 = 70, 632, 180, 660
    pw, ph = bx1 - bx0, by1 - by0
    hi = Image.new("RGB", (pw * aa, ph * aa), (255, 255, 255))
    draw = ImageDraw.Draw(hi)
    f_reg = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", 13 * aa)
    f_sub = ImageFont.truetype(r"C:\Windows\Fonts\ariali.ttf", 9 * aa)
    parts = [("(Draft", f_reg, 0.0), ("t", f_sub, 3.2 * aa), (", Ledger", f_reg, 0.0), ("t", f_sub, 3.2 * aa), (")", f_reg, 0.0)]
    tot_w = sum(draw.textlength(t, font=fn) for t, fn, _ in parts)
    cx = 0.5 * (pw * aa - tot_w)
    cy = 0.48 * ph * aa
    for txt, fn, dy in parts:
        draw.text((cx, cy + dy), txt, fill=(22, 28, 38), font=fn, anchor="lm")
        cx += draw.textlength(txt, font=fn)
    canvas.paste(hi.resize((pw, ph), Image.Resampling.LANCZOS), (bx0, by0))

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
    out_png = FIG_DIR / "themis_method.png"
    out_pdf = FIG_DIR / "themis_method.pdf"
    final_im.save(out_png, format="PNG", optimize=True, dpi=(dpi, dpi))
    final_im.save(out_pdf, format="PDF", resolution=float(dpi))
    print(f"Saved & synced polished native THEMIS 15c framework: {out_png} ({final_im.size} @ {dpi} DPI)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

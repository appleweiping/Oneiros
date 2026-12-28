#!/usr/bin/env python3
r"""Build publication-ready 300-DPI `docs/assets/framework.png` (`15d_ONEIROS` GitHub README)
from the native AI-generated diagram (`docs/assets/oneiros_github_native_image_base.jpg`),
applying only the zoomed-audit surgical fixes:
1. Redraw the 5-bar `ECAC-5 Cascade` funnel (`L1: Eval Integrity`, `L2: Welch-Holm Lineage`,
   `L3: Scope Calibration`, `L4: 3-Axis BibTeX`, `L5: 2-Thread Kill Gate`) with uniform crisp
   vector polygons and white sans-serif typography (eliminating `Scape`, `BibTēX`, and `Kili`).
2. Re-aim the Top-Band `Artifact-Claim Drift` dashed callout arrow up-right (`↗`) directly to
   the bottom of `Drifted Manuscript` instead of floating in the gap left of it.
3. Add a clean 3px gap above the short downward `↓` arrow under `ECAC-5 Cascade` so its tail
   does not collide with the bottom horizontal dash.
All clean panels (Top-Left, Stage 1, Stage 2, Lifecycle Delivery, and Bottom Navy Banner) remain 100% untouched.
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


REPO = Path(__file__).resolve().parents[1]
DOCS_DIR = REPO / "docs" / "assets"
BASE_IMG = DOCS_DIR / "oneiros_github_native_image_base.jpg"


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

    # 2a. Erase old floating up-left `Artifact-Claim Drift` dashed arrow (`y=182..241, x=1042..1098`,
    #     strictly right of `Warm Self-Review` border x=1036, below solid arrow y<=172, and above callout dash y=242)
    arr[182:241, 1042:1098] = 255

    # 3. Clean 3px gap at top of vertical `↓` arrow below `ECAC-5 Cascade` dashed border
    #    Let's sample Stage 3 card interior tint `(245, 248, 251)` at `(960, 520)`
    s3_bg = tuple(int(v) for v in np.median(raw[515:535, 955:975], axis=(0, 1)))
    # Find the bottom dashed border of `ECAC-5 Cascade` around `y=592..608, x=1095..1125` and separate arrow tail by 3px
    for yy in range(592, 610):
        # horizontal dash spans ~10px wide (`x=1100..1116`), whereas vertical arrow shaft is only ~3px wide (`x=1107..1110`)
        dark_cols = np.where(arr[yy, 1096:1122].mean(axis=1) < 160)[0]
        if 1 <= len(dark_cols) <= 5:
            # This is the vertical arrow shaft right below the horizontal dash; clear the first 2 shaft rows directly touching the dash
            prev_dark = np.where(arr[yy - 1, 1096:1122].mean(axis=1) < 160)[0]
            if len(prev_dark) >= 7:
                arr[yy : yy + 3, 1103:1115] = np.array(s3_bg, dtype=np.uint8)
                break

    # 1a. Clear old `ECAC-5 Cascade` 5-bar funnel area (`y=505..587, x=996..1222`) to exact Stage 3 interior background `s3_bg`
    arr[505:587, 996:1222] = np.array(s3_bg, dtype=np.uint8)

    canvas = Image.fromarray(arr)

    # 1b. Redraw crisp 4x-supersampled 5-trapezoid `ECAC-5 Cascade` funnel (`x0=996..1222, y0=505..587`)
    aa = 4
    fx0, fy0, fx1, fy1 = 996, 505, 1222, 587
    fpw, fph = fx1 - fx0, fy1 - fy0
    f_hi = Image.new("RGB", (fpw * aa, fph * aa), s3_bg)
    fdraw = ImageDraw.Draw(f_hi)
    f_lbl = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", int(9.6 * aa))

    # Exact measured trapezoid geometry centered at cx = 1108.5
    cx = 1108.5 - fx0
    layers = [
        # (y_top, y_bot, half_w_top, half_w_bot, fill_rgb, label)
        (507 - fy0, 520 - fy0, 109.5, 102.0, (68, 98, 126), "L1: Eval Integrity"),
        (523 - fy0, 536 - fy0, 99.5, 92.0, (72, 109, 135), "L2: Welch-Holm Lineage"),
        (539 - fy0, 552 - fy0, 89.5, 82.0, (68, 120, 136), "L3: Scope Calibration"),
        (555 - fy0, 568 - fy0, 79.5, 72.0, (60, 132, 139), "L4: 3-Axis BibTeX"),
        (571 - fy0, 584 - fy0, 69.5, 62.0, (74, 141, 143), "L5: 2-Thread Kill Gate"),
    ]
    for yt, yb, hwt, hwb, fill_rgb, label in layers:
        poly = [
            ((cx - hwt) * aa, yt * aa),
            ((cx + hwt) * aa, yt * aa),
            ((cx + hwb) * aa, yb * aa),
            ((cx - hwb) * aa, yb * aa),
        ]
        fdraw.polygon(poly, fill=fill_rgb, outline=(36, 56, 70), width=int(1.25 * aa))
        ym = 0.5 * (yt + yb) * aa + 0.3 * aa
        fdraw.text((cx * aa, ym), label, fill=(255, 255, 255), font=f_lbl, anchor="mm")

    canvas.paste(f_hi.resize((fpw, fph), Image.Resampling.LANCZOS), (fx0, fy0))

    # 2b. Draw crisp up-right `Artifact-Claim Drift` dashed arrow pointing cleanly to bottom of `Drifted Manuscript` (`(1118, 238) -> (1172, 210)`)
    _draw_dashed_arrow(canvas, (1118.0, 238.0), (1172.0, 210.0))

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
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    out_png = DOCS_DIR / "framework.png"
    final_im.save(out_png, format="PNG", optimize=True, dpi=(dpi, dpi))
    print(f"Saved & synced polished native ONEIROS 15d GitHub framework: {out_png} ({final_im.size} @ {dpi} DPI)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

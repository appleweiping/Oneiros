#!/usr/bin/env python3
r"""Build publication-ready 300-DPI `argus_method.{png,pdf}` (`15b_ONEIROS-ARGUS` NeurIPS 2027)
from the native AI-generated diagram (`papers/neurips2027_argus/figures/argus_native_image_base.jpg`),
applying all 5 zoomed-audit surgical fixes while keeping Stage 1, Stage 3, and all dashed borders untouched:
1. Fix Stage 2 `LaTeX` icon typo `Cialm Span` -> `Claim Span`.
2. Replace Stage 2 floating middle arrow with a crisp 2-way orthogonal fork into `3-Axis Citation Verifier`
   and `Cold Cross-Family Probe`.
3. Swap Top-Band Col 2 (`Prose-Only LLM Judge`) and Col 3 (`Agent Submission`) so domain causality is
   `Public Static Benchmarks -> Agent Submission -> Prose-Only LLM Judge -> Mutable Score Logs -> False-Pass Inflation`
   and re-aim `Oracle Contamination` & `Forensic Blindness` dashed callout arrows cleanly to their true targets.
4. Replace the 3 Gaussian-blurred smudge bars inside `Prose-Only LLM Judge` (`Ignored Context`) with crisp
   dimmed vector code lines matching the adjacent mini-table.
5. Make Stage 2 `Cold Cross-Family Probe` firewall arrows symmetrical (`Cube <-> [Firewall] <-> Octahedron`).
"""

from __future__ import annotations

import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont


REPO = Path(__file__).resolve().parents[1]
FIG_DIR = REPO / "papers" / "neurips2027_argus" / "figures"
BASE_IMG = FIG_DIR / "argus_native_image_base.jpg"


def _draw_aa_arrow(
    canvas: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    color: tuple[int, int, int] = (28, 36, 48),
    width_px: float = 2.1,
    head_len: float = 6.8,
    head_hw: float = 4.2,
    dashed: bool = False,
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

    if dashed:
        cur = 0.0
        dl, gl = dash_len * aa, gap_len * aa
        while cur < end_s:
            nxt = min(end_s, cur + dl)
            mdraw.line([(sx + ux * cur, sy + uy * cur), (sx + ux * nxt, sy + uy * nxt)], fill=255, width=int(width_px * aa))
            cur += dl + gl
    else:
        mdraw.line([(sx, sy), (sx + ux * end_s, sy + uy * end_s)], fill=255, width=int(width_px * aa))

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

    # --- Fix 3 & 4: Clean blurred smudge inside `Prose-Only LLM Judge`, swap Col 2 & Col 3, and re-aim callout arrows ---
    # First clean the blurry gray smudge inside a copy of `Prose-Only LLM Judge` (`x=325..562, y=72..222`)
    judge_blk = arr[72:222, 325:562].copy()  # width = 237, height = 150
    # Erase any tip of the left callout arrow that entered `x=325..327` outside the capsule border (`x_rel < 3`)
    judge_blk[:, :3] = 255
    # Inside `judge_blk`, clear entire blurry smudge (`x_rel=80..150, y_rel=76..114`, stopping 1px left of sharp mini-table at x=476 -> x_rel=151!)
    judge_blk[76:114, 80:150] = 255
    # Draw crisp dimmed/faded code-span vector bars (`#C5CDD6` & `#D5DCE4`) matching the adjacent sharp mini-table
    j_im = Image.fromarray(judge_blk)
    j_hi = j_im.crop((80, 76, 150, 114)).resize((70 * 4, 38 * 4), Image.Resampling.LANCZOS)
    jd = ImageDraw.Draw(j_hi)
    bars = [
        (3, 5, 38, 9, (192, 200, 210)),
        (10, 13, 61, 17, (206, 213, 222)),
        (10, 21, 51, 25, (192, 200, 210)),
        (3, 29, 33, 33, (206, 213, 222)),
    ]
    for bx0, by0, bx1, by1, col in bars:
        jd.rounded_rectangle([bx0 * 4, by0 * 4, bx1 * 4, by1 * 4], radius=5, fill=col)
    j_im.paste(j_hi.resize((70, 38), Image.Resampling.LANCZOS), (80, 76))
    judge_blk = np.asarray(j_im)

    # Extract full `Agent Submission` (`x=622..798, y=72..224`, width = 176, height = 152, preserving full trailing 'n'!)
    subm_blk = arr[72:224, 622:798].copy()
    subm_blk[148 - 72 : 182 - 72, : 636 - 622] = 255
    # Remove any start of Arrow 3->4 on far right edge (`x=790..798, y=148..178`)
    subm_blk[148 - 72 : 178 - 72, 168:] = 255
    # Extract horizontal solid arrow `2 -> 3` (`x=567..633, y=150..176`, width = 66, height = 26)
    mid_arrow = arr[150:176, 567:633].copy()

    # Clear entire Col 2 + Arrow 2->3 + Col 3 + old diagonal callout arrows down to `y=241` (`Forensic Blindness` top dashed border is `y=243`)
    arr12_save = arr[150:176, 260:322].copy()
    arr[72:239, 262:798] = 255
    arr[237:242, 620:642] = 255
    arr[215:239, 248:276] = 255
    arr[150:176, 260:322] = arr12_save

    # Place `Agent Submission` (`176 px`) at `x=321..497, y=72..224`
    subm_mask = subm_blk.min(axis=2) < 250
    arr[72:224, 321:497][subm_mask] = subm_blk[subm_mask]
    # Place `Arrow 2->3` (`66 px`) at `x=484..550, y=150..176` (starts 8px right of `eval.py` card `x_end=476`, ends 5px left of Judge capsule `x_start=555`!)
    ma_mask = mid_arrow.min(axis=2) < 245
    arr[150:176, 484:550][ma_mask] = mid_arrow[ma_mask]
    # Place `Prose-Only LLM Judge` (`237 px`) at `x=552..789, y=72..222` (ends 4px left of Arrow 3->4 at `x=793`!)
    jg_mask = judge_blk.min(axis=2) < 250
    arr[72:222, 552:789][jg_mask] = judge_blk[jg_mask]

    # --- Fix 2: Erase Stage 2 floating single middle arrow (`x=656..688, y=580..605`) ---
    arr[580:605, 656:688] = 255

    # --- Fix 5: Make Stage 2 `Cold Cross-Family Probe` firewall arrows symmetric (`<-> [Wall] <->`) ---
    bi_arrow = arr[651:666, 749:771].copy()  # exact native `<->` left of brick wall (`22 x 15`)
    arr[651:666, 785:807] = bi_arrow

    canvas = Image.fromarray(arr)

    # Re-draw crisp causal dashed callout arrows in Top Band (`callout top border y=240`):
    # 1. `Oracle Contamination` (`Memorized public splits...`) -> up to `Public Static Benchmarks -> Agent Submission` (`(255, 238) -> (290, 178)`)
    _draw_aa_arrow(canvas, (255.0, 238.0), (290.0, 178.0), color=(54, 65, 80), width_px=2.1, head_len=7.4, head_hw=4.5, dashed=True)
    # 2. `Forensic Blindness` (`Prose judges miss split leaks...`) -> straight up to `Prose-Only LLM Judge` (`(668, 238) -> (668, 220)`)
    _draw_aa_arrow(canvas, (656.0, 238.0), (670.0, 220.0), color=(54, 65, 80), width_px=2.1, head_len=6.8, head_hw=4.3, dashed=True)

    # --- Fix 1: Stage 2 `LaTeX` card `Cialm Span` -> `Claim Span` (`x=506..557, y=647..659`) ---
    doc_bg = tuple(int(v) for v in np.median(raw[636:645, 535:548], axis=(0, 1)))
    aa = 4
    cx0, cy0, cx1, cy1 = 506, 646, 557, 659
    cpw, cph = cx1 - cx0, cy1 - cy0
    c_hi = Image.new("RGB", (cpw * aa, cph * aa), doc_bg)
    cdraw = ImageDraw.Draw(c_hi)
    f_cl = ImageFont.truetype(r"C:\Windows\Fonts\arial.ttf", int(8.6 * aa))
    cdraw.text((0.5 * cpw * aa, 0.52 * cph * aa), "Claim Span", fill=(26, 32, 42), font=f_cl, anchor="mm")
    canvas.paste(c_hi.resize((cpw, cph), Image.Resampling.LANCZOS), (cx0, cy0))

    # --- Fix 2b: Stage 2 crisp 2-way orthogonal fork arrow (`Deterministic Lineage` `x=654` -> `3-Axis Citation` & `Cold Probe` `x=690`) ---
    # Draw clean anti-aliased stem `(655, 588) -> (671, 588)` + vertical spine `(671, 532) .. (671, 646)` + two horizontal arrowheads into `x=689`
    fk_aa = 4
    fx0, fy0, fx1, fy1 = 653, 520, 692, 660
    fpw, fph = fx1 - fx0, fy1 - fy0
    fmask = Image.new("L", (fpw * fk_aa, fph * fk_aa), 0)
    fd = ImageDraw.Draw(fmask)
    sw = int(2.1 * fk_aa)
    # Horizontal entry stem
    fd.line([((655 - fx0) * fk_aa, (588 - fy0) * fk_aa), ((671 - fx0) * fk_aa, (588 - fy0) * fk_aa)], fill=255, width=sw)
    # Vertical spine with rounded joins
    fd.line([((671 - fx0) * fk_aa, (532 - fy0) * fk_aa), ((671 - fx0) * fk_aa, (646 - fy0) * fk_aa)], fill=255, width=sw)
    for ty in (532, 646):
        fd.line([((671 - fx0) * fk_aa, (ty - fy0) * fk_aa), ((684 - fx0) * fk_aa, (ty - fy0) * fk_aa)], fill=255, width=sw)
        tx_hi, ty_hi = (689 - fx0) * fk_aa, (ty - fy0) * fk_aa
        bx_hi = (682.5 - fx0) * fk_aa
        hw_hi = 4.1 * fk_aa
        fd.polygon([(tx_hi, ty_hi), (bx_hi, ty_hi - hw_hi), (bx_hi, ty_hi + hw_hi)], fill=255)
    fsub = canvas.crop((fx0, fy0, fx1, fy1))
    fsub = Image.composite(Image.new("RGB", (fpw, fph), (28, 36, 48)), fsub, fmask.resize((fpw, fph), Image.Resampling.LANCZOS))
    canvas.paste(fsub, (fx0, fy0))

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
    out_png = FIG_DIR / "argus_method.png"
    out_pdf = FIG_DIR / "argus_method.pdf"
    final_im.save(out_png, format="PNG", optimize=True, dpi=(dpi, dpi))
    final_im.save(out_pdf, format="PDF", resolution=float(dpi))
    print(f"Saved & synced polished native ARGUS 15b framework: {out_png} ({final_im.size} @ {dpi} DPI)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Surgical 300-DPI super-resolution polisher for all 4 ONEIROS suite framework figures
(2752 x 1536 px, exact 2x of 1376 x 768 -> zero LaTeX layout shift):
- 15a: papers/icml2027_oneiros/figures/oneiros_method.{png,pdf}
- 15b: papers/neurips2027_argus/figures/argus_method.{png,pdf}
- 15c: papers/iclr2027_themis/figures/themis_method.{png,pdf}
- 15d: docs/assets/framework.png
"""

from __future__ import annotations

import io
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageFilter
import pikepdf
import pymupdf


REPO = Path(__file__).resolve().parents[1]
ASSETS_STAGE = REPO / "docs" / "assets" / "base_plates"


def scrub_pdf(pdf_path: Path) -> None:
    doc = pymupdf.open(pdf_path)
    doc.set_metadata({k: "" for k in ("format", "title", "author", "subject", "keywords", "creator", "producer", "creationDate", "modDate", "trapped")})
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
    mx = arr.max(axis=2).astype(np.int32)
    mn = arr.min(axis=2).astype(np.int32)
    arr[(mn >= 249) & ((mx - mn) <= 4)] = 255

    if kind == "15b":
        # 1) Replace '42' in Mutable Score Logs (raw x=993..1008, y=139..156) with clean white
        arr[139:156, 992:1009] = 255
        # 2) Replace non-hex characters row above 'Sealed Test Oracles (SHA-256)' (raw x=248..412, y=520..540)
        hd_fill = np.median(arr[500:514, 260:380].reshape(-1, 3), axis=0).round().astype(np.uint8)
        arr[520:540, 248:412] = hd_fill
    elif kind == "15d":
        # Clean 'Lineage-Lppkcd LaTeX' under document icon inside white Lifecycle Delivery card (raw x=924..982, y=641..681)
        arr[641:681, 924:982] = 255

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

    if kind == "15b":
        lx, ly = m_pt(1000.0, 148.0)
        ax.text(lx, ly, "51", fontsize=pt(21.5), fontfamily="Arial", color="#1E293B", ha="center", va="center", zorder=9)
        hx1, hy1 = m_pt(330.0, 526.0)
        hx2, hy2 = m_pt(330.0, 535.5)
        ax.text(hx1, hy1, "8f4e2b91c0d7a36e5b14c9082f7d3a5f", fontsize=pt(14.5), fontfamily="Consolas", color="#334155", ha="center", va="center", zorder=9)
        ax.text(hx2, hy2, "6378963586560989628925672884e1b0", fontsize=pt(14.5), fontfamily="Consolas", color="#334155", ha="center", va="center", zorder=9)
    elif kind == "15d":
        tx, ty = m_pt(953.0, 660.5)
        ax.text(tx, ty, "Lineage-\nLocked\nLaTeX", fontsize=pt(16.5), fontfamily="Arial", color="#1E293B", linespacing=1.08, ha="center", va="center", zorder=9)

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

    print(f"[SAVED ONEIROS {kind}] {out_png} ({W}x{H})")


def main() -> int:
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

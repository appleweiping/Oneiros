#!/usr/bin/env python3
"""Build all four 600-DPI UHD (5376 x 3024) ONEIROS suite framework figures and true vector PDFs.

Renders pure 1344 x 756 cel-shaded vector SVG specifications via Google Chrome Skia at
device_scale_factor=4 (5376 x 3024 @ 600 DPI) and exports true infinite-resolution vector PDFs
(with embedded Roboto Condensed and STIX Type0 fonts), followed by double-blind PDF metadata
scrubbing:
- 15a: papers/icml2027_oneiros/figures/oneiros_method.{png,pdf}
- 15b: papers/neurips2027_argus/figures/argus_method.{png,pdf}
- 15c: papers/iclr2027_themis/figures/themis_method.{png,pdf}
- 15d: docs/assets/framework.png
"""

from __future__ import annotations

import io
import shutil
import sys
from collections.abc import Callable
from pathlib import Path

import pikepdf
import pymupdf
from PIL import Image
from playwright.sync_api import Browser, sync_playwright

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from svg_plates_15a_15d import build_15a_html, build_15d_html  # noqa: E402
from svg_plates_15b_15c import build_15b_html, build_15c_html  # noqa: E402

REPO = SCRIPT_DIR.parent
ASSETS_STAGE = REPO / "docs" / "assets" / "base_plates"
OUT_W, OUT_H = 5376, 3024
OUT_DPI = 600


def scrub_pdf(pdf_path: Path) -> None:
    """Strip all producer, creator, timestamp, and XMP metadata for double-blind hygiene."""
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
        for key in list(pdf.docinfo.keys()):
            del pdf.docinfo[key]
        pdf.save(
            str(tmp2),
            deterministic_id=True,
            object_stream_mode=pikepdf.ObjectStreamMode.generate,
        )
    tmp1.unlink(missing_ok=True)
    tmp2.replace(pdf_path)


JOBS: dict[str, tuple[Callable[[], str], Path, Path, Path, Path | None]] = {
    "15a": (
        build_15a_html,
        ASSETS_STAGE / "oneiros_15a_base.png",
        REPO / "papers" / "icml2027_oneiros" / "figures" / "oneiros_method.png",
        REPO / "papers" / "icml2027_oneiros" / "figures" / "oneiros_native_image_base.jpg",
        REPO / "papers" / "icml2027_oneiros" / "figures" / "oneiros_method.pdf",
    ),
    "15b": (
        build_15b_html,
        ASSETS_STAGE / "argus_15b_base.png",
        REPO / "papers" / "neurips2027_argus" / "figures" / "argus_method.png",
        REPO / "papers" / "neurips2027_argus" / "figures" / "argus_native_image_base.jpg",
        REPO / "papers" / "neurips2027_argus" / "figures" / "argus_method.pdf",
    ),
    "15c": (
        build_15c_html,
        ASSETS_STAGE / "themis_15c_base.png",
        REPO / "papers" / "iclr2027_themis" / "figures" / "themis_method.png",
        REPO / "papers" / "iclr2027_themis" / "figures" / "themis_native_image_base.jpg",
        REPO / "papers" / "iclr2027_themis" / "figures" / "themis_method.pdf",
    ),
    "15d": (
        build_15d_html,
        ASSETS_STAGE / "oneiros_15d_base.png",
        REPO / "docs" / "assets" / "framework.png",
        REPO / "docs" / "assets" / "oneiros_github_native_image_base.jpg",
        None,
    ),
}


def _find_chrome() -> str | None:
    for cand in ("/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser"):
        if Path(cand).exists():
            return cand
    return shutil.which("google-chrome") or shutil.which("chromium")


def _render_with_browser(browser: Browser, kind: str) -> None:
    html_fn, out_stage_png, out_png, out_jpg, out_pdf = JOBS[kind]
    html_doc = html_fn()

    page = browser.new_page(viewport={"width": 1344, "height": 756}, device_scale_factor=4)
    page.set_content(html_doc, wait_until="load")
    raw_png = page.screenshot(type="png")

    uhd = Image.open(io.BytesIO(raw_png)).convert("RGB")
    assert uhd.size == (OUT_W, OUT_H), f"Expected {(OUT_W, OUT_H)}, got {uhd.size}"

    out_png.parent.mkdir(parents=True, exist_ok=True)
    out_jpg.parent.mkdir(parents=True, exist_ok=True)
    out_stage_png.parent.mkdir(parents=True, exist_ok=True)

    uhd.save(out_png, format="PNG", optimize=True, compress_level=9, dpi=(OUT_DPI, OUT_DPI))
    uhd.save(out_jpg, format="JPEG", quality=94, optimize=True, subsampling=0, dpi=(OUT_DPI, OUT_DPI))
    uhd.resize((1344, 756), Image.Resampling.LANCZOS).save(
        out_stage_png,
        format="PNG",
        optimize=True,
        compress_level=9,
    )

    if out_pdf is not None:
        pdf_bytes = page.pdf(
            width="8.96in",
            height="5.04in",
            scale=0.64,
            print_background=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        out_pdf.write_bytes(pdf_bytes)
        scrub_pdf(out_pdf)

    page.close()

    png_mb = out_png.stat().st_size / (1024 * 1024)
    pdf_info = f", vector_pdf={out_pdf.stat().st_size / 1024:.1f} KiB" if out_pdf else ""
    print(
        f"[{kind}] {out_png.relative_to(REPO)} ({OUT_W}x{OUT_H} @ {OUT_DPI} DPI, png={png_mb:.2f} MiB{pdf_info})"
    )


def build_figure(kind: str) -> None:
    if kind not in JOBS:
        raise ValueError(f"Unknown figure kind: {kind!r}")
    chrome = _find_chrome()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        try:
            _render_with_browser(browser, kind)
        finally:
            browser.close()


def main(argv: list[str] | None = None) -> int:
    args = argv if argv is not None else sys.argv[1:]
    targets = args if args else list(JOBS.keys())
    chrome = _find_chrome()
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=chrome, args=["--no-sandbox"])
        try:
            for kind in targets:
                if kind not in JOBS:
                    raise ValueError(f"Unknown figure kind: {kind!r}")
                _render_with_browser(browser, kind)
        finally:
            browser.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

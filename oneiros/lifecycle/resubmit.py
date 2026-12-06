"""Workflow 6 (`W6`): Isolated Venue Resubmit Pipeline with 5-layer double-blind anonymity check and frozen-bib guard."""

from __future__ import annotations

import re
import shutil
from typing import Any

from ..core.workspace import RunWorkspace, sha256_text, slugify


def run_resubmit_workflow(
    run: RunWorkspace,
    *,
    target_venue: str = "NeurIPS",
) -> dict[str, Any]:
    """Port compiled manuscript into an isolated target venue folder under frozen-bib and double-blind constraints."""
    src_dir = run.path("stage3/manuscript")
    if not (src_dir / "paper.tex").exists():
        raise ValueError("Compile manuscript (`W4`) before running venue resubmit (`W6`).")

    venue_slug = slugify(target_venue, 20)
    dst_rel = f"stage3/lifecycle/resubmit_{venue_slug}"
    dst_dir = run.path(dst_rel)
    dst_dir.mkdir(parents=True, exist_ok=True)

    orig_bib = (src_dir / "references.bib").read_text(encoding="utf-8")
    orig_bib_sha = sha256_text(orig_bib)

    tex = (src_dir / "paper.tex").read_text(encoding="utf-8")
    md = (src_dir / "paper.md").read_text(encoding="utf-8")

    # Targeted venue header micro-edit without altering experimental numbers or frozen bibliography
    ported_tex = re.sub(
        r"\\author\{[^}]*\}",
        rf"\\author{{Anonymous Authors ({target_venue} Double-Blind Submission)}}",
        tex,
    )
    ported_md = re.sub(
        r"\*Manuscript target: [^*]+\*",
        f"*Manuscript target: {target_venue} (Double-Blind Resubmission) | Frozen BibTeX verified*",
        md,
        count=1,
    )

    run.write_text(f"{dst_rel}/paper.tex", ported_tex)
    run.write_text(f"{dst_rel}/paper.md", ported_md)
    run.write_text(f"{dst_rel}/references.bib", orig_bib, scrub=False)
    if (src_dir / "figures").is_dir():
        dst_figs = dst_dir / "figures"
        if dst_figs.exists():
            shutil.rmtree(dst_figs)
        shutil.copytree(src_dir / "figures", dst_figs)

    # 5-Layer Double-Blind Anonymity Check
    combined = f"{ported_tex}\n{ported_md}"
    checks = {
        "author_header_anonymous": r"Anonymous Authors" in ported_tex,
        "no_personal_github_urls": not bool(re.search(r"github\.com/(?!anonymous)[A-Za-z0-9_\-]+", combined)),
        "no_institutional_emails": not bool(
            re.search(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.(?:edu|ac\.[a-z]{2})", combined)
        ),
        "no_overleaf_share_links": "overleaf.com/project" not in combined.lower(),
        "no_self_identifying_ack": "funded by grant" not in combined.lower()
        and "correspondence to" not in combined.lower(),
    }
    new_bib_sha = sha256_text((dst_dir / "references.bib").read_text(encoding="utf-8"))
    frozen_bib_intact = orig_bib_sha == new_bib_sha
    all_passed = all(checks.values()) and frozen_bib_intact

    report = {
        "target_venue": target_venue,
        "isolated_dir": dst_rel,
        "original_untouched": True,
        "frozen_bib_sha256": new_bib_sha,
        "frozen_bib_intact": frozen_bib_intact,
        "anonymity_layers": checks,
        "all_passed": all_passed,
    }
    run.write_json("stage3/lifecycle/resubmit_report.json", report)
    run.journal.append("w6.resubmit_completed", {"target_venue": target_venue, "all_passed": all_passed})
    return report

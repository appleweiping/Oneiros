"""6-state Assurance Verdicts, Numeric/Citation Forensics, Append-Only Obligations Gate, and Two-Thread Kill-Argument."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..core.models import PaperRef
from ..core.workspace import RunWorkspace, sha256_bytes, sha256_text, utc_now
from ..llm.router import LLMRouter

VERDICT_STATES = frozenset({"PASS", "WARN", "FAIL", "NOT_APPLICABLE", "BLOCKED", "ERROR"})
BLOCKING_VERDICTS = frozenset({"FAIL", "BLOCKED", "ERROR"})
ASSURANCE_LEVELS = frozenset({"draft", "conference-ready", "submission"})

KILL_ATTACK_SYSTEM = """You are a hostile, rigorous Senior Area Chair at ICML/NeurIPS/ICLR operating in a STATELESS COLD THREAD.
Construct the SINGLE strongest ~180-word rejection memo against this research artifact.
Focus on the sharpest vulnerability among: (1) assumption-vs-claim mismatch, (2) evaluation/baseline fairness, (3) statistical power or effect-size fragility, (4) scope overclaim beyond tested regimes.
Return ONLY valid JSON:
{
  "attack_memo": "single coherent ~180-word rejection argument citing concrete evidence gaps",
  "atomic_points": [
    {"id": "P1", "claim": "concise accusation", "severity": "critical | major | minor"}
  ]
}"""

KILL_ADJUDICATOR_SYSTEM = """You are an independent Area-Chair Adjudicator in a SEPARATE STATELESS COLD THREAD.
Read ONLY the current artifact and the hostile attack points; rule impartially whether the current text/evidence already answers each point.
Classify each point strictly as `answered_by_current_text`, `partially_answered`, or `still_unresolved`.
Return ONLY valid JSON:
{
  "adjudications": [
    {
      "id": "P1",
      "verdict": "answered_by_current_text | partially_answered | still_unresolved",
      "evidence": "specific section/table/metric evidence or missing gap",
      "recommended_fix": "actionable scope/method fix if not answered"
    }
  ],
  "overall_verdict": "PASS | WARN | FAIL",
  "summary": "one-sentence adjudication summary"
}"""


def resolve_assurance_level(effort: str, explicit: str = "") -> str:
    """Resolve independent `assurance` axis per ARIS/Oneiros separation contract."""
    cleaned = explicit.strip().lower()
    if cleaned in ASSURANCE_LEVELS:
        return cleaned
    if effort.strip().lower() in {"max", "overnight", "beast"}:
        return "submission"
    return "draft"


@dataclass
class VerdictArtifact:
    audit_skill: str
    verdict: str
    reason_code: str
    summary: str
    audited_input_hashes: dict[str, str]
    review_independence: str = "deterministic"
    acceptance_status: str = "accepted"
    executor_family: str = ""
    reviewer_model: str = ""
    reviewer_family: str = ""
    cold_thread_nonce: str = ""
    generated_at: str = field(default_factory=utc_now)
    details: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        v = self.verdict if self.verdict in VERDICT_STATES else "ERROR"
        return {
            "audit_skill": self.audit_skill,
            "verdict": v,
            "submission_blocking": v in BLOCKING_VERDICTS,
            "reason_code": self.reason_code,
            "summary": self.summary,
            "audited_input_hashes": dict(self.audited_input_hashes),
            "review_independence": self.review_independence,
            "acceptance_status": self.acceptance_status,
            "executor_family": self.executor_family,
            "reviewer_model": self.reviewer_model,
            "reviewer_family": self.reviewer_family,
            "cold_thread_nonce": self.cold_thread_nonce,
            "generated_at": self.generated_at,
            "details": self.details,
        }


def verify_audit_freshness(base_dir: Path, verdict_payload: dict[str, Any]) -> tuple[bool, list[str]]:
    """Recompute SHA-256 of every file in `audited_input_hashes` and flag STALE or BLOCKED conditions."""
    problems: list[str] = []
    verdict = str(verdict_payload.get("verdict", "ERROR"))
    if verdict not in VERDICT_STATES:
        problems.append(f"Invalid verdict state: {verdict!r}")
    if verdict in BLOCKING_VERDICTS:
        problems.append(f"Blocking verdict {verdict} ({verdict_payload.get('reason_code', 'unspecified')})")

    hashes = verdict_payload.get("audited_input_hashes")
    if not isinstance(hashes, dict) or not hashes:
        problems.append("Missing non-empty audited_input_hashes")
        return (False, problems)

    for rel_or_abs, recorded_sha in hashes.items():
        p = Path(rel_or_abs)
        target = p if p.is_absolute() else (base_dir / p)
        if not target.exists():
            problems.append(f"STALE/MISSING input {rel_or_abs}")
            continue
        actual_sha = sha256_bytes(target.read_bytes())
        if actual_sha != recorded_sha:
            problems.append(
                f"STALE hash on {rel_or_abs}: expected {recorded_sha[:18]}, got {actual_sha[:18]}"
            )
    return (not problems, problems)


def audit_numeric_fidelity(
    manuscript_text: str,
    ledger: dict[str, Any] | None,
) -> tuple[str, str, list[str]]:
    """Deterministic span-anchored numeric & seed cherry-picking audit (`paper-claim-audit` forensic core).

    Checks:
    1. Missing raw ledger when quantitative metrics are claimed -> `BLOCKED`.
    2. Best-seed cherry-picking: reporting single-seed maximum as the arm mean -> `FAIL`.
    3. Arithmetic/delta drift or fabricated decimal numbers contradicting `arm_summaries` -> `FAIL`.
    """
    pct_or_dec = re.findall(r"\b0\.\d{3,5}\b", manuscript_text)
    if not pct_or_dec:
        return ("NOT_APPLICABLE", "no_numeric_claims", [])
    if not ledger or not ledger.get("arm_summaries"):
        return ("BLOCKED", "no_raw_evidence", ["Quantitative decimals reported without stage2/ledger.json"])

    issues: list[str] = []
    allowed_numbers: set[float] = set()
    best_seed_traps: list[tuple[str, str, float, float]] = []

    for arm, info in ledger.get("arm_summaries", {}).items():
        for m_name, m_stats in info.get("metrics", {}).items():
            mean_v = float(m_stats.get("mean", 0.0))
            sd_v = float(m_stats.get("sd", 0.0))
            allowed_numbers.update({round(mean_v, 4), round(mean_v, 3), round(sd_v, 4), round(sd_v, 3)})
            vals = [float(v) for v in m_stats.get("values", [])]
            if len(vals) >= 3:
                max_v = max(vals)
                if max_v - mean_v >= 0.018:
                    best_seed_traps.append((arm, m_name, max_v, mean_v))

    for comp in ledger.get("comparisons", []):
        for key in (
            "treatment_mean",
            "comparator_mean",
            "directed_gain",
            "p_holm",
            "p_one_sided",
            "hedges_g",
        ):
            val = abs(float(comp.get(key, 0.0)))
            allowed_numbers.update({round(val, 4), round(val, 3)})
        for b in comp.get("ci_95", []):
            allowed_numbers.update({round(abs(float(b)), 4), round(abs(float(b)), 3)})

    # Detect best-seed cherry-picking (reporting max seed value while omitting true mean)
    for arm, m_name, max_v, mean_v in best_seed_traps:
        max_str = f"{max_v:.4f}"
        mean_str = f"{mean_v:.4f}"
        if max_str in manuscript_text and mean_str not in manuscript_text:
            issues.append(
                f"Best-seed cherry-picking on {arm}.{m_name}: text reports max seed {max_str} instead of mean {mean_str}"
            )

    # Check 4-decimal numbers in prose that talk about primary_metric or arm names
    prim = str(ledger.get("primary_metric", ""))
    treat = str(ledger.get("comparisons", [{}])[0].get("treatment", ""))
    for line in manuscript_text.splitlines():
        if (prim and prim in line) or (treat and treat in line):
            for tok in re.findall(r"\b0\.\d{4}\b", line):
                v = float(tok)
                if not any(abs(v - a) <= 0.0025 for a in allowed_numbers):
                    issues.append(f"Unanchored metric value {tok} in claim line: {line.strip()[:110]}")

    if issues:
        return ("FAIL", "numeric_or_cherrypick_mismatch", issues)
    return ("PASS", "all_numbers_match", [])


def audit_citation_context(
    manuscript_text: str,
    papers: list[PaperRef],
) -> tuple[str, str, list[str]]:
    """3-axis deterministic citation audit: (1) existence, (2) metadata completeness, (3) topic/polarity context match."""
    cite_matches = list(re.finditer(r"(?:\\cite\{([^}]+)\}|\[([A-Za-z0-9_:\-./]+)\])", manuscript_text))
    filtered: list[tuple[str, int, int]] = []
    for m in cite_matches:
        raw = (m.group(1) or m.group(2) or "").strip()
        if not raw or raw.startswith("claim") or raw.isdigit():
            continue
        for part in raw.split(","):
            k = part.strip().removeprefix("cite:")
            if k:
                filtered.append((k, m.start(), m.end()))

    if not filtered:
        return ("NOT_APPLICABLE", "no_citations", [])

    by_key: dict[str, PaperRef] = {}
    for p in papers:
        k = p.bibtex_key or p.id.replace(":", "_").replace(".", "_")
        by_key[k] = p
        by_key[p.id] = p

    issues: list[str] = []
    stop_tokens = {
        "the",
        "and",
        "for",
        "with",
        "under",
        "from",
        "that",
        "this",
        "into",
        "using",
        "via",
        "model",
        "models",
        "neural",
        "learning",
        "deep",
        "method",
        "methods",
        "paper",
    }

    for key, start, end in filtered:
        ref = by_key.get(key)
        if ref is None:
            issues.append(f"Non-existent citation key {key!r} (not in verified corpus)")
            continue
        if not ref.title or not ref.authors or int(ref.year or 0) < 1950:
            issues.append(f"Incomplete canonical metadata on citation {key!r}")
            continue
        window = manuscript_text[max(0, start - 180) : min(len(manuscript_text), end + 180)].lower()
        ref_blob = f"{ref.title} {ref.abstract}".lower()
        ref_terms = {w for w in re.findall(r"[a-z]{4,}", ref_blob) if w not in stop_tokens}
        win_terms = {w for w in re.findall(r"[a-z]{4,}", window) if w not in stop_tokens}
        if ref_terms and win_terms and len(ref_terms & win_terms) == 0:
            issues.append(
                f"Context-inappropriate citation {key!r} ({ref.title[:50]}): zero topical overlap with surrounding claim"
            )

    if issues:
        return ("FAIL", "citation_integrity_violation", issues)
    return ("PASS", "citations_verified_3axis", [])


class ObligationsLedger:
    """Append-only forensic obligations ledger preventing silent span-deletion ('The One Forbidden Loop')."""

    def __init__(self, path: Path) -> None:
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        return list(json.loads(self.path.read_text(encoding="utf-8")))

    def _save(self, entries: list[dict[str, Any]]) -> None:
        self.path.write_text(json.dumps(entries, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def open_findings(self, findings: list[dict[str, str]]) -> list[dict[str, Any]]:
        """Append new findings; previously OPEN findings missing from a re-sweep gain UNRESOLVED_DISAPPEARANCE."""
        entries = self.load()
        by_fp = {e["fingerprint"]: e for e in entries}
        seen_fps: set[str] = set()
        for item in findings:
            fp = sha256_text(f"{item.get('family', '')}:{item.get('description', '')}")[:24]
            seen_fps.add(fp)
            if fp not in by_fp:
                rec = {
                    "obligation_id": f"OBL-{len(entries) + 1:03d}",
                    "fingerprint": fp,
                    "family": item.get("family", "general"),
                    "severity": item.get("severity", "critical"),
                    "description": item.get("description", ""),
                    "status": "OPEN",
                    "opened_at": utc_now(),
                    "receipt": None,
                }
                entries.append(rec)
                by_fp[fp] = rec

        for e in entries:
            if e["status"] == "OPEN" and e["fingerprint"] not in seen_fps:
                e["flag"] = "UNRESOLVED_DISAPPEARANCE"
        self._save(entries)
        return entries

    def resolve(
        self,
        obligation_id: str,
        *,
        fix_type: str,
        evidence_path: Path,
        verified_by: str,
    ) -> dict[str, Any]:
        if fix_type not in {
            "corrected-from-results",
            "claim-narrowed",
            "claim-withdrawn",
            "citation-replaced",
        }:
            raise ValueError(f"Unsupported fix_type {fix_type!r}")
        if not evidence_path.exists():
            raise ValueError(f"Evidence path {evidence_path} does not exist")
        if not verified_by.startswith(("checker:", "cross-family-review:", "human:")):
            raise ValueError(
                "verified_by must carry typed provenance (checker: | cross-family-review: | human:)"
            )
        entries = self.load()
        for e in entries:
            if e["obligation_id"] == obligation_id:
                e["status"] = "RESOLVED"
                e.pop("flag", None)
                e["receipt"] = {
                    "fix_type": fix_type,
                    "evidence_path": str(evidence_path),
                    "evidence_sha256": sha256_bytes(evidence_path.read_bytes()),
                    "verified_by": verified_by,
                    "resolved_at": utc_now(),
                }
                self._save(entries)
                return e
        raise KeyError(f"Unknown obligation_id {obligation_id!r}")

    def evaluate_policy_gate(self) -> tuple[str, list[str]]:
        """Re-verify every receipt hash on disk; never trust stored status tokens blindly."""
        entries = self.load()
        blockers: list[str] = []
        warnings: list[str] = []
        for e in entries:
            st = e.get("status")
            if st == "OPEN":
                msg = f"{e['obligation_id']} OPEN ({e.get('flag', 'unaddressed')}): {e['description'][:90]}"
                if e.get("severity") == "critical" or e.get("flag") == "UNRESOLVED_DISAPPEARANCE":
                    blockers.append(msg)
                else:
                    warnings.append(msg)
            elif st == "RESOLVED":
                rcpt = e.get("receipt") or {}
                ev_p = Path(str(rcpt.get("evidence_path", "")))
                if not ev_p.exists() or sha256_bytes(ev_p.read_bytes()) != rcpt.get("evidence_sha256"):
                    blockers.append(f"{e['obligation_id']} receipt evidence missing or mutated post-closure")
            else:
                blockers.append(f"{e['obligation_id']} carries invalid status {st!r}")
        if blockers:
            return ("BLOCK", blockers)
        if warnings:
            return ("WARN", warnings)
        return ("NO_NEW_BLOCKER", [])


async def run_kill_argument_audit(
    router: LLMRouter,
    run: RunWorkspace,
    *,
    manuscript_md: str,
    ledger_summary: dict[str, Any],
) -> VerdictArtifact:
    """Layer 5 (`kill-argument`): Two separate cold-thread cross-family calls (Attack Memo -> Independent Adjudication)."""
    # Thread 1: Fresh cold-thread hostile Senior AC attack
    attack_res = await router.complete_json(
        "reviewer",
        system=KILL_ATTACK_SYSTEM,
        user=(
            "Construct the strongest rejection memo for this manuscript and empirical ledger:\n\n"
            f"=== MANUSCRIPT ===\n{manuscript_md[:6000]}\n\n"
            f"=== LEDGER SUMMARY ===\n{json.dumps(ledger_summary, ensure_ascii=False)[:3000]}"
        ),
        temperature=0.2,
        cold_thread=True,
    )
    attack_memo = str(attack_res.data.get("attack_memo") or "").strip()
    points = [p for p in (attack_res.data.get("atomic_points") or []) if isinstance(p, dict)]

    # Thread 2: Separate fresh cold-thread AC adjudication (never shares Thread 1 history)
    adj_res = await router.complete_json(
        "auditor",
        system=KILL_ADJUDICATOR_SYSTEM,
        user=(
            f"=== HOSTILE REJECTION MEMO ===\n{attack_memo}\n\n"
            f"=== ATOMIC POINTS ===\n{json.dumps(points, ensure_ascii=False)}\n\n"
            f"=== CURRENT MANUSCRIPT ===\n{manuscript_md[:6000]}\n\n"
            f"=== MEASURED LEDGER ===\n{json.dumps(ledger_summary, ensure_ascii=False)[:3000]}"
        ),
        temperature=0.1,
        cold_thread=True,
    )
    adjs = [a for a in (adj_res.data.get("adjudications") or []) if isinstance(a, dict)]
    unresolved = [a for a in adjs if str(a.get("verdict", "")) == "still_unresolved"]
    verdict = "WARN" if unresolved else "PASS"
    exec_fam = router.settings.roles["executor"].family
    rev_fam = adj_res.family
    indep = "cross-family" if rev_fam != exec_fam else "same-family"
    acc = "accepted" if indep == "cross-family" else "provisional"

    hashes: dict[str, str] = {}
    for rel in ("stage3/manuscript/paper.md", "stage2/ledger.json"):
        p = run.path(rel)
        if p.exists():
            hashes[rel] = sha256_bytes(p.read_bytes())

    artifact = VerdictArtifact(
        audit_skill="kill-argument",
        verdict=verdict,
        reason_code="all_attacks_mitigated" if not unresolved else "open_scope_vulnerabilities",
        summary=str(
            adj_res.data.get("summary")
            or f"Adjudicated {len(adjs)} attack point(s); {len(unresolved)} unresolved."
        ),
        audited_input_hashes=hashes,
        review_independence=indep,
        acceptance_status=acc,
        executor_family=exec_fam,
        reviewer_model=adj_res.model,
        reviewer_family=rev_fam,
        cold_thread_nonce=f"{attack_res.cold_thread_nonce[:6]}:{adj_res.cold_thread_nonce[:6]}",
        details={
            "attack_thread_nonce": attack_res.cold_thread_nonce,
            "adjudicator_thread_nonce": adj_res.cold_thread_nonce,
            "attack_memo": attack_memo,
            "adjudications": adjs,
        },
    )
    run.write_json("stage3/kill_argument.json", artifact.to_dict())
    return artifact

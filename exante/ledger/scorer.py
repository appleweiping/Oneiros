"""Evidence ledger: deterministic verdicts for every pre-registered prediction.

``build_ledger`` is a *pure* function of (locked pre-registration, journaled result files,
analysis parameters). ``exante verify`` re-runs it and compares digests, so the ledger can be
audited byte-for-byte.

Verdict rules for a prediction "treatment beats comparator on metric by at least δ"
(direction ``greater``; ``less`` mirrors the sign):

* ``missing``       fewer than two observations in either arm;
* ``refuted``       the upper bound of the (1 − α) bootstrap CI of the directed difference is
                    below δ — the pre-registered smallest effect of interest is excluded
                    (this includes significant-but-trivial effects);
* ``corroborated``  one-sided Welch p (Holm-adjusted across confirmatory predictions) < α
                    **and** the CI lower bound is above zero;
* ``inconclusive``  anything else.

Kill criteria trip when their prediction is refuted, or when ``mean(arm, metric) <op> value``.
Any tripped kill criterion makes the run outcome ``falsified``.
"""

from __future__ import annotations

import operator
from collections.abc import Sequence
from statistics import fmean, stdev
from typing import Any

from ..config import Settings
from ..core.canonical import digest
from ..core.models import LedgerEntry, Preregistration, Verdict
from ..core.workspace import Run
from ..prereg.lock import load_current
from .calibrator import license_level
from .ingest import ResultFile, load_results
from .stats import bootstrap_ci, hedges_g, holm, welch

LEDGER_SCHEMA = "exante.ledger/1"
_OPS = {"<": operator.lt, "<=": operator.le, ">": operator.gt, ">=": operator.ge}


def _round(value: float, places: int = 6) -> float:
    return float(round(value, places))


def _sig(value: float, digits: int = 6) -> float:
    """Round to significant digits (keeps tiny p-values such as 3.2e-20 instead of 0)."""

    return float(f"{value:.{digits}g}")


def _seed_for(prereg_digest: str, prediction_id: str) -> int:
    return int(digest({"prereg": prereg_digest, "prediction": prediction_id})[7:23], 16)


def _values(files: Sequence[ResultFile], arm: str, metric: str) -> tuple[list[float], list[str]]:
    rows: list[tuple[int, float]] = []
    sources: list[str] = []
    for f in files:
        hit = False
        for o in f.observations:
            if o.arm == arm and o.metric == metric:
                rows.append((o.seed, o.value))
                hit = True
        if hit:
            sources.append(f.relative)
    rows.sort()
    return [v for _, v in rows], sources


def _evaluate(
    prereg: Preregistration,
    prereg_digest: str,
    files: Sequence[ResultFile],
    resamples: int,
) -> dict[str, dict[str, Any]]:
    """Raw statistics per prediction (before multiplicity adjustment)."""

    out: dict[str, dict[str, Any]] = {}
    for p in prereg.predictions:
        usable = [f for f in files if f.prereg_version >= p.added_in_version]
        x, src_x = _values(usable, p.treatment, p.metric)
        y, src_y = _values(usable, p.comparator, p.metric)
        sources = sorted(set(src_x) | set(src_y))
        contributing = [f for f in usable if f.relative in sources]
        record: dict[str, Any] = {
            "n": {p.treatment: len(x), p.comparator: len(y)},
            "sources": sources,
            "attested": bool(contributing) and all(f.attested for f in contributing),
            "provenance_complete": bool(contributing) and all(f.provenance_complete for f in contributing),
            "stats": {},
        }
        if len(x) < 2 or len(y) < 2:
            record["p_raw"] = 1.0
            out[p.id] = record
            continue
        hi, lo = (x, y) if p.direction == "greater" else (y, x)
        test = welch(hi, lo)
        seed = _seed_for(prereg_digest, p.id)
        ci_lo, ci_hi = bootstrap_ci(hi, lo, level=1 - prereg.alpha, resamples=resamples, seed=seed)
        record["p_raw"] = test["p"]
        record["stats"] = {
            "mean_treatment": _round(fmean(x)),
            "mean_comparator": _round(fmean(y)),
            "sd_treatment": _round(stdev(x)),
            "sd_comparator": _round(stdev(y)),
            "directed_diff": _round(test["diff"]),
            "welch_t": _round(test["t"]) if abs(test["t"]) != float("inf") else None,
            "welch_df": _round(test["df"], 3),
            "p_one_sided": _sig(test["p"]),
            "ci_level": _round(1 - prereg.alpha, 4),
            "ci": [_round(ci_lo), _round(ci_hi)],
            "hedges_g": _round(hedges_g(hi, lo), 4),
            "min_effect": p.min_effect,
            "bootstrap_seed": seed,
        }
        out[p.id] = record
    return out


def _verdict(record: dict[str, Any], p_adj: float, alpha: float, min_effect: float) -> Verdict:
    stats = record["stats"]
    if not stats:
        return Verdict.MISSING
    lo, hi = stats["ci"]
    if hi < min_effect:
        return Verdict.REFUTED
    if p_adj < alpha and lo > 0:
        return Verdict.CORROBORATED
    return Verdict.INCONCLUSIVE


def _kill_checks(
    prereg: Preregistration, verdicts: dict[str, str], files: Sequence[ResultFile]
) -> list[dict[str, Any]]:
    checks = []
    for k in prereg.kill_criteria:
        item: dict[str, Any] = {"id": k.id, "description": k.description}
        if k.prediction_id:
            v = verdicts.get(k.prediction_id, Verdict.MISSING.value)
            item["rule"] = f"{k.prediction_id} is refuted"
            item["status"] = (
                "tripped"
                if v == Verdict.REFUTED.value
                else "undetermined"
                if v == Verdict.MISSING.value
                else "not_tripped"
            )
        else:
            values, _ = _values(files, k.arm, k.metric)
            item["rule"] = f"mean({k.arm}, {k.metric}) {k.op} {k.value}"
            if not values or k.op not in _OPS or k.value is None:
                item["status"] = "undetermined"
            else:
                mean = fmean(values)
                item["observed_mean"] = _round(mean)
                item["status"] = "tripped" if _OPS[k.op](mean, float(k.value)) else "not_tripped"
        checks.append(item)
    return checks


def _outcome(entries: list[LedgerEntry], kills: list[dict[str, Any]], has_files: bool) -> str:
    if not has_files:
        return "no_results"
    if any(k["status"] == "tripped" for k in kills):
        return "falsified"
    confirmatory = [e for e in entries if e.confirmatory]
    good = [e for e in confirmatory if e.verdict == Verdict.CORROBORATED.value]
    if confirmatory and len(good) == len(confirmatory):
        return "corroborated"
    if good:
        return "partially_corroborated"
    return "not_corroborated"


def build_ledger(
    prereg: Preregistration,
    prereg_digest: str,
    files: Sequence[ResultFile],
    problems: Sequence[str],
    *,
    resamples: int,
    synthetic_demo: bool,
) -> dict[str, Any]:
    raw = _evaluate(prereg, prereg_digest, files, resamples)
    confirmatory_p = {p.id: raw[p.id]["p_raw"] for p in prereg.predictions if p.confirmatory}
    adjusted = holm(confirmatory_p) if confirmatory_p else {}
    synthetic = synthetic_demo or prereg.synthetic_demo

    entries: list[LedgerEntry] = []
    for p in prereg.predictions:
        record = raw[p.id]
        p_adj = adjusted.get(p.id, record["p_raw"])
        verdict = _verdict(record, p_adj, prereg.alpha, p.min_effect)
        stats = dict(record["stats"])
        if stats:
            stats["p_adjusted"] = _sig(p_adj)
            stats["adjustment"] = "holm" if p.confirmatory else "none (exploratory)"
        observed = record["n"]
        underpowered = min(observed.values()) < prereg.seeds_per_arm
        level, reasons = license_level(
            verdict=verdict.value,
            confirmatory=p.confirmatory,
            synthetic_demo=synthetic,
            underpowered=underpowered,
            provenance_complete=record["provenance_complete"],
            attested=record["attested"],
        )
        entries.append(
            LedgerEntry(
                prediction_id=p.id,
                statement=p.statement,
                metric=p.metric,
                treatment=p.treatment,
                comparator=p.comparator,
                direction=p.direction,
                verdict=verdict.value,
                level=level,
                level_reasons=reasons,
                confirmatory=p.confirmatory,
                attested=record["attested"],
                planned_n=prereg.seeds_per_arm,
                observed_n=observed,
                stats=stats,
                sources=record["sources"],
            )
        )
    verdicts = {e.prediction_id: e.verdict for e in entries}
    kills = _kill_checks(prereg, verdicts, files)
    counts: dict[str, int] = {v.value: 0 for v in Verdict}
    for e in entries:
        counts[e.verdict] += 1
    return {
        "schema": LEDGER_SCHEMA,
        "run_id": prereg.run_id,
        "prereg_digest": prereg_digest,
        "prereg_version": prereg.version,
        "hypothesis_id": prereg.hypothesis_id,
        "hypothesis": prereg.hypothesis,
        "alpha": prereg.alpha,
        "synthetic_demo": synthetic,
        "analysis": {
            "test": "one-sided Welch t-test",
            "multiplicity": "Holm-Bonferroni over confirmatory predictions",
            "interval": "percentile bootstrap of the directed mean difference",
            "bootstrap_resamples": resamples,
        },
        "result_files": [f.summary() for f in files],
        "ingest_problems": list(problems),
        "entries": [e.to_dict() for e in entries],
        "kill_criteria": kills,
        "verdict_counts": counts,
        "outcome": _outcome(entries, kills, bool(files)),
    }


def score(run: Run, settings: Settings) -> dict[str, Any]:
    """Build ``stage3/ledger.json`` from the current locked version and journaled results."""

    prereg, prereg_digest = load_current(run)
    files, problems = load_results(run)
    ledger = build_ledger(
        prereg,
        prereg_digest,
        files,
        problems,
        resamples=settings.bootstrap_resamples,
        synthetic_demo=run.synthetic_demo,
    )
    value = digest(ledger)
    run.write_json("stage3/ledger.json", ledger)
    run.journal.append(
        "ledger.built",
        {
            "digest": value,
            "prereg_digest": prereg_digest,
            "outcome": ledger["outcome"],
            "verdict_counts": ledger["verdict_counts"],
            "result_files": [f.sha256 for f in files],
        },
    )
    run.set_status("scored", outcome=ledger["outcome"], ledger_digest=value)
    return {"digest": value, **ledger}


def recompute(run: Run, stored: dict[str, Any]) -> dict[str, Any]:
    """Rebuild a ledger with the parameters recorded in ``stored`` (used by verify)."""

    prereg, prereg_digest = load_current(run)
    files, problems = load_results(run)
    return build_ledger(
        prereg,
        prereg_digest,
        files,
        problems,
        resamples=int(stored.get("analysis", {}).get("bootstrap_resamples", 4000)),
        synthetic_demo=run.synthetic_demo,
    )

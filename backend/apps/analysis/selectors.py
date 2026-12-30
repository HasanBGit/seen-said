"""Gathers data from the other modules through their public parts and applies metrics.py. Admin only."""

from collections import Counter, defaultdict
from datetime import date, timedelta
from statistics import median
from typing import Any

from apps.accounts import public as accounts
from apps.assignments import public as assignments
from apps.catalogue import public as catalogue
from apps.reads import public as reads
from apps.reference import public as reference

from . import metrics


def _median(times: list[int]) -> float | None:
    return median(times) if times else None


DAYS_SHOWN = 14


def _per_day(dates: list[date]) -> list[dict[str, Any]]:
    """Reads on each calendar day up to the latest one, days without any included."""
    if not dates:
        return []
    counts = Counter(dates)
    span = min((max(dates) - min(dates)).days + 1, DAYS_SHOWN)
    days = [max(dates) - timedelta(days=back) for back in reversed(range(span))]
    return [{"date": d.isoformat(), "reads": counts[d]} for d in days]


def activity() -> dict[str, Any]:
    """How much was read and how long it took. No answer or report label is part of this."""
    all_reads = reads.all_reads()
    assigned = assignments.assigned_counts()
    reader_ids = sorted(set(accounts.radiologist_ids()) | {r.reader_id for r in all_reads})
    names = accounts.usernames(reader_ids)

    readers = []
    for reader_id in reader_ids:
        own = [r for r in all_reads if r.reader_id == reader_id]
        times = [r.duration_ms for r in own if r.duration_ms is not None]
        readers.append(
            {
                "name": names[reader_id],
                "submitted": len(own),
                "assigned": assigned.get(reader_id, 0),
                "timed": len(times),
                "total_ms": sum(times) if times else None,
                "median_ms": _median(times),
            }
        )

    by_finding: dict[str, list[int | None]] = defaultdict(list)
    for read in all_reads:
        for finding_id, answer in read.answers.items():
            by_finding[finding_id].append(answer.time_ms)
    findings = []
    for finding_id, values in sorted(by_finding.items()):
        times = [v for v in values if v is not None]
        findings.append(
            {"finding_id": finding_id, "answers": len(values), "timed": len(times), "median_ms": _median(times)}
        )

    scans = [
        {
            "scan_id": str(r.scan_id),
            "reader": names[r.reader_id],
            "submitted_at": r.submitted_at.isoformat(),
            "duration_ms": r.duration_ms,
        }
        for r in sorted(all_reads, key=lambda r: r.submitted_at, reverse=True)
    ]
    return {
        "reads": len(all_reads),
        "readers": readers,
        "findings": findings,
        "scans": scans,
        "days": _per_day([r.submitted_at.date() for r in all_reads]),
    }


def results() -> dict[str, Any]:
    """The study's comparison of reads with report labels. Not served by the app."""
    importance = {f.id: f.importance for f in catalogue.get_catalogue().findings}
    counts: dict[tuple[int, str], dict[str, int]] = defaultdict(lambda: defaultdict(int))
    pairs: dict[str, dict[Any, dict[int, str]]] = defaultdict(lambda: defaultdict(dict))
    all_reads = reads.all_reads()

    for read in all_reads:
        labels = reference.report_labels(read.scan_id)
        for finding_id, answer in read.answers.items():
            if finding_id not in labels:
                continue
            outcome = metrics.classify(labels[finding_id], answer.answer)
            counts[(read.reader_id, importance.get(finding_id, "unassigned"))][outcome] += 1
            pairs[finding_id][read.scan_id][read.reader_id] = answer.answer

    under_reporting = []
    for (reader_id, tag), c in sorted(counts.items()):
        under_reporting.append(
            {
                "reader_id": reader_id,
                "importance": tag,
                "both_positive": c[metrics.BOTH_POSITIVE],
                "both_negative": c[metrics.BOTH_NEGATIVE],
                "image_only": c[metrics.IMAGE_ONLY],
                "report_only": c[metrics.REPORT_ONLY],
                "uncertain": c[metrics.UNCERTAIN],
                "under_reporting_rate": metrics.under_reporting_rate(c[metrics.IMAGE_ONLY], c[metrics.BOTH_POSITIVE]),
            }
        )

    agreement = []
    for finding_id, by_scan in sorted(pairs.items()):
        a: list[bool] = []
        b: list[bool] = []
        uncertain = 0
        for answers_by_reader in by_scan.values():
            if len(answers_by_reader) != 2:
                continue
            first, second = (answers_by_reader[r] for r in sorted(answers_by_reader))
            if "uncertain" in (first, second):
                uncertain += 1
                continue
            a.append(first == "positive")
            b.append(second == "positive")
        n = len(a)
        agreement.append(
            {
                "finding_id": finding_id,
                "scans_read_by_both": n + uncertain,
                "compared": n,
                "uncertain_excluded": uncertain,
                "raw_agreement": None if n == 0 else sum(x == y for x, y in zip(a, b, strict=True)) / n,
                "kappa": metrics.cohens_kappa(a, b),
            }
        )
    return {"reads": len(all_reads), "under_reporting": under_reporting, "agreement": agreement}

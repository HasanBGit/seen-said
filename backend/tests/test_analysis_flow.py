"""Two radiologists read one scan. The admin sees activity only; the study results are computed, not served.

Numbers are worked out by hand in the comments.
"""

from uuid import UUID

import pytest
from rest_framework.test import APIClient

from apps.analysis.public import results
from apps.assignments import public as assignments
from apps.reads.public import AnswerInput, submit_read
from apps.reference import public as reference
from conftest import PASSWORD

# Report said: pleural_effusion positive, everything else negative.
REPORT = {
    "pleural_effusion": True,
    "lung_nodule": False,
    "emphysema": False,
    "hiatal_hernia": False,
    "atelectasis": False,
}
# pleural_effusion and lung_nodule are tagged important in the demo catalogue; the rest are non_important.


def read(finding: str, answer: str) -> AnswerInput:
    if answer == "positive":
        return AnswerInput(finding, answer, 4, 2_000)
    return AnswerInput(finding, answer, time_ms=1_000)


@pytest.fixture
def two_reads(radiologists: list, scan_id: UUID) -> None:
    reference.import_reference(scan_id, "dyspnea", REPORT)
    assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[1].id])
    first = {
        "pleural_effusion": "positive",
        "lung_nodule": "positive",
        "emphysema": "positive",
        "hiatal_hernia": "negative",
        "atelectasis": "uncertain",
    }
    second = {
        "pleural_effusion": "positive",
        "lung_nodule": "negative",
        "emphysema": "positive",
        "hiatal_hernia": "negative",
        "atelectasis": "negative",
    }
    submit_read(radiologists[0].id, scan_id, [read(f, a) for f, a in first.items()], duration_ms=60_000)
    submit_read(radiologists[1].id, scan_id, [read(f, a) for f, a in second.items()])


def rows(summary: dict, reader_id: int) -> dict[str, dict]:
    return {r["importance"]: r for r in summary["under_reporting"] if r["reader_id"] == reader_id}


def test_under_reporting_is_split_by_importance(radiologists: list, two_reads: None) -> None:
    summary = results()
    assert summary["reads"] == 2

    # Reader 1, important: effusion both_positive (1), nodule image_only (1). Rate 1 / (1 + 1) = 0.5
    important = rows(summary, radiologists[0].id)["important"]
    assert (important["both_positive"], important["image_only"], important["under_reporting_rate"]) == (1, 1, 0.5)
    # Reader 1, non_important: emphysema image_only (1), hiatal both_negative (1),
    # atelectasis uncertain (1). Rate 1 / 1 = 1.0
    minor = rows(summary, radiologists[0].id)["non_important"]
    counts = (minor["image_only"], minor["both_negative"], minor["uncertain"])
    assert (*counts, minor["under_reporting_rate"]) == (1, 1, 1, 1.0)
    # Reader 2, important: effusion both_positive (1), nodule both_negative (1). Rate 0 / 1 = 0.0
    assert rows(summary, radiologists[1].id)["important"]["under_reporting_rate"] == 0.0


def test_agreement_between_the_two_readers(two_reads: None) -> None:
    agreement = {a["finding_id"]: a for a in results()["agreement"]}

    # Both said positive: agree, but kappa is undefined when everyone says the same thing.
    assert (agreement["pleural_effusion"]["raw_agreement"], agreement["pleural_effusion"]["kappa"]) == (1.0, None)
    # One positive, one negative: no agreement, kappa 0.
    assert (agreement["lung_nodule"]["raw_agreement"], agreement["lung_nodule"]["kappa"]) == (0.0, 0.0)
    # One uncertain: left out of kappa and counted apart.
    assert agreement["atelectasis"]["compared"] == 0
    assert agreement["atelectasis"]["uncertain_excluded"] == 1


def test_the_admin_sees_activity_and_no_answers_or_report(admin_user, two_reads: None) -> None:
    client = APIClient()
    client.login(username="admin1", password=PASSWORD)
    body = client.get("/api/analysis/summary/").json()
    assert set(body) == {"reads", "readers", "findings", "scans", "days"}
    assert body["days"] == [{"date": body["scans"][0]["submitted_at"][:10], "reads": 2}]
    for word in ("positive", "negative", "uncertain", "confidence", "dyspnea", "agreement", "kappa"):
        assert word not in str(body).lower()

    # Reader 1 sent a scan time of 60 s, reader 2 sent none.
    first, second = body["readers"][:2]
    assert (first["submitted"], first["assigned"], first["timed"], first["median_ms"]) == (1, 1, 1, 60_000)
    assert (second["submitted"], second["timed"], second["total_ms"]) == (1, 0, None)
    # Effusion: both positive, 2 s each, so the median is 2 s.
    effusion = next(f for f in body["findings"] if f["finding_id"] == "pleural_effusion")
    assert (effusion["answers"], effusion["median_ms"]) == (2, 2_000)

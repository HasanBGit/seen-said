"""The most important tests in the repo.

A radiologist must never receive the report, the indication, importance tags or another reader's answers.
If one of these tests fails, the study is broken. Do not edit them to make a failure go away.
"""

import json
from uuid import UUID

import pytest
from rest_framework.test import APIClient

from apps.assignments import public as assignments
from apps.reads.public import AnswerInput, submit_read
from apps.reference import public as reference
from conftest import PASSWORD

OTHER_READER_NOTE = "SECRET-NOTE-FROM-THE-OTHER-READER"
FINDINGS = ["pleural_effusion", "lung_nodule", "emphysema", "hiatal_hernia", "atelectasis"]
FORBIDDEN_WORDS = [
    "dyspnea",
    "shortness of breath",
    "important",
    "importance",
    "indication",
    "report",
    "label",
    OTHER_READER_NOTE.lower(),
    "positive",
    "negative",
    "uncertain",
]


@pytest.fixture
def study(radiologists: list, scan_id: UUID) -> UUID:
    """One scan with a report and an indication, given to two readers. The second reader has already read it."""
    reference.import_reference(scan_id, "dyspnea", {f: f == "pleural_effusion" for f in FINDINGS})
    assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[1].id])
    other = [AnswerInput(f, "negative") for f in FINDINGS]
    submit_read(radiologists[1].id, scan_id, other, notes=OTHER_READER_NOTE)
    return scan_id


def logged_in(username: str) -> APIClient:
    client = APIClient()
    assert client.login(username=username, password=PASSWORD)
    return client


def test_what_a_radiologist_receives_has_only_images_and_finding_names(radiologists: list, study: UUID) -> None:
    response = logged_in("rad1").get("/api/reader/next/")
    assert response.status_code == 200
    scan = response.json()["scan"]
    assert set(scan) == {"scan_id", "images", "findings"}
    assert all(set(f) == {"id", "name"} for f in scan["findings"])
    assert scan["scan_id"] == str(study)


def test_nothing_about_the_report_the_indication_or_the_other_reader_leaks(radiologists: list, study: UUID) -> None:
    text = json.dumps(logged_in("rad1").get("/api/reader/next/").json()).lower()
    for word in FORBIDDEN_WORDS:
        assert word not in text, f"{word!r} appeared in what a radiologist receives"


def test_an_error_after_a_bad_submission_does_not_leak_either(radiologists: list, study: UUID) -> None:
    body = {"scan_id": str(study), "answers": [{"finding_id": "emphysema", "answer": "negative"}]}
    response = logged_in("rad1").post("/api/reader/reads/", body, format="json")
    assert response.status_code == 400
    text = json.dumps(response.json()).lower()
    for word in ("dyspnea", "shortness of breath", OTHER_READER_NOTE.lower()):
        assert word not in text


def test_a_radiologist_cannot_reach_the_analysis(radiologists: list, study: UUID) -> None:
    assert logged_in("rad1").get("/api/analysis/summary/").status_code == 403


def test_an_admin_cannot_reach_the_reader_endpoints(admin_user, study: UUID) -> None:
    client = logged_in("admin1")
    assert client.get("/api/reader/next/").status_code == 403
    assert client.post("/api/reader/reads/", {}, format="json").status_code == 403


def test_an_anonymous_visitor_gets_nothing(study: UUID) -> None:
    client = APIClient()
    assert client.get("/api/reader/next/").status_code in (401, 403)
    assert client.get("/api/analysis/summary/").status_code in (401, 403)


def test_the_other_reader_cannot_submit_for_a_scan_they_finished(radiologists: list, study: UUID) -> None:
    body = {"scan_id": str(study), "answers": [{"finding_id": f, "answer": "negative"} for f in FINDINGS]}
    assert logged_in("rad2").post("/api/reader/reads/", body, format="json").status_code == 403

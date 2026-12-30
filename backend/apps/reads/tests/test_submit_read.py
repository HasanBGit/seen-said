from uuid import UUID

import pytest
from rest_framework.test import APIClient

from apps.assignments import public as assignments
from apps.catalogue import public as catalogue
from apps.common.result import Err, Ok
from apps.reads.models import Read
from apps.reads.public import AnswerInput, submit_read
from conftest import PASSWORD

FINDINGS = ["pleural_effusion", "lung_nodule", "emphysema", "hiatal_hernia", "atelectasis"]


def full_answers(**overrides: AnswerInput) -> list[AnswerInput]:
    answers = {f: AnswerInput(f, "negative") for f in FINDINGS}
    answers.update(overrides)
    return list(answers.values())


@pytest.fixture
def assigned(radiologists: list, scan_id: UUID) -> UUID:
    assignments.assign_scan(scan_id, [radiologists[0].id, radiologists[1].id])
    return scan_id


def code(result) -> str:
    assert isinstance(result, Err), result
    return result.code


def test_a_complete_read_is_stored_and_finishes_the_assignment(radiologists: list, assigned: UUID) -> None:
    result = submit_read(radiologists[0].id, assigned, full_answers(), notes="Nothing else seen.")
    assert isinstance(result, Ok)
    assert Read.objects.get(id=result.value).catalogue_version == catalogue.get_catalogue().version
    assert assignments.next_scan_for(radiologists[0].id) is None


def test_every_finding_needs_an_answer(radiologists: list, assigned: UUID) -> None:
    incomplete = full_answers()[:-1]
    assert code(submit_read(radiologists[0].id, assigned, incomplete)) == "missing_answers"


def test_an_unknown_finding_is_refused(radiologists: list, assigned: UUID) -> None:
    extra = [*full_answers(), AnswerInput("made_up", "negative")]
    assert code(submit_read(radiologists[0].id, assigned, extra)) == "unknown_finding"


def test_a_finding_answered_twice_is_refused(radiologists: list, assigned: UUID) -> None:
    doubled = [*full_answers(), AnswerInput("emphysema", "negative")]
    assert code(submit_read(radiologists[0].id, assigned, doubled)) == "duplicate_finding"


def test_a_positive_finding_needs_a_confidence(radiologists: list, assigned: UUID) -> None:
    no_confidence = full_answers(emphysema=AnswerInput("emphysema", "positive"))
    assert code(submit_read(radiologists[0].id, assigned, no_confidence)) == "confidence_required"


def test_a_confidence_on_a_negative_finding_is_refused(radiologists: list, assigned: UUID) -> None:
    odd = full_answers(emphysema=AnswerInput("emphysema", "negative", 3))
    assert code(submit_read(radiologists[0].id, assigned, odd)) == "unexpected_detail"


def test_an_answer_outside_the_three_choices_is_refused(radiologists: list, assigned: UUID) -> None:
    odd = full_answers(emphysema=AnswerInput("emphysema", "maybe"))
    assert code(submit_read(radiologists[0].id, assigned, odd)) == "bad_answer"


def test_a_reader_who_was_not_assigned_cannot_submit(radiologists: list, assigned: UUID) -> None:
    assert code(submit_read(radiologists[2].id, assigned, full_answers())) == "not_assigned"


def test_a_second_submission_is_refused_and_nothing_is_overwritten(radiologists: list, assigned: UUID) -> None:
    submit_read(radiologists[0].id, assigned, full_answers())
    assert code(submit_read(radiologists[0].id, assigned, full_answers())) == "not_assigned"
    assert Read.objects.filter(scan_id=assigned, reader_id=radiologists[0].id).count() == 1


def test_reading_is_blocked_while_the_findings_list_is_a_draft(radiologists: list, assigned: UUID, settings) -> None:
    settings.CATALOGUE_DIR = settings.REPO_ROOT / "catalogue"
    catalogue.clear_cache()
    assert code(submit_read(radiologists[0].id, assigned, full_answers())) == "catalogue_not_frozen"


def test_reading_times_sent_by_the_browser_are_stored(radiologists: list, assigned: UUID) -> None:
    client = APIClient()
    assert client.login(username="rad1", password=PASSWORD)
    answers = [{"finding_id": f, "answer": "negative", "time_ms": 1500} for f in FINDINGS]
    body = {"scan_id": str(assigned), "answers": answers, "duration_ms": 9000}
    assert client.post("/api/reader/reads/", body, format="json").status_code == 201
    read = Read.objects.get()
    assert read.duration_ms == 9000
    assert {a.time_ms for a in read.answers.all()} == {1500}

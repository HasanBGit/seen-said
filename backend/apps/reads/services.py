from dataclasses import dataclass
from uuid import UUID

from django.db import transaction

from apps.assignments import public as assignments
from apps.catalogue import public as catalogue
from apps.common.result import Err, Ok, Result
from apps.studies import public as studies

from .models import Read, ReadAnswer

CONFIDENCE_RANGE = range(1, 6)


@dataclass(frozen=True)
class AnswerInput:
    finding_id: str
    answer: str
    severity: str = ""
    confidence: int | None = None


def _check_answers(answers: list[AnswerInput], expected: set[str]) -> Err | None:
    ids = [a.finding_id for a in answers]
    if len(ids) != len(set(ids)):
        return Err("duplicate_finding", "A finding was answered twice.")
    unknown = sorted(set(ids) - expected)
    if unknown:
        return Err("unknown_finding", f"Not on the list for this scan: {', '.join(unknown)}.")
    missing = sorted(expected - set(ids))
    if missing:
        return Err("missing_answers", f"Every finding needs an answer. Missing: {', '.join(missing)}.")
    for a in answers:
        if a.answer not in ReadAnswer.Answer.values:
            return Err("bad_answer", f"{a.finding_id}: answer must be positive, negative or uncertain.")
        if a.answer == ReadAnswer.Answer.POSITIVE:
            if a.severity not in ReadAnswer.Severity.values:
                return Err("severity_required", f"{a.finding_id}: a positive finding needs a severity.")
            if a.confidence not in CONFIDENCE_RANGE:
                return Err("confidence_required", f"{a.finding_id}: a positive finding needs a confidence from 1 to 5.")
        elif a.severity or a.confidence is not None:
            return Err("unexpected_detail", f"{a.finding_id}: severity and confidence are only for positive findings.")
    return None


def submit_read(reader_id: int, scan_id: UUID, answers: list[AnswerInput], notes: str = "") -> Result[int]:
    """Store a radiologist's blind read. Refuses anything that is not complete and valid."""
    current = catalogue.get_catalogue()
    if not current.frozen:
        return Err("catalogue_not_frozen", "The findings list is still a draft, so reading cannot start.")
    if not assignments.can_read(reader_id, scan_id):
        return Err("not_assigned", "This scan is not waiting for you.")
    dataset = studies.dataset_slug_for_scan(scan_id)
    if dataset is None:
        return Err("not_found", "That scan does not exist.")
    expected = {f.id for f in catalogue.findings_for_dataset(dataset)}
    problem = _check_answers(answers, expected)
    if problem:
        return problem
    with transaction.atomic():
        read = Read.objects.create(scan_id=scan_id, reader_id=reader_id, catalogue_version=current.version, notes=notes)
        ReadAnswer.objects.bulk_create(
            [
                ReadAnswer(
                    read=read, finding_id=a.finding_id, answer=a.answer, severity=a.severity, confidence=a.confidence
                )
                for a in answers
            ]
        )
        assignments.mark_done(reader_id, scan_id)
    return Ok(read.id)

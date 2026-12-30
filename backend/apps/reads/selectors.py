from dataclasses import dataclass
from datetime import datetime
from uuid import UUID

from .models import Read


@dataclass(frozen=True)
class AnswerRecord:
    answer: str
    confidence: int | None
    time_ms: int | None


@dataclass(frozen=True)
class ReadRecord:
    read_id: int
    scan_id: UUID
    reader_id: int
    catalogue_version: str
    answers: dict[str, AnswerRecord]
    submitted_at: datetime
    duration_ms: int | None


def all_reads() -> list[ReadRecord]:
    records = []
    for read in Read.objects.prefetch_related("answers").order_by("id"):
        answers = {a.finding_id: AnswerRecord(a.answer, a.confidence, a.time_ms) for a in read.answers.all()}
        records.append(
            ReadRecord(
                read.id,
                read.scan_id,
                read.reader_id,
                read.catalogue_version,
                answers,
                read.submitted_at,
                read.duration_ms,
            )
        )
    return records

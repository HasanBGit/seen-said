from dataclasses import dataclass
from uuid import UUID

from .models import Read


@dataclass(frozen=True)
class AnswerRecord:
    answer: str
    severity: str
    confidence: int | None


@dataclass(frozen=True)
class ReadRecord:
    read_id: int
    scan_id: UUID
    reader_id: int
    catalogue_version: str
    answers: dict[str, AnswerRecord]


def all_reads() -> list[ReadRecord]:
    records = []
    for read in Read.objects.prefetch_related("answers").order_by("id"):
        answers = {a.finding_id: AnswerRecord(a.answer, a.severity, a.confidence) for a in read.answers.all()}
        records.append(ReadRecord(read.id, read.scan_id, read.reader_id, read.catalogue_version, answers))
    return records

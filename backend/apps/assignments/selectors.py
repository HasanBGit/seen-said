from collections import defaultdict
from dataclasses import dataclass
from uuid import UUID

from django.db.models import Count

from apps.accounts import public as accounts
from apps.studies import public as studies

from .models import Assignment


def next_scan_for(reader_id: int) -> UUID | None:
    """The first scan this reader has not finished. The server decides the order, not the reader."""
    return (
        Assignment.objects.filter(reader_id=reader_id, completed_at__isnull=True)
        .order_by("position")
        .values_list("scan_id", flat=True)
        .first()
    )


def open_count(reader_id: int) -> int:
    """How many scans this reader has not finished, the current one included."""
    return Assignment.objects.filter(reader_id=reader_id, completed_at__isnull=True).count()


def can_read(reader_id: int, scan_id: UUID) -> bool:
    return Assignment.objects.filter(reader_id=reader_id, scan_id=scan_id, completed_at__isnull=True).exists()


def reader_ids_for_scan(scan_id: UUID) -> list[int]:
    return list(Assignment.objects.filter(scan_id=scan_id).order_by("reader_id").values_list("reader_id", flat=True))


def assigned_counts() -> dict[int, int]:
    """How many scans each reader has been given."""
    return dict(Assignment.objects.values_list("reader_id").annotate(n=Count("id")))


def assigned_scan_ids() -> list[UUID]:
    return list(Assignment.objects.values_list("scan_id", flat=True).distinct())


@dataclass(frozen=True)
class ScanReader:
    name: str
    done: bool


@dataclass(frozen=True)
class ScanAssignment:
    scan_id: UUID
    dataset: str
    slices: int
    readers: list[ScanReader]


def scan_assignments() -> list[ScanAssignment]:
    """Every scan with the radiologists it was given to. For the study team only."""
    rows = list(Assignment.objects.order_by("reader_id").values_list("scan_id", "reader_id", "completed_at"))
    names = accounts.usernames(list({reader_id for _, reader_id, _ in rows}))
    readers: dict[UUID, list[ScanReader]] = defaultdict(list)
    for scan_id, reader_id, completed_at in rows:
        readers[scan_id].append(ScanReader(names[reader_id], completed_at is not None))
    return [
        ScanAssignment(s.scan_id, s.dataset_name, s.slices, readers.get(s.scan_id, []))
        for s in studies.list_scan_sources()
    ]

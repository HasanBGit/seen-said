from uuid import UUID

from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts import public as accounts
from apps.common.result import Err, Ok, Result
from apps.studies import public as studies

from .models import Assignment

READERS_PER_SCAN = 2


def assign_scan(scan_id: UUID, reader_ids: list[int]) -> Result[int]:
    return assign_scans([scan_id], reader_ids)


def assign_scans(scan_ids: list[UUID], reader_ids: list[int]) -> Result[int]:
    """Give every scan to the same two radiologists, in the order given. All of them or none.

    Returns how many assignments were made.
    """
    if len(reader_ids) != READERS_PER_SCAN:
        return Err("need_two_readers", f"A scan needs exactly {READERS_PER_SCAN} readers.")
    if len(set(reader_ids)) != len(reader_ids):
        return Err("duplicate_reader", "The two readers must be different people.")
    if not set(reader_ids) <= set(accounts.radiologist_ids()):
        return Err("not_a_radiologist", "Every reader must be an active radiologist.")
    if len(set(scan_ids)) != len(scan_ids):
        return Err("duplicate_scan", "The same scan is listed twice.")
    if studies.existing_scan_ids(scan_ids) != set(scan_ids):
        return Err("not_found", "That scan does not exist.")
    taken = Err("already_assigned", "A chosen scan already has readers. Nothing was assigned.")
    if Assignment.objects.filter(scan_id__in=scan_ids).exists():
        return taken
    try:
        with transaction.atomic():
            for reader_id in reader_ids:
                first = Assignment.objects.filter(reader_id=reader_id).count()
                Assignment.objects.bulk_create(
                    Assignment(scan_id=scan_id, reader_id=reader_id, position=position)
                    for position, scan_id in enumerate(scan_ids, start=first)
                )
    except IntegrityError:
        # The same request arrived twice at once and the other one won.
        return taken
    return Ok(len(scan_ids) * len(reader_ids))


def mark_done(reader_id: int, scan_id: UUID) -> None:
    Assignment.objects.filter(reader_id=reader_id, scan_id=scan_id, completed_at__isnull=True).update(
        completed_at=timezone.now()
    )

from uuid import UUID

from django.db import transaction
from django.utils import timezone

from apps.accounts import public as accounts
from apps.common.result import Err, Ok, Result
from apps.studies import public as studies

from .models import Assignment

READERS_PER_SCAN = 2


def assign_scan(scan_id: UUID, reader_ids: list[int]) -> Result[int]:
    """Give a scan to exactly two different radiologists. Returns how many assignments were made."""
    if len(reader_ids) != READERS_PER_SCAN:
        return Err("need_two_readers", f"A scan needs exactly {READERS_PER_SCAN} readers.")
    if len(set(reader_ids)) != len(reader_ids):
        return Err("duplicate_reader", "The two readers must be different people.")
    if not all(accounts.is_radiologist(r) for r in reader_ids):
        return Err("not_a_radiologist", "Every reader must be an active radiologist.")
    if not studies.scan_exists(scan_id):
        return Err("not_found", "That scan does not exist.")
    if Assignment.objects.filter(scan_id=scan_id).exists():
        return Err("already_assigned", "This scan already has readers.")
    with transaction.atomic():
        for reader_id in reader_ids:
            position = Assignment.objects.filter(reader_id=reader_id).count()
            Assignment.objects.create(scan_id=scan_id, reader_id=reader_id, position=position)
    return Ok(len(reader_ids))


def mark_done(reader_id: int, scan_id: UUID) -> None:
    Assignment.objects.filter(reader_id=reader_id, scan_id=scan_id, completed_at__isnull=True).update(
        completed_at=timezone.now()
    )

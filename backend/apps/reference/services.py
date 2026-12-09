from uuid import UUID

from django.db import transaction

from apps.catalogue import public as catalogue
from apps.common.result import Err, Ok, Result

from .models import ReportLabel, ScanReference


def import_reference(scan_id: UUID, indication_id: str, labels: dict[str, bool]) -> Result[int]:
    """Store the report labels and the indication for a scan. Returns the number of labels stored."""
    known = {f.id for f in catalogue.get_catalogue().findings}
    unknown = sorted(set(labels) - known)
    if unknown:
        return Err("unknown_finding", f"Not in the catalogue: {', '.join(unknown)}.")
    if ScanReference.objects.filter(scan_id=scan_id).exists():
        return Err("already_imported", "This scan already has report labels.")
    with transaction.atomic():
        ScanReference.objects.create(scan_id=scan_id, indication_id=indication_id)
        ReportLabel.objects.bulk_create(
            [ReportLabel(scan_id=scan_id, finding_id=fid, positive=value) for fid, value in labels.items()]
        )
    return Ok(len(labels))

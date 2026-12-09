from uuid import UUID

from .models import ReportLabel, ScanReference


def report_labels(scan_id: UUID) -> dict[str, bool]:
    return dict(ReportLabel.objects.filter(scan_id=scan_id).values_list("finding_id", "positive"))


def indication_for_scan(scan_id: UUID) -> str | None:
    return ScanReference.objects.filter(scan_id=scan_id).values_list("indication_id", flat=True).first()

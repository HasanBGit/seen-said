from dataclasses import dataclass
from uuid import UUID

from django.db.models import Count

from .models import Scan


def scan_exists(scan_id: UUID) -> bool:
    return Scan.objects.filter(id=scan_id).exists()


def dataset_slug_for_scan(scan_id: UUID) -> str | None:
    return Scan.objects.filter(id=scan_id).values_list("dataset__slug", flat=True).first()


def image_urls_for_scan(scan_id: UUID) -> list[str]:
    scan = Scan.objects.filter(id=scan_id).first()
    if scan is None:
        return []
    return [image.image.url for image in scan.images.all()]


@dataclass(frozen=True)
class ScanSource:
    scan_id: UUID
    dataset_slug: str
    dataset_name: str
    external_id: str
    slices: int


def list_scan_sources() -> list[ScanSource]:
    """Every scan with the dataset it came from. For the study team only: radiologists never see these names."""
    scans = (
        Scan.objects.select_related("dataset")
        .annotate(slice_count=Count("images"))
        .order_by("dataset__slug", "external_id")
    )
    return [ScanSource(s.id, s.dataset.slug, s.dataset.name, s.external_id, s.slice_count) for s in scans]

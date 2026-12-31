from dataclasses import dataclass
from uuid import UUID

from django.core.files.base import File
from django.db.models import Count

from .models import Scan, ScanImage


def existing_scan_ids(scan_ids: list[UUID]) -> set[UUID]:
    return set(Scan.objects.filter(id__in=scan_ids).values_list("id", flat=True))


def dataset_slug_for_scan(scan_id: UUID) -> str | None:
    return Scan.objects.filter(id=scan_id).values_list("dataset__slug", flat=True).first()


def image_urls_for_scan(scan_id: UUID) -> list[str]:
    scan = Scan.objects.filter(id=scan_id).first()
    if scan is None:
        return []
    return [image.image.url for image in scan.images.all()]


def open_scan_image(scan_id: UUID, filename: str) -> File | None:  # type: ignore[type-arg]
    """The stored file of one slice, opened for reading, or None when the scan has no such slice."""
    image = ScanImage.objects.filter(scan_id=scan_id, image=f"scans/{scan_id}/{filename}").first()
    return image.image.open("rb") if image else None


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

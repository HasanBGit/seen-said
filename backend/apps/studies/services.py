from uuid import UUID

from django.core.files.base import File
from django.db import transaction

from apps.common.result import Err, Ok, Result

from .models import Dataset, Scan, ScanImage


def create_dataset(slug: str, name: str, licence: str = "") -> Dataset:
    return Dataset.objects.get_or_create(slug=slug, defaults={"name": name, "licence": licence})[0]


def add_scan(dataset_slug: str, external_id: str, images: list[File]) -> Result[UUID]:  # type: ignore[type-arg]
    dataset = Dataset.objects.filter(slug=dataset_slug).first()
    if dataset is None:
        return Err("not_found", f"No dataset called {dataset_slug}.")
    if Scan.objects.filter(dataset=dataset, external_id=external_id).exists():
        return Err("duplicate_scan", f"Scan {external_id} already exists in {dataset_slug}.")
    with transaction.atomic():
        scan = Scan.objects.create(dataset=dataset, external_id=external_id)
        for position, image in enumerate(images):
            ScanImage.objects.create(scan=scan, position=position, image=image)
    return Ok(scan.id)

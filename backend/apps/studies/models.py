import uuid
from pathlib import Path

from django.db import models


class Dataset(models.Model):
    slug = models.SlugField(unique=True)
    name = models.CharField(max_length=200)
    licence = models.CharField(max_length=200, blank=True)

    def __str__(self) -> str:
        return self.name


class Scan(models.Model):
    """A scan as a radiologist sees it: images only. Report labels and indications live in `reference`."""

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    dataset = models.ForeignKey(Dataset, on_delete=models.PROTECT, related_name="scans")
    external_id = models.CharField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["dataset", "external_id"], name="unique_scan_per_dataset")]


def scan_image_path(instance: "ScanImage", filename: str) -> str:
    """Name the file after the scan's UUID and the slice number. The source's own scan name must never reach a URL."""
    return f"scans/{instance.scan_id}/{instance.position:03d}{Path(filename).suffix.lower()}"


class ScanImage(models.Model):
    scan = models.ForeignKey(Scan, on_delete=models.CASCADE, related_name="images")
    position = models.PositiveIntegerField()
    image = models.FileField(upload_to=scan_image_path)

    class Meta:
        ordering = ["position"]
        constraints = [models.UniqueConstraint(fields=["scan", "position"], name="unique_image_position")]

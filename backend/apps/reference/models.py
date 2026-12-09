from django.db import models


class ScanReference(models.Model):
    """The report side of a scan: why it was ordered. Radiologists never reach this."""

    scan_id = models.UUIDField(unique=True)
    indication_id = models.CharField(max_length=100)


class ReportLabel(models.Model):
    """What the report said for one finding: positive or negative."""

    scan_id = models.UUIDField(db_index=True)
    finding_id = models.CharField(max_length=100)
    positive = models.BooleanField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["scan_id", "finding_id"], name="one_label_per_finding")]

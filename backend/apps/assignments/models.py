from django.db import models


class Assignment(models.Model):
    """One radiologist is asked to read one scan. Every scan has exactly two of these."""

    scan_id = models.UUIDField(db_index=True)
    reader_id = models.PositiveIntegerField(db_index=True)
    position = models.PositiveIntegerField()
    completed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["position"]
        constraints = [models.UniqueConstraint(fields=["scan_id", "reader_id"], name="one_assignment_per_reader")]

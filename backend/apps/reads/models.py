from django.db import models


class Read(models.Model):
    """One radiologist's blind read of one scan. Append only: nothing here is edited after saving."""

    scan_id = models.UUIDField(db_index=True)
    reader_id = models.PositiveIntegerField(db_index=True)
    catalogue_version = models.CharField(max_length=50)
    notes = models.TextField(blank=True)
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["scan_id", "reader_id"], name="one_read_per_reader_and_scan")]


class ReadAnswer(models.Model):
    class Answer(models.TextChoices):
        POSITIVE = "positive", "Positive"
        NEGATIVE = "negative", "Negative"
        UNCERTAIN = "uncertain", "Uncertain"

    class Severity(models.TextChoices):
        MILD = "mild", "Mild"
        MODERATE = "moderate", "Moderate"
        MARKED = "marked", "Marked"

    read = models.ForeignKey(Read, on_delete=models.CASCADE, related_name="answers")
    finding_id = models.CharField(max_length=100)
    answer = models.CharField(max_length=10, choices=Answer.choices)
    severity = models.CharField(max_length=10, choices=Severity.choices, blank=True)
    confidence = models.PositiveSmallIntegerField(null=True, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["read", "finding_id"], name="one_answer_per_finding")]

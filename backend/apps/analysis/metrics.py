"""Pure functions for the analysis. No database, no Django. Definitions are in docs/metric.md.

Not here on purpose: a consensus rule for two readers and the indication-aware accuracy. Both are
still open questions for the supervisor, and no code should guess them.
"""

from collections.abc import Sequence

BOTH_POSITIVE = "both_positive"
BOTH_NEGATIVE = "both_negative"
IMAGE_ONLY = "image_only"
REPORT_ONLY = "report_only"
UNCERTAIN = "uncertain"


def classify(report_positive: bool, read_answer: str) -> str:
    """Compare the report label with one reader's answer for one finding."""
    if read_answer == "uncertain":
        return UNCERTAIN
    read_positive = read_answer == "positive"
    if report_positive and read_positive:
        return BOTH_POSITIVE
    if not report_positive and not read_positive:
        return BOTH_NEGATIVE
    return IMAGE_ONLY if read_positive else REPORT_ONLY


def under_reporting_rate(image_only: int, both_positive: int) -> float | None:
    """Share of the reader's positive findings that the report left out. None when there are no positives."""
    positives = image_only + both_positive
    return None if positives == 0 else image_only / positives


def cohens_kappa(a: Sequence[bool], b: Sequence[bool]) -> float | None:
    """Cohen's kappa for two readers' positive/negative answers. None when it is undefined."""
    if len(a) != len(b):
        raise ValueError("The two readers must have answered the same items.")
    n = len(a)
    if n == 0:
        return None
    observed = sum(x == y for x, y in zip(a, b, strict=True)) / n
    pa, pb = sum(a) / n, sum(b) / n
    expected = pa * pb + (1 - pa) * (1 - pb)
    if expected == 1:
        return None
    return (observed - expected) / (1 - expected)

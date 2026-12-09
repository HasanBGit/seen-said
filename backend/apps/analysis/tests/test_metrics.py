import pytest

from apps.analysis import metrics


@pytest.mark.parametrize(
    ("report_positive", "answer", "expected"),
    [
        (True, "positive", "both_positive"),
        (False, "negative", "both_negative"),
        (False, "positive", "image_only"),
        (True, "negative", "report_only"),
        (True, "uncertain", "uncertain"),
        (False, "uncertain", "uncertain"),
    ],
)
def test_classify(report_positive: bool, answer: str, expected: str) -> None:
    assert metrics.classify(report_positive, answer) == expected


def test_under_reporting_rate_is_a_share_of_positives() -> None:
    # 1 finding left out by the report, 3 findings in both: 1 / (1 + 3) = 0.25
    assert metrics.under_reporting_rate(image_only=1, both_positive=3) == 0.25


def test_under_reporting_rate_is_none_without_positives() -> None:
    assert metrics.under_reporting_rate(image_only=0, both_positive=0) is None


def test_kappa_by_hand() -> None:
    # a = T T F F, b = T F F F. Observed agreement 3/4. Chance: 0.5*0.25 + 0.5*0.75 = 0.5.
    # kappa = (0.75 - 0.5) / (1 - 0.5) = 0.5
    assert metrics.cohens_kappa([True, True, False, False], [True, False, False, False]) == pytest.approx(0.5)


def test_kappa_is_zero_when_agreement_is_only_chance() -> None:
    # a = T, b = F: observed 0, chance 0, kappa = 0 / 1 = 0
    assert metrics.cohens_kappa([True], [False]) == 0.0


def test_kappa_is_undefined_when_everyone_says_the_same_thing() -> None:
    assert metrics.cohens_kappa([True, True], [True, True]) is None


def test_kappa_is_undefined_without_items() -> None:
    assert metrics.cohens_kappa([], []) is None


def test_kappa_needs_the_same_items() -> None:
    with pytest.raises(ValueError):
        metrics.cohens_kappa([True], [True, False])

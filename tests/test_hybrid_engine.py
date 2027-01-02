import pytest

from detection.hybrid_engine import combine_scores


def test_hybrid_score():

    result = combine_scores(
        70, 95, True
    )

    assert result["risk_score"] == 80

    assert result["ml_used"] is True


def test_missing_model():

    result = combine_scores(60)

    assert result["risk_score"] == 60


def test_unvalidated_model():

    result = combine_scores(
        30, 99, False
    )

    assert result["risk_score"] == 30


def test_rule_alert_preserved():

    result = combine_scores(
        95, 10, True
    )

    assert result["risk_score"] == 95


def test_maximum_score():

    result = combine_scores(
        100, 100, True
    )

    assert result["risk_score"] == 100


def test_invalid_score():

    with pytest.raises(ValueError):
        combine_scores(120)


def test_invalid_ml_score():

    with pytest.raises(ValueError):
        combine_scores(50, -10, True)
import pandas as pd
import pytest

from detection.ml_features import prepare_features

from detection.model import predict_ransomware

import detection.model as ml_model


def test_feature_preparation():

    data = pd.DataFrame([{
        "files_created": 10,
        "files_deleted": 2
    }])

    result = prepare_features(
        data,
        ["files_created", "files_deleted"]
    )

    assert result.shape == (1, 2)


def test_missing_feature():

    data = pd.DataFrame([{
        "files_created": 10
    }])

    with pytest.raises(ValueError):

        prepare_features(
            data,
            ["files_deleted"]
        )


def test_negative_feature():

    data = pd.DataFrame([{
        "files_created": -1
    }])

    with pytest.raises(ValueError):

        prepare_features(
            data,
            ["files_created"]
        )


def test_missing_model(monkeypatch):

    monkeypatch.setattr(
        ml_model,
        "load_model",
        lambda: None
    )

    result = predict_ransomware({})

    assert result["ml_available"] is False


def test_incompatible_features(monkeypatch):

    monkeypatch.setattr(
        ml_model,
        "load_model",
        lambda: {
            "feature_semantics":
                "distinct_operation_paths"
        }
    )

    result = predict_ransomware(
        {},
        feature_semantics="raw_event_counts"
    )

    assert result["ml_available"] is False
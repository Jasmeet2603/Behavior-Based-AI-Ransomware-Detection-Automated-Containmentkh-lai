from functools import lru_cache
from pathlib import Path

import joblib
import pandas as pd

from detection.ml_features import prepare_features


ROOT = Path(__file__).resolve().parents[1]

MODEL_PATH = (
    ROOT / "models" /
    "ransomware_model.joblib"
)


@lru_cache(maxsize=1)
def load_model():

    if not MODEL_PATH.exists():
        return None

    return joblib.load(MODEL_PATH)


def predict_ransomware(
    features,
    feature_semantics=None
):

    artifact = load_model()

    if artifact is None:

        return {
            "ml_available": False,
            "ml_score": None,
            "reason": "Model unavailable"
        }

    if feature_semantics != artifact["feature_semantics"]:

        return {
            "ml_available": False,
            "ml_score": None,
            "reason": "Feature semantics mismatch"
        }

    frame = pd.DataFrame([features])

    X = prepare_features(
        frame,
        artifact["features"]
    )

    model = artifact["model"]

    index = list(
        model.classes_
    ).index(1)

    probability = float(
        model.predict_proba(X)[0][index]
    )

    return {
        "ml_available": True,
        "ml_probability": probability,
        "ml_score": round(
            probability * 100,
            2
        ),
        "model_version": artifact["version"],
        "dataset_source": artifact["source"],
        "prediction": (
            "RANSOMWARE_LIKE"
            if probability >= 0.5
            else "NORMAL"
        )
    }
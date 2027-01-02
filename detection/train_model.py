import json
from pathlib import Path
from datetime import datetime, timezone

import joblib
import pandas as pd

from sklearn.ensemble import RandomForestClassifier

from sklearn.model_selection import StratifiedGroupKFold

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

from detection.ml_features import (
    CANDIDATE_FEATURES,
    prepare_features
)


ROOT = Path(__file__).resolve().parents[1]

DATASET = ROOT / "datasets" / "behavioral_dataset.csv"

MODEL_DIR = ROOT / "models"


def train():

    data = pd.read_csv(DATASET)

    data = data.dropna(
        subset=["sha256", "label"]
    )

    conflicts = (
        data.groupby("sha256")["label"]
        .nunique()
    )

    conflicting_hashes = conflicts[
        conflicts > 1
    ].index

    data = data[
        ~data["sha256"].isin(conflicting_hashes)
    ]

    data = data.drop_duplicates(
        subset=["sha256"]
    )

    features = [
        name for name in CANDIDATE_FEATURES
        if name in data.columns
    ]

    if len(features) < 2:
        raise ValueError(
            "Insufficient compatible features"
        )

    X = prepare_features(
        data,
        features
    )

    y = data["label"].astype(int)

    groups = data["sha256"]

    splitter = StratifiedGroupKFold(
        n_splits=5,
        shuffle=True,
        random_state=42
    )

    train_index, test_index = next(
        splitter.split(X, y, groups)
    )

    X_train = X.iloc[train_index]
    X_test = X.iloc[test_index]

    y_train = y.iloc[train_index]
    y_test = y.iloc[test_index]

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=12,
        min_samples_leaf=2,
        class_weight="balanced",
        random_state=42,
        n_jobs=-1
    )

    print("Training features:", features)

    model.fit(X_train, y_train)

    predictions = model.predict(X_test)

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ).ravel()

    metrics = {
        "accuracy": float(
            accuracy_score(y_test, predictions)
        ),
        "precision": float(
            precision_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),
        "recall": float(
            recall_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),
        "f1_score": float(
            f1_score(
                y_test,
                predictions,
                zero_division=0
            )
        ),
        "false_positive_rate": float(
            fp / (fp + tn)
        ),
        "confusion_matrix": [
            [int(tn), int(fp)],
            [int(fn), int(tp)]
        ],
        "training_samples": len(X_train),
        "testing_samples": len(X_test)
    }

    importance = {
        name: float(value)
        for name, value in zip(
            features,
            model.feature_importances_
        )
    }

    artifact = {
        "model": model,
        "features": features,
        "version": "1.0.0",
        "source": "MLRan",
        "feature_semantics": "distinct_operation_paths",
        "trained_at": datetime.now(
            timezone.utc
        ).isoformat(),
        "metrics": metrics,
        "feature_importance": importance
    }

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        artifact,
        MODEL_DIR / "ransomware_model.joblib"
    )

    report = {
        key: value
        for key, value in artifact.items()
        if key != "model"
    }

    (MODEL_DIR / "evaluation.json").write_text(
        json.dumps(report, indent=4),
        encoding="utf-8"
    )

    print(
        classification_report(
            y_test,
            predictions,
            labels=[0, 1],
            target_names=[
                "Benign",
                "Ransomware"
            ],
            zero_division=0
        )
    )

    print(json.dumps(metrics, indent=4))


if __name__ == "__main__":
    train()
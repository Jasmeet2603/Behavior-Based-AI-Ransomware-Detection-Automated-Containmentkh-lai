import numpy as np
import pandas as pd


CANDIDATE_FEATURES = [
    "files_created",
    "files_modified",
    "files_deleted",
    "files_renamed"
]


def prepare_features(data, feature_names):

    missing = [
        name for name in feature_names
        if name not in data.columns
    ]

    if missing:
        raise ValueError(
            f"Missing features: {missing}"
        )

    frame = data[feature_names].apply(
        pd.to_numeric,
        errors="raise"
    )

    if not np.isfinite(frame.to_numpy()).all():
        raise ValueError(
            "Invalid numerical features"
        )

    if (frame < 0).any().any():
        raise ValueError(
            "Negative behavioral counts"
        )

    return frame.astype(float)
import json
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.metrics import ConfusionMatrixDisplay


ROOT = Path(__file__).resolve().parents[1]

MODELS = ROOT / "models"

report = json.loads(
    (MODELS / "evaluation.json").read_text()
)

matrix = np.array(
    report["metrics"]["confusion_matrix"]
)

ConfusionMatrixDisplay(
    confusion_matrix=matrix,
    display_labels=[
        "Benign",
        "Ransomware"
    ]
).plot(cmap="Blues")

plt.tight_layout()

plt.savefig(
    MODELS / "confusion_matrix.png",
    dpi=150
)

plt.close()

importance = pd.Series(
    report["feature_importance"]
).sort_values()

importance.plot(
    kind="barh",
    figsize=(8, 4)
)

plt.title("Behavioral Feature Importance")

plt.tight_layout()

plt.savefig(
    MODELS / "feature_importance.png",
    dpi=150
)

plt.close()

print("Evaluation charts generated.")
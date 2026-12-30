"""Keep the Session 5 split identical for training and the offline monitor."""

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

ROOT = Path(__file__).resolve().parent
CSV = ROOT / "diabetes.csv"
BUNDLE = ROOT / "lab-runs" / "release.joblib"


def split_data():
    data = pd.read_csv(CSV)
    labels = data.pop("Outcome")
    if set(labels) != {0, 1} or data.shape[1] != 8:
        raise ValueError("Expected eight predictors and binary Outcome.")
    if not np.isfinite(data.to_numpy(dtype=float)).all():
        raise ValueError("Check for missing or non-finite features.")
    return train_test_split(
        data, labels, test_size=0.3, random_state=42, stratify=labels
    )

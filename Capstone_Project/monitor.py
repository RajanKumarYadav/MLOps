"""Offline replay of a labeled batch and a simulated input shift."""

from hashlib import sha256

import joblib
from sklearn.metrics import accuracy_score, recall_score

from dataset import BUNDLE, CSV, split_data


def glucose_shift(model, batch):
    """Absolute mean change in units of training standard deviation."""
    scaler = model.steps[0][1]
    position = list(scaler.feature_names_in_).index("Glucose")
    difference = batch["Glucose"].mean() - scaler.mean_[position]
    return abs(difference) / scaler.scale_[position]


def main():
    release = joblib.load(BUNDLE)
    if sha256(CSV.read_bytes()).hexdigest() != release["metadata"]["data_sha256"]:
        raise ValueError(
            "Use the training CSV for this replay or train a fresh release."
        )
    model = release["model"]
    _, batch, _, labels = split_data()
    predicted = model.predict(batch)
    print(release["metadata"]["model_uri"])
    print(
        f"Labeled replay: accuracy={accuracy_score(labels, predicted):.3f} "
        f"recall={recall_score(labels, predicted):.3f}"
    )
    shifted = batch.assign(Glucose=batch["Glucose"] + 40)
    for name, rows in [("baseline", batch), ("simulated", shifted)]:
        distance = glucose_shift(model, rows)
        positive_rate = model.predict(rows).mean()
        flag = "REVIEW" if distance >= 0.5 else "OK"
        print(
            f"{name}: shift={distance:.3f} SD positive_rate={positive_rate:.3f} {flag}"
        )


if __name__ == "__main__":
    main()

import math
from pathlib import Path

import joblib
import pandas as pd
from flask import Flask, jsonify, request

app = Flask(__name__)
release = joblib.load(Path(__file__).parent / "lab-runs" / "release.joblib")
model = release["model"]


@app.get("/version")
def version():
    return jsonify(release["metadata"])


FEATURES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]


def validate(payload):
    rows = payload.get("data") if isinstance(payload, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a JSON object with a non-empty 'data' array.")
    for index, row in enumerate(rows):
        if not isinstance(row, dict):
            raise TypeError(f"data[{index}] must be an object.")
        if set(row) != set(FEATURES):
            raise ValueError(
                f"data[{index}] must contain exactly: {', '.join(FEATURES)}"
            )
        for key, value in row.items():
            try:
                valid = type(value) in (int, float) and math.isfinite(value)
            except OverflowError:
                valid = False
            if not valid:
                raise ValueError(f"data[{index}].{key} must be a finite number.")
    return rows


@app.get("/health")
def health():
    return jsonify(status="ok")


@app.post("/diabetesPrediction")
def predict():
    try:
        rows = validate(request.get_json(silent=True))
    except (TypeError, ValueError) as error:
        return jsonify(error=str(error)), 400

    values = model.predict(pd.DataFrame(rows, columns=FEATURES))
    return jsonify(
        predictions=["Positive" if value == 1 else "Negative" for value in values]
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

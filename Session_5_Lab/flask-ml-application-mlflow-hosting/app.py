import math
import os

import requests
from flask import Flask, jsonify, request

app = Flask(__name__)
MODEL_URL = os.getenv("MLFLOW_MODEL_URL", "http://127.0.0.1:5021/invocations")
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

    split = {
        "columns": FEATURES,
        "data": [[float(row[key]) for key in FEATURES] for row in rows],
    }
    try:
        response = requests.post(MODEL_URL, json={"dataframe_split": split}, timeout=10)
        response.raise_for_status()
        values = response.json()["predictions"]
        if (
            not isinstance(values, list)
            or len(values) != len(rows)
            or any(value not in (0, 1) for value in values)
        ):
            raise ValueError("Invalid prediction response")
    except requests.Timeout:
        return jsonify(error="Model server timed out."), 504
    except (requests.RequestException, KeyError, TypeError, ValueError):
        return jsonify(error="Check the MLflow server URL and model signature."), 502
    return jsonify(
        predictions=["Positive" if value == 1 else "Negative" for value in values]
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5010)

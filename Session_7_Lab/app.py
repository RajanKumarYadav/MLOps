import math

import pandas as pd
from flask import Flask, jsonify, request
from src.MLOPs_project_auto_template_exception_and_logging.exception import (
    CustomException,
)
from src.MLOPs_project_auto_template_exception_and_logging.logger import logger
from src.MLOPs_project_auto_template_exception_and_logging.pipelines.inference_pipeline import (
    infer,
    load_model,
)

app = Flask(__name__)
load_model()


@app.errorhandler(CustomException)
def handle_error(error):
    logger.exception("CustomException: %s", error)
    return jsonify(error="See the server log."), 500


@app.get("/test-error")
def test_error():
    # Local teaching demo only. Remove this route before publishing the app.
    try:
        raise ValueError("Simulated pipeline failure")
    except ValueError as error:
        raise CustomException(error) from error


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

    try:
        values = infer(pd.DataFrame(rows, columns=FEATURES))
    except Exception as error:
        raise CustomException(error) from error
    logger.info("Scored %d rows", len(rows))
    return jsonify(
        predictions=["Positive" if value == 1 else "Negative" for value in values]
    )


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)

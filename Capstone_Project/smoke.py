"""Probe a running API and verify that it serves the selected local release."""

import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen

import joblib

ROOT = Path(__file__).resolve().parent


def check(base_url):
    metadata = joblib.load(ROOT / "lab-runs" / "release.joblib")["metadata"]
    for path, body, expected in [
        ("/health", None, {"status": "ok"}),
        ("/version", None, metadata),
        (
            "/diabetesPrediction",
            (ROOT / "input_diabetes.json").read_bytes(),
            {"predictions": ["Negative"]},
        ),
    ]:
        request = Request(
            base_url.rstrip("/") + path,
            data=body,
            headers={"Content-Type": "application/json"},
        )
        with urlopen(request, timeout=10) as response:
            result = json.load(response)
            print(path, response.status, result)
            if response.status != 200 or result != expected:
                raise RuntimeError(
                    f"Unexpected response from {path}. Check the release and port."
                )


if __name__ == "__main__":
    check(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000")

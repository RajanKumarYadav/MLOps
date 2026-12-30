from pathlib import Path

# Resolve files from the project, even when invoked from another directory.
ROOT = Path(__file__).resolve().parents[2]
MODEL = ROOT / "model_diabetes_prediction.joblib"

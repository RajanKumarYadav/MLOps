"""Session 5 training with a local registry and a verified release for Flask."""

import argparse
from hashlib import sha256

import joblib
import mlflow
import mlflow.sklearn
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from dataset import BUNDLE, CSV, ROOT, split_data

NAME = "capstone_diabetes"


def main(alpha):
    # Both stores stay local, including when a previous lab set a server URI.
    BUNDLE.parent.mkdir(exist_ok=True)
    uri = "sqlite:///" + (BUNDLE.parent / "mlflow.db").as_posix()
    mlflow.set_tracking_uri(uri)
    mlflow.set_registry_uri(uri)
    mlflow.set_experiment("Diabetes capstone")
    X_train, X_test, y_train, y_test = split_data()
    model = make_pipeline(
        StandardScaler(), LogisticRegression(alpha=alpha, max_iter=1000)
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    scores = {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions),
        "f1": f1_score(y_test, predictions),
    }
    digest = sha256(CSV.read_bytes()).hexdigest()
    with mlflow.start_run() as run:
        mlflow.log_params(
            {"alpha": alpha, "max_iter": 1000, "seed": 42, "test_size": 0.3}
        )
        mlflow.set_tag("data_sha256", digest)
        mlflow.log_metrics(scores)
        info = mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            input_example=X_train.head(2).astype(float),
            registered_model_name=NAME,
        )
        model_uri = f"models:/{NAME}/{info.registered_model_version}"
        restored = mlflow.sklearn.load_model(model_uri)
        if not (restored.predict(X_test) == predictions).all():
            raise RuntimeError("Registry round trip changed the test predictions.")
        release = {
            "model": restored,
            "metadata": {
                "model_uri": model_uri,
                "run_id": run.info.run_id,
                "data_sha256": digest,
            },
        }
        # Replace the previous release only after writing the new one successfully.
        temporary = BUNDLE.with_suffix(".tmp")
        joblib.dump(release, temporary)
        temporary.replace(BUNDLE)
        print(f"Train {len(X_train)} | test {len(X_test)}")
        print(" ".join(f"{name}={value:.3f}" for name, value in scores.items()))
        print(f"Verified {model_uri} | run {run.info.run_id}")
        print(f"Released {BUNDLE.relative_to(ROOT)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--alpha", type=float, default=1.0, help="Regularization strength"
    )
    main(parser.parse_args().alpha)

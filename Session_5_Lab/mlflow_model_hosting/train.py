import argparse
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def main(random_state, max_iter):
    data = pd.read_csv(Path(__file__).parent / "data" / "diabetes.csv")
    X_train, X_test, y_train, y_test = train_test_split(
        data.drop(columns="Outcome"),
        data["Outcome"],
        test_size=0.3,
        random_state=random_state,
        stratify=data["Outcome"],
    )
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=max_iter))
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    scores = {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions),
        "f1": f1_score(y_test, predictions),
    }

    # A floating-point signature accepts both whole and fractional JSON numbers.
    with mlflow.start_run():
        mlflow.log_params({"random_state": random_state, "max_iter": max_iter})
        mlflow.log_metrics(scores)
        info = mlflow.sklearn.log_model(
            sk_model=model,
            name="model",
            input_example=X_train.head(2).astype(float),
            registered_model_name="model_diabetes_prediction",
        )
        print(scores)
        print(
            f"Serve models:/model_diabetes_prediction/{info.registered_model_version}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--random_state", type=int, default=42)
    parser.add_argument("--max_iter", type=int, default=1000)
    args = parser.parse_args()
    main(args.random_state, args.max_iter)

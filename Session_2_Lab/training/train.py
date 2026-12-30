from pathlib import Path

import joblib
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler


def main():
    here = Path(__file__).resolve().parent
    data = pd.read_csv(here / "diabetes.csv")
    X_train, X_test, y_train, y_test = train_test_split(
        data.drop(columns="Outcome"),
        data["Outcome"],
        test_size=0.3,
        random_state=42,
        stratify=data["Outcome"],
    )
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    scores = {
        "accuracy": accuracy_score(y_test, predictions),
        "precision": precision_score(y_test, predictions, zero_division=0),
        "recall": recall_score(y_test, predictions),
        "f1": f1_score(y_test, predictions),
    }
    for name, value in scores.items():
        print(f"{name}: {value:.3f}")

    target = here.parent / "flask-ml-application" / "model_diabetes_prediction.joblib"
    joblib.dump(model, target)
    print(f"Saved {target}")


if __name__ == "__main__":
    main()

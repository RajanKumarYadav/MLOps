import argparse
from pathlib import Path

import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.impute import SimpleImputer
from sklearn.metrics import mean_squared_error, root_mean_squared_error
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.tree import DecisionTreeRegressor


def main(max_depth, min_samples_split):
    data = pd.read_csv(Path(__file__).parent / "data" / "Housing.csv")
    # This baseline uses numeric predictors only. Ocean proximity is categorical.
    X = data.drop(columns=["median_house_value", "ocean_proximity"])
    y = data["median_house_value"]
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    # Fit medians on training rows only and save them with the tree for inference.
    model = make_pipeline(
        SimpleImputer(strategy="median"),
        DecisionTreeRegressor(
            max_depth=max_depth, min_samples_split=min_samples_split, random_state=42
        ),
    )
    model.fit(X_train, y_train)
    predictions = model.predict(X_test)
    mse = mean_squared_error(y_test, predictions)
    rmse = root_mean_squared_error(y_test, predictions)

    mlflow.log_params({"max_depth": max_depth, "min_samples_split": min_samples_split})
    mlflow.log_metrics({"mse": mse, "rmse": rmse})
    mlflow.sklearn.log_model(
        sk_model=model,
        name="model",
        input_example=X_train.head(3),
        # Allow only the tree nodes and numeric dtype used by this pipeline.
        skops_trusted_types=["sklearn.tree._tree.Tree", "numpy.dtype"],
    )
    print(f"Test RMSE: {rmse:,.2f}")
    print(f"Test MSE: {mse:,.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--max_depth", type=int, default=5)
    parser.add_argument("--min_samples_split", type=int, default=2)
    args = parser.parse_args()

    # MLflow Projects supplies the run ID so these results belong to the project run.
    with mlflow.start_run():
        main(args.max_depth, args.min_samples_split)

# Session 4: MLflow Experiment Tracking

This lab trains a decision-tree regressor on `mlflow_experiment_tracking/data/Housing.csv`. It predicts `median_house_value` and logs the model parameters, test-set MSE, and trained model to MLflow.

## Run end to end

Prerequisites: install Miniconda (so `conda` is available in your terminal) and Python with pip.

From the `Session_4_Lab` directory:

1. Install the MLflow command-line tool:

   ```bash
   python -m pip install mlflow
   ```

2. Run the MLflow Project. MLflow creates the Conda environment defined in `conda.yaml`:

   ```bash
   cd mlflow_experiment_tracking
   mlflow run . -P max_depth=5 -P min_samples_split=2 --experiment-name "Housing Experiments"
   ```

3. Open a second terminal in `mlflow_experiment_tracking` and start the tracking UI:

   ```bash
   mlflow ui --backend-store-uri ./mlruns
   ```

4. Visit [http://localhost:5000](http://localhost:5000) to view the experiment, run metrics, parameters, and logged model. Stop the UI with `Ctrl+C`.

Change the two `-P` values to try other tree settings. Runs and artifacts are stored locally in `mlflow_experiment_tracking/mlruns`.

# Session 4: MLflow Experiment Tracking

Train a decision tree to predict `median_house_value` from the numeric columns in the bundled housing dataset. Compare two tree depths on the same 20% test split. Each run logs its parameters, test mean squared error (MSE), and a model that includes the median imputer for missing bedroom counts.

## Install MLflow on Windows

### Using Python and pip

With 64-bit Python 3.11 and the Windows Python launcher installed, open Command Prompt in the repository root:

```bat
cd Session_4_Lab\mlflow_experiment_tracking
py -3.11 -m venv .venv
.venv\Scripts\activate.bat
python -m pip install mlflow==2.12.2 pandas==2.0.3 scikit-learn==1.3.0
mlflow --version
```

Expect `mlflow, version 2.12.2`. Continue to **Run the lab** below. For later sessions, activate the existing environment from the project directory with `.venv\Scripts\activate.bat`.

### Using Conda (optional alternative)

Open Command Prompt in the repository root and run `conda --version`. If Windows does not recognize `conda`, open Anaconda Prompt and navigate to the repository root.

Run these commands for first-time setup. The `conda env create` command reads `conda.yaml` and installs MLflow 2.12.2, pandas, and scikit-learn into the lab environment.

```bat
cd Session_4_Lab\mlflow_experiment_tracking
conda env create -f conda.yaml
conda activate mlflow-env
mlflow --version
```

The version check should print `mlflow, version 2.12.2`. If you already created `mlflow-env`, skip the creation command. If the version check fails after activation, run `conda env update -n mlflow-env -f conda.yaml` from the project directory, then check again.

## Run the lab

Run both experiments in the same terminal after activating your chosen environment. The `--env-manager local` flag tells MLflow to use that environment. Use a fresh tracking directory because the bundled `mlruns` examples contain artifact paths from the original checkout.

```bat
set "MLFLOW_TRACKING_URI=file:///%CD:\=/%/lab-runs"
mlflow run . --env-manager local --experiment-name "Housing Experiments" -P max_depth=5 -P min_samples_split=2
mlflow run . --env-manager local --experiment-name "Housing Experiments" -P max_depth=8 -P min_samples_split=2
mlflow ui --backend-store-uri "%MLFLOW_TRACKING_URI%"
```

Open [localhost:5000](http://localhost:5000), select **Housing Experiments**, and compare the two runs. The lower MSE indicates smaller average squared prediction error on this split. Open either run and look under **Artifacts > model** for the saved pipeline. Stop the UI with `Ctrl+C`. To try other settings, use a positive integer for `max_depth` and an integer of at least 2 for `min_samples_split`.

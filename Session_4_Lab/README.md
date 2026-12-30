# Session 4 — Compare experiments with MLflow

**Track two housing-price regression runs in 35 minutes.**

## Learning objectives

- Change a project parameter without editing code.
- Log MSE, RMSE and a fitted imputation pipeline.
- Compare metrics while keeping a split fixed.

## Flow

```text
Housing.csv -> training medians -> decision tree -> held-out error
MLproject -> MLflow run -> SQLite metadata + local model files -> UI
```

## Why this matters in MLOps

Session 3 made one model portable. Here you record which settings produced it, preparing for registration in Session 5.

## Prerequisites and files

Python 3.12, Git and basic regression concepts. Use one environment path below. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `mlflow_experiment_tracking/MLproject` | Parameter defaults and command |
| `train.py` | Numeric baseline, training and logging |
| `data/Housing.csv` | Target median_house_value and housing predictors |
| `requirements.txt` and `conda.yaml` | pip and Conda environments |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. Install in the course environment.

```sh
cd Session_4_Lab/mlflow_experiment_tracking
python -m pip install -r requirements.txt
```

Optional Conda route from that same folder in a fresh Conda terminal, in place of pip

```sh
conda env create -f conda.yaml
conda activate mlops-session-4
```

2. Pin the tracking location in this terminal. Stay in this directory so the relative SQLite path always identifies the same database.

PowerShell

```powershell
$env:MLFLOW_TRACKING_URI = "sqlite:///mlflow.db"
```

CMD

```bat
set "MLFLOW_TRACKING_URI=sqlite:///mlflow.db"
```

macOS/Linux

```sh
export MLFLOW_TRACKING_URI=sqlite:///mlflow.db
```

3. Compare tree depths. The local environment manager uses the Python you activated. The model drops the text column ocean_proximity and learns missing-value medians on training rows. MLflow records an input example and signature. The serializer trusts two reviewed types used by this fitted tree and imputer.

```sh
mlflow run . --env-manager local -P max_depth=5 -P min_samples_split=2
mlflow run . --env-manager local -P max_depth=9 -P min_samples_split=2
```

4. Start the UI. In [the local dashboard](http://127.0.0.1:5000) open **Experiments → Default**, select both rows and choose **Compare**. Compare `max_depth` with `rmse`. Lower is better on this split. Open a run and inspect its logged model and example input.

```sh
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db
```

## Verify it works

The first run prints `Test RMSE: 74,784.78` and `Test MSE: 5,592,763,202.74`. From another activated terminal in the same project folder, check the saved metrics.

```sh
python -c "import mlflow; mlflow.set_tracking_uri('sqlite:///mlflow.db'); print(mlflow.search_runs(experiment_ids=['0'])[['params.max_depth','metrics.rmse']].head(2))"
```

Expect two rows with depths 9 and 5. Their RMSE values should round to 64,598.61 and 74,784.78 respectively. The deeper tree did better on this split.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| No runs | Use the same folder and SQLite URI for training and UI. |
| Unknown parameter | Use underscores and specify each parameter with -P. |
| Environment creation error | Activate the pinned environment and use --env-manager local. |

## Cleanup

Stop the UI with Ctrl+C and close the training terminal to clear the URI. Keep the ignored database and model directory together for comparison.

## Self-check quiz and mini-challenge

<details>
<summary>1. Why impute inside the pipeline?</summary>

Test rows cannot influence the training medians and serving reuses them.

</details>

<details>
<summary>2. Why examine RMSE?</summary>

It measures error in the target's units. MSE uses squared units.

</details>

<details>
<summary>3. Why keep the split fixed?</summary>

It isolates the effect of a changed parameter.

</details>

**Optional challenge** Try a larger minimum split size. For real model selection use a validation set and reserve the test set for the final estimate.

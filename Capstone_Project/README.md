# Capstone | Trace a prediction back to its training run

**Your brief** — A classroom team has two versions of a diabetes classifier. Both answer health checks. Your job is to prove which version a client is using, verify a batch prediction and investigate a change in incoming data. Deliver a small reproducible service and a release note another student can check.

Use only the supplied teaching data. The model is unsuitable for medical decisions. Use synthetic requests for demonstrations.

**Core project** — Allow about two hours with Python 3.12. Everything through the monitoring exercise runs locally. No Docker, account, hosted runner or cloud credentials are required. The optional [deployment workshop](DEPLOYMENT.md) covers containers, Minikube, CI/CD and Azure. The [evaluation rubric](RUBRIC.md) gives full credit for work completed locally.

## Architecture

```text
diabetes.csv -> schema checks -> stratified split
                               | 537 training rows -> scaler + logistic regression
                               | 231 test rows ----> four metrics
                                                         |
                        SQLite experiment store <--------+----> MLflow registry
                                                                    |
                                         reload specific version, verify labels
                                                                    |
                                              lab-runs/release.joblib
                                                /                  \
                         Flask API + pytest + smoke checks       offline monitor
                             |             |                     replay -> shift
                           /version    /diabetesPrediction
                             |
                  optional Docker image -> Minikube
                             |
                  optional CI -> tested image -> approved Azure deployment
```

A release is a local file containing the fitted pipeline, model URI, run ID and CSV digest. The API needs no running MLflow server. The same saved pipeline goes into Docker. Retraining replaces the local release after a successful round trip through the registry. Restart Flask and rebuild any image you want to update.

## Reference implementation

| Start here | What to inspect | Course connection |
| --- | --- | --- |
| [dataset.py](dataset.py), [diabetes.csv](diabetes.csv) | Validate eight numeric columns and binary labels, then reserve 30% with seed 42 | Sessions 1 and 5 |
| [train.py](train.py) | Fit on training rows, log metrics and parameters, register and verify the model | Sessions 1, 4 and 5 |
| [app.py](app.py), [input_diabetes.json](input_diabetes.json) | Serve the same JSON contract as the Flask lab and expose release identity | Sessions 2 and 10 |
| [test_app.py](test_app.py), [test_release.py](test_release.py), [smoke.py](smoke.py) | Check inputs, training boundaries, model provenance, drift and real HTTP | Sessions 2 and 10 |
| [monitor.py](monitor.py) | Compare a labeled historical batch with a simulated shift | Sessions 7 and 8 |
| [Dockerfile](Dockerfile), [Kubernetes manifests](k8s/), [workflow](.github/workflows/capstone.yml) | Package an existing release and automate checks before deployment | Sessions 3, 6, 9 and 10 |

These files are self-contained adaptations. The CSV, example request, runtime package pins and three API tests come directly from the sessions. You can copy this folder without moving or editing any session.

## Milestone 1 · Inspect the data and agree on a contract

Start at the repository root with your [course environment](../README.md#setup) active. Use PowerShell, CMD or a macOS/Linux shell. If you already installed these pins, the install step simply checks them. Initial package downloads require internet access.

```sh
cd Capstone_Project
python --version
python -m pip install -r requirements-dev.txt
python -m pip check
python -c "import pandas as pd; d=pd.read_csv('diabetes.csv'); print(d.shape); print(d.Outcome.value_counts().sort_index().to_dict()); print((d.Insulin == 0).sum())"
```

Expected shape `(768, 9)`, label counts `{0: 500, 1: 268}` and 374 insulin zeros. Explain why those zeros deserve investigation even if there are no null cells. The baseline retains them to reproduce Session 1. Drop Outcome from the inputs before splitting. Scaling belongs inside the pipeline so the test rows never determine its means.

**Checkpoint** — Write down the eight input names and confirm they agree with `FEATURES` in app.py. Describe how the API should handle an extra label column.

## Milestone 2 · Compare two runs and release the default model

Run the commands in order from this directory. The second run becomes the classroom release. Higher `alpha` means stronger regularization in the pinned scikit-learn version.

```sh
python train.py --alpha 10
python train.py
```

Record each model URI and run ID from stdout. Training uses a local SQLite database in `lab-runs/mlflow.db` and local MLflow model artifacts. Each successful run registers a new version under `capstone_diabetes`. After registration, the script retrieves that exact version and checks all 231 held-out predictions before replacing the bundle. Never load a joblib supplied by an untrusted party.

For the supplied CSV the reference runs produced the following rounded scores.

| alpha | Accuracy | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: |
| 10 | 0.749 | 0.695 | 0.506 | 0.586 |
| 1 | 0.745 | 0.677 | 0.519 | 0.587 |

**Inspect the evidence.** Optionally open the local UI from this same folder.

```sh
mlflow server --host 127.0.0.1 --port 5055 --backend-store-uri sqlite:///lab-runs/mlflow.db --workers 1
```

Visit [localhost:5055](http://127.0.0.1:5055), select **Experiments → Diabetes capstone**, select the two runs and compare `alpha`, precision, recall and F1. Open **Models → capstone_diabetes** to link each version back to a run. Stop the UI with Ctrl+C before continuing. Run IDs and version numbers vary. You can also compare the two command outputs without the UI.

**Checkpoint** — Explain how the precision and recall trade-off changes. We fix the default release in advance. For a real selection workflow, tune on validation data and save an untouched test set for final evaluation.

## Milestone 3 · Verify the service locally

```sh
ruff check .
python -m pytest -q
python app.py
```

Keep the Flask process running. In a second activated terminal at the repository root run

```sh
cd Capstone_Project
python smoke.py
```

The smoke check uses Python's standard HTTP client to call the following routes. It compares the running API's metadata with your local bundle and checks the sample label.

| Route | Expected response |
| --- | --- |
| `GET /health` | `200` and `{"status":"ok"}` |
| `GET /version` | The release's exact `model_uri`, `run_id` and `data_sha256` |
| `POST /diabetesPrediction` with the supplied JSON | `200` and `{"predictions":["Negative"]}` |

Try an intentional error using the second terminal. Use `curl.exe` instead of `curl` in Windows PowerShell.

```sh
curl -i -H "Content-Type: application/json" -d "{}" http://127.0.0.1:5000/diabetesPrediction
```

Expect HTTP 400 asking for a nonempty data array. The valid body is an object with a `data` list containing one or more rows of exactly eight named finite numbers. Responses maintain row order. Stop Flask with Ctrl+C in the first terminal.

**Checkpoint** — Match the run ID to milestone 2. Explain how a healthy server might still be serving an old release. Add a test in your working copy that submits two rows, one with a quoted age. Check that it receives HTTP 400 with the failing row index and no partial predictions.

## Milestone 4 · Investigate drift

```sh
python monitor.py
```

Reference output for the default model

```text
Labeled replay: accuracy=0.745 recall=0.519
baseline: shift=0.002 SD positive_rate=0.268 OK
simulated: shift=1.278 SD positive_rate=0.567 REVIEW
```

This is a repeatable offline replay. It uses labels to report accuracy and recall for the original held-out rows. It then adds 40 to Glucose in a temporary copy and compares both batches with the fitted training scaler. The CSV stays untouched.

```text
shift = absolute difference between batch and training glucose means
        divided by the training glucose standard deviation
```

The teaching rule flags `REVIEW` at 0.5 standard deviations or more. The threshold is illustrative. A mean-only check misses changes in spread or missingness. The fraction of predictions labeled positive can change even when we have no new ground truth. A shift alone cannot establish an accuracy drop.

**Checkpoint** — Record both shifts and positive prediction rates. Propose a first check, such as a unit or ingestion change, and explain which labels you need before deciding whether to retrain.

## Milestone 5 · Submit a release note

Use the [rubric and submission template](RUBRIC.md) to report your data checks, comparison, test output, API identity and drift investigation. For additional practice follow [the optional deployment workshop](DEPLOYMENT.md). A local submission needs no hosted resources.

## Troubleshooting and cleanup

| Symptom | Recovery |
| --- | --- |
| Missing `release.joblib` during import or test collection | Finish both training commands first. Check the last run printed a verified URI. |
| MLflow mentions integer columns | The logged input example uses floats. The predicted class is an integer. Keep the complete numeric inputs required by the API. |
| Old version or smoke mismatch | Stop an older Flask server on 5000. Restart after training, or rebuild the container from the new bundle. Check the full run ID. |
| Replay reports a CSV mismatch | Restore your exact training snapshot or retrain from the intended CSV. Even line endings can change a file digest. |
| Empty registry UI | Start the UI from Capstone_Project with the specified SQLite URI. Keep the local database and artifacts together. |

Stop local servers with Ctrl+C. Keep the ignored `lab-runs/` and `mlruns/` together if you want to revisit the experiments. Leave the virtual environment with `deactivate` when finished. Do not submit generated model files or databases.

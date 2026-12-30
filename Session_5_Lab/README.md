# Session 5 — Register and serve a model

**Serve a versioned classifier behind a Flask proxy in 50 minutes.**

## Learning objectives

- Separate tracking, model serving and API ports.
- Register a pipeline with an input signature.
- Translate a batch into dataframe_split format.
- Trace a request across two services.

## Flow

```text
Terminal 2: train -> Terminal 1: MLflow registry :5000 + SQLite
                                  |
                         Terminal 3: model :5021
                                  ^
client -> Terminal 4: Flask :5010 -> POST /invocations
```

## Why this matters in MLOps

Session 4 recorded training runs. A registry now gives a fitted model a stable name and version so a serving process can select it independently of the client.

## Prerequisites and files

Python 3.12, Git and four terminals. Stop previous servers on 5000. Start each terminal in the repository root with the same environment activated. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `mlflow_model_hosting/train.py` and `data/diabetes.csv` | Train and register the scaled pipeline |
| `mlflow_model_hosting/MLproject` | Exposes random_state and max_iter |
| `mlflow_model_hosting/requirements.txt` and `conda.yaml` | Environment choices |
| `flask-ml-application-mlflow-hosting/app.py` and `requirements.txt` | Flask proxy and HTTP client |
| `MLFlow_Experiments.ipynb` | Optional registry and direct scoring check |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. **Terminal 1 — install once and start the tracking server.** Use a database-backed registry. A legacy file store such as `file:./mlruns` is unsuitable for this workflow. SQLite stores metadata and the server handles local model artifacts. Keep both on disk.

```sh
cd Session_5_Lab
python -m pip install -r mlflow_model_hosting/requirements.txt -r flask-ml-application-mlflow-hosting/requirements.txt
cd mlflow_model_hosting
mlflow server --host 127.0.0.1 --port 5000 --backend-store-uri sqlite:///mlflow.db --workers 1
```

2. **Terminal 2 — train and register.** Set this environment variable separately in **both Terminals 2 and 3** before running their commands. Wait for [the server](http://127.0.0.1:5000) to respond.

PowerShell

```powershell
$env:MLFLOW_TRACKING_URI = "http://127.0.0.1:5000"
```

CMD

```bat
set "MLFLOW_TRACKING_URI=http://127.0.0.1:5000"
```

macOS/Linux

```sh
export MLFLOW_TRACKING_URI=http://127.0.0.1:5000
```

Run in Terminal 2. Check **Models → model_diabetes_prediction** in the UI. Copy the version printed by the script.

```sh
cd Session_5_Lab/mlflow_model_hosting
mlflow run . --env-manager local -P random_state=42 -P max_iter=1000
```

3. **Terminal 3 — serve the selected version.** After setting the tracking URI above, replace the final `1` in the model URI with your version. Keep this terminal running.

```sh
mlflow models serve -m models:/model_diabetes_prediction/1 --env-manager local --host 127.0.0.1 --port 5021
```

4. **Terminal 4 — run the proxy.** The default `MLFLOW_MODEL_URL` is `http://127.0.0.1:5021/invocations`. To change it, use the same shell syntax as the tracking URI with this variable name. The proxy sends ordered numeric rows and column names as `dataframe_split` and waits up to 10 seconds per network timeout.

```sh
cd Session_5_Lab
python flask-ml-application-mlflow-hosting/app.py
```

## Verify it works

Reuse Terminal 2 in `mlflow_model_hosting` once training finishes.

PowerShell

```powershell
Invoke-RestMethod http://127.0.0.1:5010/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5010/diabetesPrediction -ContentType application/json -InFile ../../Session_2_Lab/testing/input_diabetes.json
```

CMD or macOS/Linux

```sh
curl -fsS http://127.0.0.1:5010/health
curl -fsS -H "Content-Type: application/json" --data-binary "@../../Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:5010/diabetesPrediction
```

Expect `{"status":"ok"}` and `{"predictions":["Negative"]}`. PowerShell displays the same fields as objects.

Optional direct check in Terminal 2 with the servers running

```sh
cd ..
python -m pip install jupyterlab==4.7.0 ipykernel==7.4.0
python -m jupyter lab MLFlow_Experiments.ipynb
```

Run all cells. Expect `{'predictions': [0]}` from MLflow. The proxy translates that class into a readable label.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| Model version missing | Check the URI in both terminals and the version in Models. |
| HTTP 502 or 504 | Check Terminal 3, the URL and the logged column signature. Health only checks Flask. |
| Port 5000 busy | Stop the Session 4 server before starting Terminal 1. |
| Windows job backend warning | This lab runs projects locally. Wait for the tracking UI to start. |

## Cleanup

Press Ctrl+C in the notebook terminal if used, then in Terminals 4, 3 and 1. Close the terminals to clear environment variables. Retain the SQLite database and artifact folder to reuse versions.

## Self-check quiz and mini-challenge

<details>
<summary>1. Which port scores raw model requests?</summary>

5021. Port 5000 tracks experiments and 5010 exposes Flask.

</details>

<details>
<summary>2. Why record an input example?</summary>

MLflow can infer a schema and show clients a valid input.

</details>

<details>
<summary>3. How do you return to an older model?</summary>

Restart the scoring server with the earlier registered version.

</details>

**Optional challenge** Register a second version with another random seed and serve it without changing the Flask request.

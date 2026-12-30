# Session 7 — Structure, logging and exceptions

**Run a modular training pipeline and trace one controlled failure in 40 minutes.**

## Learning objectives

- Separate reusable components from orchestration.
- Train and reload a model from the command line.
- Keep diagnostic context on the server.
- Generate missing files safely.

## Flow

```text
main.py -> training pipeline -> ingestion -> scaler + classifier -> baseline -> joblib
app.py  -> inference pipeline -> cached model -> labels
        -> /test-error -> CustomException -> logs/*.log
```

## Why this matters in MLOps

A cluster can restart a failing pod, but you still need to diagnose the failure. This project turns the earlier labs into modules and adds the evidence needed for Session 8's monitoring discussion.

## Prerequisites and files

Python 3.12 and Session 2 concepts. Look under `src/MLOPs_project_auto_template_exception_and_logging/` for the Python package. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `template.py` and `__init__.py` files | Scaffolding and package boundaries |
| `diabetes.csv` and `requirements.txt` | Local data and pins |
| `components/data_ingestion.py` and `data_transformation.py` | Split rows and define scaling |
| `components/model_training.py` and `model_monitoring.py` | Fit and measure a baseline |
| `pipelines/training_pipeline.py` and `inference_pipeline.py` | Compose steps and reuse the fitted pipeline |
| `logger.py`, `exception.py` and `utils.py` | Timestamped log, error location and paths |
| `main.py` and `app.py` | Training entry point and Flask API |
| `notebooks/use_case_name.ipynb` | Optional log inspection |
| `Dockerfile` and `.dockerignore` | Optional container |
| `deployment.yaml` and `service.yaml` | Commented exercises for adapting Session 6 |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. Install dependencies and inspect the scaffold. Running it twice leaves existing files alone. Missing paths receive placeholders. Use Git to restore lost implementations.

```sh
cd Session_7_Lab
python -m pip install -r requirements.txt
python template.py
python template.py
```

For a reusable team template, [Cookiecutter](https://cookiecutter.readthedocs.io/) can prompt for project names and render a reviewed template into a new folder. This lab uses a small Python script so you can inspect every file it creates.

2. Train and make a prediction from disk.

```sh
python main.py
```

Expect `Accuracy: 0.745`, `First test prediction: 0` and a log path. Follow the imports from main into the two pipelines. A single timestamped file sits directly in `logs/` for each process.

3. Start Flask. It loads the saved pipeline once. Restart after retraining.

```sh
python app.py
```

4. Open another terminal in `Session_7_Lab`. Use the normal route first, then request a deliberate failure. The handler logs the chained exception and source location, returning a short 500 response. Without a traceback, CustomException keeps the message. Keep this demo route local.

## Verify it works

PowerShell

```powershell
Invoke-RestMethod http://127.0.0.1:5000/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/diabetesPrediction -ContentType application/json -InFile ../Session_2_Lab/testing/input_diabetes.json
```

CMD or macOS/Linux

```sh
curl -fsS http://127.0.0.1:5000/health
curl -fsS -H "Content-Type: application/json" --data-binary "@../Session_2_Lab/testing/input_diabetes.json" http://127.0.0.1:5000/diabetesPrediction
```

Expect `{"status":"ok"}` and `{"predictions":["Negative"]}`. PowerShell displays the same fields as objects.

Use `curl.exe` for Windows PowerShell or CMD, and `curl` for macOS/Linux.

```sh
curl -i http://127.0.0.1:5000/test-error
python -c "from pathlib import Path; print(max(Path('logs').glob('*.log')).read_text(encoding='utf-8'))"
```

Expect HTTP 500 with `{"error":"See the server log."}`. Find `CustomException` and `Simulated pipeline failure` in the log. Repeat the health check to confirm the server still works.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| No saved model | Run main.py before app.py. |
| No traceback in the browser | Inspect the newest log on disk. Details stay server-side. |
| Imports fail | Launch the entry point from Session_7_Lab with the course environment active. |

## Cleanup

Use Ctrl+C in the server terminal. Keep the logs for Session 8. Local models and logs are ignored by Git.

## Self-check quiz and mini-challenge

<details>
<summary>1. Which module fits the scaler?</summary>

The classifier pipeline fits it inside model_training.py.

</details>

<details>
<summary>2. Why log the original exception?</summary>

The chained traceback records the cause and source line.

</details>

<details>
<summary>3. What does the scaffold skip?</summary>

Every existing path, including empty files.

</details>

**Optional challenge** Log the prediction batch size and elapsed time together without recording any feature values.

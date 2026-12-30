# Session 2 — Serve a model with Flask

**Build and test a local JSON prediction API in 30 minutes.**

## Learning objectives

- Reproduce Session 1 training from a script.
- Validate a batch before inference.
- Distinguish a health check from a prediction test.

## Flow

```text
training/train.py -> saved pipeline -> Flask on 5000
JSON -> validate -> ordered DataFrame -> predictions
```

## Why this matters in MLOps

Session 1 trained a pipeline interactively. Session 3 packages this same request contract for other machines.

## Prerequisites and files

Python 3.12, Session 1 concepts and curl or PowerShell. The notebook artifact is unnecessary. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `training/train.py` and `diabetes.csv` | Fit on 70% and evaluate on 30% |
| `flask-ml-application/app.py` | HTTP routes and model loading |
| `flask-ml-application/requirements.txt` | Training and API packages |
| `testing/input_diabetes.json` | One example row |
| `testing/curl.txt` | Request examples in three shells |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. Install and train from the session directory.

```sh
cd Session_2_Lab
python -m pip install -r flask-ml-application/requirements.txt
python training/train.py
```

2. Check for accuracy 0.745, precision 0.677, recall 0.519 and F1 0.587. The script writes `model_diabetes_prediction.joblib` next to `app.py`. Restart the API after retraining.

3. Start the local development server and leave it running.

```sh
python flask-ml-application/app.py
```

4. In another terminal run `cd Session_2_Lab` from the repository root. Open the sample JSON. Its `data` array accepts one or more rows with exactly eight named, finite numeric values. Class 0 maps to Negative and 1 to Positive in input order. These are classroom labels.

## Verify it works

PowerShell

```powershell
Invoke-RestMethod http://127.0.0.1:5000/health
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:5000/diabetesPrediction -ContentType application/json -InFile testing/input_diabetes.json
```

CMD or macOS/Linux

```sh
curl -fsS http://127.0.0.1:5000/health
curl -fsS -H "Content-Type: application/json" --data-binary "@testing/input_diabetes.json" http://127.0.0.1:5000/diabetesPrediction
```

Expect `{"status":"ok"}` and `{"predictions":["Negative"]}`. PowerShell displays the same fields as objects.

Send an empty object to exercise validation. Use `curl.exe` in Windows PowerShell.

```sh
curl -i -H "Content-Type: application/json" -d "{}" http://127.0.0.1:5000/diabetesPrediction
```

Expect HTTP 400 and a message asking for a non-empty data array.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| Missing joblib | Run the training command before importing the app. |
| HTTP 400 | Use the exact field names and JSON numbers without quotes. |
| Address in use | Stop the previous server on port 5000. |

## Cleanup

Press Ctrl+C in the Flask terminal to release port 5000.

## Self-check quiz and mini-challenge

<details>
<summary>1. Why order the columns?</summary>

The model expects its training feature order regardless of JSON key order.

</details>

<details>
<summary>2. What does a 400 mean?</summary>

Correct the request body before retrying.

</details>

<details>
<summary>3. Does health verify a prediction?</summary>

It confirms the app loaded. A POST exercises validation and inference.

</details>

**Optional challenge** Submit two rows in one request and check that label order follows input order.

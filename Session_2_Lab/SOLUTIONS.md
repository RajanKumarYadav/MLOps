# Session 2 | Worked solutions

**Test the Flask prediction contract**

Start at the repository root in the [Session 2 environment](README.md). Run these commands in PowerShell, CMD or a macOS/Linux shell.

```sh
cd Session_2_Lab
python training/train.py
cd flask-ml-application
python
```

Use one Python interpreter throughout. Press Enter on a blank line after an indented block. Flask's test client runs without a separate server. Use `exit()` when done.

Run the blocks in sequence. They share the sample row, client and route variables.

## 1. Check the handoff

Training saves `flask-ml-application/model_diabetes_prediction.joblib`. Importing app loads it. Compare the model's ordered list and the client's unordered set separately.

```python
from pathlib import Path
import json
from app import FEATURES, app, model

sample = json.loads(Path("../testing/input_diabetes.json").read_text(encoding="utf-8"))
row = sample["data"][0]
print(model.n_features_in_, list(model.feature_names_in_) == FEATURES)
print(len(row), set(row) == set(FEATURES))
```

**Expected result**

```text
8 True
8 True
```

**Common mistake**  Start Python from the app folder so it can import app.

## 2. Find the right verb

Flask matches both path and method. The 405 response has an Allow header.

```python
client = app.test_client()
url = "/diabetesPrediction"
health = client.get("/health")
wrong = client.get(url)
print(health.status_code, health.get_json())
print(wrong.status_code, "POST" in wrong.headers["Allow"])
```

**Expected result**

```text
200 {'status': 'ok'}
405 True
```

**Common mistake**  Looking for JSON in a method error can hide the useful header.

## 3. Score the sample

Send the entire object and compare list lengths. A one-row batch still returns a list.

```python
result = client.post(url, json=sample)
print(result.status_code, result.get_json())
assert len(result.get_json()["predictions"]) == len(sample["data"])
```

**Expected result**

```text
200 {'predictions': ['Negative']}
```

**Common mistake**  Posting the inner row loses the data array.

## 4. Design a validation table

This prints the error up to the feature list. The exact-type check excludes booleans despite Python treating bool as a subclass of int. Repeat task 3 to confirm recovery.

```python
for bad in [{}, {"data": [None]}, {"data": [dict(row, Age="50")]},
            {"data": [dict(row, Age=True)]}, {"data": [dict(row, Outcome=0)]}]:
    reply = client.post(url, json=bad)
    assert reply.status_code == 400
    print(reply.status_code, reply.get_json()["error"].split(":")[0])
```

**Expected result**

```text
400 Expected a JSON object with a non-empty 'data' array.
400 data[0] must be an object.
400 data[0].Age must be a finite number.
400 data[0].Age must be a finite number.
400 data[0] must contain exactly
```

**Common mistake**  Editing row directly can carry faults into later requests.

## 5. Test two kinds of order

The DataFrame selects columns by name while retaining row order. Encode the batch explicitly to avoid automatic key sorting.

```python
second = dict(row, Glucose=220)
reordered = dict(reversed(list(row.items())))
for pair in [[reordered, second], [second, row]]:
    reply = client.post(url, data=json.dumps({"data": pair}), content_type="application/json")
    batch = reply.get_json()["predictions"]
    singles = [client.post(url, json={"data": [item]}).get_json()["predictions"][0]
               for item in pair]
    print(reply.status_code, batch, batch == singles)
```

**Expected result**

```text
200 ['Negative', 'Positive'] True
200 ['Positive', 'Negative'] True
```

**Common mistake**  Comparing only label counts would miss swapped rows.

## 6. Resolve a failed import ticket

Validation covers the full batch before inference. Preserve order, replace the confirmed value and use strict zip to catch length mismatches.

```python
ticket = [("A17", row), ("B04", dict(row, Age="50")), ("C22", dict(row, Glucose=220))]
failed = client.post(url, json={"data": [item for key, item in ticket]})
print(failed.status_code, failed.get_json())
assert "predictions" not in failed.get_json()
fixed = [(key, dict(item, Age=50) if key == "B04" else item) for key, item in ticket]
retry = client.post(url, json={"data": [item for key, item in fixed]})
assert retry.status_code == 200
labels = retry.get_json()["predictions"]
print(retry.status_code, list(zip([key for key, item in fixed], labels, strict=True)))
```

**Expected result**

```text
400 {'error': 'data[1].Age must be a finite number.'}
200 [('A17', 'Negative'), ('B04', 'Negative'), ('C22', 'Positive')]
```

**Common mistake**  Putting ticket IDs in feature dictionaries violates the exact key check.

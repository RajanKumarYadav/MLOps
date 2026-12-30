# Session 2 | Instructor guide

**Test the Flask prediction contract**

## Before class

- [ ] Complete the [environment setup](README.md) and activate it in two terminals at the repository root. Check that port 5000 is free. Close Session 1's Jupyter server if finished.
- [ ] Open [train.py](training/train.py), [app.py](flask-ml-application/app.py), the [sample](testing/input_diabetes.json) and [request commands](testing/curl.txt). Use only classroom data.
- [ ] Prepare a second window for [exercises](EXERCISES.md). Training overwrites the generated Session 2 joblib. Keep other models outside the app folder.

## Outcomes

Students can trace the model file between two processes, send a valid request, distinguish 400 from 405, test batch ordering and explain what the health endpoint can and cannot prove.

## 85-minute plan

| Minutes | Activity | Student evidence |
| --- | --- | --- |
| 0–7 | Discuss the handoff from a notebook | Name a client and its inputs |
| 7–17 | Draw the contract | Sketch one request and one response |
| 17–28 | Train and start Flask | Locate the exact file loaded at startup |
| 28–40 | Demonstrate health and scoring | Compare route, method and body |
| 40–53 | Break requests and recover | Diagnose 400 and 405 |
| 53–65 | Test key order and row order | Show paired predictions |
| 65–73 | Run the support-ticket exercise | Produce one corrected batch |
| 73–85 | [Quiz](QUIZ.md) and recap | Defend a proposed release check |

## Opening discussion

“A teammate has a web form and no Python notebook. What should they send us, and what should they get back?” Listen for named values and a label. Ask which side should know how to scale a row. The fitted pipeline already owns that knowledge.

Use a restaurant analogy. The menu tells customers what they can order. The order slip names the fields. The kitchen handles the recipe. An open sign tells you the restaurant is awake, but ordering a dish tests more of the system. Here, `/health` is the open sign.

## Whiteboard

```text
training/diabetes.csv -> train.py -> joblib on disk
                                           | load once at import
client -> POST /diabetesPrediction -> validate(data) -> DataFrame(columns=FEATURES)
                                | 400                      |
                                +-- error            model.predict
client <- JSON predictions in request order <--- 0 Negative / 1 Positive
```

Circle the disk boundary. Ask “What happens if we train again while the server runs?” Expect “The process still holds the old object until we restart.”

## Live demonstration

1. **Rebuild the pipeline.** In terminal A, use these commands on any supported shell.

```sh
cd Session_2_Lab
python training/train.py
python flask-ml-application/app.py
```

Point to `here = Path(__file__).resolve().parent` and `target` in train.py. Ask “Why isn't the output under training?” Expect “The target goes up one directory and into the app folder.” Compare accuracy 0.745 and recall 0.519 to Session 1. Trace `joblib.load` above the routes in app.py. If import fails, look for the exact filename in that directory and rerun training first.

2. **Send requests.** In terminal B run `cd Session_2_Lab`. The examples below use `curl` on macOS/Linux and CMD. In Windows PowerShell type `curl.exe` for each command.

```sh
curl -i http://127.0.0.1:5000/health
curl -i -H "Content-Type: application/json" --data-binary "@testing/input_diabetes.json" http://127.0.0.1:5000/diabetesPrediction
```

Ask “Which of those called predict?” Expect “Only the POST.” The first returns `{"status":"ok"}` and the second returns `{"predictions":["Negative"]}`. Point out the list even for one row. The strings are model outputs for a classroom dataset.

3. **Trace the request.** Ask a student to find the outer object, `data` list and first row in the sample. Trace `request.get_json(silent=True)` into `validate`. A row must have exactly the names in `FEATURES`. A set comparison checks membership. Then `pd.DataFrame(rows, columns=FEATURES)` restores the order used by the model. Ask “Can a caller send the keys backwards?” Expect “Yes. The names still match.”

## Intentional failures and troubleshooting

In terminal B, ask for predictions before running each command.

```sh
curl -i http://127.0.0.1:5000/diabetesPrediction
curl -i -H "Content-Type: application/json" -d "{}" http://127.0.0.1:5000/diabetesPrediction
```

The first gives 405 because GET is unsupported there. The second reaches validation and returns 400 because the array is missing. Rerun the valid sample POST and look for 200. A connection refusal means there was no HTTP response. Inspect terminal A and the port before changing the JSON.

4. **Live-code an in-process check.** From terminal B enter the app folder and start Python.

```sh
cd flask-ml-application
python
```

```python
from app import app
client = app.test_client()
reply = client.post("/diabetesPrediction", json={"data": [None]})
print(reply.status_code, reply.get_json())
```

Expect `400` and `data[0] must be an object.` Ask “Which port did the test client use?” It calls the Flask application inside this interpreter. No socket is involved. Use `exit()` to leave Python, then have pairs run the exercise blocks.

## Doubts and misconceptions

- **“Can I send a number in quotes?”** JSON decodes it as a string. The validator requires actual finite numbers and excludes booleans too.
- **“Does this check whether Age makes sense?”** It checks type and finiteness. The app contains no domain range rules.
- **“Can I add an ID for the response?”** An extra row field fails validation. Keep identifiers with the client and align them by position.
- **“Is an HTTP 200 evidence of accuracy?”** It describes the request outcome. Evaluating quality requires labels.

## Assignment and assessment

Use [tasks 1–3](EXERCISES.md) during the route demonstration and tasks 4–5 in pairs. For task 6 have one person act as the caller and another explain why the first attempt failed. Require the corrected IDs and predictions.

Score out of 10. Award 2 for artifact and schema checks, 2 for route and status evidence, 2 for validation cases, 2 for distinguishing key order from row order, and 2 for a safe retry with correct IDs.

## Recap and transition

Ask “What would break if we copied just app.py to another laptop?” Look for the missing environment, training data or saved pipeline. [Session 3](../Session_3_Lab/README.md) builds those ingredients into a Docker image. Stop Flask with Ctrl+C in terminal A so Docker can use the port.

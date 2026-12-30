# Modernization progress

Work through one session at a time. Check the committed files, make any needed correction, test, record output and commit locally before continuing. Pushes, merges and cloud resource creation require explicit approval.

## Session 9 — complete

Commit `70be401` replaced the Git link at `Session_9_Lab/DeployMLAppViaAzureWebApp` with six ordinary files. No further index change was necessary.

Compared `git ls-tree` for the parent of that commit and the current revision. Checked file modes with `git ls-files --stage`. Exported the app with `git archive`, ran `python train.py` and exercised Flask's test client with the Session 2 sample. Selected output follows.

```text
160000 commit 129e070d8639cd056b3a62208731b07bf0b52abf  Session_9_Lab/DeployMLAppViaAzureWebApp
040000 tree bf26edc93450bc432b410a57cce4284933542516  Session_9_Lab/DeployMLAppViaAzureWebApp
Index: 6 regular files (100644)
accuracy: 0.745
precision: 0.677
recall: 0.519
f1: 0.587
GET /health 200 {'status': 'ok'}
POST /diabetesPrediction 200 {'predictions': ['Negative']}
```

## Session 10 — complete

Commit `70be401` also replaced the Git link at `Session_10_Lab/DeployMLAppViaAzureWebAppGitHubActions`. The directory already contained ten regular files. Repeated the tree and index checks, exported the app with `git archive`, ran `python train.py`, checked the workflow path and ran `python -m pytest -q -v`. Selected output follows.

```text
160000 commit e05c53b1eb53e80187f3b2651a79a7a170627caa  Session_10_Lab/DeployMLAppViaAzureWebAppGitHubActions
040000 tree e9fded9cc5980347f6b33c45b341f2dbe66dbace  Session_10_Lab/DeployMLAppViaAzureWebAppGitHubActions
Index: 10 regular files (100644)
accuracy: 0.745
precision: 0.677
recall: 0.519
f1: 0.587
Export includes .github/workflows/deploy-azure-webapp.yml
collected 3 items
test_app.py ...                                                          [100%]
============================== 3 passed in 3.79s ==============================
```

## Session 1 teaching materials — complete

Added the instructor guide, exercises, solutions and quiz under Session_1_Lab. Ran the original notebook and six extra solution cells in a temporary directory with a copy of the CSV. The Windows kernel printed ZMQ transport warnings. Selected output follows.

```text
ROC-AUC: 0.838
Reload verified
130 20 39 42
precision=0.677 recall=0.519
training means match True
full means match False
ValueError True
recovered 231
0.50 FP=20 FN=39 recall=0.519 cost=137
0.35 FP=31 FN=24 recall=0.704 cost=103
AUC=0.838
Session 1: 4 guides, 6 matched exercises and solutions, 10 questions and explanations, local links resolved
All six solution blocks match the executed cells.
```

## Session 2 teaching materials — complete

Added the Session 2 instructor guide, exercises, solutions and quiz. Trained in a scratch copy and ran all six Python blocks extracted from SOLUTIONS.md in order with Flask's test client. The 405 and 400 cases were intentional. Selected output follows.

```text
Session 2: 4 guides, 6 matched exercises and solutions, 10 questions and explanations, local links resolved
accuracy: 0.745
precision: 0.677
recall: 0.519
f1: 0.587
8 True
8 True
200 {'status': 'ok'}
405 True
200 {'predictions': ['Negative']}
400 data[0] must be an object.
400 data[0].Age must be a finite number.
200 ['Negative', 'Positive'] True
200 ['Positive', 'Negative'] True
400 {'error': 'data[1].Age must be a finite number.'}
200 [('A17', 'Negative'), ('B04', 'Negative'), ('C22', 'Positive')]
```

## Session 3 teaching materials — complete

Added the Session 3 instructor guide, exercises, solutions and quiz. Ran the six shell blocks from SOLUTIONS.md against local Docker with a warm build cache. The empty-object failure was deliberate. Both image IDs matched, B still answered after A was removed, and the two containers and exercise tag were removed. Selected output follows.

```text
Session 3: 4 guides, 6 matched exercises and solutions, 10 questions and explanations, local links resolved
/app learner
127.0.0.1:15081
{"status":"ok"}
learner
['app.py', 'diabetes.csv', 'model_diabetes_prediction.joblib', 'requirements.txt', 'train.py']
#11 [7/7] RUN python train.py
#11 CACHED
HTTP/1.1 400 BAD REQUEST
{"error":"Expected a JSON object with a non-empty 'data' array."}
{"predictions":["Negative"]}
docker inspect --format "{{.Image}}" s3-course-a s3-course-b
sha256:62f978730c87da3d24143530f6ee4f9497ee41de16f4b2b084009ec647836bfa
sha256:62f978730c87da3d24143530f6ee4f9497ee41de16f4b2b084009ec647836bfa
docker rm s3-course-a
s3-course-a
curl -fsS http://127.0.0.1:15082/health
{"status":"ok"}
docker rm s3-course-b
s3-course-b
Untagged: s3-course:lab
```

No reproducible lab bug surfaced in the Session 1–3 exercises. The Windows Jupyter warnings were environmental. The API exercises used Flask's in-process client and the Docker lab used local HTTP. The exercise commands were not separately run in every supported shell.

## Phase 9 — local capstone complete

Added [Capstone_Project](Capstone_Project/README.md), its [optional deployment workshop](Capstone_Project/DEPLOYMENT.md), [rubric](Capstone_Project/RUBRIC.md) and reference implementation. Adapted the session code inside the new directory. The core needs Python only. The sample workflow stays inactive in the course repository and its Azure gate defaults to false.

Two training runs used the same split. Each retrieved its own registered model and compared all 231 test predictions before export. Selected output from training, model replay, tests and workflow checks follows.

```text
No broken requirements found.
Train 537 | test 231
accuracy=0.749 precision=0.695 recall=0.506 f1=0.586
Verified models:/capstone_diabetes/1 | run cc02481a345e4462b871d88ea5a66af2
Train 537 | test 231
accuracy=0.745 precision=0.677 recall=0.519 f1=0.587
Verified models:/capstone_diabetes/2 | run 259598e3fbf6478c97821bfd875df20e
6 passed in 7.12s
Labeled replay: accuracy=0.745 recall=0.519
baseline: shift=0.002 SD positive_rate=0.268 OK
simulated: shift=1.278 SD positive_rate=0.567 REVIEW
All checks passed!
actionlint exit 0
7 Python files parsed
Deployment Service ['ci', 'deploy']
```

The local Flask process, Gunicorn container and temporary Minikube deployment returned the same metadata and sample label. The local invalid-body check intentionally produced HTTP 400. Selected HTTP and deployment output follows.

```text
400 {"error":"Expected a JSON object with a non-empty 'data' array."}
deployment "diabetes-capstone" successfully rolled out
pod/diabetes-capstone-c86968fc8-tw56v   1/1     Running   0          7s
/health 200 {'status': 'ok'}
/version 200 {'data_sha256': 'd765aa828a47e8d3ba2f4de925891be77803fd0e9568d7c213cdf10c8e83d0b2', 'model_uri': 'models:/capstone_diabetes/2', 'run_id': '259598e3fbf6478c97821bfd875df20e'}
/diabetesPrediction 200 {'predictions': ['Negative']}
* Removed all traces of the "capstone-review-1230" cluster.
```

The local database and release are ignored by Git. Removed the test container, image tag, archive and disposable cluster. MLflow emitted an integer schema advisory and Minikube warned about Docker's default context. The live checks above completed. Hosted GitHub Actions and Azure were not run.

## Next action

Review the capstone locally using the student milestones. Keep changes local pending approval for any publication, merge or cloud work.

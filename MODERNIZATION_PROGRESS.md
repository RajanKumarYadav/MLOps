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

## Next action

Prepare the Session 2 materials from the Flask app and verify the solutions in a scratch copy. Keep all commits local.

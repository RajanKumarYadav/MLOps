# Session 1 — A classification proof of concept

**Train, evaluate and reload a diabetes classifier in 35 minutes.**

## Learning objectives

- Inspect the target and input distributions.
- Prevent data leakage with a fitted pipeline.
- Interpret false negatives, recall and ROC-AUC.
- Verify a saved model against held-out rows.

## Flow

```text
diabetes.csv -> stratified split -> scaler + logistic regression
                 test rows --------> metrics -> save and reload
```

## Why this matters in MLOps

This notebook establishes the baseline for Session 2. Keeping preprocessing and prediction together prevents the API from learning a different scale.

## Prerequisites and files

Python 3.12 and basic familiarity with tables. Use only the supplied teaching data. This model is unsuitable for medical decisions. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| `poc-diabetes-prediction-classification/` | Working folder for this lab |
| `diabetes.csv` | Eight numeric features and binary Outcome |
| `Logistic Regression in Python.ipynb` | Guided experiment |
| `requirements.txt` | Notebook and model dependencies |
| `diabetes-prediction.png` | Reference illustration |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked. Use the activated course environment in each Python terminal.

1. Install the notebook environment and launch JupyterLab.

```sh
cd Session_1_Lab/poc-diabetes-prediction-classification
python -m pip install -r requirements.txt
python -m jupyter lab
```

2. Open **Logistic Regression in Python.ipynb**. Choose the Python 3 kernel. Press Shift+Enter through the exploration cells. Check that there are 768 rows and 9 columns. Which label is more frequent?

3. Step through the 70/30 split and training cells. Only training rows contribute to the scaler's means. The fixed seed lets a classmate repeat the same split.

4. Inspect the classification scores, confusion matrix and ROC curve. Run the last cell to save the entire pipeline beside the notebook.

## Verify it works

Choose **Kernel → Restart Kernel and Run All Cells**. Look for `ROC-AUC: 0.838` and `Reload verified`. In a second terminal in the notebook folder run

```sh
python -c "import joblib; print(joblib.load('model_diabetes_prediction.joblib').n_features_in_)"
```

Expect `8`.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| CSV missing | Start Jupyter in the folder containing the CSV. |
| Import fails | Stop Jupyter and relaunch it with the activated Python. |
| Different scores | Restart the kernel and run all cells in order using seed 42. |

## Cleanup

Use **File → Shut Down** or press Ctrl+C in the Jupyter terminal and confirm. The generated model is ignored.

## Self-check quiz and mini-challenge

<details>
<summary>1. Why stratify?</summary>

It keeps class proportions similar across the split.

</details>

<details>
<summary>2. Which cell learns the scaling parameters?</summary>

The pipeline's fit call on training rows.

</details>

<details>
<summary>3. Why use probabilities for ROC-AUC?</summary>

They let us rank cases across thresholds. Hard labels lose that ordering.

</details>

**Optional challenge** Change the classification threshold to 0.35 and compare recall and false positives.

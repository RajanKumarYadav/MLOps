# Session 1 | Instructor guide

**From eight features to a decision**

## Before class

- [ ] Follow the [Session 1 setup](README.md) in the course environment. Open the [notebook](poc-diabetes-prediction-classification/Logistic%20Regression%20in%20Python.ipynb) beside `diabetes.csv`.
- [ ] Confirm that the CSV opens and the kernel can import scikit-learn. Use a notebook copy for extra cells. The final cell writes a local model, so use a scratch folder if you need to keep an earlier model.
- [ ] Put the blank matrix below on the board. Keep the [solutions](SOLUTIONS.md) closed on the projector. These labels are for a teaching exercise only.

## Outcomes

Students should be able to isolate the target, explain why the scaler learns only from training rows, calculate precision and recall from counts, compare two thresholds and verify a reloaded pipeline.

## 80-minute plan

| Minutes | Teaching move | Check for learning |
| --- | --- | --- |
| 0–6 | Open with the majority-class puzzle | Ask for one metric that exposes the problem |
| 6–16 | Inspect the CSV and target | Students distinguish a zero from a null |
| 16–30 | Split and fit | Partners name the data used by each fitted step |
| 30–43 | Build the confusion matrix | Calculate recall by hand |
| 43–53 | Compare thresholds | Vote on which error gets cheaper |
| 53–61 | Reload and break the feature contract | Recover without retraining |
| 61–68 | Pair assignment and debrief | Collect one decision with supporting counts |
| 68–80 | [Quiz](QUIZ.md) | Collect answers before showing the key |

## Opening discussion

“Suppose I predict zero for every row. Could I get most of the answers right without looking at a single measurement?” Count the 500 zeros out of 768 rows. That is roughly 65% accuracy with zero positive cases found. Ask what the model would miss. Listen for “all 268 positives.”

Think of a spam filter. Sending a legitimate message to spam and missing a spam message both count as mistakes, but people may value them differently. A threshold changes which messages get flagged. Scaling is a different idea. It gives measurements with very different units a common reference, like comparing exam scores by how far each sits above its class average.

## Whiteboard

```text
CSV -> features X and label y -> 537 train -> fit scaler -> fit classifier
                               231 test  -> reuse both -> scores -> labels
                                           predicted
                                        0             1
                              true 0   ____          ____
                              true 1   ____          ____
```

Draw a fence around the 537 rows. Ask students to stop you if you try to learn a mean on the other side.

## Live demonstration

From the repository root with the course environment active, use PowerShell, CMD or a macOS/Linux shell.

```sh
cd Session_1_Lab/poc-diabetes-prediction-classification
python -c "import pandas, sklearn, joblib; print(sklearn.__version__)"
python -m jupyter lab "Logistic Regression in Python.ipynb"
```

1. Run through **Explore before fitting**. Point at `data.shape` and compare `isna()` with `data == 0`. Ask “Does zero missing insulin entries settle data quality?” Expect “No. There are 374 literal zeros, and we need the data dictionary to interpret them.”
2. In **Reserve a test set**, point at `drop(columns="Outcome")`, `stratify` and `random_state=42`. Ask “What would giving the model Outcome do?” Expect “It would see the answer.” Have students predict whether the two groups will have exactly equal class fractions. Show 0.348 versus 0.351.
3. In **Learn scaling**, trace `make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))`. Say “The scaler learns each training mean and spread. A new row uses those saved values.” Run through **Read the confusion matrix**. Fill the board with 130 and 20, then 39 and 42. Ask “Which denominator counts all actual positives?” Expect 39 + 42. Recall is 42/81, while precision is 42/62.
4. Run **Compare thresholds**. Ask “Why does the notebook take column 1?” Expect “The fitted classes here are 0 and 1, and we want the score for 1.” Type this in a scratch cell.

```python
from sklearn.metrics import confusion_matrix

print(model.classes_)
print(confusion_matrix(y_test, probabilities >= 0.35))
```

Read the new rows aloud as 119, 31 and 24, 57. AUC measures ranking across thresholds. Changing one cutoff leaves the original scores intact.

5. Run **Save and reload**. Ask “What does `Reload verified` prove?” Expect “Same labels on this test set.” It says nothing about future data quality.

## Intentional failure and recovery

Run these in **separate scratch cells**. Have the class read the last line of the first error before offering help.

```python
restored = joblib.load(path)
restored.predict(X_test.drop(columns="Age"))
```

The fitted feature names reveal a missing Age column. Ask “Should we fill it with any convenient value?” Expect “First recover the real input.” Use the unchanged frame.

```python
print(len(restored.predict(X_test)))
```

Expect 231. If the CSV is missing, inspect `Path.cwd()`. If `path` is undefined, run the save cell first.

## Student doubts and misconceptions

- **“Does max_iter force 1,000 steps?”** It sets an upper limit. The solver may converge earlier.
- **“Does scaling fix missing readings?”** It rescales the values provided. The notebook retains zeros.
- **“Is 0.838 the fraction of correct predictions?”** That is ROC-AUC. Accuracy at the default decision rule is about 0.745.
- **“Can we deploy the threshold that won here?”** This is a classroom comparison. Choose a threshold on validation data and reserve a final evaluation for unseen rows.

## Assignment and assessment

Use [exercises 1–3](EXERCISES.md) as checkpoints. Pair students for exercise 6, with one person counting errors and the other challenging the decision. Assign 4–5 for independent practice.

Award 10 points across the six submissions. Give 2 for the split and zero audit, 2 for correct metric denominators, 2 for evidence of training-only scaling, 2 for reload and recovery, and 2 for a cost-based decision with a validation caveat.

## Recap and transition

Ask each pair to finish “Our pipeline needs eight features because …” Then ask how a person without Jupyter could supply those features. [Session 2](../Session_2_Lab/README.md) turns the recipe into a script and puts a JSON interface around the saved model. Stop Jupyter with Ctrl+C and confirm.

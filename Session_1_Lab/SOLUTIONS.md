# Session 1 | Worked solutions

**From eight features to a decision**

Run every cell of [Logistic Regression in Python](poc-diabetes-prediction-classification/Logistic%20Regression%20in%20Python.ipynb) first. Paste the blocks into scratch cells in order. Only reload the joblib file you just trained.

## 1. Audit the input

Count by label so the order is explicit. Zero is a recorded value. Ask the dataset owner how missing measurements were encoded.

```python
print(data.shape)
print(data["Outcome"].value_counts().sort_index().to_dict())
print(int(data["Insulin"].isna().sum()), int((data["Insulin"] == 0).sum()))
```

**Expected result**

```text
(768, 9)
{0: 500, 1: 268}
0 374
```

**Common mistake**  Treating every zero in every column as missing would erase the negative class.

## 2. Prove the split

Compare row identities on the original index. The similar fractions reflect stratification. Neither check rules out every form of leakage.

```python
for x, y in [(X_train, y_train), (X_test, y_test)]:
    print(x.shape, int(y.sum()), round(float(y.mean()), 3))
assert "Outcome" not in X_train
assert X_train.index.intersection(X_test.index).empty
```

**Expected result**

```text
(537, 8) 187 0.348
(231, 8) 81 0.351
```

**Common mistake**  Resetting both indices before comparing them destroys the original row identities.

## 3. Reconstruct the scorecard

Flatten the matrix row by row. Precision divides by all predicted positives. Recall divides by all actual positives, including the missed positives.

```python
from sklearn.metrics import confusion_matrix

tn, fp, fn, tp = confusion_matrix(y_test, predictions, labels=[0, 1]).ravel()
print(int(tn), int(fp), int(fn), int(tp))
print(f"precision={tp / (tp + fp):.3f} recall={tp / (tp + fn):.3f}")
```

**Expected result**

```text
130 20 39 42
precision=0.677 recall=0.519
```

**Common mistake**  Swapping the axes exchanges the false positives and false negatives.

## 4. Audit the scaler

The scaler's means agree with training columns alone. Learning from the full table would let the evaluation rows influence preprocessing.

```python
import numpy as np

scaler = model.steps[0][1]
means = X_train.mean().to_numpy()
print("training means match", np.allclose(scaler.mean_, means))
print("full means match", np.allclose(scaler.mean_, data[X_train.columns].mean()))
print(f"training glucose mean={X_train['Glucose'].mean():.3f}")
```

**Expected result**

```text
training means match True
full means match False
training glucose mean=120.911
```

**Common mistake**  Calling fit again replaces the evidence you meant to inspect.

## 5. Rehearse a broken handoff

A freshly loaded estimator retains the expected feature names. A dropped column breaks that contract. Restoring the original input fixes it.

```python
restored = joblib.load(path)
print([name for name, step in restored.steps], restored.n_features_in_)
print("same labels", (restored.predict(X_test) == predictions).all())
try:
    restored.predict(X_test.drop(columns="Age"))
except ValueError as error:
    print(type(error).__name__, "Age" in str(error))
print("recovered", len(restored.predict(X_test)))
```

**Expected result**

```text
['standardscaler', 'logisticregression'] 8
same labels True
ValueError True
recovered 231
```

**Common mistake**  Dropping a column in place makes the recovery step harder.

## 6. Choose a review threshold

At 0.35 the team spends 34 fewer credits. It accepts 11 extra false alarms to avoid 15 misses. The original probability ranking is unchanged. Choose on validation data and confirm on an untouched test set before making a real release decision.

```python
from sklearn.metrics import confusion_matrix

for cutoff in (0.50, 0.35):
    labels = (probabilities >= cutoff).astype(int)
    tn, fp, fn, tp = confusion_matrix(y_test, labels, labels=[0, 1]).ravel()
    print(f"{cutoff:.2f} FP={fp} FN={fn} recall={tp / (tp + fn):.3f} cost={3 * fn + fp}")
print(f"AUC={roc_auc_score(y_test, probabilities):.3f}")
```

**Expected result**

```text
0.50 FP=20 FN=39 recall=0.519 cost=137
0.35 FP=31 FN=24 recall=0.704 cost=103
AUC=0.838
```

**Common mistake**  Passing the thresholded labels to roc_auc_score loses the original ranking.

# Session 1 | Exercises

**From eight features to a decision**

Run the [lab notebook](README.md) in order. Work in scratch cells in a copy beside `diabetes.csv`. Keep the original split and fitted model for all six tasks. Submit the outputs and a sentence interpreting each. Use only the classroom data.

## 1. Audit the input

**Beginner**

Count the rows, columns and both target classes. Contrast insulin nulls with insulin zeros.

**Acceptance criteria**  Report shape, two label counts and two insulin counts. Explain what you would check before replacing zeros.

<details>
<summary>Hint</summary>

Compare a missing-value mask with an equality test.

</details>

## 2. Prove the split

**Beginner**

Audit the training and test features for leakage. Compare class balance.

**Acceptance criteria**  Show shapes, positive counts and fractions to three decimals. Demonstrate disjoint indices and the absence of Outcome from features.

<details>
<summary>Hint</summary>

The mean of binary labels is the positive fraction.

</details>

## 3. Reconstruct the scorecard

**Beginner**

Read the confusion matrix and calculate precision and recall from its four counts.

**Acceptance criteria**  Label TN, FP, FN and TP, reproduce both scores and explain which type of error reduces recall.

<details>
<summary>Hint</summary>

Fix the order of labels and follow a single true-label row.

</details>

## 4. Audit the scaler

**Intermediate**

Check whose statistics the first pipeline step learned without fitting it again.

**Acceptance criteria**  Compare all eight means against both the training and full feature frames. Give the training glucose mean and explain why the distinction matters.

<details>
<summary>Hint</summary>

Inspect the fitted attributes on the first step. Allow for floating-point roundoff.

</details>

## 5. Rehearse a broken handoff

**Intermediate**

Reload the pipeline. Compare predictions, omit Age in a temporary frame and recover.

**Acceptance criteria**  Show two step names, input width and prediction parity. Identify the exception and prove all test rows score again.

<details>
<summary>Hint</summary>

Keep the original frame intact and inspect the error message.

</details>

## 6. Choose a review threshold

**Real-world challenge**

A teaching team can spend three review credits per missed positive and one per false alarm. Compare thresholds 0.50 and 0.35 on the same positive-class probabilities. Count a score equal to the threshold as positive.

**Acceptance criteria**  Report FP, FN, recall and total cost for each cutoff. Recommend one for this exercise, explain the effect on AUC and name the data needed before rollout.

<details>
<summary>Hint</summary>

Start with a two-row cost table. Do not refit between rows.

</details>

Compare your evidence with the [worked solutions](SOLUTIONS.md) after attempting all six tasks.

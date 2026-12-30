# Session 2 | Exercises

**Test the Flask prediction contract**

Start at the repository root in the [Session 2 environment](README.md). Run these commands in PowerShell, CMD or a macOS/Linux shell.

```sh
cd Session_2_Lab
python training/train.py
cd flask-ml-application
python
```

Use one Python interpreter throughout. Press Enter on a blank line after an indented block. Flask's test client runs without a separate server. Use `exit()` when done.

Keep the [sample request](testing/input_diabetes.json) unchanged. Submit status codes, relevant fields and a sentence explaining each result.

## 1. Check the handoff

**Beginner**

Locate the training artifact and compare the pipeline's feature names with FEATURES and the sample.

**Acceptance criteria**  Give the relative path, feature count, order agreement and sample key agreement.

<details>
<summary>Hint</summary>

Read target in train.py and the objects defined by app.py.

</details>

## 2. Find the right verb

**Beginner**

Call health and prediction with GET. Inspect the allowed methods on the second response.

**Acceptance criteria**  Record both status codes, the health body and whether the second route permits POST.

<details>
<summary>Hint</summary>

A route can exist even if it rejects the method.

</details>

## 3. Score the sample

**Beginner**

Send the sample without copying its values by hand.

**Acceptance criteria**  Show the status, output field and one label per input.

<details>
<summary>Hint</summary>

The client can serialize a Python object directly.

</details>

## 4. Design a validation table

**Intermediate**

Omit data, send a null row, use a quoted age, use a Boolean age and include Outcome in a row. Isolate each fault.

**Acceptance criteria**  Give each status and failing rule. Confirm the original sample still scores.

<details>
<summary>Hint</summary>

Make a fresh dictionary for each variant.

</details>

## 5. Test two kinds of order

**Intermediate**

Make a second example with Glucose 220. Reverse the sample's key order. Submit both row orders and compare to single calls.

**Acceptance criteria**  Preserve serialization order, give both label sequences and check each against single-row predictions.

<details>
<summary>Hint</summary>

Explicit JSON serialization can preserve deliberate key ordering.

</details>

## 6. Resolve a failed import ticket

**Real-world challenge**

The client submits A17 (sample), B04 (sample with Age as string 50) and C22 (sample with Glucose 220). The source owner confirms B04's age is the number 50. Keep IDs client-side.

**Acceptance criteria**  Capture the failing index and absence of partial predictions. Repair only B04 and map all three labels to IDs with a length check.

<details>
<summary>Hint</summary>

Indices start at zero. Strict pairing can detect missing outputs.

</details>

Compare your evidence with the [worked solutions](SOLUTIONS.md) after attempting all six tasks.

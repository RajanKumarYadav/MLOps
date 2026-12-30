# Session 8 — Choose an ML design pattern

**Review a prediction system and justify two design decisions in 25 minutes.**

## Learning objectives

- Match data representations to feature types.
- Trace a model version from training to serving.
- Separate application health from model drift.

## Flow

```text
features -> versioned training set -> run -> registered model -> API
    ^                                                           |
    +------- review and retrain <- drift and quality signals ----+
```

## Why this matters in MLOps

Session 7 captured application failures. Before publishing to Azure in Sessions 9 and 10, decide how to detect a model that still responds but has become less useful.

## Prerequisites and files

Sessions 1–7 or their diagrams, Python 3.12 and a document viewer. See the [course setup](../README.md#setup).

| File or folder | Purpose |
| ---|--- |
| [ML-Patterns-Summary.pdf](ML-Patterns-Summary.pdf) | Read-only study copy |
| [ML-Patterns-Summary.docx](ML-Patterns-Summary.docx) | Companion reading on data representations |

## Step-by-step implementation

Start in the repository root. Commands work in PowerShell, CMD and macOS/Linux shells unless marked.

1. Open either reading. Compare a hashed feature (a fixed set of buckets), an embedding (learned coordinates), a feature cross (interaction between inputs) and multimodal inputs (such as text plus images). Which extra complexity would eight numeric columns justify?

2. Trace these decisions through the course. Some patterns are extensions to the small labs.

| Pattern | Where to look | Decision to make |
| --- | --- | --- |
| Feature reuse | [1](../Session_1_Lab/) and [2](../Session_2_Lab/) share preprocessing through a pipeline | A feature store can share definitions and historical values across many models. Would one pipeline suffice here? |
| Data and model versioning | [4](../Session_4_Lab/) tracks runs and [5](../Session_5_Lab/) registers versions | Record a dataset hash alongside the run ID to identify the training snapshot. |
| Online or batch serving | [2](../Session_2_Lab/), [3](../Session_3_Lab/), [6](../Session_6_Lab/) and [9](../Session_9_Lab/) serve online | Would a nightly batch meet the latency requirement? |
| Monitoring and drift | [6](../Session_6_Lab/) probes health and [7](../Session_7_Lab/) logs a baseline | Compare input distributions now and recall once new labels arrive. |
| Retraining and CI/CD | [9](../Session_9_Lab/) deploys manually and [10](../Session_10_Lab/) automates releases | A code change triggers training here. A drift alert could trigger review before retraining. |

3. In your notes, connect one training data snapshot, a run ID, a model version and an image tag. Choose a quality signal that would make you investigate a rollout.

## Verify it works

Check the two handouts from the repository root.

```sh
python -c "from pathlib import Path; print(all((Path('Session_8_Lab') / ('ML-Patterns-Summary.'+ext)).stat().st_size > 0 for ext in ('pdf','docx')))"
```

Expect `True`. Test your design against this scenario — health is green but recall drops. A useful answer identifies a comparison window, a source of new labels and a previous model version to evaluate.

## Common errors and quick fixes

| Symptom | Fix |
| ---|--- |
| Viewer cannot open one format | Use the other supplied format. |
| No live drift dashboard | Treat monitoring as a design exercise. Session 7 provides a baseline only. |

## Cleanup

Close the viewer. This exercise starts no services and creates no cloud resources.

## Self-check quiz and mini-challenge

<details>
<summary>1. Can a healthy API have poor recall?</summary>

Yes. Health measures availability. Recall requires labels.

</details>

<details>
<summary>2. Does a model version identify its dataset automatically?</summary>

Only if you recorded that relationship, for example with a dataset digest on the run.

</details>

<details>
<summary>3. Should every drift alert trigger a release?</summary>

Investigate data quality and compare candidate performance before promotion.

</details>

**Optional challenge** Sketch a rollback plan for a feature definition change that affects both training and serving.

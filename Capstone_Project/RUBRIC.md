# Assessment | 100 points, fully local

Submit a short release note, the extra test from milestone 3 and the output that supports your claims. Include the exact commands you ran. Omit secrets, raw input records, databases, archives and model binaries. No cloud account, container engine or hosted workflow is required for full marks.

| Criterion | Points | Evidence for credit |
| --- | ---: | --- |
| Data preparation | 15 | 5 for shape, feature names and target counts. 5 for interpreting literal zeros. 5 for showing a stratified split with disjoint indices. |
| Training and evaluation | 20 | 5 for explaining training-only scaling. 10 for a two-run table with alpha and all four metrics. 5 for a defensible precision versus recall interpretation. |
| Tracking and registration | 15 | 5 for both run IDs and model URIs. 5 for matching the release's CSV digest. 5 for explaining why verifying the registry round trip matters. |
| API and tests | 20 | 5 for health, 5 for release identity and prediction evidence, 5 for original test output, 5 for a mixed-validity batch test with status, index and no partial scores. |
| Monitoring and response | 20 | 5 for the replay metrics, 5 for both shift and positive-rate comparisons, 5 for explaining the threshold and its limits, 5 for an investigation plan before retraining. |
| Reproducibility and delivery | 10 | 5 for a runnable command sequence with environment and cleanup details. 5 for tracing the tested artifact to a delivery target and identifying the CI and optional CD gates. A diagram or written walkthrough earns the same credit as a live deployment. |

Score each item independently. Award half the item points for a correct approach with incomplete evidence. Award zero for a missing item or a result contradicted by the supplied output. Version numbers, run IDs and digests vary across machines. Assess consistency within the student's run.

## Release note template

Copy these headings into your submission.

1. **Problem and scope** — State what the model predicts, the intended classroom use and one limitation.
2. **Data contract** — List the feature names, class counts, zero-value finding, split sizes and a check against leakage.
3. **Experiments** — Complete the comparison table and explain the trade-off.

| alpha | Run ID | Registered URI | Accuracy | Precision | Recall | F1 |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| 10 | | | | | | |
| 1 | | | | | | |

4. **Release evidence** — Show the registry verification line, API metadata, dataset digest, sample result and test output. Explain how to detect an older server.
5. **Monitoring** — Compare baseline and shifted batches. What could cause the change? What evidence would justify intervention?
6. **Delivery and recovery** — Give reproduction commands, outline how the release travels into an image, name a condition that blocks deployment and describe which verified version you would restore if the new release failed.
7. **Verification limits** — Identify anything you did not run. Clearly distinguish observed output from an expected result.

# Session 1 | Quiz

**From eight features to a decision**

Allow 12 minutes. Choose one option per multiple-choice question. For questions 6–8, explain your reasoning in one or two sentences. For 9–10, talk through the evidence and the action you would take.

## Multiple choice

**1. Which column supplies y?**

- A. Age
- B. Outcome
- C. Glucose
- D. BMI

**2. What preserves approximate class balance?**

- A. random_state
- B. StandardScaler
- C. max_iter
- D. stratify

**3. Which data should set the scaler's means?**

- A. Training features
- B. Test features
- C. All features
- D. Labels

**4. With 42 TP and 39 FN, which expression gives recall?**

- A. 42/62
- B. 39/81
- C. 42/81
- D. 42/231

**5. Which input does this notebook use to draw the ROC curve?**

- A. Class names
- B. Positive-class probabilities
- C. Training labels alone
- D. Feature averages

## Conceptual questions

**6. Why can an always-zero rule look deceptively good?**

**7. What does a zero insulin null count leave unresolved?**

**8. Why persist the complete pipeline?**

## Interview scenarios

**9. A colleague reports higher recall after lowering the cutoff. What would you request before accepting the change?**

**10. The reloaded model matches all 231 predictions, but a new export fails after losing Age. What would you investigate?**

---

## Answer key and explanations

**1.** B. Outcome is the binary answer and is removed from the predictor frame.

**2.** D. Stratification samples each class proportionally. The seed makes the choice repeatable.

**3.** A. Fitting the scaler on training rows keeps test statistics out of training.

**4.** C. The denominator counts all 81 actual positives.

**5.** B. Continuous scores let the curve compare decisions at different cutoffs.

**6.** It gets 500 of 768 rows right because negatives dominate, yet detects none of the positives.

**7.** It says nothing about the meaning of 374 literal zeros. Verify the data source before imputing.

**8.** It preserves fitted scaling and the classifier. Recomputing scaling for each incoming batch changes the inputs.

**9.** Ask for both confusion matrices on identical validation rows and a cost or capacity constraint. More recall can mean extra false alarms. Confirm the decision on held-out data.

**10.** Compare the incoming schema with feature_names_in_, trace the export and restore the expected field and order. The parity check covered only correctly shaped historical inputs.

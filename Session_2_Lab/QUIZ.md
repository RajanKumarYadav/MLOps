# Session 2 | Quiz

**Test the Flask prediction contract**

Allow 12 minutes. Choose one option per multiple-choice question. For questions 6–8, explain your reasoning in one or two sentences. For 9–10, talk through the evidence and the action you would take.

## Multiple choice

**1. When does this module load its model?**

- A. Every GET
- B. At import
- C. During validation
- D. After a POST

**2. What does an empty data array produce?**

- A. 200
- B. 404
- C. 405
- D. 400

**3. Which JSON value satisfies the Age type rule?**

- A. 50
- B. `"50"`
- C. true
- D. null

**4. Where is feature order restored?**

- A. Set comparison
- B. JSON parser
- C. DataFrame columns argument
- D. Error handler

**5. Which request scores rows?**

- A. GET /health
- B. POST /diabetesPrediction
- C. GET /diabetesPrediction
- D. POST /predict

## Conceptual questions

**6. Why does training use __file__?**

**7. What does health tell you about a new payload?**

**8. Why return an array for one row?**

## Interview scenarios

**9. A new artifact exists but the server gives the old answer. What do you check?**

**10. Ten records produce a data[6].Age error. How do you avoid losing records?**

---

## Answer key and explanations

**1.** B. Python executes the module-level joblib.load when importing app.

**2.** D. The validator requires at least one row.

**3.** A. Only the integer is an accepted finite number here.

**4.** C. FEATURES supplies the training column order.

**5.** B. This path and method reach the scoring function.

**6.** The script finds its CSV and sibling app directory even if the working directory changes.

**7.** It shows Flask can respond. The health route never validates that payload or calls the model.

**8.** One schema handles any batch size and lets the client pair outputs by position.

**9.** Compare the training target with the app load path. Restart to load the new object and compare direct inference. An unchanged label alone cannot identify a model version.

**10.** Check the seventh row with its source. Correct the value and retry the full batch because validation returned no partial results. Verify the output count against the IDs.

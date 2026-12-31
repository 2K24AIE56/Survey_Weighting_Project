# Survey Weighting by Raking — Data Science Internship Task 3

## Project Overview
This project cleans survey responses, compares the sample with customer register population margins, and applies raking (iterative proportional fitting) to calculate survey weights.

## Dataset
- Original survey records: 1,173
- Final cleaned respondents: 1,105
- Population register: 18,640
- Weighting dimensions:
  - Block
  - Gender
  - Age band
  - Appliance band

## Data Cleaning
The cleaning process included:
- Removing partial interviews.
- Removing duplicate accounts while retaining the latest complete interview.
- Standardizing block and gender categories.
- Excluding 8 corrupted INT-06 records.
- Removing 5 records with invalid weighting categories.
- Creating age and appliance groups.

See `cleaning_log.md` for details.

## Weighting Method
Raking was used to align the cleaned sample with the customer register margins.

- Converged after 3 iterations.
- Maximum relative difference: approximately 0.074%.
- Total weight: 18,640.
- Minimum weight: 3.67.
- Maximum weight: 136.07.
- Weight ratio: 37.1.
- Kish design effect: 1.69.
- Effective sample size: approximately 652.

The original weights were retained; no arbitrary trimming was applied.

## Validation
Run the checker using:

```powershell
python check_weights.py weights.csv customer_register_margins.csv survey_responses.csv
```

Expected final status:

`RESULT: PASS`

## Main Outputs
- `clean_survey.csv` — cleaned survey dataset.
- `cleaning_log.md` — cleaning documentation.
- `weights.csv` — final respondent weights.
- `weight_diagnostics.txt` — weight diagnostics.
- `checker_output.txt` — validation output.
- `results_table.csv` — weighted and unweighted survey results.
- `sample_vs_register.png` — sample and population comparison.
- `weighted_unweighted_comparison.png` — survey result comparison.
- `methods_note.md` — methodology and findings.

## Limitations
Raking adjusts for known population margins but cannot remove all nonresponse bias, measurement errors, or differences not represented in the weighting variables. Confidence intervals based on effective sample size are approximate.

## Conclusion
The survey was cleaned and weighted using raking. The final weights successfully matched the customer register margins within the checker tolerance.

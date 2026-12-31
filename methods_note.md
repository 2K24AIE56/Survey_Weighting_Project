# Methods Note: Survey Weighting by Raking

## 1. Data Cleaning

The original survey contained 1,173 records. Partial interviews were removed, reducing the dataset to 1,126 records. Duplicate accounts were handled by retaining the latest complete interview, resulting in 1,118 records.

Eight corrupted records from interviewer INT-06 on 9 and 10 October 2026 were excluded because appliance information had been recorded incorrectly. Five additional records with missing or invalid weighting categories were removed.

The final cleaned dataset contained **1,105 respondents**.

Block and gender categories were standardized. Age groups were created as 18–29, 30–44, 45–59 and 60+. Appliance groups were created as 1–2, 3–5 and 6+.

## 2. Weighting Method

Raking (iterative proportional fitting) was used to align the survey sample with customer-register population margins for:

- Block
- Gender
- Age band
- Appliance band

The procedure started with weights equal to 1. Each iteration adjusted weights to match the population totals for each category.

The algorithm converged after 3 iterations, with a maximum relative difference of approximately 0.074%, below the 0.1% convergence target.

The final sum of weights was **18,640**, matching the register population.

The independent weighting checker returned:

**RESULT: PASS**

All margins were within the required 0.5% tolerance.

## 3. Weight Diagnostics

The minimum weight was 3.67 and the maximum was 136.07. The maximum-to-minimum ratio was 37.1, indicating substantial variation in weights.

The Kish design effect was approximately 1.69, and the effective sample size was approximately 652, compared with 1,105 cleaned respondents.

The high weight ratio was retained for the initial analysis rather than applying arbitrary trimming. Trimming would require a documented threshold and re-raking, followed by a sensitivity comparison. Results should therefore be interpreted with the observed weight variability in mind.

## 4. Weighted and Unweighted Findings

Weighting changed several survey estimates.

Cash payment preference increased from 37.16% unweighted to 44.92% weighted. Weekly UPI preference decreased from 40.95% to 34.84%.

Interest in appliance loans increased from 48.78% to 50.71%.

Among smartphone owners, UPI use was 62.20% unweighted and 60.06% weighted.

The average evening electricity supply rating was 3.32 unweighted and 3.23 weighted. Average reported outage days increased from 1.38 unweighted to 1.70 weighted.

Among women, cash preference increased from 46.95% unweighted to 52.00% weighted.

## 5. Limitations

Raking adjusts the sample to known population margins but cannot correct every source of survey bias.

It cannot automatically correct nonresponse bias within weighting categories, inaccurate answers, interviewer effects, measurement errors or unobserved differences between respondents and nonrespondents.

The confidence intervals calculated using effective sample size are approximate and do not fully account for the variance structure of raking.

## 6. Conclusion

The survey was successfully cleaned and weighted to match the customer-register population across four dimensions. The weighting checker passed all margin checks. Weighting increased the estimated preference for cash payments and average outage days, while reducing the estimated preference for weekly UPI payments.

The weighted findings provide a better-aligned summary of the registered customer population, subject to the limitations of the survey and weighting procedure.
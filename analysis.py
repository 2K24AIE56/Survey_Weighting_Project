
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

# =========================================================
# 1. LOAD DATA
# =========================================================

survey = pd.read_csv("survey_responses.csv")
margins = pd.read_csv("customer_register_margins.csv")

log = []
log.append(f"Original survey rows: {len(survey)}")

# =========================================================
# 2. REMOVE INCOMPLETE INTERVIEWS
# =========================================================

survey = survey[
    survey["status"].astype(str).str.strip().str.lower()
    == "complete"
].copy()

log.append(f"After removing partial interviews: {len(survey)}")

# =========================================================
# 3. REMOVE DUPLICATE ACCOUNTS
# =========================================================

survey["call_date"] = pd.to_datetime(
    survey["call_date"], errors="coerce"
)

survey = survey.sort_values("call_date")

survey = survey.drop_duplicates(
    subset="account_no",
    keep="last"
).copy()

log.append(f"After removing duplicate accounts: {len(survey)}")

# =========================================================
# 4. STANDARDIZE CATEGORIES
# =========================================================

block_mapping = {
    "beejakhar": "Bijakhar",
    "bijakhar": "Bijakhar",
    "kosam dih": "Kosamdih",
    "kosamdih": "Kosamdih",
    "tendupaani": "Tendupani",
    "tendupani": "Tendupani",
    "harrabahar": "Harrabahar",
    "khairwaani": "Khairwani",
    "khairwani": "Khairwani"
}

gender_mapping = {
    "m": "Male",
    "male": "Male",
    "man": "Male",
    "f": "Female",
    "female": "Female",
    "woman": "Female"
}

survey["block"] = (
    survey["block"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map(block_mapping)
)

survey["gender"] = (
    survey["gender"]
    .astype("string")
    .str.strip()
    .str.lower()
    .map(gender_mapping)
)

# =========================================================
# 5. CONVERT NUMERIC DATA
# =========================================================

survey["age_years"] = pd.to_numeric(
    survey["age_years"], errors="coerce"
)

survey["appliances"] = pd.to_numeric(
    survey["appliances"], errors="coerce"
)

# =========================================================
# 6. REMOVE CORRUPTED INT-06 RECORDS
# =========================================================

bad_dates = survey["call_date"].dt.strftime(
    "%Y-%m-%d"
).isin(["2026-10-09", "2026-10-10"])

bad_interviewer = (
    survey["interviewer_id"]
    .astype(str)
    .str.strip()
    .str.upper()
    == "INT-06"
)

corrupted = bad_dates & bad_interviewer

log.append(
    f"Corrupted INT-06 rows removed: {corrupted.sum()}"
)

survey = survey[~corrupted].copy()

# =========================================================
# 7. CREATE AGE BANDS
# =========================================================

survey["age_band"] = pd.cut(
    survey["age_years"],
    bins=[17, 29, 44, 59, float("inf")],
    labels=["18-29", "30-44", "45-59", "60+"]
)

# =========================================================
# 8. CREATE APPLIANCE BANDS
# =========================================================

survey["appliance_band"] = pd.cut(
    survey["appliances"],
    bins=[0, 2, 5, float("inf")],
    labels=["1-2", "3-5", "6+"]
)

# =========================================================
# 9. REMOVE INVALID WEIGHTING CATEGORIES
# =========================================================

before = len(survey)

survey = survey.dropna(
    subset=[
        "block",
        "gender",
        "age_band",
        "appliance_band"
    ]
).copy()

log.append(
    "Rows removed for missing/invalid weighting categories: "
    f"{before - len(survey)}"
)

log.append(f"Final cleaned respondents: {len(survey)}")

# =========================================================
# 10. SAVE CLEANED DATA AND LOG
# =========================================================

survey.to_csv("clean_survey.csv", index=False)

with open("cleaning_log.md", "w", encoding="utf-8") as file:
    file.write("# Cleaning Log\n\n")
    for item in log:
        file.write(f"- {item}\n")

print("\nDATA CLEANING COMPLETE")

for item in log:
    print(item)

print("\nFinal data shape:", survey.shape)

# =========================================================
# 11. PREPARE REGISTER MARGINS
# =========================================================

margins["dimension"] = (
    margins["dimension"]
    .astype(str)
    .str.strip()
    .str.lower()
)

margins["category"] = (
    margins["category"]
    .astype(str)
    .str.strip()
)

margins["accounts"] = pd.to_numeric(
    margins["accounts"], errors="coerce"
)

margins = margins.dropna(
    subset=["accounts"]
).copy()

block_mask = margins["dimension"] == "block"

margins.loc[block_mask, "category"] = (
    margins.loc[block_mask, "category"]
    .str.lower()
    .map(block_mapping)
)

gender_mask = margins["dimension"] == "gender"

margins.loc[gender_mask, "category"] = (
    margins.loc[gender_mask, "category"]
    .str.lower()
    .map(gender_mapping)
)

dimensions = [
    "block",
    "gender",
    "age_band",
    "appliance_band"
]

# =========================================================
# 12. VALIDATE REGISTER CATEGORIES
# =========================================================

targets = {}

for dimension in dimensions:

    register = margins[
        margins["dimension"] == dimension
    ].copy()

    if register["category"].isna().any():
        raise ValueError(
            f"Unrecognized register category in {dimension}"
        )

    if register["category"].duplicated().any():
        raise ValueError(
            f"Duplicate categories in {dimension}"
        )

    targets[dimension] = dict(
        zip(register["category"], register["accounts"])
    )

    sample_categories = set(
        survey[dimension].astype(str)
    )

    missing = set(targets[dimension]) - sample_categories

    if missing:
        raise ValueError(
            f"Missing categories in {dimension}: {missing}"
        )

    print(f"{dimension}: register categories validated")

# =========================================================
# 13. SAMPLE VS REGISTER CHART
# =========================================================

fig, axes = plt.subplots(2, 2, figsize=(16, 11))

for ax, dimension in zip(axes.flatten(), dimensions):

    register = margins[
        margins["dimension"] == dimension
    ].copy()

    register["register_share"] = (
        register["accounts"]
        / register["accounts"].sum()
        * 100
    )

    sample = (
        survey[dimension]
        .astype(str)
        .value_counts(normalize=True)
        * 100
    )

    categories = register["category"].tolist()

    sample_values = [
        sample.get(category, 0)
        for category in categories
    ]

    x = np.arange(len(categories))
    width = 0.35

    ax.bar(
        x - width / 2,
        sample_values,
        width,
        label="Survey"
    )

    ax.bar(
        x + width / 2,
        register["register_share"],
        width,
        label="Register"
    )

    ax.set_title(dimension.title())
    ax.set_xticks(x)
    ax.set_xticklabels(categories, rotation=30, ha="right")
    ax.set_ylabel("Percentage")
    ax.legend()

plt.tight_layout()
plt.savefig("sample_vs_register.png", dpi=300)
plt.close()

# =========================================================
# 14. RAKING
# =========================================================

print("\nSTARTING RAKE PROCESS")

survey["weight"] = 1.0

tolerance = 0.001
max_iterations = 10000

converged = False

for iteration in range(max_iterations):

    for dimension in dimensions:

        for category, target in targets[dimension].items():

            mask = (
                survey[dimension].astype(str) == category
            )

            current = survey.loc[mask, "weight"].sum()

            if current <= 0:
                raise ValueError(
                    f"Zero weight for {dimension}: {category}"
                )

            survey.loc[mask, "weight"] *= target / current

    max_difference = 0.0

    for dimension in dimensions:

        for category, target in targets[dimension].items():

            mask = (
                survey[dimension].astype(str) == category
            )

            current = survey.loc[mask, "weight"].sum()

            difference = abs(current - target) / target

            max_difference = max(
                max_difference, difference
            )

    if max_difference < tolerance:
        converged = True
        break

print("\nRAKING RESULTS")
print("Iterations:", iteration + 1)
print("Maximum difference:", max_difference)
print("Converged:", converged)

if not converged:
    raise RuntimeError("Raking did not converge")

# =========================================================
# 15. SAVE WEIGHTS
# =========================================================

weights_output = survey[
    [
        "resp_id",
        "block",
        "gender",
        "age_band",
        "appliance_band",
        "weight"
    ]
].copy()

weights_output["age_band"] = (
    weights_output["age_band"].astype(str)
)

weights_output["appliance_band"] = (
    weights_output["appliance_band"].astype(str)
)

weights_output.to_csv("weights.csv", index=False)

# =========================================================
# 16. WEIGHT DIAGNOSTICS
# =========================================================

minimum_weight = weights_output["weight"].min()
maximum_weight = weights_output["weight"].max()

weight_ratio = maximum_weight / minimum_weight

total_weight = weights_output["weight"].sum()

effective_n = (
    total_weight ** 2
    / (weights_output["weight"] ** 2).sum()
)

design_effect = len(weights_output) / effective_n

print("\nWEIGHT SUMMARY")
print(weights_output["weight"].describe())

print("Minimum weight:", minimum_weight)
print("Maximum weight:", maximum_weight)
print("Weight ratio:", weight_ratio)
print("Total weight:", total_weight)
print("Design effect:", design_effect)
print("Effective sample size:", effective_n)

columns = [
    "resp_id",
    "block",
    "gender",
    "age_band",
    "appliance_band",
    "weight"
]

print("\nLOWEST 10 WEIGHTS")
print(
    survey[columns]
    .nsmallest(10, "weight")
    .to_string(index=False)
)

print("\nHIGHEST 10 WEIGHTS")
print(
    survey[columns]
    .nlargest(10, "weight")
    .to_string(index=False)
)

with open(
    "weight_diagnostics.txt",
    "w",
    encoding="utf-8"
) as file:

    file.write("WEIGHT DIAGNOSTICS\n\n")
    file.write(f"Iterations: {iteration + 1}\n")
    file.write(f"Converged: {converged}\n")
    file.write(f"Minimum weight: {minimum_weight}\n")
    file.write(f"Maximum weight: {maximum_weight}\n")
    file.write(f"Weight ratio: {weight_ratio}\n")
    file.write(f"Design effect: {design_effect}\n")
    file.write(f"Effective sample size: {effective_n}\n")
    file.write(f"Total weight: {total_weight}\n")

    file.write("\nWeight summary\n")
    file.write(weights_output["weight"].describe().to_string())

    file.write("\n\nLowest 10 weights\n")
    file.write(
        survey[columns]
        .nsmallest(10, "weight")
        .to_string(index=False)
    )

    file.write("\n\nHighest 10 weights\n")
    file.write(
        survey[columns]
        .nlargest(10, "weight")
        .to_string(index=False)
    )

# =========================================================
# 17. PREPARE SURVEY ANSWERS
# =========================================================

def normalize_yes_no(series):

    return (
        series.astype("string")
        .str.strip()
        .str.upper()
        .replace({
            "YES": "Y",
            "NO": "N",
            "1": "Y",
            "0": "N"
        })
    )


survey["q1_payment_pref"] = pd.to_numeric(
    survey["q1_payment_pref"], errors="coerce"
)

survey["q2_evening_supply_rating"] = pd.to_numeric(
    survey["q2_evening_supply_rating"],
    errors="coerce"
)

survey["q3_outage_days"] = pd.to_numeric(
    survey["q3_outage_days"], errors="coerce"
)

survey["q4_appliance_loan_interest"] = normalize_yes_no(
    survey["q4_appliance_loan_interest"]
)

survey["q5_uses_upi"] = normalize_yes_no(
    survey["q5_uses_upi"]
)

survey["has_smartphone"] = normalize_yes_no(
    survey["has_smartphone"]
)

# =========================================================
# 18. RESULTS FUNCTIONS
# =========================================================

results = []

def add_percentage_results(
    data,
    column,
    question,
    valid_categories,
    subset_name="All respondents"
):

    valid = data[
        data[column].astype("string").isin(
            [str(x) for x in valid_categories]
        )
    ].copy()

    if valid.empty:
        print("No valid responses:", question)
        return

    weights = valid["weight"].astype(float)

    effective_sample = (
        weights.sum() ** 2
        / (weights ** 2).sum()
    )

    for category in valid_categories:

        selected = (
            valid[column].astype("string")
            == str(category)
        )

        group = valid.loc[selected]

        unweighted_pct = (
            selected.sum() / len(valid) * 100
        )

        weighted_pct = (
            group["weight"].sum()
            / weights.sum() * 100
        )

        margin = (
            1.96
            * np.sqrt(
                (weighted_pct / 100)
                * (1 - weighted_pct / 100)
                / effective_sample
            )
            * 100
        )

        results.append({
            "question": question,
            "response": str(category),
            "subset": subset_name,
            "base_n": len(valid),
            "weighted_base": weights.sum(),
            "effective_n": effective_sample,
            "unweighted_pct": unweighted_pct,
            "weighted_pct": weighted_pct,
            "ci_low": max(0, weighted_pct - margin),
            "ci_high": min(100, weighted_pct + margin)
        })


def add_mean_result(
    data,
    column,
    question,
    subset_name="All respondents"
):

    valid = data.dropna(subset=[column]).copy()

    if len(valid) < 2:
        return

    values = valid[column].astype(float)
    weights = valid["weight"].astype(float)

    effective_sample = (
        weights.sum() ** 2
        / (weights ** 2).sum()
    )

    unweighted_mean = values.mean()

    weighted_mean = np.average(
        values, weights=weights
    )

    weighted_variance = np.average(
        (values - weighted_mean) ** 2,
        weights=weights
    )

    weighted_sd = np.sqrt(weighted_variance)

    weighted_margin = (
        1.96 * weighted_sd / np.sqrt(effective_sample)
    )

    unweighted_sd = values.std(ddof=1)

    unweighted_margin = (
        1.96 * unweighted_sd / np.sqrt(len(valid))
    )

    results.append({
        "question": question,
        "response": "Mean",
        "subset": subset_name,
        "base_n": len(valid),
        "weighted_base": weights.sum(),
        "effective_n": effective_sample,
        "unweighted_mean": unweighted_mean,
        "weighted_mean": weighted_mean,
        "unweighted_mean_ci_low": (
            unweighted_mean - unweighted_margin
        ),
        "unweighted_mean_ci_high": (
            unweighted_mean + unweighted_margin
        ),
        "weighted_mean_ci_low": (
            weighted_mean - weighted_margin
        ),
        "weighted_mean_ci_high": (
            weighted_mean + weighted_margin
        )
    })

# =========================================================
# 19. Q1 PAYMENT PREFERENCE
# =========================================================

payment_labels = {
    1: "Cash",
    2: "Bank transfer",
    3: "UPI weekly"
}

survey["q1_label"] = (
    survey["q1_payment_pref"].map(payment_labels)
)

add_percentage_results(
    survey,
    "q1_label",
    "Q1 Payment preference",
    list(payment_labels.values())
)

women = survey[
    survey["gender"] == "Female"
].copy()

add_percentage_results(
    women,
    "q1_label",
    "Q1 Payment preference",
    list(payment_labels.values()),
    "Women only"
)

# =========================================================
# 20. Q2 EVENING SUPPLY RATING
# =========================================================

survey.loc[
    ~survey["q2_evening_supply_rating"].between(1, 5),
    "q2_evening_supply_rating"
] = np.nan

add_mean_result(
    survey,
    "q2_evening_supply_rating",
    "Q2 Average evening supply rating"
)

survey["q2_label"] = (
    survey["q2_evening_supply_rating"].astype("Int64")
)

add_percentage_results(
    survey,
    "q2_label",
    "Q2 Rating distribution",
    [1, 2, 3, 4, 5]
)

# =========================================================
# 21. Q3 OUTAGE DAYS
# =========================================================

survey.loc[
    ~survey["q3_outage_days"].between(0, 30),
    "q3_outage_days"
] = np.nan

add_mean_result(
    survey,
    "q3_outage_days",
    "Q3 Average outage days"
)

# =========================================================
# 22. Q4 APPLIANCE LOAN INTEREST
# =========================================================

add_percentage_results(
    survey,
    "q4_appliance_loan_interest",
    "Q4 Appliance loan interest",
    ["Y", "N"]
)

# =========================================================
# 23. Q5 UPI USE
# =========================================================

smartphone_owners = survey[
    survey["has_smartphone"] == "Y"
].copy()

add_percentage_results(
    smartphone_owners,
    "q5_uses_upi",
    "Q5 UPI use",
    ["Y", "N"],
    "Smartphone owners only"
)

# =========================================================
# 24. SAVE RESULTS TABLE
# =========================================================

results_df = pd.DataFrame(results)

results_df.to_csv(
    "results_table.csv",
    index=False
)

print("\nSURVEY RESULTS")
print(results_df.to_string(index=False))

# =========================================================
# 25. WEIGHTED VS UNWEIGHTED CHART
# =========================================================

percentage_results = results_df.dropna(
    subset=["unweighted_pct", "weighted_pct"]
).copy()

if not percentage_results.empty:

    percentage_results["chart_label"] = (
        percentage_results["question"]
        + "\n"
        + percentage_results["response"]
        + "\n"
        + percentage_results["subset"]
    )

    x = np.arange(len(percentage_results))
    width = 0.35

    fig, ax = plt.subplots(figsize=(16, 9))

    ax.bar(
        x - width / 2,
        percentage_results["unweighted_pct"],
        width,
        label="Unweighted"
    )

    ax.bar(
        x + width / 2,
        percentage_results["weighted_pct"],
        width,
        label="Weighted"
    )

    ax.set_ylabel("Percentage")
    ax.set_title("Unweighted vs Weighted Survey Results")

    ax.set_xticks(x)
    ax.set_xticklabels(
        percentage_results["chart_label"],
        rotation=65,
        ha="right"
    )

    ax.legend()
    plt.tight_layout()

    plt.savefig(
        "weighted_unweighted_comparison.png",
        dpi=300
    )

    plt.close()

# =========================================================
# 26. FINAL FILES
# =========================================================

print("\nFILES CREATED")

files = [
    "clean_survey.csv",
    "cleaning_log.md",
    "sample_vs_register.png",
    "weights.csv",
    "weight_diagnostics.txt",
    "results_table.csv",
    "weighted_unweighted_comparison.png"
]

for filename in files:
    print(filename)

print("\nANALYSIS COMPLETED SUCCESSFULLY")

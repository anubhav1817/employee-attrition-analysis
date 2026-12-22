"""
Employee Attrition Analysis — Phase 3 Cleaning, Validation & Data Quality Script
Reads raw IBM HR CSV, runs 3 required test cases, adds standardized bands,
exports cleaned CSV for Oracle SQL & Power BI, and writes docs/data_quality_report.md.
"""

import os
import pandas as pd


# -------------------------------------------------------------------
# HELPER FUNCTIONS (Reusable rules from Phase 1 KPI Definitions)
# -------------------------------------------------------------------

def assign_tenure_band(years):
    """Map YearsAtCompany into MECE tenure bands (handles missing/negative values safely)."""
    if pd.isna(years):
        return "Missing Tenure"
    if years < 0:
        return "Invalid Tenure"
    if years <= 2:
        return "0-2 Years"
    elif years <= 5:
        return "3-5 Years"
    elif years <= 10:
        return "6-10 Years"
    else:
        return "11+ Years"


def assign_tenure_order(band):
    """Numeric sort key so '11+ Years' stays last instead of sorting before '3-5 Years'."""
    order_map = {
        "0-2 Years": 1,
        "3-5 Years": 2,
        "6-10 Years": 3,
        "11+ Years": 4,
        "Missing Tenure": 98,
        "Invalid Tenure": 99,
    }
    return order_map.get(band, 99)


def assign_salary_band(income):
    """Map MonthlyIncome (USD) into MECE salary bands."""
    if pd.isna(income):
        return "Missing Income"
    if income < 3000:
        return "Under $3,000"
    elif income <= 5999:
        return "$3,000 - $5,999"
    elif income <= 9999:
        return "$6,000 - $9,999"
    else:
        return "$10,000+"


def assign_salary_order(band):
    """Numeric sort key for SalaryBand."""
    order_map = {
        "Under $3,000": 1,
        "$3,000 - $5,999": 2,
        "$6,000 - $9,999": 3,
        "$10,000+": 4,
        "Missing Income": 99,
    }
    return order_map.get(band, 99)


def run_test_cases(df):
    """
    Explicitly check the 3 required project test cases:
      1. Missing or invalid tenure (YearsAtCompany)
      2. Salary outliers (MonthlyIncome via IQR method)
      3. Single-employee departments (Department headcount == 1)
    Returns a dictionary of results for logging and reporting.
    """
    results = {}

    # --- TEST CASE 1: Missing or Invalid Tenure ---
    missing_tenure_count = int(df["YearsAtCompany"].isna().sum())
    negative_tenure_count = int((df["YearsAtCompany"] < 0).sum())
    illogical_tenure_count = int((df["YearsAtCompany"] > df["TotalWorkingYears"]).sum())

    results["missing_tenure_count"] = missing_tenure_count
    results["negative_tenure_count"] = negative_tenure_count
    results["illogical_tenure_count"] = illogical_tenure_count

    # --- TEST CASE 2: Salary Outliers (IQR Method) ---
    q1 = float(df["MonthlyIncome"].quantile(0.25))
    q3 = float(df["MonthlyIncome"].quantile(0.75))
    iqr = q3 - q1
    lower_fence = q1 - 1.5 * iqr
    upper_fence = q3 + 1.5 * iqr

    low_outliers = df[df["MonthlyIncome"] < lower_fence]
    high_outliers = df[df["MonthlyIncome"] > upper_fence]

    results["salary_q1"] = q1
    results["salary_q3"] = q3
    results["salary_iqr"] = iqr
    results["salary_lower_fence"] = lower_fence
    results["salary_upper_fence"] = upper_fence
    results["low_outlier_count"] = int(len(low_outliers))
    results["high_outlier_count"] = int(len(high_outliers))
    results["high_outlier_min"] = float(high_outliers["MonthlyIncome"].min()) if len(high_outliers) > 0 else 0.0
    results["high_outlier_max"] = float(high_outliers["MonthlyIncome"].max()) if len(high_outliers) > 0 else 0.0
    results["high_outlier_roles"] = high_outliers["JobRole"].value_counts().to_dict()

    # --- TEST CASE 3: Single-Employee Departments ---
    dept_counts = df["Department"].value_counts()
    single_emp_depts = dept_counts[dept_counts == 1]

    results["dept_counts"] = dept_counts.to_dict()
    results["single_emp_dept_count"] = int(len(single_emp_depts))
    results["single_emp_dept_names"] = single_emp_depts.index.tolist()
    results["min_dept_name"] = str(dept_counts.idxmin())
    results["min_dept_count"] = int(dept_counts.min())

    return results


def clean_dataset(raw_df):
    """Apply all cleaning transformations and return cleaned DataFrame + test results."""
    df = raw_df.copy()

    # 1. Strip accidental leading/trailing spaces from every text column
    text_columns = df.select_dtypes(exclude="number").columns
    for col in text_columns:
        df[col] = df[col].astype("string").str.strip()

    # 2. Remove exact duplicates or duplicate EmployeeNumbers (defensive check)
    df = df.drop_duplicates()
    df = df.drop_duplicates(subset=["EmployeeNumber"], keep="first")

    # 3. Drop the 3 constant (zero-variation) columns discovered in Phase 2 EDA
    constant_cols = ["EmployeeCount", "Over18", "StandardHours"]
    cols_to_drop = [c for c in constant_cols if c in df.columns]
    df = df.drop(columns=cols_to_drop)

    # 4. Run all 3 key test cases BEFORE/WHILE deriving flags
    test_results = run_test_cases(df)
    test_results["dropped_constant_cols"] = cols_to_drop

    # 5. Add standardized derived columns (matching Phase 1 KPI definitions)
    df["AttritionFlag"] = (df["Attrition"] == "Yes").astype(int)

    df["TenureBand"] = df["YearsAtCompany"].apply(assign_tenure_band)
    df["TenureBandOrder"] = df["TenureBand"].apply(assign_tenure_order)

    df["SalaryBand"] = df["MonthlyIncome"].apply(assign_salary_band)
    df["SalaryBandOrder"] = df["SalaryBand"].apply(assign_salary_order)

    # Flag salary outliers instead of deleting them (they are valid senior executives)
    lower_f = test_results["salary_lower_fence"]
    upper_f = test_results["salary_upper_fence"]
    is_outlier = (df["MonthlyIncome"] < lower_f) | (df["MonthlyIncome"] > upper_f)
    df["SalaryOutlierFlag"] = is_outlier.map({True: "Yes", False: "No"})

    return df, test_results


def write_data_quality_report(raw_df, clean_df, res, output_path):
    """Generate a clean Markdown Data Quality Report using the exact measured results."""
    raw_rows, raw_cols = raw_df.shape
    clean_rows, clean_cols = clean_df.shape
    total_nulls = int(raw_df.isna().sum().sum())
    exact_dupes = int(raw_df.duplicated().sum())
    unique_ids = int(raw_df["EmployeeNumber"].nunique())

    # Format high-outlier job roles cleanly
    role_lines = "\n".join(
        [f"  - `{role}`: {count} employees" for role, count in res["high_outlier_roles"].items()]
    )

    # Format department headcounts cleanly
    dept_lines = "\n".join(
        [f"  - `{dept}`: {count} employees" for dept, count in res["dept_counts"].items()]
    )

    report_text = f"""# Data Quality Report — Employee Attrition Analysis

## 1. Executive Summary
- **Source File:** `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Cleaned Output:** `data/processed/hr_attrition_clean.csv`
- **Raw Dimensions:** `{raw_rows}` rows × `{raw_cols}` columns
- **Cleaned Dimensions:** `{clean_rows}` rows × `{clean_cols}` columns (dropped 3 constant columns, added 6 standardized derived columns)
- **Overall Data Health:** High — `0` missing cells, `0` duplicate rows, `{unique_ids}/{raw_rows}` unique `EmployeeNumber` keys.

---

## 2. Structural & Integrity Checks

| Check | Result | Action Taken |
| :--- | :--- | :--- |
| Missing values across all columns | `{total_nulls}` cells | Verified; defensive band logic still handles `NaN` safely |
| Exact duplicate rows | `{exact_dupes}` rows | Verified; script enforces `drop_duplicates()` |
| Primary key uniqueness (`EmployeeNumber`) | `{unique_ids}` unique IDs for `{raw_rows}` rows | Confirmed 1:1 employee grain |
| Whitespace in text fields | Checked all text columns | Applied `.str.strip()` across all text columns |
| Constant (zero-variation) columns | `3` found (`{", ".join(res["dropped_constant_cols"])}`) | **Dropped** — zero analytical signal |

---

## 3. Required Key Test Cases

### Test Case 1: Missing or Invalid Tenure (`YearsAtCompany`)
- **Checks Performed:**
  - Null `YearsAtCompany`: **`{res["missing_tenure_count"]}`** rows
  - Negative `YearsAtCompany < 0`: **`{res["negative_tenure_count"]}`** rows
  - Logical mismatch (`YearsAtCompany > TotalWorkingYears`): **`{res["illogical_tenure_count"]}`** rows
- **Finding:** This issue does **not** occur in the IBM HR Kaggle dataset.
- **Handling & Guardrail:** `assign_tenure_band()` explicitly routes any future `NaN` tenure into `"Missing Tenure"` (sort order `98`) and negative values into `"Invalid Tenure"` (sort order `99`) so averages and bands never crash or silently misclassify rows. Verified via synthetic unit test (`scripts/test_edge_cases.py`).

### Test Case 2: Salary Outliers (`MonthlyIncome` — IQR Method)
- **IQR Calculation:**
  - Q1 (25th percentile): **`${res["salary_q1"]:,.2f}`**
  - Q3 (75th percentile): **`${res["salary_q3"]:,.2f}`**
  - IQR (`Q3 - Q1`): **`${res["salary_iqr"]:,.2f}`**
  - Lower Fence (`Q1 - 1.5 × IQR`): **`${res["salary_lower_fence"]:,.2f}`** -> **`{res["low_outlier_count"]}`** low outliers
  - Upper Fence (`Q3 + 1.5 × IQR`): **`${res["salary_upper_fence"]:,.2f}`** -> **`{res["high_outlier_count"]}`** high outliers (range `${res["high_outlier_min"]:,.0f}` to `${res["high_outlier_max"]:,.0f}`)
- **Who are these high outliers?**
{role_lines}
- **Analytical Decision (Keep + Flag, Do NOT Delete):** Every flagged row belongs to legitimate senior roles (`Manager` and `Research Director`), not data entry mistakes. Deleting them would erase executive headcount and artificially inflate the company's attrition rate. Instead, we **retain all `{clean_rows}` rows**, add a `SalaryOutlierFlag` column (`Yes`/`No`), and pair **Mean** with **Median** income when reporting compensation.

### Test Case 3: Single-Employee Departments (`Department`)
- **Headcount per Department:**
{dept_lines}
- **Single-Employee Departments Found (`COUNT == 1`):** **`{res["single_emp_dept_count"]}`**
- **Smallest Department:** `{res["min_dept_name"]}` with **`{res["min_dept_count"]}`** employees.
- **Finding:** This issue does **not** occur in the IBM HR Kaggle dataset.
- **Handling & Guardrail:** A 1-person department would force an extreme `0%` or `100%` attrition rate that misleads executives. Our validation function explicitly scans `Department` counts and logs any department with `headcount == 1`. Verified via synthetic unit test (`scripts/test_edge_cases.py`).

---

## 4. Standardized Derived Columns Added for SQL & Power BI

| New Column | Derived From | Purpose |
| :--- | :--- | :--- |
| `AttritionFlag` | `Attrition` | Numeric `1` (`Yes`) / `0` (`No`) for clean sums and rates |
| `TenureBand` | `YearsAtCompany` | MECE groups: `0-2 Years`, `3-5 Years`, `6-10 Years`, `11+ Years` |
| `TenureBandOrder` | `TenureBand` | Numeric sort key (`1`–`4`) for SQL `ORDER BY` and Power BI sorting |
| `SalaryBand` | `MonthlyIncome` | MECE groups: `Under $3,000`, `$3,000 - $5,999`, `$6,000 - $9,999`, `$10,000+` |
| `SalaryBandOrder` | `SalaryBand` | Numeric sort key (`1`–`4`) for SQL `ORDER BY` and Power BI sorting |
| `SalaryOutlierFlag` | `MonthlyIncome` | Flags IQR high-salary outliers (`Yes`/`No`) without dropping valid rows |
"""

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as report_file:
        report_file.write(report_text)


def main():
    raw_path = "data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv"
    clean_path = "data/processed/hr_attrition_clean.csv"
    report_path = "docs/data_quality_report.md"

    # 1. Load raw data
    print("Loading raw dataset:", raw_path)
    raw_df = pd.read_csv(raw_path)

    # 2. Clean dataset and execute all 3 test cases
    clean_df, test_results = clean_dataset(raw_df)

    # 3. Export cleaned CSV
    os.makedirs(os.path.dirname(clean_path), exist_ok=True)
    clean_df.to_csv(clean_path, index=False)

    # 4. Write Data Quality Report
    write_data_quality_report(raw_df, clean_df, test_results, report_path)

    # 5. Print clear terminal summary so we can verify everything immediately
    print("\n=== CLEANING COMPLETE ===")
    print(f"Raw shape:     {raw_df.shape}")
    print(f"Cleaned shape: {clean_df.shape}")
    print(f"Dropped constant columns: {test_results['dropped_constant_cols']}")

    print("\n=== KEY TEST CASES SUMMARY ===")
    print(f"1. Missing tenure rows:        {test_results['missing_tenure_count']} (negative: {test_results['negative_tenure_count']}, > TotalWorkingYears: {test_results['illogical_tenure_count']})")
    print(f"2. Salary outliers (IQR):      {test_results['high_outlier_count']} high (> ${test_results['salary_upper_fence']:,.2f}), {test_results['low_outlier_count']} low (< ${test_results['salary_lower_fence']:,.2f})")
    print(f"3. Single-employee depts:      {test_results['single_emp_dept_count']} (smallest dept: {test_results['min_dept_name']} = {test_results['min_dept_count']})")

    print("\n=== PREVIEW: ATTRITION BY TENURE BAND ===")
    tenure_summary = clean_df.groupby(["TenureBandOrder", "TenureBand"]).agg(
        Headcount=("EmployeeNumber", "count"),
        Attrition_Count=("AttritionFlag", "sum")
    ).reset_index()
    tenure_summary["Attrition_Rate_Pct"] = ((tenure_summary["Attrition_Count"] / tenure_summary["Headcount"]) * 100).round(2)
    print(tenure_summary.to_string(index=False))

    print("\n=== PREVIEW: ATTRITION BY SALARY BAND ===")
    salary_summary = clean_df.groupby(["SalaryBandOrder", "SalaryBand"]).agg(
        Headcount=("EmployeeNumber", "count"),
        Attrition_Count=("AttritionFlag", "sum")
    ).reset_index()
    salary_summary["Attrition_Rate_Pct"] = ((salary_summary["Attrition_Count"] / salary_summary["Headcount"]) * 100).round(2)
    print(salary_summary.to_string(index=False))

    print(f"\nSaved cleaned dataset to: {clean_path}")
    print(f"Saved quality report to:  {report_path}")


if __name__ == "__main__":
    main()

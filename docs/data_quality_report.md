# Data Quality Report — Employee Attrition Analysis

## 1. Executive Summary
- **Source File:** `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Cleaned Output:** `data/processed/hr_attrition_clean.csv`
- **Raw Dimensions:** `1470` rows × `35` columns
- **Cleaned Dimensions:** `1470` rows × `38` columns (dropped 3 constant columns, added 6 standardized derived columns)
- **Overall Data Health:** High — `0` missing cells, `0` duplicate rows, `1470/1470` unique `EmployeeNumber` keys.

---

## 2. Structural & Integrity Checks

| Check | Result | Action Taken |
| :--- | :--- | :--- |
| Missing values across all columns | `0` cells | Verified; defensive band logic still handles `NaN` safely |
| Exact duplicate rows | `0` rows | Verified; script enforces `drop_duplicates()` |
| Primary key uniqueness (`EmployeeNumber`) | `1470` unique IDs for `1470` rows | Confirmed 1:1 employee grain |
| Whitespace in text fields | Checked all text columns | Applied `.str.strip()` across all text columns |
| Constant (zero-variation) columns | `3` found (`EmployeeCount, Over18, StandardHours`) | **Dropped** — zero analytical signal |

---

## 3. Required Key Test Cases

### Test Case 1: Missing or Invalid Tenure (`YearsAtCompany`)
- **Checks Performed:**
  - Null `YearsAtCompany`: **`0`** rows
  - Negative `YearsAtCompany < 0`: **`0`** rows
  - Logical mismatch (`YearsAtCompany > TotalWorkingYears`): **`0`** rows
- **Finding:** This issue does **not** occur in the IBM HR Kaggle dataset.
- **Handling & Guardrail:** `assign_tenure_band()` explicitly routes any future `NaN` tenure into `"Missing Tenure"` (sort order `98`) and negative values into `"Invalid Tenure"` (sort order `99`) so averages and bands never crash or silently misclassify rows. Verified via synthetic unit test (`scripts/test_edge_cases.py`).

### Test Case 2: Salary Outliers (`MonthlyIncome` — IQR Method)
- **IQR Calculation:**
  - Q1 (25th percentile): **`$2,911.00`**
  - Q3 (75th percentile): **`$8,379.00`**
  - IQR (`Q3 - Q1`): **`$5,468.00`**
  - Lower Fence (`Q1 - 1.5 × IQR`): **`$-5,291.00`** -> **`0`** low outliers
  - Upper Fence (`Q3 + 1.5 × IQR`): **`$16,581.00`** -> **`114`** high outliers (range `$16,595` to `$19,999`)
- **Who are these high outliers?**
  - `Manager`: 74 employees
  - `Research Director`: 40 employees
- **Analytical Decision (Keep + Flag, Do NOT Delete):** Every flagged row belongs to legitimate senior roles (`Manager` and `Research Director`), not data entry mistakes. Deleting them would erase executive headcount and artificially inflate the company's attrition rate. Instead, we **retain all `1470` rows**, add a `SalaryOutlierFlag` column (`Yes`/`No`), and pair **Mean** with **Median** income when reporting compensation.

### Test Case 3: Single-Employee Departments (`Department`)
- **Headcount per Department:**
  - `Research & Development`: 961 employees
  - `Sales`: 446 employees
  - `Human Resources`: 63 employees
- **Single-Employee Departments Found (`COUNT == 1`):** **`0`**
- **Smallest Department:** `Human Resources` with **`63`** employees.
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

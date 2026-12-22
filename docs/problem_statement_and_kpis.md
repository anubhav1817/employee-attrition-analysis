# Problem Statement and KPI Definitions — Employee Attrition Analysis

## 1. Business Context & Problem Statement
Employee attrition is one of the costliest challenges in Human Resources (HR). Every departure triggers recruiting expenses, onboarding time, lost institutional knowledge, and extra workload on remaining teammates.

Using the **IBM HR Analytics Employee Attrition & Performance** dataset (1,470 employee records across 35 attributes), this project investigates **who is leaving, where attrition is concentrated, and which workplace factors correlate most strongly with turnover**.

### Core Analytical Questions
1. What is the overall employee attrition rate, and how does it vary across `Department`, `JobRole`, and `Gender`?
2. At what point in an employee's tenure (`YearsAtCompany`) is attrition risk highest?
3. How does compensation (`MonthlyIncome`) relate to attrition across salary bands?
4. Which workplace factors—such as `OverTime`, `JobSatisfaction`, `WorkLifeBalance`, and `BusinessTravel`—separate employees who leave from those who stay?
5. What concrete, data-backed retention actions should HR prioritize?

---

## 2. Dataset Scope & Grain
- **Source:** Kaggle — IBM HR Analytics Employee Attrition & Performance (`WA_Fn-UseC_-HR-Employee-Attrition.csv`)
- **Domain:** HR and Education (fictional benchmark dataset created by IBM data scientists)
- **Grain:** One row per employee, uniquely identified by `EmployeeNumber`
- **Target Variable:** `Attrition` (`'Yes'` = Left company, `'No'` = Active/Retained)

---

## 3. KPI Definitions (7 Core Metrics)

All percentages are rounded to **2 decimal places** across Python, Oracle SQL, and Power BI for exact reconciliation.

| # | KPI Name | Plain-Language Meaning | Exact Formula (Real IBM HR Columns) | Target Format |
| :--- | :--- | :--- | :--- | :--- |
| 1 | **Total Headcount** | Total number of employees in the dataset (or selected filter) | `COUNT(EmployeeNumber)` | Whole number (e.g., `1,470`) |
| 2 | **Attrition Count** | Number of employees who left the company | `COUNT(EmployeeNumber)` where `Attrition = 'Yes'` | Whole number |
| 3 | **Active Employees (Retained)** | Number of employees who stayed with the company | `COUNT(EmployeeNumber)` where `Attrition = 'No'` | Whole number |
| 4 | **Attrition Rate (%)** | Share of employees who left out of total headcount | `(Attrition Count / Total Headcount) * 100` | Percentage (`0.00%`) |
| 5 | **Retention Rate (%)** | Share of employees who stayed out of total headcount | `(Active Employees / Total Headcount) * 100` (equals `100% - Attrition Rate`) | Percentage (`0.00%`) |
| 6 | **Average Monthly Income** | Mean monthly salary (paired with Median to check skew from salary outliers) | `AVG(MonthlyIncome)` (overall, and split by `Attrition = 'Yes'` vs. `'No'`) | Currency (`$#,##0`) |
| 7 | **Average Tenure (Years)** | Mean number of years employees have worked at the company | `AVG(YearsAtCompany)` (overall, and split by `Attrition = 'Yes'` vs. `'No'`) | Decimal (`0.00 yrs`) |

### Supporting Engagement Metric (Secondary KPI)
- **Average Job Satisfaction (1–4 Scale):** `AVG(JobSatisfaction)` where `1 = Low`, `2 = Medium`, `3 = High`, `4 = Very High`.
- **Overtime Attrition Rate (%):** `(COUNT where OverTime = 'Yes' AND Attrition = 'Yes') / (COUNT where OverTime = 'Yes') * 100`.

---

## 4. Standardized Segment Definitions (MECE Bands)

To guarantee that Python, Oracle SQL, and Power BI produce identical group totals, all three tools will use these exact non-overlapping rules:

### A. Tenure Band (derived from `YearsAtCompany`)
| Band Label | Sort Order | Rule (`YearsAtCompany`) | HR Interpretation |
| :--- | :---: | :--- | :--- |
| `0-2 Years` | 1 | `0 <= YearsAtCompany <= 2` | New hires & early career |
| `3-5 Years` | 2 | `3 <= YearsAtCompany <= 5` | Developing / mid-early tenure |
| `6-10 Years` | 3 | `6 <= YearsAtCompany <= 10` | Established contributors |
| `11+ Years` | 4 | `YearsAtCompany >= 11` | Long-tenured / senior staff |

### B. Salary Band (derived from `MonthlyIncome`)
| Band Label | Sort Order | Rule (`MonthlyIncome` in USD) | Pay Tier |
| :--- | :---: | :--- | :--- |
| `Under $3,000` | 1 | `MonthlyIncome < 3000` | Entry / low pay band |
| `$3,000 - $5,999` | 2 | `3000 <= MonthlyIncome <= 5999` | Mid pay band |
| `$6,000 - $9,999` | 3 | `6000 <= MonthlyIncome <= 9999` | Upper-mid pay band |
| `$10,000+` | 4 | `MonthlyIncome >= 10000` | Senior / executive pay band |

### C. Required Dashboard Slicers & Drill-Down Hierarchy
- **Slicers (required by acceptance criteria):** `Department` and `Gender`
- **Drill-Down Hierarchy:** `Department` -> `JobRole` (allows HR to click a high-attrition department and immediately see which specific job roles inside it drive the turnover)

---

## 5. Key Data-Quality Test Cases (To Verify in Phase 3)
Even if a test case returns 0 rows in the clean Kaggle CSV, our Python script will explicitly test for it and log the result in our Data Quality Report:
1. **Missing Tenure:** Check for null or negative values in `YearsAtCompany` (and verify `YearsAtCompany <= TotalWorkingYears`).
2. **Salary Outliers:** Flag statistical outliers in `MonthlyIncome` using the Interquartile Range (IQR) method, and decide whether they are valid executive salaries (keep + flag) or data entry errors (fix/remove).
3. **Single-Employee Departments:** Check whether any `Department` has `COUNT(EmployeeNumber) = 1` (which would distort department attrition rates to either `0%` or `100%`).

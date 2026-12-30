# Employee Attrition Analysis (Python • Oracle SQL • Interactive Dashboard)

An end-to-end HR analytics project analyzing why employees leave using the **IBM HR Analytics Employee Attrition** dataset (`1,470` employees, `35` raw features). Built on a unified **5-table Star Schema** reconciled with **0 row variance** across Raw CSV, Python (`pandas`), Oracle SQL (APEX), and an interactive HR dashboard.

---

## Executive Snapshot

| Core Metric | Verified Value |
| :--- | :---: |
| **Total Headcount** | `1,470` |
| **Attrition Count (`Yes`)** | `237` |
| **Overall Attrition Rate** | **`16.12%`** |
| **Retention Rate** | `83.88%` |
| **Avg / Median Monthly Income** | `$6,502.93` / `$4,919.00` |
| **Average Tenure** | `7.01 years` |

### Top 4 Actionable HR Findings
1. **OverTime Burnout (~3x Risk):** Overtime workers leave at **30.53%** vs. **10.44%** for non-overtime staff.
2. **Early-Tenure Drop-Off:** Employees with **0–2 Years** tenure leave at **29.82%**, compared to **8.13%** at **11+ Years**.
3. **Entry-Level Pay Pressure:** The **Under $3,000/month** band leaves at **28.61%** (vs. **8.90%** for `$10,000+`). Employees who *both* work overtime and earn under `$3,000` leave at **54.29%** (`57/105`).
4. **Role-Level Hotspots:** **Sales** leads departments (**20.63%**), driven by **Sales Representative** (**39.76%**); inside R&D, **Laboratory Technician** (**23.94%**) contrasts sharply with **Research Director** (**2.50%**).

![Attrition Hotspots by Job Role](assets/insight_04_jobrole_hotspots.png)

---

## Data Architecture (Star Schema)

All analytics, Oracle SQL views, and dashboard visuals read from the same normalized **1 Fact + 4 Dimension** Star Schema:

![Star Schema Data Model](assets/star_schema_diagram.png)

---

## Repository Structure

| Folder / File | Purpose |
| :--- | :--- |
| `data/raw/` | Untouched IBM HR Kaggle CSV (`1,470` rows × `35` cols) |
| `data/processed/` | Cleaned dataset (`hr_attrition_clean.csv`) + 5 Star Schema CSVs (`star_schema/`) |
| `notebooks/01_eda.ipynb` | Exploratory Data Analysis notebook with initial distributions & charts |
| `scripts/` | Repeatable Python pipeline (cleaning, edge-case unit tests, Star Schema builder, Oracle SQL generator, reconciliation, dashboard & chart builders) |
| `sql/` | Oracle APEX scripts: DDL (`01`), compact data loads (`02a`/`02b`), analytical queries (`03`), and 5 reusable reporting views (`04`) |
| `dashboard/index.html` | Interactive HR dashboard with 5 KPI cards, Department & Gender slicers, and `Department -> JobRole` click drill-down |
| `powerbi/dax_measures.dax` | Complete DAX measure definitions (`_Measures` table) for Power BI Desktop |
| `docs/` | [Problem & KPIs](docs/problem_statement_and_kpis.md) • [Data Quality Report](docs/data_quality_report.md) • [Star Schema Model](docs/star_schema_model.md) • [Reconciliation](docs/verification_and_reconciliation.md) • [Insights Summary](docs/insights_summary.md) • [Demo Script](docs/demo_video_script.md) |
| `assets/` | High-resolution Star Schema diagram, EDA plots, and 4 executive insight charts |

---

## How to Reproduce

### 1. Python Pipeline & Interactive Dashboard (macOS / Linux)
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install pandas numpy matplotlib seaborn jupyter kagglehub

python scripts/clean_hr_data.py
python scripts/test_edge_cases.py
python scripts/build_star_schema.py
python scripts/verify_reconciliation.py
python scripts/build_dashboard.py
open dashboard/index.html
```

### 2. Oracle SQL (Oracle APEX Cloud Workspace)
Upload and run the scripts inside `sql/` via **SQL Workshop -> SQL Scripts** in exact order:
1. `01_ddl_create_tables.sql` (5 tables with PK, FK, and `CHECK` constraints)
2. `02a_load_dims.sql` (loads all 4 Dimension tables — `1,489` rows)
3. `02b_load_fact.sql` (loads `FACT_EMPLOYEE_ATTRITION` — `1,470` rows)
4. `03_attrition_queries.sql` (overall KPIs, Department, Tenure Band, Salary Band, JobRole, OverTime, Gender, and test-case checks)
5. `04_create_views.sql` (creates 5 reusable `VW_*` views)

---

## Data Quality & Reconciliation Highlights
- **0 missing values**, **0 duplicates**, **3 constant columns dropped** (`EmployeeCount`, `Over18`, `StandardHours`).
- **3 Required Edge-Case Tests Verified** (real data + synthetic unit tests in `scripts/test_edge_cases.py`): missing/negative tenure, `114` IQR executive salary outliers (retained & flagged, not deleted), and single-employee departments.
- **0-Row Variance:** Manual `awk` count (`237 / 1,470 = 16.12%`), Python Star Schema, Oracle SQL views, and the interactive dashboard match 100%.

---

**Author:** Anubhav Tyagi ([@anubhav1817](https://github.com/anubhav1817))

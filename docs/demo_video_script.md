# 3-Minute Demo Video & Viva Walkthrough Script

**How to Record on macOS:** Press **`Cmd + Shift + 5`**, choose **Record Entire Screen** (or Selected Portion), turn on your Microphone under **Options**, and click **Record**.

---

## 0:00 – 0:30 | Problem Statement & Star Schema
- **Show on screen:** GitHub `README.md` -> scroll to `assets/star_schema_diagram.png`.
- **Say:** *"Hi, I'm Anubhav Tyagi. This project analyzes employee attrition across 1,470 IBM HR records to uncover why employees leave and how HR can reduce turnover. Instead of using a flat CSV, I modeled the data into a 5-table Star Schema—one central Fact table surrounded by four Dimension tables for Employee Demographics, Department/JobRole, Tenure Band, and Salary Band—so Python, Oracle SQL, and the dashboard stay 100% consistent."*

## 0:30 – 1:10 | Python Cleaning & 3 Edge-Case Tests
- **Show on screen:** `docs/data_quality_report.md` and run `python scripts/test_edge_cases.py` in Terminal.
- **Say:** *"During Python EDA, I found zero missing values and zero duplicates, and dropped three constant columns—EmployeeCount, Over18, and StandardHours. I tested three required edge cases: missing tenure, single-employee departments, and salary outliers. Using the IQR method, I flagged 114 high-salary outliers—all legitimate Managers and Research Directors—so I retained and flagged them instead of deleting them, and proved my guardrails catch dirty data via synthetic unit tests."*

## 1:10 – 1:50 | Oracle SQL & Cross-Tool Reconciliation
- **Show on screen:** Oracle APEX SQL Scripts (`01` to `04`) + `docs/verification_and_reconciliation.md`.
- **Say:** *"Next, I deployed the Star Schema to Oracle APEX using DDL with Primary Key, Foreign Key, and CHECK constraints, split the load into compact scripts for APEX limits, and built five reporting views. I verified the 16.12% attrition rate manually on the raw CSV—237 divided by 1,470—and ran an automated reconciliation script confirming zero row variance across Raw CSV, Python, Oracle SQL, and the dashboard."*

## 1:50 – 2:30 | Live Interactive Dashboard Demo
- **Show on screen:** Open `dashboard/index.html` in Safari/Chrome.
- **Click & Say:**
  1. Point to the **5 KPI cards** (`1,470`, `237`, `16.12%`, `$6,502.93`, `7.01`).
  2. Click the **Sales** bar in Chart 1 -> *"Clicking any department drills down to JobRole—showing Sales Representative at 39.76% attrition."* Click **Back**.
  3. Click **Female** in the **Gender Slicer** -> *"Slicers cross-filter every KPI and chart instantly—Female attrition is 14.80% across 588 employees."* Click **Reset All Filters**.

## 2:30 – 3:00 | Top Insights & Retention Plan
- **Show on screen:** `docs/insights_summary.md` (scroll past the 4 charts to the Prioritized Action Plan table).
- **Say:** *"Four clear drivers stand out: overtime workers leave nearly 3x faster (30.53% vs. 10.44%), early-tenure hires in years 0 to 2 leave at 29.82%, the under-$3,000 salary band leaves at 28.61%, and employees facing both overtime and under-$3,000 pay leave at 54.29%. Targeting workload balance, 30-60-90 onboarding, entry-level pay bands, and first-year Sales Rep quotas gives HR the highest retention impact. Thank you!"*

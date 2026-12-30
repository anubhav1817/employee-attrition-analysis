"""Phase 8: Computes exact Star Schema metrics and writes docs/insights_summary.md."""
import os
import pandas as pd

star = "data/processed/star_schema"
df = (
    pd.read_csv(f"{star}/fact_employee_attrition.csv")
      .merge(pd.read_csv(f"{star}/dim_department_role.csv"), on="DeptRoleKey")
      .merge(pd.read_csv(f"{star}/dim_tenure_band.csv"), on="TenureBandKey")
      .merge(pd.read_csv(f"{star}/dim_salary_band.csv"), on="SalaryBandKey")
)


def stats(mask):
    sub = df[mask]
    hc, left = len(sub), int(sub["AttritionFlag"].sum())
    return hc, left, (left / hc * 100.0) if hc else 0.0


tot_hc, tot_left, tot_rate = stats(df["EmployeeNumber"].notna())
ot_y_hc, ot_y_l, ot_y_r = stats(df["OverTime"] == "Yes")
ot_n_hc, ot_n_l, ot_n_r = stats(df["OverTime"] == "No")
ot_mult = ot_y_r / ot_n_r

t0_hc, t0_l, t0_r = stats(df["TenureBand"] == "0-2 Years")
t11_hc, t11_l, t11_r = stats(df["TenureBand"] == "11+ Years")
t0_share = (t0_l / tot_left) * 100.0

s1_hc, s1_l, s1_r = stats(df["SalaryBand"] == "Under $3,000")
s4_hc, s4_l, s4_r = stats(df["SalaryBand"] == "$10,000+")
s1_share = (s1_l / tot_left) * 100.0
med_left = df.loc[df["AttritionFlag"] == 1, "MonthlyIncome"].median()
med_stay = df.loc[df["AttritionFlag"] == 0, "MonthlyIncome"].median()

sales_hc, sales_l, sales_r = stats(df["Department"] == "Sales")
hr_hc, hr_l, hr_r = stats(df["Department"] == "Human Resources")
rd_hc, rd_l, rd_r = stats(df["Department"] == "Research & Development")

sr_hc, sr_l, sr_r = stats(df["JobRole"] == "Sales Representative")
lt_hc, lt_l, lt_r = stats(df["JobRole"] == "Laboratory Technician")
hrr_hc, hrr_l, hrr_r = stats(df["JobRole"] == "Human Resources")
rdir_hc, rdir_l, rdir_r = stats(df["JobRole"] == "Research Director")

# Compound risk: OverTime = Yes AND Under $3,000
comp_hc, comp_l, comp_r = stats((df["OverTime"] == "Yes") & (df["SalaryBand"] == "Under $3,000"))

md = f"""# Executive Insights Summary — Employee Attrition Analysis

## Executive Overview
Across **{tot_hc:,} employees**, **{tot_left} employees left**, resulting in a company-wide attrition rate of **{tot_rate:.2f}%**. Rather than being spread evenly across the workforce, turnover is sharply concentrated in four measurable risk pockets: **overtime workload**, **first-two-year onboarding**, **entry-level pay bands**, and **frontline sales/lab roles**. Notably, employees who both work overtime *and* earn under $3,000/month leave at an alarming **{comp_r:.2f}%** ({comp_l}/{comp_hc}).

---

## Insight 1: Overtime Work Nearly Triples Attrition Risk
- **Evidence:** Employees working overtime leave at **{ot_y_r:.2f}%** ({ot_y_l}/{ot_y_hc}), which is **{ot_mult:.2f}x higher** than non-overtime staff at **{ot_n_r:.2f}%** ({ot_n_l}/{ot_n_hc}). Overtime workers represent just **{ot_y_hc / tot_hc * 100:.1f}%** of headcount yet account for **{ot_y_l / tot_left * 100:.1f}%** of all company departures.
- **Why It Matters:** Sustained overtime signals chronic understaffing or poor workload distribution, accelerating burnout well before annual review cycles catch it.
- **Recommended Action:** Cap recurring overtime hours per quarter, audit high-overtime teams for staffing gaps, and introduce compensatory time-off (comp-off) policies.

![Attrition Rate by OverTime](../assets/insight_01_overtime.png)

---

## Insight 2: Early Tenure (0–2 Years) Is the Peak Departure Window
- **Evidence:** Employees in the **0–2 Years** band have an attrition rate of **{t0_r:.2f}%** ({t0_l}/{t0_hc})—nearly **double** the company average ({tot_rate:.2f}%) and **{t0_r / t11_r:.1f}x higher** than tenured staff in the **11+ Years** band (**{t11_r:.2f}%**, {t11_l}/{t11_hc}). Early-tenure employees alone generate **{t0_share:.1f}%** of total company attrition.
- **Why It Matters:** Losing employees within 24 months destroys recruiting and training ROI before new hires reach full productivity.
- **Recommended Action:** Launch structured 30-60-90 day onboarding check-ins, pair every new hire with a peer mentor, and conduct mandatory 6-month "stay interviews" to surface blockers early.

![Attrition Rate by Tenure Band](../assets/insight_02_tenure_band.png)

---

## Insight 3: Entry-Level Compensation (Under $3,000/Month) Drives Heavy Turnover
- **Evidence:** Employees earning **Under $3,000/month** leave at **{s1_r:.2f}%** ({s1_l}/{s1_hc}), generating **{s1_share:.1f}%** of all departures, compared to just **{s4_r:.2f}%** ({s4_l}/{s4_hc}) in the **$10,000+** tier. Overall, median monthly pay for leavers (**${med_left:,.0f}**) is **${med_stay - med_left:,.0f} lower** than for active employees (**${med_stay:,.0f}**).
- **Why It Matters:** Using median income (which resists distortion from the 114 senior executive salary outliers flagged in Phase 3) confirms a genuine pay-competitiveness gap at entry-level grades.
- **Recommended Action:** Benchmark entry-level bands against local market rates, establish transparent 12-month skill-based progression steps, and prioritize base-pay adjustments for high performers under $3,000/month.

![Attrition Rate by Salary Band](../assets/insight_03_salary_band.png)

---

## Insight 4: Attrition Hotspots Concentrate in Sales and Entry-Level Lab Roles
- **Evidence:** At the department level, **Sales** leads turnover at **{sales_r:.2f}%** ({sales_l}/{sales_hc}), followed by **Human Resources** at **{hr_r:.2f}%** ({hr_l}/{hr_hc}), while **Research & Development** stays below average at **{rd_r:.2f}%** ({rd_l}/{rd_hc}). Drilling down to `JobRole` exposes the true hotspots:
  - **Sales Representative:** **{sr_r:.2f}%** ({sr_l}/{sr_hc}) — nearly 2.5x company average
  - **Laboratory Technician:** **{lt_r:.2f}%** ({lt_l}/{lt_hc})
  - **Human Resources (role):** **{hrr_r:.2f}%** ({hrr_l}/{hrr_hc})
  - **Research Director (benchmark):** **{rdir_r:.2f}%** ({rdir_l}/{rdir_hc})
- **Why It Matters:** Department-wide policies waste budget on low-risk roles. Even inside low-attrition R&D, `Laboratory Technician` suffers high churn while `Research Director` is virtually stable.
- **Recommended Action:** Redesign `Sales Representative` quotas/commission ramps during year 1 and build a clear technical career ladder from `Laboratory Technician` to `Research Scientist`.

![Attrition Rate by Job Role](../assets/insight_04_jobrole_hotspots.png)

---

## Prioritized Retention Action Plan

| Priority | Target Segment | Current Attrition Rate | Primary HR Intervention | Success KPI (12-Month Target) |
| :---: | :--- | :---: | :--- | :--- |
| **P1** | OverTime + Under $3,000/mo | **{comp_r:.2f}%** | Workload rebalance + entry-level pay review | Reduce segment rate below **25%** |
| **P2** | `Sales Representative` | **{sr_r:.2f}%** | First-year quota ramp + coaching + commission review | Reduce role attrition below **25%** |
| **P3** | `0-2 Years` Tenure Band | **{t0_r:.2f}%** | 30-60-90 onboarding + 6-month stay interviews | Reduce 0–2 yr rate below **20%** |
| **P4** | `Laboratory Technician` | **{lt_r:.2f}%** | Clear promotion track to Research Scientist + shift review | Reduce role attrition below **16%** |
"""

os.makedirs("docs", exist_ok=True)
with open("docs/insights_summary.md", "w", encoding="utf-8") as f:
    f.write(md)

print("Saved docs/insights_summary.md successfully!")
print(f"Compound Risk (OverTime=Yes & Under $3,000): {comp_r:.2f}% ({comp_l}/{comp_hc})")

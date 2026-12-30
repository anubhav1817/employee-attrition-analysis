"""Joins the 5 Star Schema CSVs and writes dashboard/data.js for dashboard/index.html."""
import json
import os
import pandas as pd

star = "data/processed/star_schema"
fact = pd.read_csv(f"{star}/fact_employee_attrition.csv")
emp = pd.read_csv(f"{star}/dim_employee.csv")[["EmployeeNumber", "Gender"]]
dept = pd.read_csv(f"{star}/dim_department_role.csv")
ten = pd.read_csv(f"{star}/dim_tenure_band.csv")[["TenureBandKey", "TenureBand"]]
sal = pd.read_csv(f"{star}/dim_salary_band.csv")[["SalaryBandKey", "SalaryBand"]]

df = (
    fact.merge(emp, on="EmployeeNumber")
        .merge(dept, on="DeptRoleKey")
        .merge(ten, on="TenureBandKey")
        .merge(sal, on="SalaryBandKey")
)

rows = [
    {
        "d": str(r["Department"]), "r": str(r["JobRole"]), "g": str(r["Gender"]),
        "t": str(r["TenureBand"]), "to": int(r["TenureBandKey"]),
        "s": str(r["SalaryBand"]), "so": int(r["SalaryBandKey"]),
        "o": str(r["OverTime"]), "a": int(r["AttritionFlag"]),
        "inc": float(r["MonthlyIncome"]), "yrs": int(r["YearsAtCompany"]),
    }
    for _, r in df.iterrows()
]

os.makedirs("dashboard", exist_ok=True)
with open("dashboard/data.js", "w", encoding="utf-8") as f:
    f.write("window.HR_DATA = " + json.dumps(rows) + ";\n")

print(f"Saved dashboard/data.js ({len(rows)} employee records)")

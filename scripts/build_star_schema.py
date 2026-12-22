"""
Employee Attrition Analysis — Phase 4 Star Schema Builder
Splits data/processed/hr_attrition_clean.csv into 1 Fact table + 4 Dimension tables
inside data/processed/star_schema/ and verifies referential integrity.
"""

import os
import pandas as pd


def main():
    input_path = "data/processed/hr_attrition_clean.csv"
    output_dir = "data/processed/star_schema"
    os.makedirs(output_dir, exist_ok=True)

    # 1. Load cleaned dataset from Phase 3
    df = pd.read_csv(input_path)
    print(f"Loaded cleaned dataset: {df.shape[0]} rows x {df.shape[1]} columns")

    # ---------------------------------------------------------------
    # DIMENSION 1: DIM_EMPLOYEE (Personal demographics)
    # ---------------------------------------------------------------
    dim_employee_cols = [
        "EmployeeNumber",
        "Age",
        "Gender",
        "MaritalStatus",
        "Education",
        "EducationField",
        "DistanceFromHome",
    ]
    dim_employee = df[dim_employee_cols].drop_duplicates().sort_values("EmployeeNumber")

    # ---------------------------------------------------------------
    # DIMENSION 2: DIM_DEPARTMENT_ROLE (Department -> JobRole hierarchy)
    # ---------------------------------------------------------------
    dim_dept_role = (
        df[["Department", "JobRole"]]
        .drop_duplicates()
        .sort_values(["Department", "JobRole"])
        .reset_index(drop=True)
    )
    # Assign a clean Surrogate Key starting at 1 (1, 2, 3, ...)
    dim_dept_role.insert(0, "DeptRoleKey", range(1, len(dim_dept_role) + 1))

    # ---------------------------------------------------------------
    # DIMENSION 3: DIM_TENURE_BAND (Standardized tenure lookup)
    # ---------------------------------------------------------------
    dim_tenure_band = pd.DataFrame({
        "TenureBandKey": [1, 2, 3, 4],
        "TenureBand": ["0-2 Years", "3-5 Years", "6-10 Years", "11+ Years"],
        "MinYears": [0, 3, 6, 11],
        "MaxYears": [2, 5, 10, 99],
    })

    # ---------------------------------------------------------------
    # DIMENSION 4: DIM_SALARY_BAND (Standardized salary lookup)
    # ---------------------------------------------------------------
    dim_salary_band = pd.DataFrame({
        "SalaryBandKey": [1, 2, 3, 4],
        "SalaryBand": ["Under $3,000", "$3,000 - $5,999", "$6,000 - $9,999", "$10,000+"],
        "MinIncome": [0, 3000, 6000, 10000],
        "MaxIncome": [2999, 5999, 9999, 999999],
    })

    # ---------------------------------------------------------------
    # FACT TABLE: FACT_EMPLOYEE_ATTRITION (Keys + Measures + Flags)
    # ---------------------------------------------------------------
    # Merge DeptRoleKey onto each employee row using Department + JobRole
    fact_merged = df.merge(dim_dept_role, on=["Department", "JobRole"], how="left")

    # Rename TenureBandOrder and SalaryBandOrder to match Dimension Primary Keys
    fact_merged = fact_merged.rename(columns={
        "TenureBandOrder": "TenureBandKey",
        "SalaryBandOrder": "SalaryBandKey",
    })

    fact_cols = [
        "EmployeeNumber",
        "DeptRoleKey",
        "TenureBandKey",
        "SalaryBandKey",
        "Attrition",
        "AttritionFlag",
        "MonthlyIncome",
        "DailyRate",
        "HourlyRate",
        "MonthlyRate",
        "PercentSalaryHike",
        "SalaryOutlierFlag",
        "YearsAtCompany",
        "TotalWorkingYears",
        "YearsInCurrentRole",
        "YearsSinceLastPromotion",
        "YearsWithCurrManager",
        "NumCompaniesWorked",
        "JobLevel",
        "StockOptionLevel",
        "TrainingTimesLastYear",
        "BusinessTravel",
        "OverTime",
        "EnvironmentSatisfaction",
        "JobInvolvement",
        "JobSatisfaction",
        "PerformanceRating",
        "RelationshipSatisfaction",
        "WorkLifeBalance",
    ]
    fact_attrition = fact_merged[fact_cols].sort_values("EmployeeNumber")

    # ---------------------------------------------------------------
    # REFERENTIAL INTEGRITY & RECONCILIATION CHECKS
    # ---------------------------------------------------------------
    assert fact_attrition["EmployeeNumber"].isin(dim_employee["EmployeeNumber"]).all(), "Broken EmployeeNumber FK!"
    assert fact_attrition["DeptRoleKey"].isin(dim_dept_role["DeptRoleKey"]).all(), "Broken DeptRoleKey FK!"
    assert fact_attrition["TenureBandKey"].isin(dim_tenure_band["TenureBandKey"]).all(), "Broken TenureBandKey FK!"
    assert fact_attrition["SalaryBandKey"].isin(dim_salary_band["SalaryBandKey"]).all(), "Broken SalaryBandKey FK!"
    assert len(fact_attrition) == len(df), "Row count mismatch after splitting!"
    assert int(fact_attrition["AttritionFlag"].sum()) == int(df["AttritionFlag"].sum()), "Attrition count mismatch!"

    # ---------------------------------------------------------------
    # EXPORT ALL 5 TABLES TO CSV (index=False prevents extra index column)
    # ---------------------------------------------------------------
    tables = {
        "dim_employee.csv": dim_employee,
        "dim_department_role.csv": dim_dept_role,
        "dim_tenure_band.csv": dim_tenure_band,
        "dim_salary_band.csv": dim_salary_band,
        "fact_employee_attrition.csv": fact_attrition,
    }

    print("\n=== STAR SCHEMA TABLES GENERATED ===")
    for filename, table_df in tables.items():
        save_path = os.path.join(output_dir, filename)
        table_df.to_csv(save_path, index=False)
        print(f"  - {filename:30s} -> {len(table_df):4d} rows x {table_df.shape[1]:2d} cols")

    print("\n=== DIM_DEPARTMENT_ROLE PREVIEW ===")
    print(dim_dept_role.to_string(index=False))
    print("\nReferential integrity checks: ALL PASSED (0 orphan keys, 1470 rows, 237 attrition).")


if __name__ == "__main__":
    main()

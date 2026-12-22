"""
Synthetic unit test proving our cleaning logic catches all 3 required test cases:
  1. Missing tenure (NaN YearsAtCompany)
  2. Salary outlier (extreme MonthlyIncome)
  3. Single-employee department (1 person in 'Legal')
"""

import pandas as pd
from clean_hr_data import clean_dataset

# Build a tiny 5-row synthetic dataset containing all 3 edge cases
synthetic_df = pd.DataFrame({
    "EmployeeNumber": [101, 102, 103, 104, 105],
    "Attrition": ["Yes", "No", "No", "No", "Yes"],
    "Department": ["Sales", "Sales", "Sales", "Sales", "Legal"],  # 'Legal' has only 1 employee!
    "JobRole": ["Sales Executive", "Sales Executive", "Sales Executive", "Manager", "Legal Counsel"],
    "MonthlyIncome": [4000, 4200, 4500, 50000, 4800],             # 50,000 is a huge IQR outlier!
    "YearsAtCompany": [None, 2, 4, 12, 1],                        # Employee 101 has missing tenure!
    "TotalWorkingYears": [5, 3, 6, 15, 4],
    "EmployeeCount": [1, 1, 1, 1, 1],
    "Over18": ["Y", "Y", "Y", "Y", "Y"],
    "StandardHours": [80, 80, 80, 80, 80],
})

# Run the exact same cleaning function used on the real IBM HR data
cleaned_test_df, test_res = clean_dataset(synthetic_df)

# Verify Test Case 1: Missing Tenure caught AND safely labeled
assert test_res["missing_tenure_count"] == 1, "Failed to detect missing tenure!"
emp_101_band = cleaned_test_df.loc[cleaned_test_df["EmployeeNumber"] == 101, "TenureBand"].iloc[0]
assert emp_101_band == "Missing Tenure", f"Expected 'Missing Tenure', got {emp_101_band}"

# Verify Test Case 2: Salary Outlier caught AND flagged without deleting the row
assert test_res["high_outlier_count"] == 1, "Failed to detect salary outlier!"
emp_104_flag = cleaned_test_df.loc[cleaned_test_df["EmployeeNumber"] == 104, "SalaryOutlierFlag"].iloc[0]
assert emp_104_flag == "Yes", f"Expected SalaryOutlierFlag='Yes', got {emp_104_flag}"
assert len(cleaned_test_df) == 5, "Outlier row should be flagged, not deleted!"

# Verify Test Case 3: Single-Employee Department ('Legal') caught
assert test_res["single_emp_dept_count"] == 1, "Failed to detect single-employee department!"
assert "Legal" in test_res["single_emp_dept_names"], "Expected 'Legal' in single-employee departments!"

print("ALL 3 SYNTHETIC EDGE-CASE TESTS PASSED!")
print("  - Missing Tenure caught:           ", test_res["missing_tenure_count"], "-> labeled:", emp_101_band)
print("  - Salary Outlier caught & flagged: ", test_res["high_outlier_count"], "-> $50,000 flagged:", emp_104_flag)
print("  - Single-Employee Dept caught:     ", test_res["single_emp_dept_names"])

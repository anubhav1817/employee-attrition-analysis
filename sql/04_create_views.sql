-- ============================================================================
-- Employee Attrition Analysis — Script 04: Reusable Oracle SQL Views
-- ============================================================================

CREATE OR REPLACE VIEW VW_HR_KPI_SUMMARY AS
SELECT
    COUNT(EmployeeNumber)                                                       AS Total_Headcount,
    SUM(AttritionFlag)                                                          AS Attrition_Count,
    COUNT(EmployeeNumber) - SUM(AttritionFlag)                                  AS Active_Employees,
    ROUND(SUM(AttritionFlag) * 100.0 / NULLIF(COUNT(EmployeeNumber), 0), 2)     AS Attrition_Rate_Pct,
    ROUND((COUNT(EmployeeNumber) - SUM(AttritionFlag)) * 100.0
          / NULLIF(COUNT(EmployeeNumber), 0), 2)                                AS Retention_Rate_Pct,
    ROUND(AVG(MonthlyIncome), 2)                                                AS Avg_Monthly_Income,
    ROUND(MEDIAN(MonthlyIncome), 2)                                             AS Median_Monthly_Income,
    ROUND(AVG(YearsAtCompany), 2)                                               AS Avg_Tenure_Years
FROM FACT_EMPLOYEE_ATTRITION;

CREATE OR REPLACE VIEW VW_ATTRITION_BY_DEPARTMENT AS
SELECT
    d.Department,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.MonthlyIncome), 2)                                              AS Avg_Monthly_Income,
    ROUND(AVG(f.YearsAtCompany), 2)                                             AS Avg_Tenure_Years
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_DEPARTMENT_ROLE d ON f.DeptRoleKey = d.DeptRoleKey
GROUP BY d.Department;

CREATE OR REPLACE VIEW VW_ATTRITION_BY_TENURE_BAND AS
SELECT
    t.TenureBandKey,
    t.TenureBand,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.MonthlyIncome), 2)                                              AS Avg_Monthly_Income
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_TENURE_BAND t ON f.TenureBandKey = t.TenureBandKey
GROUP BY t.TenureBandKey, t.TenureBand;

CREATE OR REPLACE VIEW VW_ATTRITION_BY_SALARY_BAND AS
SELECT
    s.SalaryBandKey,
    s.SalaryBand,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.YearsAtCompany), 2)                                             AS Avg_Tenure_Years
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_SALARY_BAND s ON f.SalaryBandKey = s.SalaryBandKey
GROUP BY s.SalaryBandKey, s.SalaryBand;

CREATE OR REPLACE VIEW VW_ATTRITION_DEPT_ROLE_GENDER AS
SELECT
    d.Department,
    d.JobRole,
    e.Gender,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.MonthlyIncome), 2)                                              AS Avg_Monthly_Income
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_DEPARTMENT_ROLE d ON f.DeptRoleKey = d.DeptRoleKey
INNER JOIN DIM_EMPLOYEE e        ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY d.Department, d.JobRole, e.Gender;

SELECT * FROM VW_HR_KPI_SUMMARY;
SELECT * FROM VW_ATTRITION_BY_DEPARTMENT ORDER BY Attrition_Rate_Pct DESC;
SELECT * FROM VW_ATTRITION_BY_TENURE_BAND ORDER BY TenureBandKey ASC;
SELECT * FROM VW_ATTRITION_BY_SALARY_BAND ORDER BY SalaryBandKey ASC;

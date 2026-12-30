-- ============================================================================
-- Employee Attrition Analysis — Script 03: Oracle Analytical Queries
-- ============================================================================

-- QUERY 0: Row Counts Across All 5 Star-Schema Tables
SELECT 'DIM_EMPLOYEE'            AS Table_Name, COUNT(*) AS Row_Count FROM DIM_EMPLOYEE
UNION ALL
SELECT 'DIM_DEPARTMENT_ROLE'     AS Table_Name, COUNT(*) AS Row_Count FROM DIM_DEPARTMENT_ROLE
UNION ALL
SELECT 'DIM_TENURE_BAND'         AS Table_Name, COUNT(*) AS Row_Count FROM DIM_TENURE_BAND
UNION ALL
SELECT 'DIM_SALARY_BAND'         AS Table_Name, COUNT(*) AS Row_Count FROM DIM_SALARY_BAND
UNION ALL
SELECT 'FACT_EMPLOYEE_ATTRITION' AS Table_Name, COUNT(*) AS Row_Count FROM FACT_EMPLOYEE_ATTRITION;

-- QUERY 1: Overall Company KPIs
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

-- QUERY 2: Attrition Rate by Department
SELECT
    d.Department,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.MonthlyIncome), 2)                                              AS Avg_Monthly_Income,
    ROUND(AVG(f.YearsAtCompany), 2)                                             AS Avg_Tenure_Years
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_DEPARTMENT_ROLE d ON f.DeptRoleKey = d.DeptRoleKey
GROUP BY d.Department
ORDER BY Attrition_Rate_Pct DESC;

-- QUERY 3: Attrition Rate by Tenure Band
SELECT
    t.TenureBandKey,
    t.TenureBand,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.MonthlyIncome), 2)                                              AS Avg_Monthly_Income
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_TENURE_BAND t ON f.TenureBandKey = t.TenureBandKey
GROUP BY t.TenureBandKey, t.TenureBand
ORDER BY t.TenureBandKey ASC;

-- QUERY 4: Attrition Rate by Salary Band
SELECT
    s.SalaryBandKey,
    s.SalaryBand,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.YearsAtCompany), 2)                                             AS Avg_Tenure_Years
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_SALARY_BAND s ON f.SalaryBandKey = s.SalaryBandKey
GROUP BY s.SalaryBandKey, s.SalaryBand
ORDER BY s.SalaryBandKey ASC;

-- QUERY 5: Drill-Down — Attrition by Department and JobRole
SELECT
    d.Department,
    d.JobRole,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct,
    ROUND(AVG(f.MonthlyIncome), 2)                                              AS Avg_Monthly_Income
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_DEPARTMENT_ROLE d ON f.DeptRoleKey = d.DeptRoleKey
GROUP BY d.Department, d.JobRole
ORDER BY d.Department ASC, Attrition_Rate_Pct DESC;

-- QUERY 6: Attrition by OverTime Status
SELECT
    OverTime,
    COUNT(EmployeeNumber)                                                       AS Headcount,
    SUM(AttritionFlag)                                                          AS Attrition_Count,
    ROUND(SUM(AttritionFlag) * 100.0 / NULLIF(COUNT(EmployeeNumber), 0), 2)     AS Attrition_Rate_Pct
FROM FACT_EMPLOYEE_ATTRITION
GROUP BY OverTime
ORDER BY Attrition_Rate_Pct DESC;

-- QUERY 7: Attrition by Department and Gender
SELECT
    d.Department,
    e.Gender,
    COUNT(f.EmployeeNumber)                                                     AS Headcount,
    SUM(f.AttritionFlag)                                                        AS Attrition_Count,
    ROUND(SUM(f.AttritionFlag) * 100.0 / NULLIF(COUNT(f.EmployeeNumber), 0), 2) AS Attrition_Rate_Pct
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_DEPARTMENT_ROLE d ON f.DeptRoleKey = d.DeptRoleKey
INNER JOIN DIM_EMPLOYEE e        ON f.EmployeeNumber = e.EmployeeNumber
GROUP BY d.Department, e.Gender
ORDER BY d.Department ASC, e.Gender ASC;

-- QUERY 8: SQL Verification of Key Test Cases
SELECT
    COUNT(CASE WHEN YearsAtCompany IS NULL OR YearsAtCompany < 0 THEN 1 END)    AS Invalid_Tenure_Rows,
    COUNT(CASE WHEN SalaryOutlierFlag = 'Yes' THEN 1 END)                       AS Salary_Outlier_Rows
FROM FACT_EMPLOYEE_ATTRITION;

SELECT
    d.Department,
    COUNT(f.EmployeeNumber) AS Headcount
FROM FACT_EMPLOYEE_ATTRITION f
INNER JOIN DIM_DEPARTMENT_ROLE d ON f.DeptRoleKey = d.DeptRoleKey
GROUP BY d.Department
HAVING COUNT(f.EmployeeNumber) = 1;

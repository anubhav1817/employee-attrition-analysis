# Data Model & Star-Schema Diagram — Employee Attrition Analysis

## 1. Modeling Choice: Why a Star Schema?
Instead of keeping all 38 columns inside one flat table, we decomposed the cleaned IBM HR dataset into a **Star Schema** consisting of **1 Fact Table** and **4 Dimension Tables**:
- **Cleaner SQL queries & views:** Joins cleanly on integer keys (`DeptRoleKey`, `TenureBandKey`, `SalaryBandKey`) and enforces relational integrity via Primary Key (`PK`) and Foreign Key (`FK`) constraints in Oracle SQL.
- **Native Power BI performance & sorting:** Dimension lookup tables (`DIM_TENURE_BAND`, `DIM_SALARY_BAND`) allow exact chronological/pay-tier sorting (`Sort by Column`), while `DIM_DEPARTMENT_ROLE` provides a clean single-table **`Department -> JobRole`** drill-down hierarchy and **`Department`** slicer.
- **Zero data loss:** All `1,470` employee records and `237` attrition cases reconcile 100% with `data/processed/hr_attrition_clean.csv`.

---

## 2. Visual Star-Schema Diagram

![Star Schema Data Model](../assets/star_schema_diagram.png)

### Interactive ER / Star-Schema Diagram (Mermaid — Renders Live on GitHub)

```mermaid
erDiagram
    DIM_EMPLOYEE ||--|| FACT_EMPLOYEE_ATTRITION : "EmployeeNumber (1:1 snapshot)"
    DIM_DEPARTMENT_ROLE ||--o{ FACT_EMPLOYEE_ATTRITION : "DeptRoleKey (1:N)"
    DIM_TENURE_BAND ||--o{ FACT_EMPLOYEE_ATTRITION : "TenureBandKey (1:N)"
    DIM_SALARY_BAND ||--o{ FACT_EMPLOYEE_ATTRITION : "SalaryBandKey (1:N)"

    DIM_EMPLOYEE {
        NUMBER EmployeeNumber PK
        NUMBER Age
        VARCHAR2 Gender
        VARCHAR2 MaritalStatus
        NUMBER Education
        VARCHAR2 EducationField
        NUMBER DistanceFromHome
    }

    DIM_DEPARTMENT_ROLE {
        NUMBER DeptRoleKey PK
        VARCHAR2 Department
        VARCHAR2 JobRole
    }

    DIM_TENURE_BAND {
        NUMBER TenureBandKey PK
        VARCHAR2 TenureBand
        NUMBER MinYears
        NUMBER MaxYears
    }

    DIM_SALARY_BAND {
        NUMBER SalaryBandKey PK
        VARCHAR2 SalaryBand
        NUMBER MinIncome
        NUMBER MaxIncome
    }

    FACT_EMPLOYEE_ATTRITION {
        NUMBER EmployeeNumber PK, FK
        NUMBER DeptRoleKey FK
        NUMBER TenureBandKey FK
        NUMBER SalaryBandKey FK
        VARCHAR2 Attrition
        NUMBER AttritionFlag
        NUMBER MonthlyIncome
        NUMBER DailyRate
        NUMBER HourlyRate
        NUMBER MonthlyRate
        NUMBER PercentSalaryHike
        VARCHAR2 SalaryOutlierFlag
        NUMBER YearsAtCompany
        NUMBER TotalWorkingYears
        NUMBER YearsInCurrentRole
        NUMBER YearsSinceLastPromotion
        NUMBER YearsWithCurrManager
        NUMBER NumCompaniesWorked
        NUMBER JobLevel
        NUMBER StockOptionLevel
        NUMBER TrainingTimesLastYear
        VARCHAR2 BusinessTravel
        VARCHAR2 OverTime
        NUMBER EnvironmentSatisfaction
        NUMBER JobInvolvement
        NUMBER JobSatisfaction
        NUMBER PerformanceRating
        NUMBER RelationshipSatisfaction
        NUMBER WorkLifeBalance
    }
```

---

## 3. Table & Relationship Summary

| Table Name | Role | Row Count | Primary Key (PK) | Foreign Keys (FK) | Cardinality to Fact |
| :--- | :--- | :---: | :--- | :--- | :---: |
| `FACT_EMPLOYEE_ATTRITION` | Fact | 1,470 | `EmployeeNumber` | `EmployeeNumber`, `DeptRoleKey`, `TenureBandKey`, `SalaryBandKey` | Center |
| `DIM_EMPLOYEE` | Dimension | 1,470 | `EmployeeNumber` | None | `1:1` (snapshot) |
| `DIM_DEPARTMENT_ROLE` | Dimension | 11 | `DeptRoleKey` | None | `1:N` |
| `DIM_TENURE_BAND` | Dimension | 4 | `TenureBandKey` | None | `1:N` |
| `DIM_SALARY_BAND` | Dimension | 4 | `SalaryBandKey` | None | `1:N` |

---

## 4. Handling Real-World Dataset Nuances
- **Shared `JobRole` across Departments:** In the IBM HR dataset, the `Manager` role appears in `Sales`, `Research & Development`, and `Human Resources`. Grouping `(Department, JobRole)` into `DIM_DEPARTMENT_ROLE` avoids ambiguous many-to-many joins and supports a clean Power BI drill-down hierarchy (`Department -> JobRole`).
- **Single-Snapshot Grain:** Each employee appears once (`EmployeeNumber` is unique). Separating demographics into `DIM_EMPLOYEE` keeps the schema ready to scale to `1:N` if quarterly or annual HR snapshots are added later.

-- ============================================================================
-- Employee Attrition Analysis — Script 01: Oracle DDL (Star Schema Tables)
-- ============================================================================

CREATE TABLE DIM_EMPLOYEE (
    EmployeeNumber    NUMBER(10)    NOT NULL,
    Age               NUMBER(3)     NOT NULL,
    Gender            VARCHAR2(20)  NOT NULL,
    MaritalStatus     VARCHAR2(20)  NOT NULL,
    Education         NUMBER(2)     NOT NULL,
    EducationField    VARCHAR2(50)  NOT NULL,
    DistanceFromHome  NUMBER(4)     NOT NULL,
    CONSTRAINT pk_dim_employee PRIMARY KEY (EmployeeNumber),
    CONSTRAINT chk_emp_age     CHECK (Age >= 18)
);

CREATE TABLE DIM_DEPARTMENT_ROLE (
    DeptRoleKey       NUMBER(5)     NOT NULL,
    Department        VARCHAR2(50)  NOT NULL,
    JobRole           VARCHAR2(60)  NOT NULL,
    CONSTRAINT pk_dim_dept_role PRIMARY KEY (DeptRoleKey),
    CONSTRAINT uq_dept_jobrole  UNIQUE (Department, JobRole)
);

CREATE TABLE DIM_TENURE_BAND (
    TenureBandKey     NUMBER(2)     NOT NULL,
    TenureBand        VARCHAR2(30)  NOT NULL,
    MinYears          NUMBER(3)     NOT NULL,
    MaxYears          NUMBER(3)     NOT NULL,
    CONSTRAINT pk_dim_tenure_band PRIMARY KEY (TenureBandKey)
);

CREATE TABLE DIM_SALARY_BAND (
    SalaryBandKey     NUMBER(2)     NOT NULL,
    SalaryBand        VARCHAR2(30)  NOT NULL,
    MinIncome         NUMBER(10)    NOT NULL,
    MaxIncome         NUMBER(10)    NOT NULL,
    CONSTRAINT pk_dim_salary_band PRIMARY KEY (SalaryBandKey)
);

CREATE TABLE FACT_EMPLOYEE_ATTRITION (
    EmployeeNumber            NUMBER(10)    NOT NULL,
    DeptRoleKey               NUMBER(5)     NOT NULL,
    TenureBandKey             NUMBER(2)     NOT NULL,
    SalaryBandKey             NUMBER(2)     NOT NULL,
    Attrition                 VARCHAR2(5)   NOT NULL,
    AttritionFlag             NUMBER(1)     NOT NULL,
    MonthlyIncome             NUMBER(10)    NOT NULL,
    DailyRate                 NUMBER(10)    NOT NULL,
    HourlyRate                NUMBER(10)    NOT NULL,
    MonthlyRate               NUMBER(10)    NOT NULL,
    PercentSalaryHike         NUMBER(5)     NOT NULL,
    SalaryOutlierFlag         VARCHAR2(5)   NOT NULL,
    YearsAtCompany            NUMBER(3)     NOT NULL,
    TotalWorkingYears         NUMBER(3)     NOT NULL,
    YearsInCurrentRole        NUMBER(3)     NOT NULL,
    YearsSinceLastPromotion   NUMBER(3)     NOT NULL,
    YearsWithCurrManager      NUMBER(3)     NOT NULL,
    NumCompaniesWorked        NUMBER(3)     NOT NULL,
    JobLevel                  NUMBER(2)     NOT NULL,
    StockOptionLevel          NUMBER(2)     NOT NULL,
    TrainingTimesLastYear     NUMBER(2)     NOT NULL,
    BusinessTravel            VARCHAR2(30)  NOT NULL,
    OverTime                  VARCHAR2(5)   NOT NULL,
    EnvironmentSatisfaction   NUMBER(2)     NOT NULL,
    JobInvolvement            NUMBER(2)     NOT NULL,
    JobSatisfaction           NUMBER(2)     NOT NULL,
    PerformanceRating         NUMBER(2)     NOT NULL,
    RelationshipSatisfaction  NUMBER(2)     NOT NULL,
    WorkLifeBalance           NUMBER(2)     NOT NULL,
    CONSTRAINT pk_fact_emp_attrition PRIMARY KEY (EmployeeNumber),
    CONSTRAINT fk_fact_employee      FOREIGN KEY (EmployeeNumber) REFERENCES DIM_EMPLOYEE (EmployeeNumber),
    CONSTRAINT fk_fact_dept_role     FOREIGN KEY (DeptRoleKey)    REFERENCES DIM_DEPARTMENT_ROLE (DeptRoleKey),
    CONSTRAINT fk_fact_tenure_band   FOREIGN KEY (TenureBandKey)  REFERENCES DIM_TENURE_BAND (TenureBandKey),
    CONSTRAINT fk_fact_salary_band   FOREIGN KEY (SalaryBandKey)  REFERENCES DIM_SALARY_BAND (SalaryBandKey),
    CONSTRAINT chk_attrition_val     CHECK (Attrition IN ('Yes', 'No')),
    CONSTRAINT chk_attrition_flag    CHECK (AttritionFlag IN (0, 1)),
    CONSTRAINT chk_years_non_neg     CHECK (YearsAtCompany >= 0),
    CONSTRAINT chk_income_positive   CHECK (MonthlyIncome > 0)
);

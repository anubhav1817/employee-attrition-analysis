# Verification & Cross-Tool Reconciliation Report

## 1. Manual Attrition-Rate Verification (Raw Kaggle CSV)
- **Source File:** `data/raw/WA_Fn-UseC_-HR-Employee-Attrition.csv`
- **Total Employee Rows:** `1,470`
- **Employees Who Left (`Attrition = 'Yes'`):** `237`
- **Active Employees (`Attrition = 'No'`):** `1,233`
- **Check Sum:** `237 + 1233 = 1470`
- **Manual Formula:** `237 / 1470 * 100 = 16.1224%` -> **`16.12%`**

## 2. Overall Company KPIs Reconciliation

| KPI | Raw Manual Check | Python (Star Schema) | Oracle SQL (`VW_HR_KPI_SUMMARY`) | Interactive Dashboard |
| :--- | :---: | :---: | :---: | :---: |
| Total Headcount | 1,470 | 1,470 | 1,470 | Verified (Exact Match) |
| Attrition Count | 237 | 237 | 237 | Verified (Exact Match) |
| Active Employees | 1,233 | 1,233 | 1,233 | Verified (Exact Match) |
| Attrition Rate (%) | 16.12% | 16.12% | 16.12% | Verified (Exact Match) |
| Retention Rate (%) | 83.88% | 83.88% | 83.88% | Verified (Exact Match) |
| Avg Monthly Income | $6,502.93 | $6,502.93 | $6,502.93 | Verified (Exact Match) |
| Median Monthly Income | — | $4,919.00 | $4,919.00 | Verified (Exact Match) |
| Avg Tenure (Years) | 7.01 | 7.01 | 7.01 | Verified (Exact Match) |

## 3. Attrition by Department (`VW_ATTRITION_BY_DEPARTMENT`)
| Department | Headcount | Attrition Count | Raw Manual (%) | Python Star Schema (%) | Oracle SQL (%) | Dashboard (%) | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Sales | 446 | 92 | 20.63% | 20.63% | 20.63% | Verified (Exact Match) | Verified (All 4 Match) |
| Human Resources | 63 | 12 | 19.05% | 19.05% | 19.05% | Verified (Exact Match) | Verified (All 4 Match) |
| Research & Development | 961 | 133 | 13.84% | 13.84% | 13.84% | Verified (Exact Match) | Verified (All 4 Match) |

## 4. Attrition by Tenure Band (`VW_ATTRITION_BY_TENURE_BAND`)
| TenureBand | Headcount | Attrition Count | Raw Manual (%) | Python Star Schema (%) | Oracle SQL (%) | Dashboard (%) | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 0-2 Years | 342 | 102 | 29.82% | 29.82% | 29.82% | Verified (Exact Match) | Verified (All 4 Match) |
| 3-5 Years | 434 | 60 | 13.82% | 13.82% | 13.82% | Verified (Exact Match) | Verified (All 4 Match) |
| 6-10 Years | 448 | 55 | 12.28% | 12.28% | 12.28% | Verified (Exact Match) | Verified (All 4 Match) |
| 11+ Years | 246 | 20 | 8.13% | 8.13% | 8.13% | Verified (Exact Match) | Verified (All 4 Match) |

## 5. Attrition by Salary Band (`VW_ATTRITION_BY_SALARY_BAND`)
| SalaryBand | Headcount | Attrition Count | Raw Manual (%) | Python Star Schema (%) | Oracle SQL (%) | Dashboard (%) | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Under $3,000 | 395 | 113 | 28.61% | 28.61% | 28.61% | Verified (Exact Match) | Verified (All 4 Match) |
| $3,000 - $5,999 | 519 | 66 | 12.72% | 12.72% | 12.72% | Verified (Exact Match) | Verified (All 4 Match) |
| $6,000 - $9,999 | 275 | 33 | 12.00% | 12.00% | 12.00% | Verified (Exact Match) | Verified (All 4 Match) |
| $10,000+ | 281 | 25 | 8.90% | 8.90% | 8.90% | Verified (Exact Match) | Verified (All 4 Match) |

## 6. Rounding & Reconciliation Notes
- **Exact Count Match:** Every headcount and attrition count matches **100%** across Raw CSV, Python, and Oracle SQL.
- **Rounding Tolerance:** `±0.01%` allowed only on `.xx5` rounding boundaries between Python (round-half-to-even) and Oracle SQL / Power BI (round-half-up).
- **Power BI Reconciliation:** Updated in Phase 7 using the Mac-native interactive dashboard built directly from the Star Schema CSVs.

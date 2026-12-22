"""
Generates a clean visual Star Schema diagram (assets/star_schema_diagram.png)
for the Employee Attrition Analysis data model.
"""

import os
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def draw_table_box(ax, x, y, width, height, title, lines, header_color, body_color):
    """Draw a rounded database table box with a colored title bar and column list."""
    # Outer table body box
    body = FancyBboxPatch(
        (x, y), width, height,
        boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor=body_color, edgecolor=header_color, linewidth=1.8
    )
    ax.add_patch(body)

    # Header bar at the top of the box
    header_h = 4.6
    header = FancyBboxPatch(
        (x, y + height - header_h), width, header_h,
        boxstyle="round,pad=0.3,rounding_size=1.2",
        facecolor=header_color, edgecolor=header_color, linewidth=1.0
    )
    ax.add_patch(header)

    # Table title text
    ax.text(
        x + width / 2, y + height - header_h / 2,
        title, color="white", fontsize=9.5, fontweight="bold",
        ha="center", va="center", family="sans-serif"
    )

    # Column lines inside body
    start_y = y + height - header_h - 2.3
    line_gap = 2.65
    for idx, line in enumerate(lines):
        is_key = line.startswith("PK") or line.startswith("FK")
        ax.text(
            x + 1.2, start_y - idx * line_gap,
            line,
            color="#1b263b" if is_key else "#333333",
            fontsize=8.2,
            fontweight="bold" if is_key else "normal",
            ha="left", va="top", family="monospace"
        )


def draw_connector(ax, x1, y1, x2, y2, left_label, right_label):
    """Draw a straight relationship line with cardinality labels near each end."""
    ax.plot([x1, x2], [y1, y2], color="#415a77", linewidth=2.0, zorder=1)
    # Position cardinality labels slightly inset from the endpoints
    lx = x1 + (x2 - x1) * 0.14
    ly = y1 + (y2 - y1) * 0.14 + 1.6
    rx = x1 + (x2 - x1) * 0.84
    ry = y1 + (y2 - y1) * 0.84 + 1.6
    ax.text(lx, ly, left_label, fontsize=9, fontweight="bold", color="#d62828", ha="center")
    ax.text(rx, ry, right_label, fontsize=9, fontweight="bold", color="#d62828", ha="center")


def main():
    os.makedirs("assets", exist_ok=True)
    fig, ax = plt.subplots(figsize=(15, 8.5))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")

    # Diagram title and subtitle
    ax.text(
        50, 96.5, "Employee Attrition Analysis — Star Schema Data Model",
        fontsize=15, fontweight="bold", color="#0d1b2a", ha="center", va="center"
    )
    ax.text(
        50, 93.0, "Grain: 1 Row per Employee (1,470 rows)  |  1 Fact Table + 4 Dimension Tables",
        fontsize=10, color="#415a77", ha="center", va="center"
    )

    # Center FACT table
    fact_lines = [
        "PK,FK EmployeeNumber",
        "FK    DeptRoleKey",
        "FK    TenureBandKey",
        "FK    SalaryBandKey",
        "----------------------------",
        "      Attrition (Yes/No)",
        "      AttritionFlag (1/0)",
        "      MonthlyIncome, DailyRate",
        "      HourlyRate, MonthlyRate",
        "      PercentSalaryHike",
        "      SalaryOutlierFlag",
        "      YearsAtCompany",
        "      TotalWorkingYears",
        "      YearsInCurrentRole",
        "      YearsSinceLastPromotion",
        "      YearsWithCurrManager",
        "      NumCompaniesWorked",
        "      JobLevel, StockOptionLevel",
        "      TrainingTimesLastYear",
        "      BusinessTravel, OverTime",
        "      JobSatisfaction (1-4)",
        "      WorkLifeBalance (1-4)",
        "      Environment/Rel. Sat.,",
        "      JobInvolvement, PerfRating",
    ]
    draw_table_box(
        ax, x=35, y=13, width=30, height=74,
        title="FACT_EMPLOYEE_ATTRITION (1,470)",
        lines=fact_lines, header_color="#1d3557", body_color="#f1f5f9"
    )

    # Top-Left DIM_EMPLOYEE
    draw_table_box(
        ax, x=2, y=54, width=26, height=31,
        title="DIM_EMPLOYEE (1,470)",
        lines=[
            "PK EmployeeNumber",
            "-------------------------",
            "   Age",
            "   Gender  [Slicer]",
            "   MaritalStatus",
            "   Education",
            "   EducationField",
            "   DistanceFromHome",
        ],
        header_color="#2a9d8f", body_color="#f0fdfa"
    )

    # Bottom-Left DIM_DEPARTMENT_ROLE
    draw_table_box(
        ax, x=2, y=16, width=26, height=24,
        title="DIM_DEPARTMENT_ROLE (11)",
        lines=[
            "PK DeptRoleKey",
            "-------------------------",
            "   Department  [Slicer]",
            "   JobRole     [Drill-Down]",
        ],
        header_color="#2a9d8f", body_color="#f0fdfa"
    )

    # Top-Right DIM_TENURE_BAND
    draw_table_box(
        ax, x=72, y=54, width=26, height=26,
        title="DIM_TENURE_BAND (4)",
        lines=[
            "PK TenureBandKey (1-4)",
            "-------------------------",
            "   TenureBand",
            "   MinYears",
            "   MaxYears",
        ],
        header_color="#2a9d8f", body_color="#f0fdfa"
    )

    # Bottom-Right DIM_SALARY_BAND
    draw_table_box(
        ax, x=72, y=16, width=26, height=26,
        title="DIM_SALARY_BAND (4)",
        lines=[
            "PK SalaryBandKey (1-4)",
            "-------------------------",
            "   SalaryBand",
            "   MinIncome",
            "   MaxIncome",
        ],
        header_color="#2a9d8f", body_color="#f0fdfa"
    )

    # Relationship connectors (Dimension -> Fact)
    draw_connector(ax, 28.4, 70, 34.6, 70, "1", "1 (1:N*)")
    draw_connector(ax, 28.4, 28, 34.6, 28, "1", "N")
    draw_connector(ax, 65.4, 67, 71.6, 67, "N", "1")
    draw_connector(ax, 65.4, 29, 71.6, 29, "N", "1")

    # Footer note
    ax.text(
        50, 5.5,
        "*DIM_EMPLOYEE to FACT_EMPLOYEE_ATTRITION is 1:1 in a single HR snapshot (designed as 1:N for future multi-period snapshots).",
        fontsize=8.5, color="#555555", ha="center", va="center", style="italic"
    )

    output_path = "assets/star_schema_diagram.png"
    plt.tight_layout()
    plt.savefig(output_path, dpi=200, bbox_inches="tight", facecolor="white")
    plt.close()
    print("Saved Star Schema diagram to:", output_path)


if __name__ == "__main__":
    main()

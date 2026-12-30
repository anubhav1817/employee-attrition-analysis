"""Phase 8: Generates 4 executive insight charts from the Star Schema CSVs."""
import os
import pandas as pd
import matplotlib.pyplot as plt

os.makedirs("assets", exist_ok=True)
star = "data/processed/star_schema"

fact = pd.read_csv(f"{star}/fact_employee_attrition.csv")
dept = pd.read_csv(f"{star}/dim_department_role.csv")
ten = pd.read_csv(f"{star}/dim_tenure_band.csv")
sal = pd.read_csv(f"{star}/dim_salary_band.csv")

df = (
    fact.merge(dept, on="DeptRoleKey")
        .merge(ten, on="TenureBandKey")
        .merge(sal, on="SalaryBandKey")
)

baseline = (df["AttritionFlag"].sum() / len(df)) * 100.0
plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]


def summarize(group_cols, sort_col, ascending=False):
    g = df.groupby(group_cols, as_index=False).agg(
        Headcount=("EmployeeNumber", "count"),
        Left=("AttritionFlag", "sum"),
    )
    g["Rate"] = (g["Left"] / g["Headcount"]) * 100.0
    return g.sort_values(sort_col, ascending=ascending).reset_index(drop=True)


def save_vbar(data, x_col, title, xlabel, out_file, ylim_pad=8):
    colors = ["#e63946" if r > baseline else "#2a9d8f" for r in data["Rate"]]
    fig, ax = plt.subplots(figsize=(8, 4.8))
    bars = ax.bar(data[x_col], data["Rate"], color=colors, width=0.58)
    ax.axhline(baseline, color="#1d3557", linestyle="--", linewidth=1.4, label=f"Company Avg ({baseline:.2f}%)")
    for bar, (_, row) in zip(bars, data.iterrows()):
        lbl = f"{row['Rate']:.2f}%\n({int(row['Left'])}/{int(row['Headcount'])})"
        ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.8, lbl, ha="center", va="bottom", fontsize=9, fontweight="bold", color="#1d3557")
    ax.set_title(title, fontsize=13, fontweight="bold", color="#1d3557", pad=12)
    ax.set_xlabel(xlabel, fontsize=10, color="#333")
    ax.set_ylabel("Attrition Rate (%)", fontsize=10, color="#333")
    ax.set_ylim(0, data["Rate"].max() + ylim_pad)
    ax.grid(axis="y", linestyle=":", alpha=0.5)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper right")
    plt.tight_layout()
    plt.savefig(out_file, dpi=180, facecolor="white")
    plt.close()


# Chart 1: OverTime
ot_df = summarize(["OverTime"], "Rate", ascending=False)
save_vbar(ot_df, "OverTime", "Insight 1: OverTime Employees Leave at Nearly 3x the Rate", "Works OverTime?", "assets/insight_01_overtime.png", ylim_pad=9)

# Chart 2: Tenure Band (chronological order 1..4)
ten_df = summarize(["TenureBandKey", "TenureBand"], "TenureBandKey", ascending=True)
save_vbar(ten_df, "TenureBand", "Insight 2: Early-Tenure Employees (0-2 Years) Face Highest Turnover", "Tenure Band", "assets/insight_02_tenure_band.png", ylim_pad=9)

# Chart 3: Salary Band (pay-tier order 1..4)
sal_df = summarize(["SalaryBandKey", "SalaryBand"], "SalaryBandKey", ascending=True)
save_vbar(sal_df, "SalaryBand", "Insight 3: Under-$3,000 Salary Band Drives Disproportionate Attrition", "Monthly Income Band (USD)", "assets/insight_03_salary_band.png", ylim_pad=9)

# Chart 4: JobRole Horizontal Bar Chart
role_df = summarize(["JobRole"], "Rate", ascending=True)
colors = ["#e63946" if r > baseline else "#2a9d8f" for r in role_df["Rate"]]
fig, ax = plt.subplots(figsize=(9, 5.4))
bars = ax.barh(role_df["JobRole"], role_df["Rate"], color=colors, height=0.65)
ax.axvline(baseline, color="#1d3557", linestyle="--", linewidth=1.4, label=f"Company Avg ({baseline:.2f}%)")
for bar, (_, row) in zip(bars, role_df.iterrows()):
    lbl = f" {row['Rate']:.2f}% ({int(row['Left'])}/{int(row['Headcount'])})"
    ax.text(bar.get_width() + 0.4, bar.get_y() + bar.get_height() / 2, lbl, va="center", ha="left", fontsize=8.8, fontweight="bold", color="#1d3557")
ax.set_title("Insight 4: Attrition Hotspots Concentrate in Sales & Lab Roles", fontsize=13, fontweight="bold", color="#1d3557", pad=12)
ax.set_xlabel("Attrition Rate (%)", fontsize=10, color="#333")
ax.set_xlim(0, role_df["Rate"].max() + 12)
ax.grid(axis="x", linestyle=":", alpha=0.5)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="lower right")
plt.tight_layout()
plt.savefig("assets/insight_04_jobrole_hotspots.png", dpi=180, facecolor="white")
plt.close()

print("Generated 4 insight charts in assets/:")
for f in sorted(os.listdir("assets")):
    if f.startswith("insight_"):
        print("  -", f)

"""
Generates two compact, Oracle APEX-friendly load scripts (< 250 KB each):
  - sql/02a_load_dims.sql : All 4 Dimension tables (loaded first)
  - sql/02b_load_fact.sql : Central Fact table (loaded second)
"""

import os
import pandas as pd


def format_oracle_value(val):
    if pd.isna(val):
        return "NULL"
    if isinstance(val, (int, float)) and not isinstance(val, bool):
        if float(val).is_integer():
            return str(int(val))
        return str(val)
    text = str(val).replace("'", "''")
    text = text.replace("&", "' || CHR(38) || '")
    return f"'{text}'"


def write_compact_inserts(output_sql, table_list):
    """Write compact INSERT INTO table VALUES (...) statements to keep file size small."""
    total_rows = 0
    with open(output_sql, "w", encoding="utf-8") as sql_file:
        sql_file.write(f"-- Auto-generated compact Oracle load script: {output_sql}\n\n")
        for table_name, csv_path in table_list:
            df = pd.read_csv(csv_path)
            sql_file.write(f"-- Loading {table_name} ({len(df)} rows)\n")
            for row_num, (_, row) in enumerate(df.iterrows(), start=1):
                values_str = ", ".join([format_oracle_value(row[col]) for col in df.columns])
                sql_file.write(f"INSERT INTO {table_name} VALUES ({values_str});\n")
                if row_num % 500 == 0:
                    sql_file.write("COMMIT;\n")
            sql_file.write("COMMIT;\n\n")
            total_rows += len(df)
    size_kb = os.path.getsize(output_sql) / 1024
    print(f"Saved {output_sql:26s} -> {total_rows:4d} INSERTs ({size_kb:.1f} KB)")


def main():
    os.makedirs("sql", exist_ok=True)

    dim_tables = [
        ("DIM_EMPLOYEE", "data/processed/star_schema/dim_employee.csv"),
        ("DIM_DEPARTMENT_ROLE", "data/processed/star_schema/dim_department_role.csv"),
        ("DIM_TENURE_BAND", "data/processed/star_schema/dim_tenure_band.csv"),
        ("DIM_SALARY_BAND", "data/processed/star_schema/dim_salary_band.csv"),
    ]
    fact_tables = [
        ("FACT_EMPLOYEE_ATTRITION", "data/processed/star_schema/fact_employee_attrition.csv"),
    ]

    write_compact_inserts("sql/02a_load_dims.sql", dim_tables)
    write_compact_inserts("sql/02b_load_fact.sql", fact_tables)


if __name__ == "__main__":
    main()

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


def write_inserts_for_table(sql_file, table_name, csv_path):
    df = pd.read_csv(csv_path)
    col_list = ", ".join(df.columns)
    sql_file.write(f"-- Loading {table_name} ({len(df)} rows)\n")
    for row_num, (_, row) in enumerate(df.iterrows(), start=1):
        values_str = ", ".join([format_oracle_value(row[col]) for col in df.columns])
        sql_file.write(f"INSERT INTO {table_name} ({col_list}) VALUES ({values_str});\n")
        if row_num % 500 == 0:
            sql_file.write("COMMIT;\n")
    sql_file.write("COMMIT;\n\n")
    return len(df)


def main():
    os.makedirs("sql", exist_ok=True)
    output_sql = "sql/02_load_data.sql"
    load_order = [
        ("DIM_EMPLOYEE", "data/processed/star_schema/dim_employee.csv"),
        ("DIM_DEPARTMENT_ROLE", "data/processed/star_schema/dim_department_role.csv"),
        ("DIM_TENURE_BAND", "data/processed/star_schema/dim_tenure_band.csv"),
        ("DIM_SALARY_BAND", "data/processed/star_schema/dim_salary_band.csv"),
        ("FACT_EMPLOYEE_ATTRITION", "data/processed/star_schema/fact_employee_attrition.csv"),
    ]
    total_rows = 0
    with open(output_sql, "w", encoding="utf-8") as sql_file:
        sql_file.write("-- Employee Attrition Analysis — Script 02: Oracle Data Load (INSERT DML)\n\n")
        for table_name, csv_path in load_order:
            count = write_inserts_for_table(sql_file, table_name, csv_path)
            total_rows += count
            print(f"  Generated {count:4d} INSERTs for {table_name}")
    print(f"Saved {output_sql} ({total_rows} total INSERTs)")


if __name__ == "__main__":
    main()

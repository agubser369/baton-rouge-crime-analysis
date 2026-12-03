
# Baton Rouge Crime Data ETL Pipeline
# Extract, transform, validate, and load crime incident data.

from pathlib import Path
import pandas as pd
import sqlite3


# ==================================================
# PROJECT PATHS
# ==================================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

RAW_DATA = (
    PROJECT_ROOT / "data/raw/"
    "Baton_Rouge_Police_Crime_Incidents_20260623.csv"
)

PROCESSED_DATA = (
    PROJECT_ROOT / "data/processed/cleaned_crime_data.csv"
)

DATABASE = PROJECT_ROOT / "database/crime_data.db"

REPORT = PROJECT_ROOT / "results/data_quality_report.md"


# ==================================================
# EXTRACT
# ==================================================

def extract_data():

    df = pd.read_csv(
        RAW_DATA,
        dtype={
            "INCIDENT NUMBER": "string",
            "CHARGE ID": "string",
            "ZIP CODE": "string",
            "NIBRS CODE": "string"
        },
        low_memory=False
    )

    print("Extraction complete.")
    print(f"Original records: {len(df):,}")
    print(f"Original columns: {len(df.columns)}")

    return df


# ==================================================
# TRANSFORM
# ==================================================

def transform_data(df):

    df = df.copy()

    # Record original data quality metrics
    original_rows = len(df)
    original_columns = len(df.columns)
    original_missing = int(df.isna().sum().sum())
    duplicate_rows = int(df.duplicated().sum())

    # Remove exact duplicate records
    df = df.drop_duplicates().copy()

    # Standardize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(" ", "_")
    )

    # Remove completely empty columns
    empty_columns = df.columns[
        df.isna().all()
    ].tolist()

    df = df.drop(columns=empty_columns)

    # Remove unnecessary whitespace
    for column in df.select_dtypes(
        include=["object", "string"]
    ).columns:

        df[column] = df[column].str.strip()
        df[column] = df[column].replace("", pd.NA)

    # Standardize date formats
    date_columns = [
        "charge_date",
        "report_date",
        "approved_date"
    ]

    invalid_dates = {}

    for column in date_columns:

        original_dates = df[column].notna()

        converted = pd.to_datetime(
            df[column],
            format="%m/%d/%Y %I:%M:%S %p",
            errors="coerce"
        )

        invalid_dates[column] = int(
            (original_dates & converted.isna()).sum()
        )

        df[column] = converted.dt.strftime(
            "%Y-%m-%d %H:%M:%S"
        )

    # Standardize ZIP codes
    df["zip_code"] = df["zip_code"].str.replace(
        r"\.0+$", "", regex=True
    )

    valid_zip = df["zip_code"].str.fullmatch(
        r"\d{1,5}", na=False
    )

    invalid_zip_codes = int(
        (df["zip_code"].notna() & ~valid_zip).sum()
    )

    df["zip_code"] = (
        df["zip_code"]
        .where(valid_zip)
        .str.zfill(5)
    )

    # Reset row index
    df = df.reset_index(drop=True)

    # Generate data quality metrics
    metrics = {
        "Original records": original_rows,
        "Original columns": original_columns,
        "Original missing values": original_missing,
        "Exact duplicate rows removed": duplicate_rows,
        "Empty columns removed": len(empty_columns),
        "Cleaned records": len(df),
        "Cleaned columns": len(df.columns),
        "Remaining missing values": int(
            df.isna().sum().sum()
        ),
        "Missing incident numbers": int(
            df["incident_number"].isna().sum()
        ),
        "Repeated charge IDs": int(
            df["charge_id"].dropna().duplicated().sum()
        ),
        "Invalid ZIP codes": invalid_zip_codes
    }

    for column, count in invalid_dates.items():
        metrics[f"Invalid {column} values"] = count

    # Validate record counts
    if len(df) != original_rows - duplicate_rows:
        raise ValueError("Record count validation failed.")

    print("\nTransformation complete.")
    print(f"Duplicates removed: {duplicate_rows:,}")
    print(f"Empty columns removed: {empty_columns}")
    print(f"Cleaned records: {len(df):,}")

    return df, metrics


# ==================================================
# LOAD
# ==================================================

def load_data(df):

    PROCESSED_DATA.parent.mkdir(
        parents=True, exist_ok=True
    )

    DATABASE.parent.mkdir(
        parents=True, exist_ok=True
    )

    # Export cleaned CSV
    df.to_csv(PROCESSED_DATA, index=False)

    # Load cleaned records into SQLite
    with sqlite3.connect(DATABASE) as conn:

        df.to_sql(
            "crime_incidents",
            conn,
            if_exists="replace",
            index=False
        )

        # Create a table with a generated primary key
        conn.execute("""
            DROP TABLE IF EXISTS crime_records
        """)

        conn.execute("""
            CREATE TABLE crime_records (
                record_id INTEGER PRIMARY KEY,
                incident_number TEXT,
                charge_id TEXT,
                charge_date TEXT,
                report_date TEXT,
                statute_category TEXT,
                district TEXT,
                neighborhood TEXT
            )
        """)

        conn.execute("""
            INSERT INTO crime_records (
                incident_number,
                charge_id,
                charge_date,
                report_date,
                statute_category,
                district,
                neighborhood
            )
            SELECT
                incident_number,
                charge_id,
                charge_date,
                report_date,
                statute_category,
                district,
                neighborhood
            FROM crime_incidents
        """)

        # Create an index for date-based queries
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_charge_date
            ON crime_records(charge_date)
        """)

        # Validate database record counts
        loaded_rows = conn.execute("""
            SELECT COUNT(*)
            FROM crime_incidents
        """).fetchone()[0]

        structured_rows = conn.execute("""
            SELECT COUNT(*)
            FROM crime_records
        """).fetchone()[0]

        if loaded_rows != len(df) or structured_rows != len(df):
            raise ValueError("Database validation failed.")

    print("\nLoading complete.")
    print(f"Database records loaded: {loaded_rows:,}")
    print("Database record count validation passed.")

    return loaded_rows


# ==================================================
# DATA QUALITY REPORT
# ==================================================

def generate_report(metrics):

    REPORT.parent.mkdir(
        parents=True, exist_ok=True
    )

    with open(REPORT, "w", encoding="utf-8") as file:

        file.write("# Data Quality Report\n\n")
        file.write("| Metric | Result |\n")
        file.write("|---|---:|\n")

        for metric, value in metrics.items():
            file.write(f"| {metric} | {value:,} |\n")

        file.write(
            "\nDatabase record count validation: PASSED\n"
        )

    print("\nData quality report generated.")


# ==================================================
# EXECUTE PIPELINE
# ==================================================

def main():

    print("BATON ROUGE CRIME DATA ETL PIPELINE\n")

    raw_df = extract_data()

    cleaned_df, metrics = transform_data(raw_df)

    metrics["Database records loaded"] = load_data(
        cleaned_df
    )

    generate_report(metrics)

    print("\nETL pipeline completed successfully.")


if __name__ == "__main__":
    main()

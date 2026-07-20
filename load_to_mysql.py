import os
from pathlib import Path

import pandas as pd
from sqlalchemy import create_engine, text

ROOT = Path(__file__).resolve().parent
CLEANED_DATA_PATH = ROOT / "data" / "bank_branch_performance_cleaned.csv"

DB_NAME = os.getenv("MYSQL_DB_NAME", "bank_branch_analytics")
DB_USER = os.getenv("MYSQL_USER", "root")
DB_PASSWORD = os.getenv("MYSQL_PASSWORD", "password")
DB_HOST = os.getenv("MYSQL_HOST", "localhost")
DB_PORT = os.getenv("MYSQL_PORT", "3306")


def build_url(database_name: str | None = None) -> str:
    db_name = database_name or DB_NAME
    return f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{db_name}"


def main():
    if not CLEANED_DATA_PATH.exists():
        raise FileNotFoundError(f"Cleaned data file not found: {CLEANED_DATA_PATH}")

    print("Loading cleaned data into MySQL...")
    df = pd.read_csv(CLEANED_DATA_PATH)

    # Make sure the month column is written as a DATE value in MySQL
    df["month"] = pd.to_datetime(df["month"]).dt.strftime("%Y-%m-%d")

    branches_df = (
        df[["branch_id", "branch_name", "city", "region"]]
        .drop_duplicates()
        .copy()
    )

    monthly_df = df[
        [
            "branch_id",
            "month",
            "transaction_count",
            "transaction_volume",
            "total_deposits",
            "deposit_growth_pct",
            "occupancy_cost",
            "headcount",
            "customer_satisfaction_score",
            "occupancy_cost_outlier",
        ]
    ].copy()

    base_url = f"mysql+mysqlconnector://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}"
    base_engine = create_engine(base_url)

    try:
        with base_engine.begin() as connection:
            connection.execute(text(f"CREATE DATABASE IF NOT EXISTS {DB_NAME}"))
    except Exception as exc:
        print("Could not connect to MySQL. Please confirm MySQL is running and update the connection values.")
        print(exc)
        return

    engine = create_engine(build_url(DB_NAME))

    with engine.begin() as connection:
        connection.execute(text("DROP TABLE IF EXISTS monthly_performance"))
        connection.execute(text("DROP TABLE IF EXISTS branches"))

        connection.execute(
            text(
                """
                CREATE TABLE branches (
                    branch_id VARCHAR(20) PRIMARY KEY,
                    branch_name VARCHAR(100),
                    city VARCHAR(50),
                    region VARCHAR(50)
                )
                """
            )
        )

        connection.execute(
            text(
                """
                CREATE TABLE monthly_performance (
                    branch_id VARCHAR(20),
                    month DATE,
                    transaction_count INT,
                    transaction_volume DECIMAL(14, 2),
                    total_deposits DECIMAL(14, 2),
                    deposit_growth_pct DECIMAL(8, 2),
                    occupancy_cost DECIMAL(14, 2),
                    headcount INT,
                    customer_satisfaction_score DECIMAL(4, 2),
                    occupancy_cost_outlier BOOLEAN,
                    PRIMARY KEY (branch_id, month),
                    CONSTRAINT fk_branch FOREIGN KEY (branch_id) REFERENCES branches(branch_id)
                )
                """
            )
        )

    branches_df.to_sql("branches", engine, if_exists="append", index=False, method="multi")
    monthly_df.to_sql(
        "monthly_performance",
        engine,
        if_exists="append",
        index=False,
        method="multi",
    )

    print("Data loading complete")
    print(f"Loaded {len(branches_df)} branches")
    print(f"Loaded {len(monthly_df)} monthly performance rows")


if __name__ == "__main__":
    main()

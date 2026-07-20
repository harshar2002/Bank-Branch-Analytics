from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent
RAW_DATA_PATH = ROOT / "data" / "bank_branch_performance_raw.csv"
CLEANED_DATA_PATH = ROOT / "data" / "bank_branch_performance_cleaned.csv"
LOG_PATH = ROOT / "data" / "cleaning_log.txt"


def detect_outliers(series: pd.Series):
    """Return a boolean mask for outliers using the IQR rule."""
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1
    lower_bound = q1 - 1.5 * iqr
    upper_bound = q3 + 1.5 * iqr
    mask = (series < lower_bound) | (series > upper_bound)
    return mask, lower_bound, upper_bound


def main():
    if not RAW_DATA_PATH.exists():
        raise FileNotFoundError(f"Raw data file not found: {RAW_DATA_PATH}")

    print("Reading raw CSV...")
    df = pd.read_csv(RAW_DATA_PATH)
    log_lines = [f"Loaded {len(df)} rows from {RAW_DATA_PATH.name}"]

    # 1) Remove duplicate rows
    duplicate_count = df.duplicated().sum()
    if duplicate_count > 0:
        df = df.drop_duplicates()
        log_lines.append(f"Removed {duplicate_count} duplicate rows")

    # 2) Convert important columns to numeric types and handle missing values
    numeric_columns = [
        "transaction_count",
        "transaction_volume",
        "total_deposits",
        "deposit_growth_pct",
        "occupancy_cost",
        "headcount",
        "customer_satisfaction_score",
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    for column in numeric_columns:
        missing_count = df[column].isna().sum()
        if missing_count > 0:
            median_value = df[column].median()
            df[column] = df[column].fillna(median_value)
            log_lines.append(
                f"Filled {missing_count} missing values in {column} using the column median"
            )

    # 3) Standardize the month column
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m", errors="coerce")
    df = df.sort_values(["branch_id", "month"]).reset_index(drop=True)

    # 4) Clip and flag occupancy cost outliers
    outlier_mask, lower_bound, upper_bound = detect_outliers(df["occupancy_cost"])
    if outlier_mask.sum() > 0:
        df["occupancy_cost_outlier"] = outlier_mask
        df["occupancy_cost"] = df["occupancy_cost"].clip(lower=lower_bound, upper=upper_bound)
        log_lines.append(
            f"Flagged and clipped {outlier_mask.sum()} occupancy cost outliers using the IQR rule"
        )
    else:
        df["occupancy_cost_outlier"] = False

    # 5) Keep customer satisfaction in a realistic range
    df["customer_satisfaction_score"] = df["customer_satisfaction_score"].clip(lower=1, upper=5)

    # 6) Make sure headcount is whole numbers for easier reporting
    df["headcount"] = df["headcount"].round().astype(int)

    CLEANED_DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(CLEANED_DATA_PATH, index=False)
    LOG_PATH.write_text("\n".join(log_lines), encoding="utf-8")

    print("Cleaning complete")
    print("Saved cleaned data to", CLEANED_DATA_PATH)
    print("Saved cleaning log to", LOG_PATH)
    print("\nCleaning summary:")
    for line in log_lines:
        print("-", line)


if __name__ == "__main__":
    main()

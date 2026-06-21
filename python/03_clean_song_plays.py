import pandas as pd
import sys
from pathlib import Path

INPUT_FILE = "song_plays_raw.csv"
OUTPUT_FILE = "song_plays_cleaned.csv"

# Columns that define a duplicate "play event" -- play_id is intentionally
# excluded, since it's just a surrogate key, not part of the business meaning.
DEDUPE_KEY = ["user_id", "song_id", "play_timestamp"]

# Columns a row cannot be missing and still be usable.
CRITICAL_FIELDS = ["user_id", "song_id", "play_timestamp"]

RAW_TIMESTAMP_FORMAT = "%m/%d/%Y %H:%M"


def load_data(path: str) -> pd.DataFrame:
    if not Path(path).exists():
        print(f"ERROR: input file not found: {path}")
        sys.exit(1)
    return pd.read_csv(path)


def clean_data(df: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    summary = {"rows_before": len(df)}

    # Treat blank / whitespace-only cells as missing, not as empty strings
    df = df.replace(r"^\s*$", pd.NA, regex=True)

    # --- 1. Remove duplicate plays (by business key, not play_id) ---
    before = len(df)
    df = df.drop_duplicates(subset=DEDUPE_KEY, keep="first")
    summary["duplicate_plays_removed"] = before - len(df)

    # --- 2. Remove rows missing a critical field ---
    missing_breakdown = {
        col: int(df[col].isna().sum()) for col in CRITICAL_FIELDS
    }
    before = len(df)
    df = df.dropna(subset=CRITICAL_FIELDS)
    summary["rows_missing_critical_fields_removed"] = before - len(df)
    summary["missing_field_breakdown"] = missing_breakdown

    # --- 3. Standardize play_timestamp to ISO format ---
    parsed = pd.to_datetime(
        df["play_timestamp"], format=RAW_TIMESTAMP_FORMAT, errors="coerce"
    )
    unparseable = int(parsed.isna().sum())
    if unparseable:
        # Safety net: drop any timestamp that still didn't parse correctly
        df = df.loc[parsed.notna()].copy()
        parsed = parsed.loc[parsed.notna()]
    summary["unparseable_timestamps_removed"] = unparseable
    df["play_timestamp"] = parsed.dt.strftime("%Y-%m-%d %H:%M:%S")

    # --- 4. Clean up ID types (now safe -- nulls already removed) ---
    df["user_id"] = df["user_id"].astype(int)
    df["song_id"] = df["song_id"].astype(int)
    df["play_id"] = df["play_id"].astype(int)

    df = df.sort_values("play_id").reset_index(drop=True)
    summary["rows_after"] = len(df)
    return df, summary


def print_summary(summary: dict) -> None:
    print("=" * 55)
    print("DATA CLEANING SUMMARY")
    print("=" * 55)
    print(f"Rows before cleaning              : {summary['rows_before']}")
    print(f"Duplicate plays removed           : {summary['duplicate_plays_removed']}")
    print(f"Rows missing critical fields       : {summary['rows_missing_critical_fields_removed']}")
    for col, n in summary["missing_field_breakdown"].items():
        if n:
            print(f"   - missing {col:<15}: {n}")
    print(f"Unparseable timestamps removed     : {summary['unparseable_timestamps_removed']}")
    print("-" * 55)
    print(f"Rows after cleaning                : {summary['rows_after']}")
    print("=" * 55)


def main():
    df = load_data(INPUT_FILE)
    cleaned_df, summary = clean_data(df)
    cleaned_df.to_csv(OUTPUT_FILE, index=False)
    print_summary(summary)
    print(f"\nCleaned data written to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()

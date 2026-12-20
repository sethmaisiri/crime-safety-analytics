"""Cleaning and standardisation for the Somerville 'Police Data: Crime Reports' schema.

Raw columns: incnum, day_and_month, year, police_shift, offensecode, offense, incdesc,
             offensetype, category, blockcode, ward
Notes about the source (from the portal's description):
  * one row = one incident, listing only its most severe offense
  * "sensitive" incidents have day/month, shift and block removed - only the year remains
"""
from __future__ import annotations
import pandas as pd

REQUIRED = ["incnum", "day_and_month", "year", "police_shift", "offensecode", "offense",
            "offensetype", "category", "blockcode", "ward"]
SHIFT_SHORT = {"Day Shift (8AM - 4PM)": "Day (8AM-4PM)",
               "First Half (4PM - Midnight)": "Evening (4PM-Midnight)",
               "Last Half (Midnight - 8AM)": "Night (Midnight-8AM)"}


def clean(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    missing = [c for c in REQUIRED if c not in raw.columns]
    if missing:
        raise ValueError(f"Expected columns missing: {missing}. Found: {list(raw.columns)}")
    log = {"rows_raw": len(raw)}
    df = raw.copy()

    # 1. rows with no offense information cannot be analysed
    bad = df["offense"].isna() | df["category"].isna()
    log["rows_dropped_missing_offense"] = int(bad.sum())
    df = df[~bad]

    # 2. duplicates (same incident + same offense code)
    before = len(df)
    df = df.drop_duplicates(subset=["incnum", "offensecode"])
    log["duplicate_rows_dropped"] = before - len(df)

    # 3. text tidy-up
    for c in ["offense", "offensetype", "category", "police_shift", "ward"]:
        df[c] = df[c].astype("string").str.strip()
    df["police_shift"] = df["police_shift"].replace(SHIFT_SHORT)

    # 4. date: only month/day + year exist; build a real date where month/day are present
    md = df["day_and_month"].astype("string").str.strip()
    df["occurred_date"] = pd.to_datetime(md + "/" + df["year"].astype(str), format="%m/%d/%Y", errors="coerce")
    df["date_known"] = df["occurred_date"].notna()
    log["rows_with_year_only_(sensitive)"] = int((~df["date_known"]).sum())
    df["month"] = df["occurred_date"].dt.month
    df["day_of_week"] = df["occurred_date"].dt.day_name()

    # 5. census block code: 15-digit id stored as float in the CSV; restore it as text
    df["block_code"] = df["blockcode"].round().astype("Int64").astype("string")
    df = df.drop(columns=["blockcode", "day_and_month"])

    log["rows_missing_ward"] = int(df["ward"].isna().sum())
    df = df.rename(columns={"incnum": "incident_id", "police_shift": "shift", "offensecode": "offense_code",
                            "offensetype": "offense_type"})
    df = df[["incident_id", "year", "occurred_date", "month", "day_of_week", "shift", "offense_code", "offense",
             "offense_type", "category", "ward", "block_code", "date_known"]]
    log["rows_clean"] = len(df)
    log["latest_date_in_data"] = str(df["occurred_date"].max().date())
    return df.reset_index(drop=True), log

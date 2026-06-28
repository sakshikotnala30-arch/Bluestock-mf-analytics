"""
Day 2 - Data Cleaning 
Capstone Project I - Mutual Fund Analytics 
Bluestock Fintech
"""
import pandas as pd 
import numpy as np
import os
RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"

os.makedirs(PROCESSED_DIR, exist_ok=True)
def clean_nav_history():
    print("\n" + "=" * 70)
    print("Cleaning: 02_nav_history.csv")
    print("=" * 70)

    df = pd.read_csv(os.path.join(RAW_DIR, "02_nav_history.csv"))
    print(f"Original shape: {df.shape}")

    df["date"] = pd.to_datetime(df['date'], errors="coerce")

    bad_dates = df['date'].isnull().sum()
    if bad_dates:
        print(f" Dropping {bad_dates} rows with unparshable dates")
        df = df.dropna(subset=["date"])

    df = df.sort_values(["amfi_code", "date"]).reset_index(drop=True)
    
    dupes = df.duplicated(subset=["amfi_code", "date"]).sum()
    if dupes:
        print(f" Removing {dupes} duplicate (amfi_code, date) rows")
        df = df.drop_duplicates(subset=["amfi_code", "date"], keep="first")

    invalid_nav = (df["nav"] <= 0) | df["nav"].isnull()
    if invalid_nav.sum():
        print(f" Found {invalid_nav.sum()} rows with NAV <= 0 or missing - removing")
        df = df[~invalid_nav]

    filled_frames = []
    for code, group in df.groupby("amfi_code"):
        group = group.set_index("date").sort_index()
        full_range = pd.date_range(group.index.min(), group.index.max(), freq="D")
        group = group.reindex(full_range)
        group["amfi_code"] = code
        group["nav"] = group["nav"].ffill()
        group = group.reset_index().rename(columns={"index": "date"})
        filled_frames.append(group)

    df_filled = pd.concat(filled_frames, ignore_index=True)
    df_filled = df_filled[["amfi_code", "date", "nav"]]

    print(f"Final shape after cleaning + forward-fill: {df_filled.shape}")
    print(f"Remaining nulls: {df_filled.isnull().sum().sum()}")

    out_path = os.path.join(PROCESSED_DIR, "02_nav_history_cleaned.csv")
    df_filled.to_csv(out_path, index=False)
    print(f"Saved to: {out_path}")
    return df_filled  

def clean_investor_transactions():
    print("\n" + "=" * 70)
    print("Cleaning: 08_investor_transactions.csv")
    print("=" * 70)

    df = pd.read_csv(os.path.join(RAW_DIR, "08_investor_transactions.csv"))
    print(f"Original shape: {df.shape}")

    df["transaction_date"] = pd.to_datetime(df["transaction_date"], errors="coerce")
    bad_dates = df["transaction_date"].isnull().sum()
    if bad_dates:
        print(f" Dropping {bad_dates} rows with unparseable transaction dates")
        df = df.dropna(subset=["transaction_date"])

    print(f" Unique transaction_type values before: {df['transaction_type'].unique()}")
    df["transaction_type"] = df["transaction_type"].str.strip().str.title()
    type_map = {"Sip": "SIP", "Lumpsum": "Lumpsum", "Redemption": "Redemption"}
    df["transaction_type"] = df["transaction_type"].map(type_map).fillna(df["transaction_type"])
    print(f" Unique transaction_type values after: {df['transaction_type'].unique()}")

    invalid_amt = (df["amount_inr"] <= 0) | df["amount_inr"].isnull()
    if invalid_amt.sum():
        print(f" Removing {invalid_amt.sum()} rows with amount_inr <= 0 or missing")
        df = df[-invalid_amt]

    valid_kyc = {"Verified", "Pending", "Rejected"}
    print(f" Unique kyc_status values: {df['kyc_status'].unique()}")
    invalid_kyc = ~df["kyc_status"].isin(valid_kyc)
    if invalid_kyc.sum():
        print(f" WARNING: {invalid_kyc.sum()} rows with amount_inr <= 0 or missing")

    print(f"Final shape: {df.shape}")
    out_path = os.path.join(PROCESSED_DIR, "08_investor_transactions_cleaned.csv")
    df.to_csv(out_path, index=False)
    print(f"Saved to: {out_path}")
    return df

def clean_scheme_performance():
    print("\n" + "=" * 70)
    print("Cleaning: 07_scheme_performance.csv")
    print("=" * 70)

    df = pd.read_csv(os.path.join(RAW_DIR, "07_scheme_performance.csv"))
    print(f"Original shape: {df.shape}")

    numeric_cols =[
        "return_1yr_pct", "return_3yr_pct", "return_5yr_pct", "benchmark_3yr_pct",
        "alpha", "beta", "sharpe_ratio", "sortino_ratio", "std_dev_ann_pct",
        "max_drawdown_pct", "expense_ratio_pct"
    ]  

    for col in numeric_cols:
        non_numeric = pd.to_numeric(df[col], errors="coerce").isnull() & df[col].notnull()
        if non_numeric.sum():
            print(f" WARNING: {non_numeric.sum()} non-numeric values found in {col}")
        df[col] = pd.to_numeric(df[col], errors="coerce")

    out_of_range = (df["expense_ratio_pct"] < 0.1) | (df["expense_ratio_pct"] > 2.5) 
    print(f" Funds with expense_ratio_pct outside [0.1, 2.5]: {out_of_range.sum()}")
    if out_of_range.sum():
        print(df.loc[out_of_range, ["scheme_name", "expense_ration_pct"]])

    print(f"Final shape: {df.shape}")
    out_path = os.path.join(PROCESSED_DIR, "07_scheme_performance_cleaned.csv")
    df.to_csv(out_path, index=False)
    print(f"Saved to: {out_path}")
    return df

def main():
    nav_df = clean_nav_history()
    txn_df = clean_investor_transactions()
    perf_df = clean_scheme_performance()

    print("\n\n" + "=" * 70)
    print("Day 2 DATA CLEANING SUMMARY")
    print("=" * 70)
    print(f"nav_history_cleaned: {nav_df.shape}")
    print(f"investor_transactions_cleaned: {txn_df.shape}")
    print(f"scheme_performance_cleaned: {perf_df.shape}")

    return nav_df, txn_df, perf_df

if __name__ == "__main__":
    main()
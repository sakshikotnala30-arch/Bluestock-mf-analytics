"""
Day 1 - Data Ingestion
Capstone Project I - Mutual Fund Analytics Bluestock Fintech 

Loads all 10 provided CSV datasets, prints shape/dtypes/head, and notes anomalies for each.
"""

import pandas as pd
import os

RAW_DATA_DIR = "data/raw"

csv_files = [
    "01_fund_master.csv",
    "02_nav_history.csv",
    "03_aum_by_fund_house.csv",
    "04_monthly_sip_inflows.csv",
    "05_category_inflows.csv",
    "06_industry_folio_count.csv",
    "07_scheme_performance.csv",
    "08_investor_transactions.csv",
    "09_portfolio_holdings.csv",
    "10_benchmark_indices.csv"
]

def load_and_inspect(filename):
    path = os.path.join(RAW_DATA_DIR, filename)
    print(f"\n{'='*70}")
    print(f"Loading: {filename}")
    print('='*70)

    try:
        df = pd.read_csv(path)
    except Exception as e:
        print(f" ERROR loading {filename}: {e}")
        return None
    
    print(f"Shape: {df.shape}")
    print(f"\nDtypes:\n{df.dtypes}")
    print(f"\nHead:\n{df.head()}")

    missing = df.isnull().sum()
    missing = missing[missing > 0]
    print(f"\nMissing values (columns with >0 missing):\n{missing if len(missing) else 'None'}")
    print(f"Duplicate rows: {df.duplicated().sum()}")

    return df

def main():
    dataframes = {}
    for f in csv_files:
        df = load_and_inspect(f)
        if df is not None:
            dataframes[f] = df

    print(f"\n\nSuccessfully loaded {len(dataframes)} / {len(csv_files)} files.")

    print(f"\n{'='*70}")
    print("DATA QUALITY SUMMARY")
    print('='*70)
    for name, df in dataframes.items():
        print(f"{name}: {df.shape[0]} rows, {df.shape[1]} cols,"
              f"{df.isnull().sum().sum()} total missing values,"
              f"{df.duplicated().sum()} duplicate rows")
        
        return dataframes

if __name__ == "__main__":
    main()            

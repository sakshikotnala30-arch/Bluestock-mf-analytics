"""
Day 2 - Load Data into SQLite
Capstone Project I - Mutual Fund Analytics 
Bluestock Fintech 
"""
import pandas as pd
import sqlite3
from sqlalchemy import create_engine
import os

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"
DB_PATH = "bluestock_mf.db"
SCHEMA_PATH = "sql/schema.sql"

def create_schema():
    print("Creating schema in", DB_PATH)
    conn = sqlite3.connect(DB_PATH)
    with open(SCHEMA_PATH, "r") as f:
        schema_sql = f.read()
    conn.executescript(schema_sql)
    conn.commit()
    conn.close()
    print("Schema created successfully,\n")   

def build_dim_date(all_dates):
    dates = pd.to_datetime(pd.Series(all_dates).dropna().unique())
    dim_date = pd.DataFrame({"date_id": dates})
    dim_date["year"] = dim_date["date_id"].dt.year
    dim_date["month"] = dim_date["date_id"].dt.month
    dim_date["day"] = dim_date["date_id"].dt.day
    dim_date["month_name"] = dim_date["date_id"].dt.month_name()
    dim_date["quarter"] = dim_date["date_id"].dt.quarter
    dim_date["day_of_week"] = dim_date["date_id"].dt.day_name()
    dim_date["is_weekend"] = dim_date["date_id"].dt.dayofweek.isin([5, 6]).astype(int)
    dim_date["date_id"] = dim_date["date_id"].dt.strftime("%Y-%m-%d")
    return dim_date.drop_duplicates(subset=["date_id"]).reset_index(drop=True)    
    
def main():
    create_schema()
    engine = create_engine(f"sqlite:///{DB_PATH}")

    fund_master = pd.read_csv(os.path.join(RAW_DIR, "01_fund_master.csv"))
    nav_history = pd.read_csv(os.path.join(PROCESSED_DIR, "02_nav_history_cleaned.csv"))
    aum_by_house = pd.read_csv(os.path.join(RAW_DIR, "03_aum_by_fund_house.csv"))
    transactions = pd.read_csv(os.path.join(PROCESSED_DIR, "08_investor_transactions_cleaned.csv"))
    performance = pd.read_csv(os.path.join(PROCESSED_DIR, "07_scheme_performance_cleaned.csv"))

    all_dates = pd.concat([
        pd.to_datetime(nav_history["date"]),
        pd.to_datetime(transactions["transaction_date"]),
        pd.to_datetime(aum_by_house["date"]),
    ])
    dim_date = build_dim_date (all_dates)
    print(f"dim_date rows: {len(dim_date)}")
    dim_date.to_sql("dim_date", engine, if_exists="append", index=False)

    dim_fund = fund_master.copy()
    print(f"dim_fund rows: {len(dim_fund)}")
    dim_fund.to_sql("dim_fund", engine, if_exists="append", index=False)

    fact_nav = nav_history.copy()
    fact_nav["date"] = pd.to_datetime(fact_nav["date"]).dt.strftime("%Y-%m-%d")
    fact_nav = fact_nav.rename(columns={"date": "date_id"})
    print(f"fact_nav rows: {len(fact_nav)}")
    fact_nav.to_sql("fact_nav", engine, if_exists="append", index=False)

    fact_txn = transactions.copy()
    fact_txn["transaction_date"] = pd.to_datetime(fact_txn["transaction_date"]).dt.strftime("%Y-%m-%d")
    fact_txn = fact_txn.rename(columns={"transaction_date": "date_id"})
    print(f"fact_transactions rows: {len(fact_txn)}")
    fact_txn.to_sql("fact_transactions", engine, if_exists="append", index=False)

    fact_perf = performance.drop(columns=["scheme_name", "fund_house", "category", "plan"])
    print(f"fact_performance rows: {len(fact_perf)}")
    fact_perf.to_sql("fact_performance", engine, if_exists="append", index=False)

    fact_aum = aum_by_house.copy()
    fact_aum["date"] = pd.to_datetime(fact_aum["date"]).dt.strftime("%Y-%m-%d")
    fact_aum = fact_aum.rename(columns={"date": "date_id"})
    print(f"fact_aum rows: {len(fact_aum)}")
    fact_aum.to_sql("fact_aum", engine, if_exists="append", index=False)

    print("\n" + "=" * 70)
    print("VERIFICATION: Row counts in database vs source")
    print("=" * 70)
    conn = sqlite3.connect(DB_PATH)
    for table in ["dim_fund", "dim_date", "fact_nav", "fact_transactions",
                   "fact_performance", "fact_aum"]:
        count = conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
        print(f"{table}: {count} rows")
    conn.close()


if __name__ == "__main__":
    main()
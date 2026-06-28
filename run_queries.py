"""
Day 2 - Run Analytical Queries
Capstone Project I - Mutual Fund Analytics
Bluestock Fintech
"""

import sqlite3
import pandas as pd

DB_PATH = "bluestock_mf.db"
QUERIES_PATH = "sql/queries.sql"

def main():
    conn = sqlite3.connect(DB_PATH)

    with open(QUERIES_PATH, "r") as f:
        sql_text = f.read()

    raw_queries =[q.strip() for q in sql_text.split(";") if q.strip()]

    query_num = 0
    for q in raw_queries:
        lines = [line for line in q.split("\n") if not line.strip().startswith("--") and line.strip()]
        clean_query = "\n".join(lines).strip()
        if not clean_query:
            continue
        query_num += 1
        print("\n" + "=" * 70)
        print(f"QUERY {query_num}")
        print("=" * 70)
        try:
            result = pd.read_sql_query(clean_query, conn)
            print(result.to_string(index=False))
        except Exception as e:
            print(f"ERROR running query: {e}")
    conn.close()

if __name__ == "__main__":
    main()


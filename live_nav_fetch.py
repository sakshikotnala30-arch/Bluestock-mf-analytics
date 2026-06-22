"""
Day 1 - Live NAV Fetch
Capstone Project I - Mutual Fund Analytics Bluestock Fintech

Fetches live NAV data from mfapi.in for 6 mutual fund schemas and saves each as raw CSV file in data/raw/
"""

import requests
import pandas as pd
import os

RAW_DATA_DIR = "data/raw"

schemes = {
    "125497": "HDFC_Top_100_Direct",
    "119551": "SBI_Bluechip",
    "120503": "ICICI_Bluechip",
    "118632": "Nippon_Large_Cap",
    "119092": "Axis_Bluechip",
    "120841": "Kotak_Bluechip",
}
BASE_URL = "https://api.mfapi.in/mf/"

def fetch_nav(scheme_code, scheme_label):
    url = BASE_URL + scheme_code
    print(f"\nFetching: {scheme_label} (code: {scheme_code})")

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f" ERROR fetching {scheme_code}: {e}")
        return None

    data = response.json()
    meta = data.get("meta", {})
    nav_history = data.get("data", [])

    if not nav_history:
        print(f" WARNING: No NAV data returned for {scheme_code}")
        return None

    print(f" API fund_house: {meta.get('fund_house')}")
    print(f" API scheme_name: {meta.get('scheme.name')}")
    print(f" Records fetched: {len(nav_history)}")

    df = pd.DataFrame(nav_history)
    df["scheme_code"] = scheme_code
    df["scheme_name_api"] = meta.get("scheme_name")
    df["fund_house"] = meta.get("fund_house")

    os.makedirs(RAW_DATA_DIR, exist_ok=True)
    filepath = os.path.join(RAW_DATA_DIR, f"nav_{scheme_label}.csv")
    df.to_csv(filepath, index=False)
    print(f" Saved to: {filepath}")

    return df

def main():
    all_data = {}
    for code, label in schemes.items():
        df = fetch_nav(code, label)
        if df is not None:
            all_data[label] = df

    print(f"\n\nSucessfully fetched {len(all_data)} / {len(schemes)} schemes.")
    return all_data

if __name__ == "__main__":
    main()           

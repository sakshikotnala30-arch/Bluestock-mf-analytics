# Data Dictionary — Mutual Fund Analytics Database

**Project:** Capstone Project I - Mutual Fund Analytics
**Company:** Bluestock Fintech
**Database:** `bluestock_mf.db` (SQLite)
**Last updated:** Day 2

This document describes every table and column in the star-schema database, including data types, business definitions, and the original source file each field came from.

---

## 1. `dim_fund` (Dimension Table)

One row per mutual fund scheme. Source: `01_fund_master.csv`

| Column | Type | Business Definition |
|---|---|---|
| amfi_code | INTEGER (PK) | Unique AMFI scheme code identifying the fund |
| fund_house | TEXT | Name of the Asset Management Company (AMC) managing the fund |
| scheme_name | TEXT | Full name of the mutual fund scheme |
| category | TEXT | Broad fund category (e.g. Equity, Debt, Hybrid) |
| sub_category | TEXT | Specific sub-category (e.g. Large Cap, Small Cap, Liquid) |
| plan | TEXT | Plan type — Direct or Regular |
| launch_date | TEXT | Date the scheme was launched |
| benchmark | TEXT | Benchmark index the fund is compared against |
| expense_ratio_pct | REAL | Annual fee charged by the fund as % of AUM |
| exit_load_pct | REAL | Penalty % charged on early redemption |
| min_sip_amount | INTEGER | Minimum SIP investment allowed (INR) |
| min_lumpsum_amount | INTEGER | Minimum lumpsum investment allowed (INR) |
| fund_manager | TEXT | Name of the fund manager |
| risk_category | TEXT | Risk level (Low, Moderate, High, Very High) |
| sebi_category_code | TEXT | SEBI-assigned scheme category code |

---

## 2. `dim_date` (Dimension Table)

One row per calendar date appearing anywhere in the dataset. Generated programmatically in `load_to_sqlite.py`.

| Column | Type | Business Definition |
|---|---|---|
| date_id | TEXT (PK) | Date in YYYY-MM-DD format |
| year | INTEGER | Calendar year |
| month | INTEGER | Calendar month (1-12) |
| day | INTEGER | Day of month |
| month_name | TEXT | Full month name (e.g. January) |
| quarter | INTEGER | Calendar quarter (1-4) |
| day_of_week | TEXT | Day name (e.g. Monday) |
| is_weekend | INTEGER | 1 if Saturday/Sunday, else 0 |

---

## 3. `fact_nav` (Fact Table)

Daily NAV per fund. Source: `02_nav_history.csv` (cleaned to `02_nav_history_cleaned.csv`)

| Column | Type | Business Definition |
|---|---|---|
| nav_id | INTEGER (PK) | Auto-generated row ID |
| amfi_code | INTEGER (FK -> dim_fund) | Fund this NAV belongs to |
| date_id | TEXT (FK -> dim_date) | Date of the NAV reading |
| nav | REAL | Net Asset Value per unit on that date (INR) |

**Cleaning notes:** Dates parsed to datetime, sorted by fund + date, duplicates removed, NAV <= 0 dropped, missing weekend/holiday NAVs forward-filled from the last known value.

---

## 4. `fact_transactions` (Fact Table)

Individual investor transactions. Source: `08_investor_transactions.csv` (cleaned to `08_investor_transactions_cleaned.csv`)

| Column | Type | Business Definition |
|---|---|---|
| transaction_id | INTEGER (PK) | Auto-generated row ID |
| investor_id | TEXT | Unique investor identifier |
| date_id | TEXT (FK -> dim_date) | Date the transaction occurred |
| amfi_code | INTEGER (FK -> dim_fund) | Fund the transaction relates to |
| transaction_type | TEXT | SIP, Lumpsum, or Redemption |
| amount_inr | INTEGER | Transaction amount in INR |
| state | TEXT | Investor's state |
| city | TEXT | Investor's city |
| city_tier | TEXT | City tier classification (Tier 1/2/3) |
| age_group | TEXT | Investor's age bracket |
| gender | TEXT | Investor's gender |
| annual_income_lakh | REAL | Investor's annual income (in lakhs INR) |
| payment_mode | TEXT | Payment method (UPI, Cheque, Net Banking, Mandate) |
| kyc_status | TEXT | KYC verification status (Verified/Pending/Rejected) |

**Cleaning notes:** transaction_type values standardised to title case, amount_inr <= 0 removed, dates parsed, KYC status values checked against expected enum.

---

## 5. `fact_performance` (Fact Table)

Performance metrics per fund. Source: `07_scheme_performance.csv` (cleaned to `07_scheme_performance_cleaned.csv`)

| Column | Type | Business Definition |
|---|---|---|
| performance_id | INTEGER (PK) | Auto-generated row ID |
| amfi_code | INTEGER (FK -> dim_fund) | Fund these metrics belong to |
| return_1yr_pct | REAL | 1-year trailing return (%) |
| return_3yr_pct | REAL | 3-year annualised return (%) |
| return_5yr_pct | REAL | 5-year annualised return (%) |
| benchmark_3yr_pct | REAL | Benchmark's 3-year return (%) for comparison |
| alpha | REAL | Excess return vs benchmark (risk-adjusted) |
| beta | REAL | Volatility relative to the market |
| sharpe_ratio | REAL | Risk-adjusted return measure (return per unit of total risk) |
| sortino_ratio | REAL | Risk-adjusted return measure (penalises only downside risk) |
| std_dev_ann_pct | REAL | Annualised standard deviation of returns (volatility) |
| max_drawdown_pct | REAL | Largest peak-to-trough decline (%) |
| aum_crore | INTEGER | Assets Under Management for the fund (in crore INR) |
| expense_ratio_pct | REAL | Annual fee as % of AUM |
| morningstar_rating | INTEGER | Morningstar star rating (1-5) |
| risk_grade | TEXT | Overall risk classification |

**Cleaning notes:** All numeric columns validated as numeric (non-numeric coerced to null), expense_ratio_pct checked against expected range of 0.1%-2.5%.

---

## 6. `fact_aum` (Fact Table)

AUM by fund house over time. Source: `03_aum_by_fund_house.csv`

| Column | Type | Business Definition |
|---|---|---|
| aum_id | INTEGER (PK) | Auto-generated row ID |
| date_id | TEXT (FK -> dim_date) | Date of the AUM snapshot |
| fund_house | TEXT | Name of the AMC |
| aum_lakh_crore | REAL | AUM expressed in lakh crore INR |
| aum_crore | INTEGER | AUM expressed in crore INR |
| num_schemes | INTEGER | Number of schemes offered by this fund house at this date |

---

## Source File Reference

| Source CSV | Used For |
|---|---|
| 01_fund_master.csv | dim_fund |
| 02_nav_history.csv | fact_nav (after cleaning) |
| 03_aum_by_fund_house.csv | fact_aum |
| 04_monthly_sip_inflows.csv | Not yet loaded into DB — reserved for later analysis |
| 05_category_inflows.csv | Not yet loaded into DB — reserved for later analysis |
| 06_industry_folio_count.csv | Not yet loaded into DB — reserved for later analysis |
| 07_scheme_performance.csv | fact_performance (after cleaning) |
| 08_investor_transactions.csv | fact_transactions (after cleaning) |
| 09_portfolio_holdings.csv | Not yet loaded into DB — reserved for later analysis |
| 10_benchmark_indices.csv | Not yet loaded into DB — reserved for later analysis |

## Known Data Anomalies

1. **Scheme code mismatch:** mfapi.in scheme code 125497, labelled "HDFC Top 100 Direct" in the original task instructions, actually returns "SBI Small Cap Fund - Direct Plan - Growth" via the live API. This is documented but not corrected, since the live fetch reflects the actual API response.
2. **Missing YoY growth values:** `04_monthly_sip_inflows.csv` has 12 missing values in `yoy_growth_pct` — expected, since the first 12 months of data have no prior-year comparison.

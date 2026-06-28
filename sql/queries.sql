-- Query 1: Top 5 funds by AUM
SELECT f.scheme_name, f.fund_house, p.aum_crore
FROM fact_performance p 
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.aum_crore DESC 
LIMIT 5;

--  Query 2: Average NAV per month (across all funds)
SELECT d.year, d.month, ROUND(AVG(n.nav), 2) AS avg_nav
FROM fact_nav n 
JOIN dim_date d ON d.date_id = n.date_id
GROUP BY d.year, d.month
ORDER BY d.year, d.month;

--  Query 3: SIP YoY growth (from fact_transactions, SIP type only, by year)
SELECT d.year, COUNT(*) AS sip_transaction_count, SUM(t.amount_inr) AS total_sip_amount
FROM fact_transactions t 
JOIN dim_date d ON d.date_id = t.date_id
WHERE t.transaction_type = 'SIP'
GROUP BY d.year
ORDER BY d.year;

-- Query 4: Transactions by state
SELECT state, COUNT(*) AS num_transactions, SUM(amount_inr) AS total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_amount DESC;

--Query 5: Funds with expense_ratio < 1%
SELECT f.scheme_name, f.fund_house, p.expense_ratio_pct
FROM fact_performance p
JOIN dim_fund f ON f.amfi_code = p.amfi_code
WHERE p.expense_ratio_pct < 1.0
ORDER BY p.expense_ratio_pct ASC;

--Query 6: Top 5 fund by 3-year return
SELECT f.scheme_name, f.category, p.return_3yr_pct
FROM fact_performance p 
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.return_3yr_pct DESC
LIMIT 5;

--Query 7: Average transaction amount by transaction type
SELECT transaction_type, COUNT(*) AS num_transactions, ROUND(AVG(amount_inr), 2) AS avg_amount
FROM fact_transactions
GROUP BY transaction_type
ORDER BY avg_amount DESC;

--Query 8: Funds with highesr Sharpe ratio(risk-adjusted return leaders)
SELECT f.scheme_name, f.risk_category, p.sharpe_ratio, p.sortino_ratio
FROM fact_performance p 
JOIN dim_fund f ON f.amfi_code = p.amfi_code
ORDER BY p.sharpe_ratio DESC
LIMIT 5;

--Query 9: AUM growth by fund house over time (latest vs earliest data in data)
SELECT fund_house,
       MIN(aum_crore) AS earliest_aum,
       MAX(aum_crore) AS latest_aum,
       MAX(aum_crore) - MIN(aum_crore) AS aum_change
FROM fact_aum
GROUP BY fund_house
ORDER BY aum_change DESC;

-- Query 10: Investor KYC status breakdown by age group
SELECT age_group, kyc_status, COUNT(*) AS num_investors
FROM fact_transactions
GROUP BY age_group, kyc_status
ORDER BY age_group, num_investors DESC;
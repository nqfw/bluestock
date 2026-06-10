-- 1. Top 5 funds by AUM
SELECT f.scheme_name, f.fund_house, a.total_aum_cr
FROM dim_fund f
JOIN fact_aum a ON f.amfi_code = a.amfi_code
ORDER BY a.total_aum_cr DESC
LIMIT 5;

-- 2. Average NAV per month
SELECT strftime('%Y-%m', date) AS month, AVG(nav) as avg_nav
FROM fact_nav
GROUP BY month
ORDER BY month;

-- 3. SIP YoY growth
SELECT strftime('%Y', transaction_date) AS year, SUM(amount) as total_sip_amount
FROM fact_transactions
WHERE transaction_type = 'SIP'
GROUP BY year
ORDER BY year;

-- 4. Transactions by state
SELECT state, COUNT(transaction_id) as total_transactions, SUM(amount) as total_amount
FROM fact_transactions
GROUP BY state
ORDER BY total_amount DESC;

-- 5. Funds with expense_ratio < 1%
SELECT scheme_name, expense_ratio_pct, category
FROM dim_fund
WHERE expense_ratio_pct < 1.0
ORDER BY expense_ratio_pct ASC;

-- 6. Total investors by age group
SELECT age_group, COUNT(DISTINCT investor_id) as unique_investors
FROM fact_transactions
GROUP BY age_group
ORDER BY unique_investors DESC;

-- 7. Inflow (SIP+Lumpsum) vs Outflow (Redemption)
SELECT 
    CASE WHEN transaction_type IN ('SIP', 'Lumpsum') THEN 'Inflow' ELSE 'Outflow' END as flow_type,
    SUM(amount) as total_amount
FROM fact_transactions
GROUP BY flow_type;

-- 8. Top 3 Fund Houses by Total SIP Amount
SELECT f.fund_house, SUM(t.amount) as total_sip
FROM dim_fund f
JOIN fact_transactions t ON f.amfi_code = t.amfi_code
WHERE t.transaction_type = 'SIP'
GROUP BY f.fund_house
ORDER BY total_sip DESC
LIMIT 3;

-- 9. Average SIP Amount per transaction
SELECT AVG(amount) as avg_sip_amount
FROM fact_transactions
WHERE transaction_type = 'SIP';

-- 10. Funds with zero exit load
SELECT scheme_name, category, exit_load_pct
FROM dim_fund
WHERE exit_load_pct = 0.0;

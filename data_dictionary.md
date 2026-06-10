# Data Dictionary: Bluestock MF Capstone

## 1. dim_fund
- `amfi_code` (INTEGER): Primary Key. Unique identifier assigned by AMFI.
- `fund_house` (TEXT): Name of the AMC (e.g., SBI Mutual Fund).
- `scheme_name` (TEXT): Full name of the mutual fund scheme.
- `category` (TEXT): Broad category (Equity, Debt, Hybrid).
- `sub_category` (TEXT): Specific sub-category (Large Cap, Small Cap, Liquid).
- `plan` (TEXT): Direct or Regular plan.
- `launch_date` (DATE): Inception date of the fund.
- `benchmark` (TEXT): Benchmark index (e.g., NIFTY 100 TRI).
- `expense_ratio_pct` (REAL): Annual expense ratio percentage.
- `exit_load_pct` (REAL): Exit load percentage if redeemed early.

## 2. fact_nav
- `nav_id` (INTEGER): Auto-increment primary key.
- `amfi_code` (INTEGER): Foreign Key linking to `dim_fund`.
- `date` (DATE): Date of the NAV record.
- `nav` (REAL): Net Asset Value for that specific date.

## 3. fact_transactions
- `transaction_id` (TEXT): Unique transaction identifier.
- `amfi_code` (INTEGER): Foreign Key linking to `dim_fund`.
- `transaction_date` (DATE): Date the transaction occurred.
- `investor_id` (TEXT): Unique anonymized investor identifier.
- `transaction_type` (TEXT): Type of flow (SIP, Lumpsum, Redemption).
- `amount` (REAL): Transaction value in INR.

## 4. fact_performance
- `performance_id` (INTEGER): Auto-increment primary key.
- `amfi_code` (INTEGER): Foreign Key linking to `dim_fund`.
- `1yr_return`, `3yr_return`, `5yr_return` (REAL): Annualized point-to-point returns.

*Source: Downloaded datasets generated for the Bluestock MF Capstone Project.*

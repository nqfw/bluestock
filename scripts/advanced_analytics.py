import pandas as pd
import numpy as np
import sqlite3
import matplotlib.pyplot as plt
import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
REPORTS_DIR = BASE_DIR / "reports" / "charts"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

conn = sqlite3.connect(DB_PATH)

print("Loading data for Advanced Analytics...")
nav_df = pd.read_sql("SELECT amfi_code, date, nav FROM fact_nav ORDER BY amfi_code, date", conn)
nav_df['date'] = pd.to_datetime(nav_df['date'])

fund_df = pd.read_sql("SELECT amfi_code, scheme_name FROM dim_fund", conn)

# 1. Historical VaR (95%) and CVaR
print("Computing VaR and CVaR...")
var_list = []
grouped = nav_df.groupby('amfi_code')

for code, group in grouped:
    group = group.set_index('date').sort_index()
    group['daily_return'] = group['nav'].pct_change()
    ret = group['daily_return'].dropna()
    
    if len(ret) > 250:
        var_95 = np.percentile(ret, 5)
        cvar_95 = ret[ret <= var_95].mean()
    else:
        var_95 = np.nan
        cvar_95 = np.nan
        
    var_list.append({
        'amfi_code': code,
        'VaR_95_pct': var_95 * 100,
        'CVaR_95_pct': cvar_95 * 100
    })

var_df = pd.DataFrame(var_list).merge(fund_df, on='amfi_code')
var_df.to_csv(PROCESSED_DIR / "var_cvar_report.csv", index=False)
print("Saved var_cvar_report.csv")

# 2. 90-day Rolling Sharpe for 5 selected funds
print("Computing 90-day rolling Sharpe...")
top_5_codes = var_df.head(5)['amfi_code'].tolist()
top_5_names = var_df.head(5)['scheme_name'].tolist()

plt.figure(figsize=(14, 6))
Rf = 0.065
daily_rf = (1 + Rf)**(1/252) - 1

colors = ['b', 'g', 'r', 'c', 'm']
for i, code in enumerate(top_5_codes):
    f_nav = nav_df[nav_df['amfi_code'] == code].set_index('date').sort_index()
    f_nav['ret'] = f_nav['nav'].pct_change()
    f_nav['excess_ret'] = f_nav['ret'] - daily_rf
    
    roll_mean = f_nav['excess_ret'].rolling(window=90).mean() * 252
    roll_std = f_nav['ret'].rolling(window=90).std() * np.sqrt(252)
    f_nav['rolling_sharpe'] = roll_mean / roll_std
    
    plt.plot(f_nav.index, f_nav['rolling_sharpe'], label=top_5_names[i], color=colors[i], alpha=0.8)

plt.title("90-Day Rolling Sharpe Ratio (Top 5 Funds)")
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.savefig(REPORTS_DIR / "rolling_sharpe.png")
print("Saved rolling_sharpe.png")

# 3. Sector HHI Concentration
print("Computing Sector HHI Concentration...")
holdings = pd.read_csv(PROCESSED_DIR / "09_portfolio_holdings.csv")
# HHI = Sum of squared weights
hhi_df = holdings.groupby('amfi_code').apply(lambda x: (x['weight_pct'] ** 2).sum()).reset_index(name='HHI_Score')
hhi_df = hhi_df.merge(fund_df, on='amfi_code', how='left')
hhi_df.sort_values('HHI_Score', ascending=False, inplace=True)
hhi_df.to_csv(PROCESSED_DIR / "sector_hhi.csv", index=False)

# 4. SIP Continuity & Cohort Analysis
print("Analyzing SIP Continuity...")
txns = pd.read_sql("SELECT investor_id, transaction_date, amount, amfi_code FROM fact_transactions WHERE transaction_type='SIP'", conn)
txns['transaction_date'] = pd.to_datetime(txns['transaction_date'])
txns = txns.sort_values(['investor_id', 'amfi_code', 'transaction_date'])

txns['prev_date'] = txns.groupby(['investor_id', 'amfi_code'])['transaction_date'].shift(1)
txns['gap_days'] = (txns['transaction_date'] - txns['prev_date']).dt.days

# Flag gaps > 35 days (Missed SIP)
gaps = txns[txns['gap_days'] > 35].copy()
gaps.to_csv(PROCESSED_DIR / "sip_missed_alerts.csv", index=False)
print("Saved sip_missed_alerts.csv")

print("Advanced Analytics Complete!")

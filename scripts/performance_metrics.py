import pandas as pd
import numpy as np
from scipy import stats
import sqlite3
import os
import matplotlib.pyplot as plt
from pathlib import Path

# Setup paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
REPORTS_DIR = BASE_DIR / "reports" / "charts"
PROCESSED_DIR = BASE_DIR / "data" / "processed"

os.makedirs(REPORTS_DIR, exist_ok=True)
conn = sqlite3.connect(DB_PATH)

print("Loading NAV data...")
# Load NAV history
nav_df = pd.read_sql("SELECT amfi_code, date, nav FROM fact_nav ORDER BY amfi_code, date", conn)
nav_df['date'] = pd.to_datetime(nav_df['date'])

# Get fund master info
fund_df = pd.read_sql("SELECT amfi_code, scheme_name, expense_ratio_pct FROM dim_fund", conn)

# Load Benchmark
print("Loading Benchmark data...")
bench_df = pd.read_csv(PROCESSED_DIR / "10_benchmark_indices.csv")
bench_df['date'] = pd.to_datetime(bench_df['date'], format='mixed', dayfirst=True)
bench_df = bench_df.pivot(index='date', columns='index_name', values='close_value')
bench_df = bench_df.sort_index()

# Forward fill benchmarks just in case
bench_full = pd.DataFrame(index=pd.date_range(start=bench_df.index.min(), end=bench_df.index.max()))
bench_full = bench_full.join(bench_df).ffill()

# Calculate Nifty 100 daily returns
bench_full['nifty100_ret'] = bench_full['NIFTY100'].pct_change()

# We will calculate metrics per fund
metrics_list = []

print("Computing Performance Metrics...")
grouped = nav_df.groupby('amfi_code')

for amfi_code, group in grouped:
    group = group.set_index('date').sort_index()
    
    # 1. Daily Returns
    group['daily_return'] = group['nav'].pct_change()
    
    # Drop first NaNs
    group = group.dropna(subset=['daily_return'])
    
    # Total years logic for CAGR
    years_avail = (group.index.max() - group.index.min()).days / 365.25
    
    # 2. CAGR (1yr, 3yr, 5yr)
    def calc_cagr(g, yrs):
        if years_avail < yrs:
            return np.nan
        end_nav = g['nav'].iloc[-1]
        start_date = g.index.max() - pd.DateOffset(years=yrs)
        # Find nearest date
        nearest_date = g.index[g.index <= start_date]
        if len(nearest_date) == 0:
            return np.nan
        start_nav = g.loc[nearest_date[-1], 'nav']
        return (end_nav / start_nav) ** (1/yrs) - 1

    cagr_1y = calc_cagr(group, 1)
    cagr_3y = calc_cagr(group, 3)
    cagr_5y = calc_cagr(group, 5)
    
    # 3. Sharpe Ratio
    Rf = 0.065 # 6.5% proxy
    daily_rf = (1 + Rf)**(1/252) - 1
    excess_ret = group['daily_return'] - daily_rf
    ann_excess_ret = excess_ret.mean() * 252
    ann_std = group['daily_return'].std() * np.sqrt(252)
    sharpe = ann_excess_ret / ann_std if ann_std != 0 else np.nan
    
    # 4. Sortino Ratio
    neg_ret = excess_ret[excess_ret < 0]
    downside_std = neg_ret.std() * np.sqrt(252)
    sortino = ann_excess_ret / downside_std if downside_std != 0 else np.nan
    
    # 5. Alpha and Beta vs Nifty 100
    merged = group[['daily_return']].join(bench_full[['nifty100_ret']], how='inner').dropna()
    if len(merged) > 10:
        slope, intercept, r_value, p_value, std_err = stats.linregress(merged['nifty100_ret'], merged['daily_return'])
        beta = slope
        alpha = intercept * 252 # annualized
    else:
        beta = np.nan
        alpha = np.nan
        
    # 6. Maximum Drawdown
    running_max = group['nav'].cummax()
    drawdown = (group['nav'] / running_max) - 1
    max_dd = drawdown.min()
    worst_dd_date = drawdown.idxmin()
    
    metrics_list.append({
        'amfi_code': amfi_code,
        'cagr_1yr': cagr_1y,
        'cagr_3yr': cagr_3y,
        'cagr_5yr': cagr_5y,
        'sharpe_ratio': sharpe,
        'sortino_ratio': sortino,
        'alpha': alpha,
        'beta': beta,
        'max_drawdown': max_dd
    })

metrics_df = pd.DataFrame(metrics_list)

# Join with fund info
metrics_df = pd.merge(metrics_df, fund_df, on='amfi_code', how='inner')

# 7. Fund Scorecard (0-100)
# Rankings (higher is better, except expense ratio and max DD where lower is better, hence inverse)
metrics_df['rank_3yr'] = metrics_df['cagr_3yr'].rank(ascending=True, na_option='bottom')
metrics_df['rank_sharpe'] = metrics_df['sharpe_ratio'].rank(ascending=True, na_option='bottom')
metrics_df['rank_alpha'] = metrics_df['alpha'].rank(ascending=True, na_option='bottom')
metrics_df['rank_exp_inv'] = metrics_df['expense_ratio_pct'].rank(ascending=False, na_option='bottom')
metrics_df['rank_dd_inv'] = metrics_df['max_drawdown'].rank(ascending=True, na_option='bottom') # since negative, higher value is less drawdown -> no wait. -10% is > -20%. But we want small drop. max_dd is negative. Smallest drop means highest value. So ascending=True is right!

max_rank = len(metrics_df)

# Normalize ranks to 0-100 scale before weights
def normalize(col):
    return (col - 1) / (max_rank - 1) * 100

metrics_df['score_3yr'] = normalize(metrics_df['rank_3yr']) * 0.30
metrics_df['score_sharpe'] = normalize(metrics_df['rank_sharpe']) * 0.25
metrics_df['score_alpha'] = normalize(metrics_df['rank_alpha']) * 0.20
metrics_df['score_exp'] = normalize(metrics_df['rank_exp_inv']) * 0.15
metrics_df['score_dd'] = normalize(metrics_df['rank_dd_inv']) * 0.10

metrics_df['composite_score'] = metrics_df[['score_3yr', 'score_sharpe', 'score_alpha', 'score_exp', 'score_dd']].sum(axis=1)

# Sort by scorecard
metrics_df = metrics_df.sort_values('composite_score', ascending=False)

# Export CSVs
print("Exporting metrics...")
metrics_df.to_csv(PROCESSED_DIR / "fund_scorecard.csv", index=False)
metrics_df[['amfi_code', 'scheme_name', 'alpha', 'beta']].to_csv(PROCESSED_DIR / "alpha_beta.csv", index=False)

# 8. Benchmark comparison chart
print("Plotting Benchmark Comparison...")
top_5_codes = metrics_df.head(5)['amfi_code'].tolist()
top_5_names = metrics_df.head(5)['scheme_name'].tolist()

plt.figure(figsize=(14, 8))
# Plot Benchmark
bench_to_plot = bench_full[['NIFTY50', 'NIFTY100']].dropna()
# Rebase benchmarks to 100 at common start
common_start = pd.to_datetime('2022-01-01') # roughly
bench_to_plot = bench_to_plot[bench_to_plot.index >= common_start]
bench_to_plot['Nifty 50 Rebased'] = bench_to_plot['NIFTY50'] / bench_to_plot['NIFTY50'].iloc[0] * 100
bench_to_plot['Nifty 100 Rebased'] = bench_to_plot['NIFTY100'] / bench_to_plot['NIFTY100'].iloc[0] * 100

plt.plot(bench_to_plot.index, bench_to_plot['Nifty 50 Rebased'], label='Nifty 50', color='black', linewidth=2, linestyle='--')
plt.plot(bench_to_plot.index, bench_to_plot['Nifty 100 Rebased'], label='Nifty 100', color='grey', linewidth=2, linestyle='--')

# Plot Funds
colors = ['red', 'blue', 'green', 'orange', 'purple']
for i, code in enumerate(top_5_codes):
    f_nav = nav_df[nav_df['amfi_code'] == code].set_index('date').sort_index()
    f_nav = f_nav[f_nav.index >= common_start]
    if not f_nav.empty:
        # Rebase to 100
        rebased = f_nav['nav'] / f_nav['nav'].iloc[0] * 100
        plt.plot(f_nav.index, rebased, label=top_5_names[i], color=colors[i])

plt.title('Top 5 Funds vs Benchmarks (Rebased to 100)')
plt.ylabel('Rebased NAV / Index Value')
plt.legend(bbox_to_anchor=(1.05, 1), loc='upper left')
plt.tight_layout()
plt.savefig(REPORTS_DIR / "benchmark_comparison.png")
print("Saved benchmark_comparison.png")
print("Day 4 Analytics Complete!")

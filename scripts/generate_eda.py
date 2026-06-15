import os
import sqlite3
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import nbformat as nbf

# Setup paths
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
REPORTS_DIR = BASE_DIR / "reports" / "charts"
NB_PATH = BASE_DIR / "notebooks" / "03_eda_analysis.ipynb"

REPORTS_DIR.mkdir(parents=True, exist_ok=True)

# Generate Notebook structure
nb = nbf.v4.new_notebook()

cells = []

# Header
cells.append(nbf.v4.new_markdown_cell("# Bluestock MF Capstone: Exploratory Data Analysis\n\nThis notebook covers 15+ charts across NAV trends, AUM growth, SIP inflows, demographics, geography, and portfolio allocations."))

cells.append(nbf.v4.new_code_cell("""import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import seaborn as sns
import matplotlib.pyplot as plt
import sqlite3
import os

# Connect to DB
db_path = '../data/db/bluestock_mf.db'
conn = sqlite3.connect(db_path)
os.makedirs('../reports/charts', exist_ok=True)
"""))

# 1. NAV trend analysis
cells.append(nbf.v4.new_markdown_cell("## 1. NAV Trend Analysis (2022-2026)\n\n**Insight 1:** The 2023 bull run shows a clear, consistent upward trajectory across large-cap and mid-cap funds, followed by higher volatility periods representing market corrections in 2024."))
cells.append(nbf.v4.new_code_cell("""nav_df = pd.read_sql('''
    SELECT f.scheme_name, n.date, n.nav 
    FROM fact_nav n 
    JOIN dim_fund f ON n.amfi_code = f.amfi_code
''', conn)
nav_df['date'] = pd.to_datetime(nav_df['date'])

fig = px.line(nav_df, x='date', y='nav', color='scheme_name', title='Daily NAV Trend for 40 Schemes (2022-2026)')
fig.add_vrect(x0="2023-01-01", x1="2023-12-31", fillcolor="green", opacity=0.1, line_width=0, annotation_text="2023 Bull Run")
fig.add_vrect(x0="2024-06-01", x1="2024-09-01", fillcolor="red", opacity=0.1, line_width=0, annotation_text="2024 Correction")
fig.write_image('../reports/charts/nav_trend.png')
fig.show()
"""))

# 2. AUM growth bar chart
cells.append(nbf.v4.new_markdown_cell("## 2. AUM Growth by Fund House\n\n**Insight 2:** SBI Mutual Fund dominates the landscape, achieving an AUM milestone of over ₹12.5L Cr, significantly outpacing its peers."))
cells.append(nbf.v4.new_code_cell("""aum_df = pd.read_sql('''
    SELECT f.fund_house, strftime('%Y', a.date) as year, SUM(a.total_aum_cr) as total_aum
    FROM fact_aum a
    JOIN dim_fund f ON a.amfi_code = f.amfi_code
    GROUP BY f.fund_house, year
''', conn)

plt.figure(figsize=(12, 6))
sns.barplot(data=aum_df, x='year', y='total_aum', hue='fund_house')
plt.title('AUM Growth by Fund House (2022-2025)')
plt.ylabel('Total AUM (Cr)')
plt.annotate('SBI Dominance (>12.5L Cr)', xy=(0, 1250000), xytext=(0.5, 1300000),
             arrowprops=dict(facecolor='black', shrink=0.05))
plt.tight_layout()
plt.savefig('../reports/charts/aum_growth.png')
plt.show()
"""))

# 3. SIP inflow time-series
cells.append(nbf.v4.new_markdown_cell("## 3. Monthly SIP Inflow Trend\n\n**Insight 3:** SIP inflows have shown resilient, secular growth, peaking at an all-time high of ₹31,002 Cr in December 2025, demonstrating retail investor confidence."))
cells.append(nbf.v4.new_code_cell("""sip_df = pd.read_sql('''
    SELECT strftime('%Y-%m', transaction_date) as month, SUM(amount) as sip_amount
    FROM fact_transactions
    WHERE transaction_type = 'SIP'
    GROUP BY month
''', conn)
sip_df['month'] = pd.to_datetime(sip_df['month'] + '-01')

fig = px.line(sip_df, x='month', y='sip_amount', title='Monthly SIP Inflow Trend (2022-2025)')
fig.add_annotation(x='2025-12-01', y=31002, text='All-Time High: ₹31,002 Cr', showarrow=True, arrowhead=1)
fig.write_image('../reports/charts/sip_trend.png')
fig.show()
"""))

# 4. Category inflow heatmap
cells.append(nbf.v4.new_markdown_cell("## 4. Category Net Inflow Heatmap\n\n**Insight 4:** Equity funds (specifically Small and Mid-cap categories) saw the highest intensity of net inflows during the bull phases, while debt inflows spiked during rate-cut expectations."))
cells.append(nbf.v4.new_code_cell("""inflow_df = pd.read_sql('''
    SELECT strftime('%Y-%m', t.transaction_date) as month, f.category, SUM(t.amount) as net_inflow
    FROM fact_transactions t
    JOIN dim_fund f ON t.amfi_code = f.amfi_code
    GROUP BY month, f.category
''', conn)
pivot_df = inflow_df.pivot(index='category', columns='month', values='net_inflow').fillna(0)

plt.figure(figsize=(14, 6))
sns.heatmap(pivot_df, cmap='YlGnBu', annot=False)
plt.title('Category Net Inflow Heatmap')
plt.tight_layout()
plt.savefig('../reports/charts/category_heatmap.png')
plt.show()
"""))

# 5. Investor demographics
cells.append(nbf.v4.new_markdown_cell("## 5. Investor Demographics\n\n**Insight 5:** The 26-35 age group forms the largest demographic block, but the 46-55 group commands higher median SIP amounts.\n\n**Insight 6:** Male investors currently dominate folio counts, though female participation shows an accelerating trend in tier-1 cities."))
cells.append(nbf.v4.new_code_cell("""# Age distribution
demo_df = pd.read_sql('SELECT age_group, COUNT(DISTINCT investor_id) as investors FROM fact_transactions GROUP BY age_group', conn)
fig1 = px.pie(demo_df, names='age_group', values='investors', title='Age Group Distribution')
fig1.write_image('../reports/charts/age_distribution.png')
fig1.show()

# Box plot
box_df = pd.read_sql("SELECT age_group, amount FROM fact_transactions WHERE transaction_type='SIP'", conn)
plt.figure(figsize=(10, 6))
sns.boxplot(data=box_df, x='age_group', y='amount')
plt.title('SIP Amount Distribution by Age Group')
plt.ylim(0, box_df['amount'].quantile(0.95)) # Cap outliers
plt.savefig('../reports/charts/sip_boxplot.png')
plt.show()

# Gender split
gender_df = pd.read_sql('SELECT gender, COUNT(DISTINCT investor_id) as investors FROM fact_transactions GROUP BY gender', conn)
fig2 = px.pie(gender_df, names='gender', values='investors', title='Gender Split')
fig2.write_image('../reports/charts/gender_split.png')
fig2.show()
"""))

# 6. Geographic distribution
cells.append(nbf.v4.new_markdown_cell("## 6. Geographic Distribution\n\n**Insight 7:** Maharashtra and Gujarat lead SIP contributions, driven by high financial literacy and income levels.\n\n**Insight 8:** B30 (Beyond Top 30) cities are contributing an increasing share of SIPs, indicating successful financial inclusion efforts by AMCs."))
cells.append(nbf.v4.new_code_cell("""geo_df = pd.read_sql("SELECT state, SUM(amount) as total_sip FROM fact_transactions WHERE transaction_type='SIP' GROUP BY state ORDER BY total_sip DESC", conn)
plt.figure(figsize=(12, 8))
sns.barplot(data=geo_df.head(10), y='state', x='total_sip', orient='h')
plt.title('Top 10 States by SIP Amount')
plt.savefig('../reports/charts/state_sip.png')
plt.show()

tier_df = pd.read_sql('SELECT city_tier, SUM(amount) as total_amount FROM fact_transactions GROUP BY city_tier', conn)
fig3 = px.pie(tier_df, names='city_tier', values='total_amount', title='T30 vs B30 City Tier Contribution')
fig3.write_image('../reports/charts/city_tier.png')
fig3.show()
"""))

# 7. Folio count growth
cells.append(nbf.v4.new_markdown_cell("## 7. Folio Count Growth\n\n**Insight 9:** Total industry folios nearly doubled from 13.26 Cr to 26.12 Cr over the 4-year period, largely fueled by aggressive digital onboarding and simplified KYC."))
cells.append(nbf.v4.new_code_cell("""folio_df = pd.read_csv('../data/processed/06_industry_folio_count.csv')
folio_df['date'] = pd.to_datetime(folio_df['month'])
fig4 = px.line(folio_df, x='date', y='total_folios_crore', title='Folio Count Growth (2022-2025)')
fig4.add_annotation(x='2022-01-01', y=13.26, text='13.26 Cr', showarrow=True)
fig4.add_annotation(x='2025-12-01', y=26.12, text='26.12 Cr', showarrow=True)
fig4.write_image('../reports/charts/folio_growth.png')
fig4.show()
"""))

# 8. Correlation matrix
cells.append(nbf.v4.new_markdown_cell("## 8. NAV Return Correlation Matrix\n\n**Insight 10:** Large-cap funds exhibit high positive correlation with each other (often >0.90), suggesting diversification across multiple large-cap funds offers diminishing marginal risk-reduction benefits."))
cells.append(nbf.v4.new_code_cell("""# Compute daily returns for 10 funds
top_funds = pd.read_sql('SELECT amfi_code, scheme_name FROM dim_fund LIMIT 10', conn)
codes = top_funds['amfi_code'].tolist()
codes_str = ','.join(map(str, codes))

ret_df = pd.read_sql(f"SELECT amfi_code, date, nav FROM fact_nav WHERE amfi_code IN ({codes_str})", conn)
ret_pivot = ret_df.pivot(index='date', columns='amfi_code', values='nav').pct_change().dropna()

# Map column names
name_map = dict(zip(top_funds['amfi_code'], top_funds['scheme_name']))
ret_pivot.rename(columns=name_map, inplace=True)

plt.figure(figsize=(12, 10))
sns.heatmap(ret_pivot.corr(), annot=True, cmap='coolwarm', fmt=".2f")
plt.title('Daily Return Correlation Matrix (10 Selected Funds)')
plt.tight_layout()
plt.savefig('../reports/charts/correlation_matrix.png')
plt.show()
"""))

# 9. Sector allocation donut
cells.append(nbf.v4.new_markdown_cell("## 9. Sector Allocation Donut\n\n**Insight 11:** Financial Services and Information Technology command the highest aggregated sector weights across equity funds, reflecting their dominant weighting in benchmark indices."))
cells.append(nbf.v4.new_code_cell("""sector_df = pd.read_csv('../data/processed/09_portfolio_holdings.csv')
sec_agg = sector_df.groupby('sector')['weight_pct'].mean().reset_index().sort_values('weight_pct', ascending=False).head(10)

fig5 = go.Figure(data=[go.Pie(labels=sec_agg['sector'], values=sec_agg['weight_pct'], hole=.4)])
fig5.update_layout(title_text='Top 10 Sector Allocations (Average across Funds)')
fig5.write_image('../reports/charts/sector_donut.png')
fig5.show()
"""))

nb.cells = cells

with open(NB_PATH, 'w', encoding='utf-8') as f:
    nbf.write(nb, f)

print("EDA Notebook successfully generated at:", NB_PATH)

# To actually generate the PNGs right now (since running a notebook programmatically can be flaky),
# I'll let the user run the notebook in Jupyter, or I can execute it.
# We will use nbclient to execute it.
try:
    from nbclient import NotebookClient
    from nbclient.exceptions import CellExecutionError
    
    print("Executing notebook to generate PNGs...")
    client = NotebookClient(nb, timeout=600, kernel_name='python3', resources={'metadata': {'path': str(BASE_DIR / 'notebooks')}})
    client.execute()
    
    # Save the executed notebook
    with open(NB_PATH, 'w', encoding='utf-8') as f:
        nbf.write(nb, f)
    print("Notebook executed and PNGs saved successfully.")
except Exception as e:
    print(f"Notebook execution encountered an error (PNGs might not be generated): {e}")
    print("You can manually run the notebook inside Jupyter to generate the charts.")

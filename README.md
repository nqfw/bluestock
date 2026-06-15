# Bluestock MF Capstone Project

## 📖 Project Overview
This project is an end-to-end data analytics and business intelligence solution for analyzing the Indian Mutual Fund industry. It ingests raw CSV datasets, performs rigorous ETL (Extract, Transform, Load) processes, warehouses data in a SQLite Star Schema, generates programmatic EDA, computes advanced financial performance metrics (Sharpe, CAGR, VaR), and provides an interactive dashboard.

## 🚀 Setup Instructions

### Prerequisites
- Python 3.10+
- Virtual Environment (recommended)

### Installation
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd bluestock_mf_capstone
   ```
2. Install the required dependencies:
   ```bash
   pip install pandas numpy sqlalchemy plotly seaborn matplotlib scipy streamlit fpdf2 python-pptx jupyter nbclient
   ```

## ⚙️ How to Run the Pipeline
We have provided a master execution script that automates the ETL, metric calculations, and advanced analytics in sequential order.

Run the pipeline from the project root:
```bash
python run_pipeline.py
```
*Note: Ensure all raw datasets are placed in `data/raw/` before running the pipeline.*

## 📈 How to Open the Dashboard
The interactive Business Intelligence dashboard was built using Streamlit (replacing Power BI per Bonus Challenge requirements). 

To launch the dashboard:
```bash
streamlit run dashboard/app.py
```

### Optional: Publishing to Streamlit Community Cloud
To publish this dashboard so anyone can access it via a URL:
1. Push this repository to GitHub.
2. Sign up for a free account at [Streamlit Community Cloud](https://share.streamlit.io/).
3. Click "New app", select your repository, set the branch to `master`, and the main file path to `dashboard/app.py`.
4. Click Deploy! Your app will be live and shareable.

## 🗂️ Dataset Descriptions
- **01_fund_master.csv**: Base dimensional data for mutual fund schemes (Categories, Expense Ratios, Fund Houses).
- **02_nav_history.csv**: Daily Historical Net Asset Value (NAV) data across funds.
- **03_aum_by_fund_house.csv**: Asset Under Management (AUM) values aggregated by AMC.
- **06_industry_folio_count.csv**: Temporal folio growth demonstrating retail participation.
- **07_scheme_performance.csv**: Trailing performance metrics (1Y, 3Y, 5Y Returns).
- **08_investor_transactions.csv**: Fictionalized demographic and transactional data (SIP/Lumpsum).
- **09_portfolio_holdings.csv**: Asset allocations and weightings for each mutual fund.
- **10_benchmark_indices.csv**: Historical returns for broad market indices (e.g., NIFTY 50, NIFTY 100) used for Alpha/Beta calculations.

---
*Created by the Advanced Capstone AI Agent.*

import pandas as pd
import sqlite3
import argparse
from pathlib import Path

def get_recommendations(risk_profile, top_n=3):
    BASE_DIR = Path(__file__).resolve().parent.parent
    DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"
    SCORECARD_PATH = BASE_DIR / "data" / "processed" / "fund_scorecard.csv"
    
    if not SCORECARD_PATH.exists():
        print("Error: fund_scorecard.csv not found. Run performance metrics first.")
        return
        
    scores = pd.read_csv(SCORECARD_PATH)
    
    risk_mapping = {
        'conservative': ['Liquid', 'Gilt', 'Debt'],
        'moderate': ['Large Cap', 'Hybrid', 'Flexi Cap'],
        'aggressive': ['Mid Cap', 'Small Cap', 'Sectoral']
    }
    
    categories = risk_mapping.get(risk_profile.lower(), [])
    
    if not categories:
        print(f"Unknown risk profile: {risk_profile}. Choose conservative, moderate, or aggressive.")
        return
    
    # Filter by risk category
    # Fetch categories from DB
    conn = sqlite3.connect(DB_PATH)
    fund_df = pd.read_sql("SELECT amfi_code, category FROM dim_fund", conn)
    scores = pd.merge(scores, fund_df, on='amfi_code', how='left')
    
    subset = scores[scores['category'].isin(categories)].copy()
    
    # Sort by Sharpe Ratio
    top_funds = subset.sort_values('sharpe_ratio', ascending=False).head(top_n)
    
    print(f"\n--- Top {top_n} Recommendations for {risk_profile.upper()} Risk Profile ---")
    for idx, row in top_funds.iterrows():
        print(f"Fund: {row['scheme_name']}")
        print(f"Category: {row['category']}")
        print(f"Sharpe Ratio: {row['sharpe_ratio']:.2f}")
        print(f"3Y CAGR: {row['cagr_3yr']*100:.2f}%")
        print(f"Alpha: {row['alpha']:.2f}")
        print("-" * 40)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Mutual Fund Recommender')
    parser.add_argument('risk', type=str, help='Risk Profile (conservative, moderate, aggressive)')
    args = parser.parse_args()
    
    get_recommendations(args.risk)

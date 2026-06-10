import pandas as pd
import numpy as np
from sqlalchemy import create_engine
import os
import glob
from pathlib import Path

# Set up paths
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DIR = BASE_DIR / "data" / "raw"
PROCESSED_DIR = BASE_DIR / "data" / "processed"
DB_PATH = BASE_DIR / "data" / "db" / "bluestock_mf.db"

# Ensure processed directory exists
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

# 1. Clean nav_history.csv
print("Cleaning nav_history.csv...")
nav_path = RAW_DIR / "02_nav_history.csv"
if nav_path.exists():
    nav_df = pd.read_csv(nav_path)
    nav_df['date'] = pd.to_datetime(nav_df['date'], format='mixed', dayfirst=True)
    # Remove duplicates
    nav_df = nav_df.drop_duplicates(subset=['amfi_code', 'date'])
    # Validate NAV > 0
    nav_df = nav_df[nav_df['nav'] > 0]
    
    # Forward-fill missing NAV for holidays/weekends
    # Create a full date range for each fund
    clean_navs = []
    for code, group in nav_df.groupby('amfi_code'):
        group = group.set_index('date').sort_index()
        # Reindex to full date range
        full_idx = pd.date_range(start=group.index.min(), end=group.index.max(), freq='D')
        group = group.reindex(full_idx)
        # Ffill
        group['nav'] = group['nav'].ffill()
        group['amfi_code'] = code
        clean_navs.append(group.reset_index().rename(columns={'index': 'date'}))
        
    nav_clean_df = pd.concat(clean_navs, ignore_index=True)
    nav_clean_df.to_csv(PROCESSED_DIR / "02_nav_history.csv", index=False)
else:
    print(f"Warning: {nav_path} not found.")

# 2. Clean investor_transactions.csv
print("Cleaning investor_transactions.csv...")
txn_path = RAW_DIR / "08_investor_transactions.csv"
if txn_path.exists():
    txn_df = pd.read_csv(txn_path)
    
    # Standardise transaction_type values
    type_map = {
        'sip': 'SIP', 'SIP': 'SIP', 'Systematic Investment': 'SIP',
        'lumpsum': 'Lumpsum', 'LUMPSUM': 'Lumpsum', 'Lump Sum': 'Lumpsum',
        'redemption': 'Redemption', 'REDEMPTION': 'Redemption', 'Withdrawal': 'Redemption'
    }
    txn_df['transaction_type'] = txn_df['transaction_type'].map(type_map).fillna(txn_df['transaction_type'])
    
    # Validate amount > 0
    if 'amount_inr' in txn_df.columns:
        txn_df = txn_df.rename(columns={'amount_inr': 'amount'})
    txn_df = txn_df[txn_df['amount'] > 0]
    
    # Fix date formats
    txn_df['transaction_date'] = pd.to_datetime(txn_df['transaction_date'], format='mixed', dayfirst=True)
    
    # Check KYC status enum values
    kyc_valid = ['Verified', 'Pending', 'Rejected']
    txn_df['kyc_status'] = txn_df['kyc_status'].apply(lambda x: x if x in kyc_valid else 'Unknown')
    
    txn_df.to_csv(PROCESSED_DIR / "08_investor_transactions.csv", index=False)
else:
    print(f"Warning: {txn_path} not found.")

# 3. Clean scheme_performance.csv
print("Cleaning scheme_performance.csv...")
perf_path = RAW_DIR / "07_scheme_performance.csv"
if perf_path.exists():
    perf_df = pd.read_csv(perf_path)
    
    # Validate all return values are numeric
    return_cols = ['1yr_return', '3yr_return', '5yr_return']
    for col in return_cols:
        if col in perf_df.columns:
            perf_df[col] = pd.to_numeric(perf_df[col], errors='coerce')
    
    # Check expense_ratio range (0.1% - 2.5%)
    if 'expense_ratio_pct' in perf_df.columns:
        # Just flagging or filtering, let's clip or filter anomalous ones.
        # Instructions: "flag anomalies". We'll create a flag column.
        perf_df['is_expense_anomalous'] = ~perf_df['expense_ratio_pct'].between(0.1, 2.5)
        
    perf_df.to_csv(PROCESSED_DIR / "07_scheme_performance.csv", index=False)
else:
    print(f"Warning: {perf_path} not found.")

# 4. Process all other CSVs by simply copying them to processed (or light cleaning)
print("Processing remaining datasets...")
for file in RAW_DIR.glob("*.csv"):
    if file.name not in ["02_nav_history.csv", "08_investor_transactions.csv", "07_scheme_performance.csv"]:
        df = pd.read_csv(file)
        df.to_csv(PROCESSED_DIR / file.name, index=False)

# 5. Load to SQLite DB
print("Loading datasets into SQLite...")
engine = create_engine(f"sqlite:///{DB_PATH}")

# Execute schema to create tables
schema_path = BASE_DIR / "sql" / "schema.sql"
if schema_path.exists():
    with engine.connect() as conn:
        with open(schema_path, 'r') as f:
            # SQLAlchemy text() is needed for executing scripts or we can just run split commands
            from sqlalchemy import text
            schema_sql = f.read()
            for statement in schema_sql.split(';'):
                if statement.strip():
                    conn.execute(text(statement))
        conn.commit()
    print("Schema created successfully.")

# Map CSVs to dimension/fact tables and load using to_sql
table_mapping = {
    "01_fund_master.csv": "dim_fund",
    "02_nav_history.csv": "fact_nav",
    "07_scheme_performance.csv": "fact_performance",
    "08_investor_transactions.csv": "fact_transactions"
    # Additional mappings can be added based on columns
}

for csv_name, table_name in table_mapping.items():
    csv_path = PROCESSED_DIR / csv_name
    if csv_path.exists():
        df = pd.read_csv(csv_path)
        print(f"Loading {csv_name} into {table_name} ({len(df)} rows)...")
        # Load data, replace existing if needed, or append
        try:
            df.to_sql(table_name, con=engine, if_exists='append', index=False)
        except Exception as e:
            print(f"Error loading {table_name}: {e}")

print("ETL Pipeline completed successfully!")

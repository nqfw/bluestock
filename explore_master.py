import pandas as pd

df = pd.read_csv("data/raw/01_fund_master.csv")

print("--- Fund Master Exploration ---")
print("Unique Fund Houses:", df['fund_house'].unique().tolist())
print("Unique Categories:", df['category'].unique().tolist())
print("Unique Sub-Categories:", df['sub_category'].unique().tolist())
print("Unique Risk Categories:", df['risk_category'].unique().tolist())

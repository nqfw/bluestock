import pandas as pd
import os

fund_master_path = "data/raw/01_fund_master.csv"
nav_history_path = "data/raw/02_nav_history.csv"

if os.path.exists(fund_master_path) and os.path.exists(nav_history_path):
    fund_master = pd.read_csv(fund_master_path)
    nav_history = pd.read_csv(nav_history_path)
    
    master_codes = set(fund_master['amfi_code'])
    nav_codes = set(nav_history['amfi_code'])
    
    missing_in_nav = master_codes - nav_codes
    
    print("--- AMFI Validation Summary ---")
    print(f"Total Unique AMFI Codes in Fund Master: {len(master_codes)}")
    print(f"Total Unique AMFI Codes in NAV History: {len(nav_codes)}")
    
    if len(missing_in_nav) == 0:
        print("Validation Passed: All AMFI codes in fund_master exist in nav_history.")
    else:
        print(f"Validation Failed: {len(missing_in_nav)} codes from fund_master are missing in nav_history.")
        print(f"Missing Codes: {sorted(list(missing_in_nav))}")
    
    # Let's also check if nav_history has codes not in fund_master
    extra_in_nav = nav_codes - master_codes
    if len(extra_in_nav) > 0:
        print(f"Note: There are {len(extra_in_nav)} AMFI codes in nav_history that are NOT in fund_master.")
else:
    print("Files not found.")

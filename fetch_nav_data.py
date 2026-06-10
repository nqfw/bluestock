import requests
import pandas as pd
import os

FUNDS = {
    "HDFC_Top_100_Direct": "125497",
    "SBI_Bluechip": "119551",
    "ICICI_Bluechip": "120503",
    "Nippon_Large_Cap": "118632",
    "Axis_Bluechip": "119092",
    "Kotak_Bluechip": "120841"
}

RAW_DATA_DIR = os.path.join("data", "raw")
os.makedirs(RAW_DATA_DIR, exist_ok=True)

def fetch_and_save_nav(fund_name, fund_code):
    url = f"https://api.mfapi.in/mf/{fund_code}"
    print(f"Fetching data for {fund_name} ({fund_code})...")
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        if "data" in data and len(data["data"]) > 0:
            df = pd.DataFrame(data["data"])
            
            # Additional info
            meta = data.get("meta", {})
            df["fund_house"] = meta.get("fund_house", "")
            df["scheme_category"] = meta.get("scheme_category", "")
            df["scheme_name"] = meta.get("scheme_name", "")
            
            csv_path = os.path.join(RAW_DATA_DIR, f"{fund_name}_{fund_code}.csv")
            df.to_csv(csv_path, index=False)
            print(f"Saved {csv_path}")
        else:
            print(f"No NAV data found for {fund_code}")
    else:
        print(f"Failed to fetch data for {fund_code}. Status: {response.status_code}")

if __name__ == "__main__":
    for name, code in FUNDS.items():
        fetch_and_save_nav(name, code)
    print("Done fetching NAV data.")

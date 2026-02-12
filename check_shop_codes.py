
import pandas as pd
import glob
import os

target_dir = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\SHOP"
shop_files = glob.glob(os.path.join(target_dir, "*SHOP*.xlsx"))

print(f"Scanning {len(shop_files)} SHOP files...")
found_codes = []

for f in shop_files:
    try:
        df = pd.read_excel(f, header=None)
        # Simple search for Code column
        # Assuming header row has "Mã SP"
        header_idx = -1
        for i, row in df.iterrows():
            row_str = " ".join([str(v) for v in row.values]).lower()
            if "mã" in row_str and "sp" in row_str:
                header_idx = i
                break
        
        if header_idx != -1:
            df.columns = df.iloc[header_idx]
            df = df.iloc[header_idx+1:]
            
            # Find col
            col = next((c for c in df.columns if "mã" in str(c).lower() and "sp" in str(c).lower()), None)
            if col:
                codes = df[col].astype(str).tolist()
                found_codes.extend(codes)
    except Exception as e:
        print(f"Error: {e}")

search_term = "T1S1&3-SP01"
matches = [c for c in found_codes if search_term in c]
print(f"Found {len(matches)} matches for '{search_term}':")
for m in matches:
    print(f" - {m}")

if not matches:
    print("Code NOT found in SHOP files.")

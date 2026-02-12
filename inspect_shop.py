import pandas as pd
import sys
import io

# Force UTF-8 stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

shop_file = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\NESTING\251230_R02_BD_ECO_92_NESTING NAM O S01 S03 (Nam O T3).xlsx"
# Wait, parent folder might be NAM O?
# ls output:
# E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM O S01 S03\VT\CNC\NESTING
# Ah, the parent folder is NAM O in LS output too!
shop_file = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM O S01 S03\VT\CNC\NESTING\251230_R02_BD_ECO_92_NESTING NAM O S01 S03 (Nam O T3).xlsx"

try:
    print("Reading SHOP file...")
    df = pd.read_excel(shop_file, nrows=10, header=None)
    for idx, row in df.iterrows():
        # Convert values to string to avoid print issues, filter None
        vals = [str(v) for v in row.values if pd.notna(v)]
        print(f"Row {idx}: {vals}")
except Exception as e:
    print(f"Error: {e}")

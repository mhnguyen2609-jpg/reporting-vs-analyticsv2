import pandas as pd
import os
import sys

# Force UTF-8 for Windows console
sys.stdout.reconfigure(encoding='utf-8')

file_path = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\NESTING\251230_R02_BD_ECO_92_NESTING NAM Ô S01 S03 (Nam O T3)_PROCESSED.xlsx"

if not os.path.exists(file_path):
    print("File not found")
    exit()

# Try reading first few rows to find header
df = pd.read_excel(file_path, header=None, nrows=20)
print(df.to_string())

print("\n--- Potential Headers ---")
for idx, row in df.iterrows():
    print(f"Row {idx}: {row.values}")

import glob
import os
import pandas as pd
import sys
import io

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

root_dir = r"E:\Dropbox\Apps\remotely-save\LIFE\Report"
pattern = os.path.join(root_dir, "**", "*NESTING*.xlsx")

print(f"Searching for: {pattern}")
files = glob.glob(pattern, recursive=True)

print(f"Found {len(files)} files.")
for f in files:
    print(f"Match: {f}")
    
# Inspect the one in CNC\NESTING
for f in files:
    if "CNC" in f and "NESTING" in f:
        print(f"\nInspecting CNC NESTING file: {f}")
        try:
            df = pd.read_excel(f, nrows=10, header=None)
            print(df.to_string())
        except Exception as e:
            print(f"Error reading {f}: {e}")
        break

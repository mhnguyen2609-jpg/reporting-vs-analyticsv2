
import pandas as pd
import glob
import os

target_dir = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\NESTING"
files = glob.glob(os.path.join(target_dir, "*.xlsx"))

if files:
    f = files[0]
    print(f"Checking NESTING file: {os.path.basename(f)}")
    try:
        df = pd.read_excel(f, nrows=5)
        print("Columns:", df.columns.tolist())
        print(df.head().to_string())
    except Exception as e:
        print(e)
else:
    print("No NESTING files found.")

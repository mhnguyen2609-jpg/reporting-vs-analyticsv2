import sys
import pandas as pd

# Force UTF-8 for Windows console
sys.stdout.reconfigure(encoding='utf-8')

pd.set_option('display.max_rows', 50)
pd.set_option('display.max_columns', 20)
pd.set_option('display.width', 1000)

file_path = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\SHOP\251230_R02_BD_ECO_92_SHOPT NAM Ô S01 S03 (TANG 3 S01 SG).xlsx"

print(f"Reading {file_path}")
df = pd.read_excel(file_path, header=None)

# Normalize header manually based on finding
header_row = 9
df.columns = df.iloc[header_row]
df = df[header_row + 1:]

print("Columns:", df.columns.tolist())
qty_col = 'Số lượng'

if qty_col in df.columns:
    print(f"'{qty_col}' column found.")
    non_null = df[df[qty_col].notna()]
    print(f"Non-null count: {len(non_null)}")
    if len(non_null) > 0:
        print("Sample non-null rows:")
        print(non_null[[qty_col, 'Tên SP', 'Mã SP']].head(10))
    else:
        print("Column is entirely empty/NaN.")
else:
    print(f"'{qty_col}' column NOT found.")

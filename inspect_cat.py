import pandas as pd

file_path = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\CAT\TC251230_Ô S01 S03 (TẦNG 1 S01 VÀ S03) SX LẦN 1.xlsx"

try:
    xl = pd.ExcelFile(file_path)
    print("Sheet Names:", xl.sheet_names)
    
    # Try reading the first sheet if DATA is not found
    sheet_to_read = 'DATA' if 'DATA' in xl.sheet_names else xl.sheet_names[0]
    print(f"Reading sheet: {sheet_to_read}")
    
    df = pd.read_excel(file_path, sheet_name=sheet_to_read, nrows=5)
    print("Columns:", list(df.columns))
    print("-" * 30)
    # Check for requested columns
    cols_to_check = ['LABEL', 'MATERIAL', 'GRAIN', 'LENGTH', 'WIDTH', 'THICKNESS']
    available_cols = [c for c in cols_to_check if c in df.columns]
    print(df[available_cols].to_string())
except Exception as e:
    print(f"Error: {e}")

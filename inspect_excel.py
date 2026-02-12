
import pandas as pd
import os
import sys

file_path = "E:\\Dropbox\\Apps\\remotely-save\\LIFE\\Report\\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\\VT\\CNC\\CAT\\TC251230_Ô S01 S03 (TẦNG 1 S01 VÀ S03) SX LẦN 1.xlsx"

try:
    xl = pd.ExcelFile(file_path)
    print("Sheet names:", xl.sheet_names)
    
    target_sheet = None
    
    sheet_map = {s.lower(): s for s in xl.sheet_names}
    
    if "sum" in sheet_map:
        target_sheet = sheet_map["sum"]
    else:
        # try to find containing "sum"
        for s in xl.sheet_names:
            if "sum" in s.lower():
                target_sheet = s
                break
    
    with open("inspect_output.txt", "w", encoding="utf-8") as f:
        if target_sheet:
            f.write(f"Reading sheet: {target_sheet}\n")
            df = pd.read_excel(file_path, sheet_name=target_sheet)
            f.write(f"Columns: {df.columns.tolist()}\n")
            f.write("Head:\n")
            f.write(df.iloc[5:35].to_string() + "\n")
        else:
            f.write("Could not find a sheet named 'sum' or containing 'sum'.\n")

except Exception as e:
    print(f"Error: {e}")

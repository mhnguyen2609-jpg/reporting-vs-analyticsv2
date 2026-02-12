
import os
import pandas as pd
import sys

# Set encoding for output
sys.stdout.reconfigure(encoding='utf-8')

root = r'E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03'

def find_files(root_dir):
    cat_file = None
    nesting_file = None
    
    for dirpath, dirnames, filenames in os.walk(root_dir):
        # Check folder context for stricter identification
        folder_upper = os.path.basename(dirpath).upper()
        
        for fn in filenames:
            if fn.lower().endswith(('.xlsx', '.xls')) and not fn.startswith('~$'):
                full_path = os.path.join(dirpath, fn)
                
                # Check for CAT file
                if 'CAT' in folder_upper or 'CẮT' in folder_upper:
                     if not cat_file: cat_file = full_path
                
                # Check for NESTING file
                if 'NESTING' in folder_upper:
                     if not nesting_file: nesting_file = full_path
                     
        if cat_file and nesting_file: break
    
    return cat_file, nesting_file

cat_f, nesting_f = find_files(root)

print(f"CAT File: {cat_f}")
print(f"NESTING File: {nesting_f}")
print("-" * 30)

def inspect_data_sheet(filepath, label):
    if not filepath:
        print(f"No {label} file found.")
        return

    try:
        xls = pd.ExcelFile(filepath)
        print(f"[{label}] Sheets: {xls.sheet_names}")
        
        if 'Data' in xls.sheet_names:
            df = pd.read_excel(filepath, sheet_name='Data', nrows=5)
            print(f"[{label}] 'Data' Sheet Head:")
            print(df.to_string())
            print(f"[{label}] Columns: {list(df.columns)}")
        else:
            print(f"[{label}] No 'Data' sheet found.")
            
    except Exception as e:
        print(f"Error reading {label}: {e}")
    print("-" * 30)

inspect_data_sheet(cat_f, "CAT")
inspect_data_sheet(nesting_f, "NESTING")

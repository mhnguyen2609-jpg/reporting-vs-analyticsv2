import pandas as pd
import sys
import os

# Force UTF-8 for Windows console
sys.stdout.reconfigure(encoding='utf-8')

pd.set_option('display.max_rows', 100)
pd.set_option('display.max_columns', 20)
pd.set_option('display.width', 1000)

target_dir = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\SHOP"

print(f"Scanning {target_dir}...")

for filename in os.listdir(target_dir):
    if not filename.endswith(('.xlsx', '.xls')): continue
    
    file_path = os.path.join(target_dir, filename)
    print(f"\nReading {filename}")
    
    try:
        # Read file
        df = pd.read_excel(file_path, header=None)
        
        # Assume header is at row 9 based on previous analysis
        header_row = 9
        if len(df) > header_row + 1:
            df.columns = df.iloc[header_row]
            df = df[header_row + 1:]
            
            # Find Note col
            note_cols = [c for c in df.columns if isinstance(c, str) and 'ghi' in c.lower() and 'chú' in c.lower()]
            
            if note_cols:
                note_col = note_cols[0]
                print(f"Found Note column: '{note_col}'")
                
                # Filter non-null notes
                notes = df[note_col].dropna().astype(str).unique()
                print("Unique values in Ghi chú:")
                for n in notes:
                    print(f"  - [{n}]")
            else:
                 print("Note column NOT found.")
                 print("Columns:", df.columns.tolist())
        else:
            print("File too short.")

    except Exception as e:
        print(f"Error: {e}")


import sys
import os
import traceback

# Add project root to path
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

print(f"Project Root: {PROJECT_ROOT}")

try:
    from src.extract_product_table import extract_product_logs, save_product_logs
    
    print("Import successful. Starting extraction...")
    
    DEFAULT_ROOT = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03"
    
    df = extract_product_logs(DEFAULT_ROOT)
    print(f"Extraction complete. found {len(df)} rows.")
    
    print("Saving logs...")
    save_product_logs(df, PROJECT_ROOT)
    print("Save complete.")

except Exception:
    traceback.print_exc()

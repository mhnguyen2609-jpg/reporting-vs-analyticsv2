import os
import sys
import pandas as pd
from pathlib import Path

# Add project root to path to import existing modules
sys.path.append(os.getcwd())

try:
    from src.utils.file_scanner import scan_project_files
    from src.utils.excel_parser import read_excel_data
except ImportError:
    try:
        # Fallback for when running independently
        import sys
        sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
        from src.utils.file_scanner import scan_project_files
        from src.utils.excel_parser import read_excel_data
    except ImportError as e:
        print(f"Error: Could not import src.utils. {e}")
        sys.exit(1)

# Set stdout to UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass # Python < 3.7 or other issue

def highlight(text, color_code):
    return f"\033[{color_code}m{text}\033[0m"

class ProcessVerifier:
    def __init__(self, target_dir):
        self.target_dir = target_dir
        # self.scanner = FileScanner(target_dir) # Removed: FileScanner class not found
        # self.parser = ExcelParser() # Removed: ExcelParser class not found
        self.stats = {
            "SHOP_TC": 0, "SHOP_DK": 0, "VAN": 0, "VT": 0, "OTHER": 0,
            "Ordered": 0, "Extra": 0, "Reduced": 0, "Production": 0
        }

    def verify(self):
        print(f"\nScanning directory: {self.target_dir}")
        print("-" * 60)

        # 1. Scan Files
        # files = self.scanner.scan_all()
        # scan_project_files returns list of dicts, we need paths
        scan_results = scan_project_files(self.target_dir)
        files = [r['path'] for r in scan_results] # Extract paths
        
        grouped_files = self._group_files(files)

        print(f"Found {len(files)} Excel files.")
        
        # 2. Process Categories
        for category, file_list in grouped_files.items():
            count = len(file_list)
            print(f"Category {highlight(category, '36')}: {count} files")
            
            if category == "SHOP_DK":
                self._verify_shop_logic(file_list)

        # 3. Print Summary
        print("-" * 60)
        print("VERIFICATION SUMMARY")
        print("-" * 60)
        print(f"Total SHOP_DK Files Processed: {self.stats['SHOP_DK']}")
        print(f"  - Items 'Đặt hàng' (Ordered):      {highlight(self.stats['Ordered'], '32')}")
        print(f"  - Items 'Phát sinh' (Extra):       {highlight(self.stats['Extra'], '33')}")
        print(f"  - Items 'Bỏ/CĐT' (Reduced):        {highlight(self.stats['Reduced'], '31')}")
        print(f"  - Items 'Sản xuất' (Production):   {self.stats['Production']}")
        print("-" * 60)

    def _group_files(self, files):
        # Re-implementing logic from process.md for verification
        groups = {"SHOP_TC": [], "SHOP_DK": [], "VAN": [], "VT": [], "OTHER": []}
        
        for f in files:
            name = f.upper()
            if "DMVTN-VAN" in name:
                groups["VAN"].append(f)
            elif "DMVT-VAN" in name or "DMVN-VAN" in name or ("XUAT" in name and "VAN" in name):
                 groups["VAN"].append(f)
            elif "SHOPT" in name:
                groups["SHOP_TC"].append(f)
            elif "SHOP" in name: # Logic: Shop without T
                groups["SHOP_DK"].append(f)
                self.stats["SHOP_DK"] += 1
            elif "DMVT" in name:
                groups["VT"].append(f)
            else:
                groups["OTHER"].append(f)
        return groups

    def _verify_shop_logic(self, file_list):
        print(f"\nVerifying Logic on SHOP_DK files...")
        for file_path in file_list:
            try:
                # Use read_excel_data to handle header detection and normalization automatically
                # source_type='SHOP_DK' for correct key extraction, though logic here focuses on 'Ghi chú'
                df = read_excel_data(file_path, source_type='SHOP_DK')
                
                if df is None or df.empty:
                    continue
                
                # Check for 'Ghi chú' column. 
                # normalize_columns in excel_parser doesn't map 'Ghi chú' to a standard key like 'note'.
                # But it keeps other columns.
                # Use fuzzy matching for 'Ghi chú' in the returned dataframe columns
                note_col = next((c for c in df.columns if 'ghi' in str(c).lower() and 'chú' in str(c).lower()), None)
                if not note_col:
                     note_col = next((c for c in df.columns if 'note' in str(c).lower()), None)

                if not note_col: 
                    continue
                
                # Process Rows
                for _, row in df.iterrows():
                    note = str(row.get(note_col, '')).lower()
                    
                    if "đặt hàng" in note:
                        self.stats["Ordered"] += 1
                        # print(f"  [Ordered] Found in {os.path.basename(file_path)}")
                    elif "phát sinh" in note:
                        self.stats["Extra"] += 1
                        # print(f"  [Extra] Found in {os.path.basename(file_path)}")
                    elif any(x in note for x in ["bỏ", "cđt", "cdt"]):
                        self.stats["Reduced"] += 1
                        print(f"  [Reduced] Found '{note}' in {os.path.basename(file_path)}")
                    else:
                        self.stats["Production"] += 1

            except Exception as e:
                print(f"  Error reading {os.path.basename(file_path)}: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python verify_process.py <path_to_scan>")
        # Default for quick test if no arg provided
        target = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\Data" 
        print(f"No path provided, using default: {target}")
    else:
        target = sys.argv[1]

    verifier = ProcessVerifier(target)
    verifier.verify()

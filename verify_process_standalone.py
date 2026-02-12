import os
import glob
import sys
import pandas as pd
import warnings
import io
import collections # Added for defaultdict
from typing import List, Dict, Optional, Union

# Force UTF-8 for Windows console
sys.stdout.reconfigure(encoding='utf-8')

# ==========================================
# CONSTANTS & CONFIG
# ==========================================
EXCEL_EXTENSIONS = ['.xlsx', '.xls', '.xlsm']

# File Naming Keywords for Identification
NamingKeywords = {
    'VAN_NHAP': ['DMVTN-VAN'],
    'VAN_XUAT': ['DMVT-VAN', 'DMVN-VAN', 'XUAT'], # Context: VAN folder
    'SHOP_TC': ['SHOPT'],
    'SHOP_DK': ['SHOP'],
    'VT_NHAP': ['DMVTN'],
    'VT_XUAT': ['DMVT'],
}

PRIORITY_KEYWORDS = ['sắt', 'inox', 'da', 'nỉ', 'kính', 'gương', 'đá', 'nhôm', 'alumi', 'mica']

def highlight(text, color_code):
    return f"\033[{color_code}m{text}\033[0m"

# ==========================================
# FILE SCANNER LOGIC
# ==========================================
# Moved identify_source_type into ProcessVerifier class as it now uses self.warnings
# def identify_source_type(filename: str, full_path: str) -> Optional[str]:
#     filename_upper = filename.upper()
#     path_upper = os.path.dirname(full_path).upper()
#     # print(f"DEBUG: {filename} in {os.path.basename(path_upper)}") # Uncomment for debugging
    
#     # 1. SHOP Logic (Folder: VT\CNC\SHOP or similar containing 'SHOP' in path)
#     if 'SHOP' in path_upper:
#         if 'SHOPT' in filename_upper: return 'SHOP_DK' # Restore SHOPT files
#         if 'SHOP' in filename_upper: return 'SHOP_TC'

#     # 2. NHAP Logic (Folder: VT\DMVT\NHAP)
#     if 'NHAP' in path_upper:
#         # print(f"  -> Check NHAP: {filename}")
#         if 'DMVTN-VAN' in filename_upper: return 'VAN_NHAP'
#         if 'DMVTN' in filename_upper: return 'VT_NHAP'
#         # return 'VT_NHAP' # Removed default
    
#     # 3. XUAT Logic (Folder: VT\DMVT\XUAT)
#     if 'XUAT' in path_upper:
#         # print(f"  -> Check XUAT: {filename}")
#         if 'DMVT-VAN' in filename_upper: return 'VAN_XUAT'
#         if 'DMVT' in filename_upper: return 'VT_XUAT'
#         # return 'VT_XUAT' # Removed default

#     # 4. NESTING Logic
#     if 'NESTING' in path_upper:
#         return 'NESTING'

#     # 5. CAT Logic
#     if 'CAT' in path_upper or 'CẮT' in path_upper: # Handle Vietnamese folder name if needed
#         return 'CAT'
    
#     return None

class FileScanner:
    def __init__(self, root_path, verifier_instance): # Modified to accept verifier instance
        self.root_path = root_path
        self.verifier = verifier_instance # Store verifier instance to call its method

    def scan_all(self):
        results = []
        for root, dirs, files in os.walk(self.root_path):
            folder_name = os.path.basename(root)
            for filename in files:
                if not any(filename.lower().endswith(ext) for ext in EXCEL_EXTENSIONS):
                    continue
                if filename.startswith('~$'): continue

                full_path = os.path.join(root, filename)
                # Identify type using verifier instance method
                stype = self.verifier.identify_source_type(filename, full_path)
                
                # If identified, add to list
                if stype:
                    # DEBUG: Print all files and their types
                    print(f"File: {os.path.basename(full_path)} | Folder: {folder_name} -> Type: {stype}")
                    
                    # Keep structure compatible with verification loop
                    results.append(full_path)
        return results

# ==========================================
# EXCEL PARSER LOGIC
# ==========================================
class ExcelParser:
    def normalize_header(self, df):
        # Scan first 20 rows for header keywords
        header_keywords = ['số lượng', 'tên hàng', 'mã sp', 'mã hiệu', 'stt', 'khối lượng', 'ghi chú']
        
        best_idx = 0
        found = False
        
        # Limit scan to first 20 rows
        scan_df = df.head(20)
        
        for idx, row in scan_df.iterrows():
            row_values = [str(v).lower().strip() for v in row.values if pd.notna(v)]
            matches = sum(1 for kw in header_keywords if any(kw in val for val in row_values))
            if matches >= 2:
                best_idx = idx
                found = True
                break
        
        if not found: return None

        # Reload with header
        # Note: In real valid parser, we'd reload the file. 
        # Here we just set columns from that row and slice for simplicity/speed in verification
        new_header = df.iloc[best_idx]
        df = df[best_idx + 1:]
        df.columns = new_header
        return df

# ==========================================
# VERIFICATION LOGIC
# ==========================================
class ProcessVerifier:
    def __init__(self, target_dir):
        self.target_dir = target_dir
        self.scanner = FileScanner(target_dir, self) # Pass self as verifier_instance
        self.parser = ExcelParser()
        self.stats = {
            "Ordered": 0,
            "Extra": 0,
            "Reduced": 0,
            "Production": 0,
            "Production_TC": 0,
            "SHOP_TT": 0,  # Was SHOP_TC
            "SHOP_DK": 0,
            "VAN_NHAP": 0,
            "VAN_XUAT": 0,
            "VT_NHAP": 0,
            "VT_XUAT": 0,
            "VT_NHAP_QTY": 0,
            "VT_XUAT_QTY": 0,
            "CNC_DK": 0,   # Was CNC_TC
            "CNC_TT": 0
        }
        self.warnings = collections.defaultdict(list) # Category -> List of files

        # Track unique items per category
        self.unique_products = set()
        
        # Track unique items per category
        self.unique_all_shop = set() # SHOP_TT
        self.unique_shop_dk = set()  # SHOP_DK (SHOPT)
        
        self.item_status_map = {} # item_code -> status (ORDERED, EXTRA, REDUCED, PRODUCTION)
        
        # VT Sets
        self.unique_vt_dk_priority = set()
        self.unique_vt_dk_normal = set()
        self.unique_vt_tt_priority = set()
        self.unique_vt_tt_normal = set()

    def identify_source_type(self, filename: str, full_path: str) -> Optional[str]:
        filename_upper = filename.upper()
        if "_PROCESSED" in filename_upper: return None # Strict Ignore
        path_upper = os.path.dirname(full_path).upper()
        # print(f"DEBUG: {filename} in {os.path.basename(path_upper)}") # Uncomment for debugging
        
        # 1. SHOP Logic (Folder: VT\CNC\SHOP or similar containing 'SHOP' in path)
        if 'SHOP' in path_upper:
            # print(f"DEBUG: SHOP Path found for {filename}")
            if 'SHOPT' in filename_upper: return 'SHOP_DK' # Restore SHOPT files
            if 'SHOP' in filename_upper: return 'SHOP_TT'  # Was SHOP_TC
            self.warnings['SHOP'].append(filename) # Log ignored file
            return None

        # 1. CAT Logic (Folder: VT\CNC\CAT)
        if 'CAT' in path_upper or 'CẮT' in path_upper:
            # VAN_XUAT: Located in CAT folder (per user req), contains 'DMVT-VAN'
            if 'DMVT-VAN' in filename_upper: return 'VAN_XUAT'
            
            # Standard CAT
            return 'CAT'

        # 2. NESTING Logic
        if 'NESTING' in path_upper:
             return 'NESTING'

        # 3. DMVT Logic (Folder: VT\DMVT)
        if 'DMVT' in path_upper:
            # VAN_NHAP: Filename contains 'DMVT-VAN' in DMVT folder
            if 'DMVT-VAN' in filename_upper: return 'VAN_NHAP'
            
            # VT_NHAP: Filename contains 'DMVTN'
            if 'DMVTN' in filename_upper: return 'VT_NHAP'
            
            # VT_XUAT: Filename contains 'DMVT' (and not matched above)
            if 'DMVT' in filename_upper: return 'VT_XUAT'
            
            self.warnings['DMVT'].append(filename) # Log ignored file
            return None

        # 4. NESTING Logic
        if 'NESTING' in path_upper:
            return 'NESTING'

        # 5. CAT Logic
        if 'CAT' in path_upper or 'CẮT' in path_upper: # Handle Vietnamese folder name if needed
            return 'CAT'
        
        return None    
        # Track unique items per category
        self.unique_products = set()
        
        # Track unique items per category
        self.unique_ordered = set()
        self.unique_extra = set()
        self.unique_reduced = set()
        self.unique_production = set()
        self.unique_reduced = set()
        self.unique_production = set()
        self.unique_all_shop = set() # For SHOP_TT analysis
        self.unique_shop_dk = set() # For SHOP_DK (Planned - SHOPT)
        
        # VT Sets
        self.unique_vt_dk_priority = set()
        self.unique_vt_dk_normal = set()
        self.unique_vt_tt_priority = set()
        self.unique_vt_tt_normal = set()
        
        self.item_status_map = {} # Item Code -> Status (to handle priority)

    def extract_boards_from_sum_sheet(self, file_path):
        """
        Extracts board quantity (Unit='Tấm') from the 'Sum' sheet of CAT/NESTING files.
        """
        try:
            xl = pd.ExcelFile(file_path)
            target_sheet = None
            for s in xl.sheet_names:
                if 'sum' in s.lower():
                    target_sheet = s
                    break
            if not target_sheet: return 0
            
            # Read first few rows to find header
            df_head = pd.read_excel(file_path, sheet_name=target_sheet, header=None, nrows=20)
            
            header_idx = -1
            for idx, row in df_head.iterrows():
                row_str = str(row.values).lower()
                if 'stt' in row_str and 'loại' in row_str:
                    header_idx = idx
                    break
            
            if header_idx == -1: return 0
            
            # Reload with header
            df = pd.read_excel(file_path, sheet_name=target_sheet, header=header_idx)
            df.columns = [str(c).strip().lower() for c in df.columns]
            
            # Find Quantity and Unit columns
            qty_col = next((c for c in df.columns if 'số lượng' in c), None)
            unit_col = next((c for c in df.columns if 'đơn vị' in c), None)
            
            if not qty_col or not unit_col: return 0
            
            total = 0
            for _, row in df.iterrows():
                unit = str(row.get(unit_col, '')).lower().strip()
                if 'tấm' in unit:
                    try:
                        val = float(row.get(qty_col, 0))
                        total += val
                    except: pass
            return total

        except Exception as e:
            # print(f"Error reading Sum sheet in {os.path.basename(file_path)}: {e}")
            return 0

    def extract_metrics(self, file_list, metric_type="sum_quantity"):
        total = 0
        unique_items = set()
        
        for file_path in file_list:
            try:
                df = pd.read_excel(file_path, header=None)
                df = self.parser.normalize_header(df)
                if df is None or df.empty: continue
                
                # Standardize columns
                df.columns = [str(c).strip().lower() for c in df.columns]
                
                # Find Quantity Column
                qty_col = next((c for c in df.columns if 'lượng' in c or 'qty' in c), None)
                
                # Find Item Code/Name Column (for VT count)
                # Prioritize 'Mã SP' > 'Tên SP' > 'Mã hiệu' > 'Tên hàng'
                possible_cols = [c for c in df.columns if isinstance(c, str)]
                item_col = next((c for c in possible_cols if 'mã' in c.lower() and 'sp' in c.lower()), None)
                if not item_col:
                    item_col = next((c for c in possible_cols if 'tên' in c.lower() and 'sp' in c.lower()), None)
                if not item_col:
                    item_col = next((c for c in possible_cols if 'mã' in c.lower() and 'hiệu' in c.lower()), None)
                if not item_col:
                    item_col = next((c for c in possible_cols if 'tên' in c.lower()), None)

                if metric_type == "sum_quantity":
                    # Try to sum 'Số lượng' if column exists
                    file_sum = 0
                    if qty_col:
                        try:
                            qty_series = pd.to_numeric(df[qty_col], errors='coerce').fillna(0)
                            file_sum = qty_series.sum()
                        except:
                            file_sum = 0
                    
                    # Fallback: If sum is 0 (or col missing), count rows with valid 'Mã SP' or 'Tên SP'
                    if file_sum == 0:
                        if item_col:
                            # Count rows where item_col is not null/empty
                            valid_rows = df[df[item_col].notna() & (df[item_col].astype(str).str.strip() != '')]
                            fallback_count = len(valid_rows)
                            # print(f"DEBUG: {os.path.basename(file_path)} - Sum 0. Found item_col '{item_col}'. Valid rows: {fallback_count}")
                            file_sum = fallback_count
                        else:
                            # print(f"DEBUG: {os.path.basename(file_path)} - Sum 0. item_col NOT FOUND. Cols: {list(df.columns)}")
                            pass
                    
                    total += file_sum

                elif metric_type == "count_unique" and item_col:
                    # Add unique items
                    items = df[item_col].dropna().astype(str).str.strip().tolist()
                    unique_items.update(items)

            except Exception as e:
                # print(f"Error processing {os.path.basename(file_path)}: {e}")
                pass
        
        if metric_type == "count_unique":
            return len(unique_items)
        return total

    def _verify_cnc_logic(self, nesting_files, cat_files):
        print("\\nVerifying Logic on CNC files...")
        
        # 1. NESTING (DK)
        # nesting_files passed as arg
        total_dk = 0
        for f in nesting_files:
            try:
                df = pd.read_excel(f) 
                df.columns = [str(c).lower().strip() for c in df.columns]
                
                qty_col = 'grain' if 'grain' in df.columns else next((c for c in df.columns if 'lượng' in c or 'qty' in c), None)
                
                if qty_col and qty_col in df.columns:
                    val = pd.to_numeric(df[qty_col], errors='coerce').fillna(0).sum()
                    total_dk += val
                    print(f"  - NESTING File: {os.path.basename(f)} | Qty ({qty_col}): {val}")
                else:
                    print(f"  - NESTING File: {os.path.basename(f)} | Warning: No quantity/grain column found.")
            except Exception as e:
                print(f"  - Error reading NESTING {os.path.basename(f)}: {e}")

        # 2. CAT (TT)
        # cat_files passed as arg
        total_tt = 0
        for f in cat_files:
            if "_PROCESSED" in str(f).upper(): continue # Avoid double counting
            try:
                df = pd.read_excel(f)
                df.columns = [str(c).lower().strip() for c in df.columns]
                
                qty_col = 'grain' if 'grain' in df.columns else next((c for c in df.columns if 'lượng' in c or 'qty' in c), None)
                
                if qty_col and qty_col in df.columns:
                    val = pd.to_numeric(df[qty_col], errors='coerce').fillna(0).sum()
                    total_tt += val
                    print(f"  - CAT File: {os.path.basename(f)} | Qty ({qty_col}): {val}")
                else:
                    print(f"  - CAT File: {os.path.basename(f)} | Warning: No quantity/grain column found.")
            except Exception as e:
                print(f"  - Error reading CAT {os.path.basename(f)}: {e}")

        self.stats["CNC_DK"] = total_dk # Was CNC_TC
        self.stats["CNC_TT"] = total_tt

    def verify(self):
        print(f"\nScanning directory: {self.target_dir}")
        print("-" * 60)

        # 1. Scan Files
        files = self.scanner.scan_all()
        grouped_files = self._group_files(files)
        
        # 2. Calculate Metrics (Simple)
        # SHOP_DK (Old Plan from SHOPT) - IGNORED now
        # cad_tt = self.extract_metrics(grouped_files['SHOP_DK'], "sum_quantity") 
        
        # CNC (SX): Sum Quantity
        cnc_tc = self.extract_metrics(grouped_files['NESTING'], "sum_quantity")
        cnc_tt = self.extract_metrics(grouped_files['CAT'], "sum_quantity")
        
        # VAN (Board): Sum Quantity - NOW HANDLED IN LOOP WITH TẤM FILTER
        # van_tc = self.extract_metrics(grouped_files['VAN_XUAT'], "sum_quantity")
        # van_tt = self.extract_metrics(grouped_files['VAN_NHAP'], "sum_quantity")
        
        # VT (Materials): Count Unique Items - NOW HANDLED IN LOOP
        # vt_tc = self.extract_metrics(grouped_files['VT_NHAP'], "count_unique")
        # vt_tt = self.extract_metrics(grouped_files['VT_XUAT'], "count_unique")

        # 3. Process Categories (Detailed verification to populate stats)
        # We run this BEFORE printing the table so stats are ready
        self.unique_production_items = set() # Track unique items for SHOP_TT (Production)
        
        for category, file_list in grouped_files.items():
            if category == "SHOP_DK":
                self._verify_shop_logic(file_list, is_shop_tc=False)
            elif category == "SHOP_TT": # Was SHOP_TC
                self._verify_shop_logic(file_list, is_shop_tc=True)
            elif category == "VT_NHAP": # Using NHAP as the 'Plan' or 'Source' for classification
                 self._verify_vt_logic(file_list, is_import=True)
            elif category == "VT_XUAT":
                 self._verify_vt_logic(file_list, is_import=False)
            elif category == "VAN_NHAP":
                 self._verify_van_logic(file_list, is_import=True)
            elif category == "VAN_XUAT":
                 self._verify_van_logic(file_list, is_import=False)
        
        # Verify CNC Logic (Combined NESTING/CAT)
        self._verify_cnc_logic(grouped_files.get('NESTING', []), grouped_files.get('CAT', []))
        
        # Update VAN stats from CAT files (Sum sheet) - RESTORED PER USER REQ
        print(f"\nVerifying Ván Xuất from CAT Sum Sheets...")
        total_cat_boards = 0
        cat_files = grouped_files.get('CAT', [])
        for f in cat_files:
            # Skip _PROCESSED for this check as we need the original Sum sheet
            if "_PROCESSED" in str(f).upper(): continue
            
            val = self.extract_boards_from_sum_sheet(f)
            if val > 0:
                print(f"  - CAT File: {os.path.basename(f)} | Ván (Sum Sheet): {val}")
                total_cat_boards += val
        
        # Store as VAN_TT (Actual)
        self.stats["VAN_TT"] = total_cat_boards
        
        # Reload vars from stats
        cnc_dk = self.stats.get("CNC_DK", 0) # Was CNC_TC
        cnc_tt = self.stats.get("CNC_TT", 0)

        # 4. Print Overview Table
        print("-" * 110)
        print("OVERVIEW TABLE ESTIMATION")
        print("-" * 140)
        print(f"{'CATEGORY':<15} | {'DK':<15} | {'TT':<15} | {'Ordered':<10} | {'Extra':<10} | {'Reduced':<10} | {'% COMPLETE':<10} | {'Ghi chú (Notes)':<30}")
        print("-" * 140)
        
        def calc_pct(n, d):
            if d == 0: return "0.0%"
            return f"{n/d*100:.1f}%"
            
        def fmt(val):
            return f"{val:,.2f}" if isinstance(val, float) else f"{val}"

        # Mapping: 
        # All SHOP metrics are now Count Unique Items
        # And we must use the resolved item_status_map
        
        ordered_count = sum(1 for v in self.item_status_map.values() if v == "ORDERED")
        extra_count = sum(1 for v in self.item_status_map.values() if v == "EXTRA")
        reduced_count = sum(1 for v in self.item_status_map.values() if v == "REDUCED")
        production_count = sum(1 for v in self.item_status_map.values() if v == "PRODUCTION")
        
        # SHOP_TT -> Count Unique Production Items (No Note)
        shop_tt = production_count
        
        # SHOP_DK -> Count Unique of SHOPT items
        shop_dk = len(self.unique_shop_dk)
        
        # Total Actual for % Calculation = SHOP_TT (Production) + Ordered + Extra + Reduced
        total_actual = shop_tt + ordered_count + extra_count + reduced_count
        
        # Determine VT Metrics from Sets
        # Note: Logic above aggregates ALL VT files into sets.
        # But we need separation of NHAP (TC) vs XUAT (TT) if we want % Complete.
        # Currently _verify_vt_logic aggregates blindly into unique_vt_all.
        # Let's fix this in step 5 (next tool call) or rely on simple counts for now.
        # Actually, for "VẬT TƯ" and "VẬT TƯ ƯU TIÊN", we usually look at the "List" (NHAP) vs "Done" (XUAT).
        # But the prompt just said "CALCULATE".
        # Let's use the sets representing the 'Total' found.
        # For simplicity, let's just print the counts we found.
        
        # Determine VT Metrics from Sets (Split)
        vt_dk_priority = len(self.unique_vt_dk_priority)
        vt_dk_normal = len(self.unique_vt_dk_normal)
        vt_dk_total = vt_dk_priority + vt_dk_normal
        
        vt_tt_priority = len(self.unique_vt_tt_priority)
        vt_tt_normal = len(self.unique_vt_tt_normal)
        vt_tt_total = vt_tt_priority + vt_tt_normal
        
        # Retrieve VT Quantities
        vt_dk_qty = self.stats.get("VT_NHAP_QTY", 0) # DK (Planned)
        vt_tt_qty = self.stats.get("VT_XUAT_QTY", 0) # TT (Actual)
        
        # Note: Previous table had VT_XUAT for TT, VT_NHAP for DK?
        # Let's check:
        # Before: 
        #   category == "VT_NHAP" -> _verify_vt_logic(..., is_import=True)
        #   category == "VT_XUAT" -> _verify_vt_logic(..., is_import=False)
        #   vt_dk_total comes from unique_vt_dk_* (is_import=True) -> NHAP
        #   vt_tt_total comes from unique_vt_tt_* (is_import=False) -> XUAT
        # So NHAP = DK (Plan). XUAT = TT (Actual). CORRECT.

        # Prepare Notes
        note_van = ""
        if self.warnings['NHAP'] or self.warnings['XUAT']:
            invalid_count = len(self.warnings['NHAP']) + len(self.warnings['XUAT'])
            if invalid_count > 0: note_van = f"Ignored {invalid_count} file(s) in NHAP/XUAT"

        note_vt = ""
         # Reuse same warning logic or separate? Arrays are shared if I just check NHAP/XUAT keys.
         # Actually VAN and VT share folders. So the warning applies to both or either.
         # I will just put it on VAN line for visibility.

        # Retrieve VAN stats calculated in loop
        # UPDATE LOGIC: VAN_TT (Actual) = CAT Sum (stored in VAN_TT)
        #               VAN_DK (Planned) = VAN_NHAP (from DMVT files)
        van_tt_val = self.stats.get("VAN_TT", 0) # TT (Actual)
        van_dk_val = self.stats.get("VAN_NHAP", 0) # DK (Planned)

        print(f"{'CAD (Shop)':<15} | {shop_dk:<15,.2f} | {shop_tt:<15,.2f} | {ordered_count:<10} | {extra_count:<10} | {reduced_count:<10} | {calc_pct(total_actual, shop_dk):<10} | {''}")
        print(f"{'CNC (SX)':<15} | {cnc_dk:<15,.2f} | {cnc_tt:<15,.2f} | {'-':<10} | {'-':<10} | {'-':<10} | {calc_pct(cnc_tt, cnc_dk):<10} | {''}")
        print(f"{'VÁN (tấm)':<15} | {van_dk_val:<15,.2f} | {van_tt_val:<15,.2f} | {'-':<10} | {'-':<10} | {'-':<10} | {calc_pct(van_tt_val, van_dk_val):<10} | {note_van}")
        print(f"{'VẬT TƯ (Items)':<15} | {vt_dk_total:<15} | {vt_tt_total:<15} | {'-':<10} | {'-':<10} | {'-':<10} | {calc_pct(vt_tt_total, vt_dk_total):<10} | {''}")
        print(f"{'VẬT TƯ (Qty)':<15} | {vt_dk_qty:<15,.2f} | {vt_tt_qty:<15,.2f} | {'-':<10} | {'-':<10} | {'-':<10} | {calc_pct(vt_tt_qty, vt_dk_qty):<10} | {''}")
        print(f"{' - Priority':<15} | {vt_dk_priority:<15} | {vt_tt_priority:<15} | {'-':<10} | {'-':<10} | {'-':<10} | {calc_pct(vt_tt_priority, vt_dk_priority):<10} | {''}")
        print(f"{' - Normal':<15} | {vt_dk_normal:<15} | {vt_tt_normal:<15} | {'-':<10} | {'-':<10} | {'-':<10} | {calc_pct(vt_tt_normal, vt_dk_normal):<10} | {''}")
        print("-" * 140)

        if self.warnings:
            print("\nWARNING: IGNORED FILES (Not Matching Strict Name Rules):")
            for cat, files in self.warnings.items():
                for f in files:
                    print(f"  [{cat}] {f}")
            print("-" * 60)
        
        print("\nCAD (SHOP) BREAKDOWN (Unique Items - Note Prioritized):")
        print(f"  - Ordered (Đặt hàng): {ordered_count}")
        print(f"  - Production (SX):    {production_count}")
        print(f"  - Extra (Phát sinh):  {extra_count}")
        print(f"  - Reduced (Bỏ/CĐT):   {reduced_count}")
        print(f"  - TOTAL (Actual):     {total_actual} (Compare to SHOP_DK (Planned): {shop_dk})")
        print("-" * 60)
        
        # Breakdown Summary
        print(f"Found {len(files)} relevant Excel files.")
        for cat, flist in grouped_files.items():
            print(f"Category  {highlight(cat, '36')}: {len(flist)} files")
        print("-" * 60)
        print("VERIFICATION SUMMARY")
        print("-" * 60)
        print("Files Processed:")
        for k, v in self.stats.items():
             print(f"  - {k}: {v}")
        print("-" * 30)
        print(f"  - Items 'Đặt hàng' (Ordered) [SHOP Only]:      {highlight(ordered_count, '32')}")
        print(f"  - Items 'Phát sinh' (Extra)  [SHOP Only]:       {highlight(extra_count, '33')}")
        print(f"  - Items 'Bỏ/CĐT' (Reduced)   [SHOP Only]:      {highlight(reduced_count, '31')}")
        print(f"  - Items 'Sản xuất' (Production) [SHOP Only]:   {self.stats['Production']}")
        print("-" * 60)

    def _group_files(self, files):
        groups = {
            "SHOP_TT": [], "SHOP_DK": [], 
            "VAN_NHAP": [], "VAN_XUAT": [], 
            "VT_NHAP": [], "VT_XUAT": [], 
            "NESTING": [], "CAT": [],
            "OTHER": []
        }
        
        # Create a map from filename to full path for quick lookup
        file_map = {os.path.basename(f): f for f in files}

        for f_path_full in files: # Renamed to avoid confusion with re-assigned f_path
            fname = os.path.basename(f_path_full)
            # The user's instruction re-assigns f_path based on file_map.
            # This implies that the original `files` list might contain full paths,
            # but the `f_path` used later should be derived from `file_map`.
            # If `file_map` is intended to filter or resolve paths, it needs to be defined.
            # Assuming `file_map` is intended to be a map of base filenames to full paths.
            f_path = file_map.get(fname, "") # Use fname (basename) as key
            
            # If the file path is empty after lookup, it means it wasn't in the map (shouldn't happen if `files` is the source)
            # or if `file_map` was intended for a different purpose.
            # For now, let's assume `f_path` should be the full path.
            # The original `f_path` from the loop is already the full path.
            # The instruction `f_path = file_map.get(os.path.basename(fname), "")` seems redundant or incorrect if `files` already contains full paths.
            # I will interpret it as ensuring `f_path` is the full path, and `fname` is the basename.
            
            stype = self.identify_source_type(fname, f_path)
            if stype is None: 
                continue # Skip if type cannot be identified
            if stype in groups:
                groups[stype].append(f_path)
                if stype in self.stats:
                    self.stats[stype] += 1
                else:
                    # quick fix for stats if keys missing
                    self.stats[stype] = self.stats.get(stype, 0) + 1
            else:
                groups['OTHER'].append(f_path)
                
        return groups

    def _verify_shop_logic(self, file_list, is_shop_tc=False):
        # We need to process all files first to build the unique map
        # But this function is called per file-group.
        # To handle "Note overrides No Note" globally, we should ideally process this 
        # based on the global self.unique_all_shop logic, but we can't easily change the architecture now.
        # Alternatively: We store all (code, status) pairs in a list, then resolve them at the end?
        # BETTER: Use a global dictionary `self.item_status_map` initialized in __init__.
        
        file_type = "SHOP_TC" if is_shop_tc else "SHOP_DK"
        print(f"\nVerifying Logic on {file_type} files...")
        
        # Print files found in this category
        for f in file_list:
             print(f"  - Use File: {f}")
        
        for file_path in file_list:
            try:
                # Read without header initially to find it
                df = pd.read_excel(file_path, header=None) 
                df = self.parser.normalize_header(df)
                
                if df is None or df.empty:
                    continue

                # Find Note column and Product Code column
                # Standardize column names
                df.columns = [str(c).strip() for c in df.columns]
                
                note_col = next((c for c in df.columns if 'ghi' in str(c).lower() and 'chú' in str(c).lower()), None)
                if not note_col:
                     # Try simpler match
                     note_col = next((c for c in df.columns if 'ghi' in str(c).lower()), None)

                # Find 'Mã SP' column
                sp_col = next((c for c in df.columns if 'mã' in str(c).lower() and 'sp' in str(c).lower()), None)
                if not sp_col:
                    sp_col = next((c for c in df.columns if 'mã' in str(c).lower() and 'hiệu' in str(c).lower()), None)
                
                if not note_col:
                    continue

                # Process Rows
                for _, row in df.iterrows():
                    note = str(row.get(note_col, '')).lower()
                    
                    item_code = ""
                    if sp_col:
                        item_code = str(row.get(sp_col, '')).strip()
                        # Only proceed if we have a valid item code
                        if not item_code or item_code.lower() == 'nan':
                            continue
                            
                    # Determine Status for this row
                    row_status = "PRODUCTION" # Default
                    if "phát sinh" in note:
                        row_status = "EXTRA"
                    elif "đặt hàng" in note:
                        row_status = "ORDERED"
                    elif any(x in note for x in ["bỏ", "cđt", "cdt", "không làm"]):
                        row_status = "REDUCED"
                    
                    # Update Global Map with Priority
                    # Priority: REDUCED > EXTRA > ORDERED > PRODUCTION
                    # Actually user said: "Take value with Note". 
                    # So any Note (Reduced/Extra/Ordered) > Production.
                    
                    # Update Global Map with Priority
                    # Priority: REDUCED > EXTRA > ORDERED > PRODUCTION
                    # Only update status for SHOP files (Actual). SHOPT is just for Plan count.
                    
                    if is_shop_tc:
                        if item_code not in self.item_status_map:
                            self.item_status_map[item_code] = row_status
                        else:
                            current_status = self.item_status_map[item_code]
                            if current_status == "PRODUCTION" and row_status != "PRODUCTION":
                                self.item_status_map[item_code] = row_status
                            
                    # Track that we saw this item
                    if is_shop_tc:
                        self.unique_all_shop.add(item_code)
                    else:
                        # SHOP_DK (SHOPT)
                        self.unique_shop_dk.add(item_code)

            except Exception as e:
                print(f"  Error reading {os.path.basename(file_path)}: {e}")

            except Exception as e:
                print(f"  Error reading {os.path.basename(file_path)}: {e}")

    def _verify_vt_logic(self, file_list, is_import=True):
        # Process VT files to distinguish Priority vs Normal
        # is_import=True -> NHAP (Source/DK? Wait. usually NHAP is Actual Bought? Or Plan List?)
        # Let's align with process.md:
        # VT_NHAP -> Column 'DK' (Planned List?) -> Wait, usually NHAP is Import.
        # But process.md table says: "VẬT TƯ (Items) | Count Unique (NHAP) | Count Unique (XUAT)"
        # So NHAP is DK, XUAT is TT.
        
        ftype = "VT_NHAP" if is_import else "VT_XUAT"
        print(f"\nVerifying Logic on {ftype} files...")
        
        for f in file_list:
             print(f"  - Use File: {f}")
             
        for file_path in file_list:
            try:
                df = pd.read_excel(file_path, header=None)
                df = self.parser.normalize_header(df)
                if df is None or df.empty: continue
                
                df.columns = [str(c).strip().lower() for c in df.columns]
                
                # Find Item Code
                item_col = next((c for c in df.columns if 'mã' in c and 'sp' in c), None) # Mã SP
                if not item_col: item_col = next((c for c in df.columns if 'mã' in c and 'hiệu' in c), None) # Mã hiệu
                
                # Find Name/Specification for Priority check
                name_col = next((c for c in df.columns if 'tên' in c and 'hàng' in c), None) # Tên hàng
                if not name_col: name_col = next((c for c in df.columns if 'quy' in c and 'cách' in c), None) # Quy cách
                
                # Find Quantity
                qty_col = next((c for c in df.columns if 'lượng' in c or 'qty' in c or 'sl' == c), None)

                if not item_col: continue

                for _, row in df.iterrows():
                    item_code = str(row.get(item_col, '')).strip()
                    if not item_code or item_code.lower() == 'nan': continue
                    
                    item_name = ""
                    if name_col:
                        item_name = str(row.get(name_col, '')).lower()
                    
                    # Get Quantity
                    qty_val = 0
                    if qty_col:
                        try:
                            qty_val = float(row.get(qty_col, 0))
                        except:
                            pid = str(row.get(qty_col, '')).replace(',', '.') # Handle comma decimal
                            try: qty_val = float(pid)
                            except: pass

                    # Check Priority
                    is_priority = any(k in item_name for k in PRIORITY_KEYWORDS)
                    
                    # is_import=True -> VT_NHAP (DK)
                    # is_import=False -> VT_XUAT (TT)
                    
                    if is_import:
                        self.stats["VT_NHAP_QTY"] = self.stats.get("VT_NHAP_QTY", 0) + qty_val
                        if is_priority:
                            self.unique_vt_dk_priority.add(item_code)
                        else:
                            self.unique_vt_dk_normal.add(item_code)
                    else:
                        self.stats["VT_XUAT_QTY"] = self.stats.get("VT_XUAT_QTY", 0) + qty_val
                        if is_priority:
                            self.unique_vt_tt_priority.add(item_code)
                        else:
                            self.unique_vt_tt_normal.add(item_code)

            except Exception as e:
                print(f"  Error reading {os.path.basename(file_path)}: {e}")

    def _verify_van_logic(self, file_list, is_import=True):
        # Process VAN files: Sum Quantity only where Unit == 'tấm'
        ftype = "VAN_NHAP" if is_import else "VAN_XUAT"
        print(f"\nVerifying Logic on {ftype} files (Unit='tấm')...")
        
        total_qty = 0
        
        for f in file_list:
             print(f"  - Use File: {f}")
             
        for file_path in file_list:
            try:
                df = pd.read_excel(file_path, header=None)
                df = self.parser.normalize_header(df)
                if df is None or df.empty: continue
                
                df.columns = [str(c).strip().lower() for c in df.columns]
                
                # Find Quantity
                qty_col = next((c for c in df.columns if 'lượng' in c or 'qty' in c), None)
                
                # Find Unit (ĐVT)
                unit_col = next((c for c in df.columns if 'đvt' in c or 'đơn vị' in c or 'unit' in c), None)

                if not qty_col: continue

                file_sum = 0
                for _, row in df.iterrows():
                    # Check Unit if column exists
                    if unit_col:
                        unit_val = str(row.get(unit_col, '')).lower().strip()
                        if 'tấm' not in unit_val:
                            continue # Skip if not 'tấm'
                    
                    # Sum Quantity
                    try:
                        val = float(row.get(qty_col, 0))
                        file_sum += val
                    except:
                        pass
                
                total_qty += file_sum

            except Exception as e:
                print(f"  Error reading {os.path.basename(file_path)}: {e}")
                
        # Update stats directly
        if is_import:
            self.stats["VAN_NHAP"] = total_qty
        else:
            self.stats["VAN_XUAT"] = total_qty

if __name__ == "__main__":
    target = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03"
    if len(sys.argv) > 1:
        target = sys.argv[1]

    verifier = ProcessVerifier(target)
    verifier.verify()

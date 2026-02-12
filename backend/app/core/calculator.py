
import os
import re
import pandas as pd
import collections
from typing import Optional, Dict, List, Any
from ..utils.excel_parser import ExcelParser

class ProjectCalculator:
    def __init__(self, root_dir: str):
        self.root_dir = root_dir
        self.parser = ExcelParser()
        self.stats = {
            "Ordered": 0, "Extra": 0, "Reduced": 0, "Production": 0,
            "SHOP_TT": 0, "SHOP_DK": 0,
            "CNC_DK": 0, "CNC_TT": 0,
            "VAN_NHAP": 0, "VAN_XUAT": 0,
            "VT_NHAP": 0, "VT_XUAT": 0
        }
        self.warnings = collections.defaultdict(list)
        self.item_status_map = {} 
        self.unique_shop_dk = set() # SHOPT

    def identify_source_type(self, filename: str, full_path: str) -> Optional[str]:
        filename_upper = filename.upper()
        if "_PROCESSED" in filename_upper: return None # Strict Ignore
        path_upper = os.path.dirname(full_path).upper()
        
        # 1. SHOP Logic (Folder: SHOP)
        if 'SHOP' in path_upper:
            if 'SHOPT' in filename_upper: return 'SHOP_DK'
            if 'SHOP' in filename_upper: return 'SHOP_TT'
            self.warnings['SHOP'].append(filename)
            return None

        # 2. CAT Folder (CNC & Ván Xuất - ALL files contribute)
        if 'CAT' in path_upper or 'CẮT' in path_upper:
            if filename_upper.endswith('.XLSX') or filename_upper.endswith('.XLS'):
                return 'CAT'
        
        # 3. NESTING Folder
        if 'NESTING' in path_upper:
            return 'NESTING'

        # 4. DMVT Folder (VAN_NHAP, VT_NHAP, VT_XUAT)
        if 'DMVT' in path_upper:
            # VAN_NHAP: Filename contains 'DMVT-VAN'
            if 'DMVT-VAN' in filename_upper: return 'VAN_NHAP'
            # VT_NHAP: Filename contains 'DMVTN'
            if 'DMVTN' in filename_upper: return 'VT_NHAP'
            # VT_XUAT: Filename contains 'DMVT' (fallback)
            if 'DMVT' in filename_upper: return 'VT_XUAT'
        
        return None

    def calculate_metrics(self, files: List[str]) -> Dict[str, Any]:
        # Group Files
        groups = collections.defaultdict(list)
        for f in files:
            fname = os.path.basename(f)
            stype = self.identify_source_type(fname, f)
            if stype: groups[stype].append(f)
        
        # Process SHOP
        self._process_shop_logic(groups.get('SHOP_TT', []), is_shop_tt=True)
        self._process_shop_logic(groups.get('SHOP_DK', []), is_shop_tt=False)
        
        # Process CNC
        self._process_cnc_logic(groups.get('NESTING', []), groups.get('CAT', []))
        
        # Process VAN (Count Quantity Tấm)
        # User REQ: Ván Xuất is Thực Tế (TT). So Import (NHAP) is likely Dự Kiến (DK) or Input.
        
        # VAN_TT (Actual/Export) = Sum of Boards from ALL CAT files (Sum Sheet)
        # Note: All files in CAT folder are processed for board usage.
        
        van_tt_cat_sum = 0
        for f in groups.get('CAT', []):
            van_tt_cat_sum += self._extract_boards_from_sum_sheet(f)
            
        self.stats['VAN_TT'] = van_tt_cat_sum
        
        # VAN_DK (Planned/Import)
        self.stats['VAN_DK'] = self._sum_quantity(groups.get('VAN_NHAP', []), 'tấm')

        # VT Logic (Pass through for now or implement verified logic)
        
        # Build Result Dict
        ordered = sum(1 for v in self.item_status_map.values() if v == "ORDERED")
        extra = sum(1 for v in self.item_status_map.values() if v == "EXTRA")
        reduced = sum(1 for v in self.item_status_map.values() if v == "REDUCED")
        production = sum(1 for v in self.item_status_map.values() if v == "PRODUCTION")
        
        return {
            "SHOP": {
                "DK": len(self.unique_shop_dk),
                "TT": production,
                "Ordered": ordered,
                "Extra": extra,
                "Reduced": reduced
            },
            "CNC": {
                "DK": self.stats['CNC_DK'],
                "TT": self.stats['CNC_TT']
            },
            "VAN": {
                "DK": self.stats['VAN_DK'],
                "TT": self.stats['VAN_TT']
            }
        }

    def _process_shop_logic(self, files, is_shop_tt):
        for f in files:
            try:
                df = pd.read_excel(f, header=None)
                df = self.parser.normalize_header(df)
                if df is None or df.empty: continue
                
                df.columns = [str(c).strip().lower() for c in df.columns]
                
                # Find Columns
                note_col = next((c for c in df.columns if 'ghi' in c and 'chú' in c), None) or next((c for c in df.columns if 'ghi' in c), None)
                sp_col = next((c for c in df.columns if 'mã' in c and 'sp' in c), None) or next((c for c in df.columns if 'mã' in c and 'hiệu' in c), None)
                
                if not note_col: continue

                for _, row in df.iterrows():
                    item_code = str(row.get(sp_col, '')).strip() if sp_col else ""
                    if not item_code or item_code.lower() == 'nan': continue
                    
                    note = str(row.get(note_col, '')).lower()
                    
                    row_status = "PRODUCTION"
                    if "phát sinh" in note:
                        row_status = "EXTRA"
                    elif "đặt hàng" in note:
                        row_status = "ORDERED"
                    elif any(x in note for x in ["bỏ", "cđt", "cdt", "không làm"]):
                        row_status = "REDUCED"
                    
                    if is_shop_tt:
                        # Update status if new status is not PRODUCTION (priority)
                        if item_code not in self.item_status_map:
                            self.item_status_map[item_code] = row_status
                        else:
                            if self.item_status_map[item_code] == "PRODUCTION" and row_status != "PRODUCTION":
                                self.item_status_map[item_code] = row_status
                    else:
                        self.unique_shop_dk.add(item_code)

            except Exception as e: pass

    def _process_cnc_logic(self, nesting_files, cat_files):
        total_dk = 0
        for f in nesting_files:
             total_dk += self._read_qty(f)
        
        total_tt = 0
        for f in cat_files:
             # Skip processed files to avoid double counting if cleaner logic needed, 
             # but filename filtering should handle it. Assuming input list is filtered.
             total_tt += self._read_qty(f)
             
        self.stats['CNC_DK'] = total_dk
        self.stats['CNC_TT'] = total_tt

    def _read_qty(self, f):
        try:
            df = pd.read_excel(f)
            df.columns = [str(c).lower().strip() for c in df.columns]
            qty_col = 'grain' if 'grain' in df.columns else next((c for c in df.columns if 'lượng' in c or 'qty' in c), None)
            if qty_col: return pd.to_numeric(df[qty_col], errors='coerce').fillna(0).sum()
        except: pass
        return 0

    def _extract_boards_from_sum_sheet(self, f):
        """
        Extracts board quantity (Unit='Tấm') from the 'Sum' sheet of CAT/NESTING files.
        """
        try:
            xl = pd.ExcelFile(f)
            target_sheet = None
            for s in xl.sheet_names:
                if 'sum' in s.lower():
                    target_sheet = s
                    break
            if not target_sheet: return 0
            
            # Read first few rows to find header
            df_head = pd.read_excel(f, sheet_name=target_sheet, header=None, nrows=20)
            
            header_idx = -1
            for idx, row in df_head.iterrows():
                row_str = str(row.values).lower()
                if 'stt' in row_str and 'loại' in row_str:
                    header_idx = idx
                    break
            
            if header_idx == -1: return 0
            
            # Reload with header
            df = pd.read_excel(f, sheet_name=target_sheet, header=header_idx)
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
        except Exception:
            return 0

    def _sum_quantity(self, files, unit_filter=None):
        total = 0
        for f in files:
            try:
                # Step 1: Find header row (same logic as ExcelParser.parse_file)
                df_temp = pd.read_excel(f, nrows=20, header=None)
                header_idx = -1
                for idx, row in df_temp.iterrows():
                    row_str = " ".join([str(x).lower() for x in row.values])
                    if 'stt' in row_str and ('tên' in row_str or 'mã' in row_str or 'lượng' in row_str):
                        header_idx = idx
                        break
                
                if header_idx == -1: continue
                
                # Step 2: Read with correct header
                df = pd.read_excel(f, header=header_idx)
                df.columns = [str(c).strip().lower() for c in df.columns]
                
                qty_col = next((c for c in df.columns if 'lượng' in c or 'qty' in c), None)
                unit_col = next((c for c in df.columns if 'đvt' in c or 'đơn vị' in c or 'unit' in c), None)
                
                if not qty_col: continue

                file_sum = 0
                for _, row in df.iterrows():
                    if unit_filter:
                        if not unit_col: continue
                        if unit_filter not in str(row.get(unit_col, '')).lower(): continue
                    
                    try:
                        val = float(row.get(qty_col, 0))
                        if not pd.isna(val):
                            file_sum += val
                    except: pass
                total += file_sum
            except: pass
        return total


import os
import sys
import pandas as pd
import json
import glob
from datetime import datetime

# ==========================================
# CONFIG
# ==========================================
EXCEL_EXTENSIONS = ['.xlsx', '.xls', '.xlsm']

class ProductLogExtractor:
    def __init__(self, root_path):
        self.root_path = root_path
        self.logs = []

    def run(self):
        print(f"Scanning {self.root_path}...")
        for root, dirs, files in os.walk(self.root_path):
            for filename in files:
                if not any(filename.lower().endswith(ext) for ext in EXCEL_EXTENSIONS):
                    continue
                if filename.startswith('~$'): continue
                
                full_path = os.path.join(root, filename)
                category = self.identify_category(filename, full_path)
                
                if category:
                    self.process_file(full_path, category)
        
        return self.logs

    def identify_category(self, filename, full_path):
        fname_upper = filename.upper()
        path_upper = os.path.dirname(full_path).upper()
        
        if 'SHOP' in path_upper:
            # Both SHOP and SHOPT are 'Shop' category
            return 'Shop'
            
        if 'NHAP' in path_upper:
            if 'DMVTN-VAN' in fname_upper: return 'Ván'
            if 'DMVTN' in fname_upper: return 'Vật tư'
            
        if 'XUAT' in path_upper:
            if 'DMVT-VAN' in fname_upper: return 'Ván'
            if 'DMVT' in fname_upper: return 'Vật tư'
            
        if 'NESTING' in path_upper: return 'CNC'
        if 'CAT' in path_upper: return 'CNC'
        
        return None

    def process_file(self, filepath, category):
        try:
            df = pd.read_excel(filepath, header=None)
            df = self.normalize_header(df)
            if df is None or df.empty: return

            # Standardize columns
            df.columns = [str(c).strip() for c in df.columns]
            cols_lower = [str(c).lower() for c in df.columns]

            # Function to find column by keywords
            def find_col(keywords):
                for i, col in enumerate(cols_lower):
                    for kw in keywords:
                        if kw in col: return df.columns[i]
                return None

            # Mapping based on Category
            row_data = []
            
            # File timestamp
            try:
                mtime = os.path.getmtime(filepath)
                dt_str = datetime.fromtimestamp(mtime).strftime('%Y-%m-%d %H:%M:%S')
            except:
                dt_str = ""

            if category == 'Shop':
                # Shop Columns: Mã SP, Tên SP, Số lượng, Ghi chú
                sp_col = find_col(['mã sp', 'mã hiệu', 'ký hiệu'])
                name_col = find_col(['tên sp', 'tên hàng', 'tên sản phẩm'])
                qty_col = find_col(['số lượng', 'sl'])
                note_col = find_col(['ghi chú', 'diễn giải'])
                
                for _, row in df.iterrows():
                    # Check validity (must have SP or Name)
                    sp = str(row.get(sp_col, '')).strip() if sp_col else ""
                    name = str(row.get(name_col, '')).strip() if name_col else ""
                    
                    if not sp and not name: continue
                    if sp.lower() in ['nan', 'none', 'mã sp']: continue # Skip header repeat or empty

                    item = {
                        "id": os.path.basename(os.path.dirname(filepath)), # Use Folder name as Project ID proxy?
                        "sp": sp,
                        "name": name,
                        "item": "", # Optional sub-item
                        "qty": row.get(qty_col, 0) if qty_col else 0,
                        "time": dt_str,
                        "note": str(row.get(note_col, '')).strip() if note_col else "",
                        "category": "Shop"
                    }
                    if item['sp'] or item['name']:
                        self.logs.append(item)

            elif category == 'Vật tư':
                 # VT Columns: Mã VT, Tên VT, ĐVT, Số lượng
                code_col = find_col(['mã vt', 'mã vật tư'])
                name_col = find_col(['tên vt', 'tên vật tư', 'tên hàng'])
                qty_col = find_col(['số lượng', 'sl'])
                # unit_col = find_col(['đvt', 'đơn vị'])
                note_col = find_col(['ghi chú', 'diễn giải'])

                for _, row in df.iterrows():
                    name = str(row.get(name_col, '')).strip() if name_col else ""
                    if not name or name.lower() == 'nan': continue

                    item = {
                        "id": "",
                        "sp": str(row.get(code_col, '')).strip() if code_col else "",
                        "name": name,
                        "item": "",
                        "qty": row.get(qty_col, 0) if qty_col else 0,
                        "time": dt_str,
                        "note": str(row.get(note_col, '')).strip() if note_col else "",
                        "category": "Vật tư"
                    }
                    self.logs.append(item)
            
            # Add other categories simplistic logic if needed...
            
            # (CNC/Ván implementation skipped for brevity in prototype, add if requested)

        except Exception as e:
            print(f"Error reading {os.path.basename(filepath)}: {e}")

    def normalize_header(self, df):
        # Look for a row that acts as header (contains 'STT' or 'Mã' or 'Tên')
        for i, row in df.iterrows():
            row_str = " ".join([str(val).lower() for val in row])
            if 'stt' in row_str or 'mã' in row_str or 'tên' in row_str:
                df.columns = df.iloc[i]
                return df.iloc[i+1:].reset_index(drop=True)
        return df

if __name__ == "__main__":
    target = r"E:\Dropbox\Apps\remotely-save\LIFE\Report"
    if len(sys.argv) > 1:
        target = sys.argv[1]
    
    extractor = ProductLogExtractor(target)
    logs = extractor.run()
    
    # Print first 20 items and summary
    print(f"\nExtracted {len(logs)} items.")
    print("-" * 50)
    print(json.dumps(logs[:5], ensure_ascii=False, indent=2))
    print("-" * 50)
    
    # Group by Category
    from collections import Counter
    cats = Counter(item['category'] for item in logs)
    print("Summary by Category:")
    for c, count in cats.items():
        print(f"  - {c}: {count}")

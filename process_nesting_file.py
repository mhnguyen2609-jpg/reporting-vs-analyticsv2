
import pandas as pd
import os
import glob
import warnings
import sys
import io

# Force UTF-8 stdout
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
warnings.filterwarnings("ignore")

# Config
ROOT_DIR = r"E:\Dropbox\Apps\remotely-save\LIFE\Report"
# Find first NESTING file to process (Demo mode)
# In production, this would probably iterate all or accept an arg
NESTING_DIR = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\NESTING"
files = glob.glob(os.path.join(NESTING_DIR, "*.xlsx"))
NESTING_FILE_PATH = files[0] if files else None

if not NESTING_FILE_PATH:
    print("No NESTING file found.")
    sys.exit()

OUTPUT_PATH = NESTING_FILE_PATH.replace(".xlsx", "_PROCESSED.xlsx")

class ExcelParser:
    def parse_file(self, file_path):
        # ... Reuse logic from process_cat_file or verify_process ...
        # Simplified for getting Codes from SHOP
        try:
            df = pd.read_excel(file_path, header=None)
            # Find header with 'mã' and 'sp'
            header_idx = -1
            for idx, row in df.iterrows():
                s = " ".join([str(v).lower() for v in row.values])
                if 'mã' in s and 'sp' in s:
                    header_idx = idx
                    break
            
            if header_idx == -1: return None
            df = pd.read_excel(file_path, header=header_idx)
            df.columns = [str(c).lower().strip() for c in df.columns]
            
            col = next((c for c in df.columns if 'mã' in c and 'sp' in c), None)
            if not col: return None
            
            codes = set()
            for v in df[col].dropna():
                codes.add(str(v).strip())
            return codes
        except: return None

def get_unique_shop_codes(root_dir):
    shop_codes = set()
    files = glob.glob(os.path.join(root_dir, "**/*SHOP*/*.xlsx"), recursive=True)
    parser = ExcelParser()
    print(f"Scanning {len(files)} SHOP files...")
    for f in files:
        if "~$" in f: continue
        c = parser.parse_file(f)
        if c: shop_codes.update(c)
    return sorted(list(shop_codes), key=len, reverse=True)

def process_nesting_file():
    print(f"Processing NESTING: {os.path.basename(NESTING_FILE_PATH)}")
    
    # 1. Get SHOP Codes for splitting
    shop_codes = get_unique_shop_codes(ROOT_DIR)
    
    # 2. Read NESTING
    try:
        # Header detection
        df = pd.read_excel(NESTING_FILE_PATH, header=None, nrows=20)
        h_idx = -1
        for i, r in df.iterrows():
            s = " ".join([str(v).lower() for v in r.values])
            if 'label' in s or 'material' in s:
                h_idx = i
                break
        
        if h_idx == -1: 
            print("Header not found.")
            return

        df = pd.read_excel(NESTING_FILE_PATH, header=h_idx)
        df.columns = [str(c).strip().lower() for c in df.columns]
        
    except Exception as e:
        print(f"Error reading file: {e}")
        return

    # 3. Transform
    output_rows = []
    
    # Identify columns
    # Common Nesting cols: Label, Material, Qty (or Grain/Count), Length, Width
    col_label = next((c for c in df.columns if 'label' in c), None)
    col_mat = next((c for c in df.columns if 'material' in c), None)
    col_qty = next((c for c in df.columns if 'grain' in c or 'qty' in c or 'count' in c), 'grain')
    col_l = next((c for c in df.columns if 'length' in c), 'length')
    col_w = next((c for c in df.columns if 'width' in c), 'width')
    
    if not col_label:
        print("Label column not found.")
        return

    for _, row in df.iterrows():
        label = str(row.get(col_label, '')).strip()
        mat = str(row.get(col_mat, '')).strip()
        qty = row.get(col_qty, 0)
        l = row.get(col_l, 0)
        w = row.get(col_w, 0)
        
        # Split Logic
        ma_sp = ""
        ten_sp = label
        
        # Match Code
        matched = False
        for code in shop_codes:
            if label.startswith(code):
                ma_sp = code
                ten_sp = label[len(code):].strip()
                if ten_sp and ten_sp[0] in ['-', '_']: ten_sp = ten_sp[1:].strip()
                matched = True
                break
        
        # Fallback Split
        if not matched and '_' in label:
            parts = label.split('_', 1)
            ma_sp = parts[0].strip()
            ten_sp = parts[1].strip()
            
        dim = f"{l}x{w}"
        
        output_rows.append({
            'Mã SP': ma_sp,
            'Tên SP': ten_sp,
            'Mã hiệu': mat,
            'Quy cách': dim,
            'Số lượng': qty
        })
        
    # Save
    out_df = pd.DataFrame(output_rows)
    print("Top 5 Results:")
    print(out_df.head().to_string())
    out_df.to_excel(OUTPUT_PATH, index=False)
    print(f"Saved to {OUTPUT_PATH}")

if __name__ == "__main__":
    process_nesting_file()

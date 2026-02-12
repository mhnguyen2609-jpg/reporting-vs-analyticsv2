import pandas as pd
import os
import glob
import warnings
import sys
import io

# Force UTF-8 stdout to avoid crashes on Windows
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
warnings.filterwarnings("ignore")

# Paths
ROOT_DIR = r"E:\Dropbox\Apps\remotely-save\LIFE\Report"
CAT_FILE_PATH = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03\VT\CNC\CAT\TC251230_Ô S01 S03 (TẦNG 1 S01 VÀ S03) SX LẦN 1.xlsx"
TARGET_SHEET = "Data" 

# Output path
OUTPUT_PATH = CAT_FILE_PATH.replace(".xlsx", "_PROCESSED.xlsx")

class ExcelParser:
    def parse_file(self, file_path):
        try:
            # Read first 20 rows to find header
            df_temp = pd.read_excel(file_path, nrows=20, header=None)
            header_idx = -1
            
            for idx, row in df_temp.iterrows():
                row_str = " ".join([str(x).lower() for x in row.values])
                if 'stt' in row_str and ('tên' in row_str or 'mã' in row_str):
                    header_idx = idx
                    break
            
            if header_idx == -1: return None # No valid header found

            # Read with correct header
            df = pd.read_excel(file_path, header=header_idx)
            df.columns = [str(c).lower().strip() for c in df.columns]
            
            # Find relevant column: Item Code
            # Priority 1: 'mã' AND 'sp' (e.g. "Mã SP")
            item_col = next((c for c in df.columns if 'mã' in c and 'sp' in c), None)
            
            # Priority 2: 'code'
            if not item_col:
                item_col = next((c for c in df.columns if 'code' in c), None)
                
            # Priority 3: 'mã' but NOT 'hiệu' (avoid "Mã hiệu")
            if not item_col:
                item_col = next((c for c in df.columns if 'mã' in c and 'hiệu' not in c), None)

            if not item_col: return None
            
            # Extract valid codes
            codes = set()
            for val in df[item_col].dropna().unique():
                s = str(val).strip()
                if s and s.lower() != 'nan' and s.lower() != 'mã sp' and len(s) > 1:
                    codes.add(s)
            
            return codes

        except Exception as e:
            # print(f"Error parsing {file_path}: {e}")
            return None

def get_unique_shop_codes(root_dir):
    parser = ExcelParser()
    shop_codes = set()
    pattern = "**/*SHOP*/*.xlsx"
    files = glob.glob(os.path.join(root_dir, pattern), recursive=True)
    
    print(f"Scanning {len(files)} SHOP/SHOPT files for codes...")
    
    for f in files:
        if "~$" in f: continue
        codes = parser.parse_file(f)
        if codes:
            shop_codes.update(codes)
            
    print(f"Found {len(shop_codes)} unique codes.") # Should be > 0 now
    # Sort by length descending to match longest prefix first
    return sorted(list(shop_codes), key=lambda x: len(x), reverse=True)

def process_cat_file():
    # 1. Get Codes
    shop_codes = get_unique_shop_codes(ROOT_DIR)
    
    # 2. Read CAT File
    print(f"Reading CAT file: {os.path.basename(CAT_FILE_PATH)}")
    try:
        df = pd.read_excel(CAT_FILE_PATH, sheet_name=TARGET_SHEET)
    except Exception as e:
        print(f"Error reading CAT file: {e}")
        return

    # Normalize columns
    df.columns = [str(c).lower().strip() for c in df.columns]
    
    # 3. Transform
    output_rows = []
    
    for idx, row in df.iterrows():
        # Source values
        label = str(row.get('label', '')).strip()
        material = str(row.get('material', '')).strip()
        grain = row.get('grain', '') 
        length = row.get('length', 0)
        width = row.get('width', 0)
        thickness = row.get('thickness', 0)
        
        # Split Label
        ma_sp = ""
        ten_sp = label
        
        # Try to match prefix
        matched = False
        for code in shop_codes:
            # Check if label starts with code
            # Need to be careful: "A1" starts with "A"? 
            # Usually Code is separated by space or dash, or just concatenated.
            # User said: "Dựa vào Mã SP... để tách... Mã SP và Tên SP là phần còn lại"
            if label.startswith(code):
                ma_sp = code
                ten_sp = label[len(code):].strip()
                # Clean up leading separators
                if ten_sp and ten_sp[0] in ['-', '_', '.', ' ']:
                    ten_sp = ten_sp[1:].strip()
                matched = True
                break
        
        # Format Dimensions
        try:
            l_str = f"{int(float(length))}"
        except: l_str = str(length)
        try:
            w_str = f"{int(float(width))}"
        except: w_str = str(width)
        try:
            t_str = f"{int(float(thickness))}"
        except: t_str = str(thickness)
        
        quy_cach = f"{l_str}x{w_str}x{t_str}"
            
        output_rows.append({
            'Mã SP': ma_sp,
            'Tên SP': ten_sp,
            'Mã hiệu': material,
            'Quy cách': quy_cach,
            'Số lượng': grain
        })
        
    # 4. Save
    df_out = pd.DataFrame(output_rows)
    print("Top 5 Rows:")
    print(df_out.head().to_string())
    df_out.to_excel(OUTPUT_PATH, index=False)
    print(f"\nSaved processed file to: {OUTPUT_PATH}")

if __name__ == "__main__":
    process_cat_file()

"""
Product Log Extractor (Nhật Ký Sản Phẩm)
=========================================
Extracts individual product rows from all Excel files in a project folder.
Each row maps 1:1 to a row in the "Sản phẩm" tab.

Output columns:
  - Mã HĐ (Contract ID) — from project folder name
  - Mã SP (Product Code)
  - Tên SP (Product Name)
  - Tên hàng (Item Name)
  - Số lượng (Quantity)
  - Thời gian (Timestamp — file modification time)
  - Ghi chú (Note)
"""

import sys
import os
import pandas as pd
from datetime import datetime

# Add project root to path
sys.path.append(os.getcwd())

try:
    from src.utils.file_scanner import scan_project_files
    from src.utils.excel_parser import find_header_row, normalize_columns, read_cell_c8
except ImportError:
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from src.utils.file_scanner import scan_project_files
    from src.utils.excel_parser import find_header_row, normalize_columns, read_cell_c8

# Set stdout to UTF-8 for Windows console
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass


def extract_stt(filename: str) -> str:
    """
    Extracts the STT (sequence number) prefix from filename.
    '2. 251230_SHOP...' -> 'L2'
    '3. 251230_SHOP...' -> 'L3'
    'filename.xlsx' (no prefix) -> '' (empty, not written)
    """
    import re
    # 1. Check prefix "1. ", "2. "
    match = re.match(r'^(\d+)\.\s', filename)
    if match:
        return f"L{match.group(1)}"
    
    # 2. Check suffix/infix "Lần 1", "L1", "Đợt 1"
    # Matches: "L1", "L 1", "Lần 1", "Lan 1"
    search = re.search(r'(?:L(?:[A-ZÀ-Ỹ]+)?|DOT|ĐỢT)\s*(\d+)', filename, re.IGNORECASE)
    if search:
        # Check context: usually preceded by space or underscore, not part of a word like "PLAN1"
        # Since we use re.search, it finds anywhere.
        # "NAM Ô" -> No match. "PLAN" -> No match.
        # "L1" -> Match.
        return f"L{search.group(1)}"

    return ""  # No STT prefix/suffix found


def read_h3_sum_date(file_path: str) -> str:
    """
    Reads date from cell H3 in sheet 'Sum' of NESTING/CAT files.
    H3 = Row 3 (1-indexed) = Row 2 (0-indexed), Column H = Column 7 (0-indexed).
    Value format: 'Ngày xuất: 20/1/2026' -> '20/01/2026'
    """
    import re
    try:
        # Try both 'Sum' and 'SUM' (case may vary)
        xf = pd.ExcelFile(file_path)
        sum_sheet = None
        for s in xf.sheet_names:
            if s.upper() == 'SUM':
                sum_sheet = s
                break
        if not sum_sheet:
            return ''
        
        df_raw = pd.read_excel(xf, sheet_name=sum_sheet, header=None, nrows=5)
        if df_raw.shape[0] > 2 and df_raw.shape[1] > 7:
            value = df_raw.iloc[2, 7]  # H3
            if pd.notna(value):
                val_str = str(value).strip()
                
                # Extract date part after colon: "Ngày xuất: 20/1/2026"
                if ':' in val_str:
                    val_str = val_str.split(':', 1)[1].strip()
                
                # Normalize separators
                val_str = val_str.replace('.', '/').replace('-', '/')
                
                # Parse and format to dd/mm/yyyy
                # Try various formats
                for fmt in ['%d/%m/%Y', '%d/%m/%y']:
                    try:
                        from datetime import datetime
                        dt = datetime.strptime(val_str, fmt)
                        return dt.strftime('%d/%m/%Y')
                    except ValueError:
                        continue
                
                return val_str  # Return as-is if parsing fails
    except Exception:
        pass
    return ''


def derive_contract_id(filepath: str) -> str:
    """
    Derives Contract ID (Mã HĐ) from the project folder name.
    Example: '.../3. 251230_R02_BD_ECO_92_NAM Ô S01 S03/VT/CNC/SHOP/file.xlsx'
             -> '251230_R02_BD_ECO_92_NAM Ô S01 S03' (or folder name)
    """
    parts = filepath.replace('\\', '/').split('/')
    for part in parts:
        stripped = part.strip()
        # Skip empty parts and purely numeric parts (e.g. '2026')
        if not stripped or stripped.isdigit():
            continue
        if stripped[0].isdigit() or stripped.upper().startswith('TC'):
            if '. ' in stripped and stripped.split('. ')[0].isdigit():
                stripped = stripped.split('. ', 1)[1]
            return stripped
    return os.path.basename(os.path.dirname(filepath))


def extract_product_logs(root_path: str) -> pd.DataFrame:
    """
    Scans all Excel files in root_path and extracts individual product rows.
    Returns a DataFrame with columns matching the Product Log table.
    """
    print(f"Scanning {root_path} for Excel files...")
    files = scan_project_files(root_path)
    print(f"Found {len(files)} relevant Excel files.")

    all_rows = []

    for file_info in files:
        file_path = file_info['path']
        filename = file_info['filename']
        source_type = file_info['source_type']
        
        # print(f"DEBUG: Scanned {filename} as {source_type}")

        try:
            skip_standard_extraction = False
            
            # Determine date logic
            if source_type in ('NESTING', 'CAT'):
                # 1. Determine Date from H3 in Sum sheet (or original file)
                # Logic to determine file date for CNC files
                folder = os.path.dirname(file_path)
                # If we are at original file (no _PROCESSED), use itself
                if '_PROCESSED' not in filename.upper():
                     file_date = read_h3_sum_date(file_path)
                else:
                    # We are at _PROCESSED file, find original
                    original_name = filename.replace('_PROCESSED', '').replace('_processed', '')
                    original_path = os.path.join(folder, original_name)
                    
                    if os.path.exists(original_path):
                        file_date = read_h3_sum_date(original_path)
                    else:
                        file_date = ''
                        for f in os.listdir(folder):
                            if '_PROCESSED' not in f.upper() and f.endswith(('.xlsx', '.xls')):
                                candidate = os.path.join(folder, f)
                                file_date = read_h3_sum_date(candidate)
                                if file_date:
                                    break
            else:
                # Other files: date from cell C8
                file_date = read_cell_c8(file_path)
            
            # Get STT/Lần from filename prefix
            lan = extract_stt(filename)
            
            # Build Thời gian string
            if file_date and lan:
                time_str = f"{file_date} - {lan}"
            elif file_date:
                time_str = file_date
            elif lan:
                time_str = lan
            else:
                time_str = ""

            # Derive contract ID from folder structure
            contract_id = derive_contract_id(file_path)

            # --- PROCESS CAT / NESTING: Read 'Data' Sheet ---
            if source_type in ('NESTING', 'CAT'):
                try:
                    # Read 'Data' sheet directly
                    # Note: header is usually row 0
                    xls = pd.ExcelFile(file_path)
                    if 'Data' in xls.sheet_names:
                        df_data = pd.read_excel(file_path, sheet_name='Data')
                        # Normalize columns (lowercase, strip)
                        df_data.columns = [str(c).strip().lower() for c in df_data.columns]
                        
                        # Map columns
                        # label -> Tên hàng (Item Name)
                        # material -> Mã hiệu (Reference Code) / Tên SP (Product Name)?
                        # grain -> Ghi chú (Note)
                        # length, width, thickness -> Kích thước (Size)
                        # quantity -> 1 (per row)
                        
                        for _, row in df_data.iterrows():
                            lbl = str(row.get('label', '')).strip()
                            mat = str(row.get('material', '')).strip()
                            grain = str(row.get('grain', '')).strip()
                            
                            l = row.get('length', '')
                            w = row.get('width', '')
                            t = row.get('thickness', '')
                            
                            # Format dimensions
                            try:
                                l_val = float(l) if l else 0
                                w_val = float(w) if w else 0
                                t_val = float(t) if t else 0
                                # Format as L x W x T
                                # Typically: 1000x500x18
                                sz = f"{l_val}x{w_val}x{t_val}"
                            except:
                                sz = f"{l}x{w}x{t}"
                            
                            if lbl or mat:
                                all_rows.append({
                                    'Mã HĐ': contract_id,
                                    'Mã SP': '', # CNC data usually doesn't have product code 
                                    'Tên SP': mat, # Use Material as Product Name context
                                    'Mã hiệu': '', 
                                    'Tên hàng': lbl, # Label is key identifier
                                    'Kích thước': sz,
                                    'Số lượng': 1,
                                    'Đơn vị': 'tấm' if source_type == 'CAT' else 'chi tiết', # Estimation
                                    'Thời gian': time_str,
                                    'Ghi chú': f"Grain: {grain}" if grain and grain != 'nan' else '',
                                    'Loại': source_type,
                                })
                    else:
                        # Fallback? If no Data sheet, maybe try generic?
                        # Usually CAT/NESTING must have Data sheet.
                        pass
                except Exception as e:
                    print(f"  Error reading Data sheet for {filename}: {e}")

            # --- PROCESS OTHERS (SHOP/NHAP/XUAT): Generic Header Search ---
            else:
                # Read Excel with auto header detection
                header_row = find_header_row(file_path)
                df = pd.read_excel(file_path, header=header_row)

                # Normalize column names
                col_mapping = normalize_columns(df.columns)
                df = df.rename(columns=col_mapping)
                df = df.loc[:, ~df.columns.duplicated()]

                # Extract each row individually
                for _, row in df.iterrows():
                        # Get standardized values (may or may not exist)
                        ma_sp = str(row.get('ma_sp', '')).strip()
                        ten_sp = str(row.get('ten_sp', '')).strip()  # New: Tên SP
                        ten_hang = str(row.get('ten_hang', '')).strip()
                        ma_hieu = str(row.get('ma_hieu', '')).strip()
                        kich_thuoc = str(row.get('kich_thuoc', '')).strip()
                        quantity = row.get('quantity', '')
                        don_vi = str(row.get('don_vi', '')).strip()
                        ghi_chu = str(row.get('ghi_chu', '')).strip()

                        # Clean nan values
                        if ma_sp.lower() in ['nan', 'none', '']: ma_sp = ''
                        if ten_sp.lower() in ['nan', 'none', '']: ten_sp = ''
                        if ten_hang.lower() in ['nan', 'none', '']: ten_hang = ''
                        if ma_hieu.lower() in ['nan', 'none', '']: ma_hieu = ''
                        if kich_thuoc.lower() in ['nan', 'none', '']: kich_thuoc = ''
                        if don_vi.lower() in ['nan', 'none', '']: don_vi = ''
                        if ghi_chu.lower() in ['nan', 'none', '']: ghi_chu = ''

                        # Try to get numeric quantity
                        try:
                            qty_val = float(quantity)
                            if qty_val == 0 and 'SHOP' in source_type:
                                qty_val = 1  # Default for shop items
                        except (ValueError, TypeError):
                            qty_val = ''

                        # Skip completely empty rows
                        if not ma_sp and not ten_hang and not ma_hieu and not ten_sp:
                            continue

                        all_rows.append({
                            'Mã HĐ': contract_id,
                            'Mã SP': ma_sp,
                            'Tên SP': ten_sp,
                            'Mã hiệu': ma_hieu,
                            'Tên hàng': ten_hang,
                            'Kích thước': kich_thuoc,
                            'Số lượng': qty_val,
                            'Đơn vị': don_vi,
                            'Thời gian': time_str,
                            'Ghi chú': ghi_chu,
                            'Loại': source_type,
                        })
        
        except Exception as e:
            print(f"  Error processing {filename}: {e}")

        # NEW LOGIC: Check for CAT Sum Sheet for Board Extraction
        if source_type == 'CAT':
            try:
                # Need to read the file again for the specific sheet
                # Or optimize later. For now, separate read for safety.
                 
                 # Re-find original/processed path logic
                 # If we are in the loop, 'file_path' is what we are processing.
                 # If this is _PROCESSED, we might want the original Sum sheet? 
                 # Or does _PROCESSED keep the Sum sheet?
                 # Assuming we want to extract from the SAME file if it has the sheet.
                 # But in the loop above we skip non-processed files.
                 # Actually, earlier in the loop: if source_type in ('NESTING', 'CAT'): if '_PROCESSED' not in filename: continue
                 # So we are processing the _PROCESSED file.
                 # Does the _PROCESSED file contain the 'Sum' sheet?
                 # Usually _PROCESSED contains just the Data.
                 # The 'Sum' sheet is likely in the ORIGINAL file.
                 
                 # Logic to find original file was used for 'read_h3_sum_date'.
                 # Let's reuse that logic to get the path to the file with the 'Sum' sheet.
                 
                 target_path_for_sum = file_path # Default
                 if '_PROCESSED' in filename.upper():
                    folder = os.path.dirname(file_path)
                    original_name = filename.replace('_PROCESSED', '').replace('_processed', '')
                    original_path = os.path.join(folder, original_name)
                    if os.path.exists(original_path):
                        target_path_for_sum = original_path
                 
                 # print(f"DEBUG: Processing CAT SUM for {filename}. Target Path: {target_path_for_sum}")

                 # Now read Sum sheet from target_path_for_sum
                 try:
                    xl_sum = pd.ExcelFile(target_path_for_sum)
                    sum_sheet_name = next((s for s in xl_sum.sheet_names if 'sum' in s.lower()), None)
                    
                    if sum_sheet_name:
                        # Read header
                        df_head = pd.read_excel(target_path_for_sum, sheet_name=sum_sheet_name, header=None, nrows=20)
                        header_idx = -1
                        for idx, row in df_head.iterrows():
                            r_str = str(row.values).lower()
                            if 'stt' in r_str and 'loại' in r_str:
                                header_idx = idx
                                break
                        
                        if header_idx != -1:
                            df_sum = pd.read_excel(target_path_for_sum, sheet_name=sum_sheet_name, header=header_idx)
                            df_sum.columns = [str(c).strip().lower() for c in df_sum.columns]
                            
                            # Map columns
                            # Mô tả chi tiết -> Mã hiệu
                            # Loại -> Kích thước
                            # Số lượng -> Số lượng
                            # Đơn vị -> Đơn vị
                            # H3 -> Thời gian (Already have read_h3_sum_date logic, can verify)
                            
                            col_des = next((c for c in df_sum.columns if 'mô tả' in c or 'chi tiết' in c), None) # Mã hiệu
                            col_type = next((c for c in df_sum.columns if 'loại' in c), None) # Kích thước
                            col_qty = next((c for c in df_sum.columns if 'số lượng' in c), None)
                            col_unit = next((c for c in df_sum.columns if 'đơn vị' in c), None)
                            
                            # Get time from H3 if not already set (re-read to be safe or use time_str from mapped logic)
                            # time_str is set above based on H3 of original file already. Use it.
                            
                            if col_qty and col_unit:
                                for _, row in df_sum.iterrows():
                                    unit_val = str(row.get(col_unit, '')).lower().strip()
                                    if 'tấm' in unit_val:
                                        # Extract
                                        ma_hieu_val = str(row.get(col_des, '')).strip() if col_des else ""
                                        kich_thuoc_val = str(row.get(col_type, '')).strip() if col_type else ""
                                        
                                        try:
                                            qty_val = float(row.get(col_qty, 0))
                                        except:
                                            qty_val = 0
                                            
                                        if qty_val > 0:
                                            all_rows.append({
                                                'Mã HĐ': contract_id,
                                                'Mã SP': '', # No Product Code for raw board info
                                                'Tên SP': '',
                                                'Mã hiệu': ma_hieu_val,
                                                'Tên hàng': 'Ván (Sum Sheet)', # distinct name
                                                'Kích thước': kich_thuoc_val,
                                                'Số lượng': qty_val,
                                                'Đơn vị': unit_val,
                                                'Thời gian': time_str,
                                                'Ghi chú': 'Extracted from Sum Sheet',
                                                'Loại': 'CAT_SUM', # Tag as distinct source
                                            })
                 except Exception: pass
            except Exception as e:
                print(f"  Error processing Sum Sheet for {filename}: {e}")

    return pd.DataFrame(all_rows)



def save_product_logs(df: pd.DataFrame, target_path: str):
    """
    Saves the dataframe to Parquet (primary) and CSV (backup).
    """
    if df.empty:
        print("DataFrame is empty, nothing to save.")
        return

    # Force save to report root
    col_rename = {
        'Mã HĐ': 'contract_id',
        'Mã SP': 'product_code',
        'Tên SP': 'product_name',
        'Mã hiệu': 'reference_code',
        'Tên hàng': 'item_name',
        'Kích thước': 'size',
        'Số lượng': 'quantity',
        'Đơn vị': 'unit',
        'Thời gian': 'timestamp',
        'Ghi chú': 'note',
        'Loại': 'category'
    }
    df_export = df.rename(columns=col_rename)
    
    # Ensure all columns are string type for Parquet compatibility
    for col in df_export.columns:
        df_export[col] = df_export[col].astype(str)
    
    # Save Parquet (primary cache)
    output_parquet = os.path.join(target_path, "product_log.parquet")
    df_export.to_parquet(output_parquet, index=False, engine='pyarrow')
    print(f"\nParquet cache saved to {output_parquet}")
    
    # Save CSV backup (for human inspection)
    output_csv = os.path.join(target_path, "product_log_v2.csv")
    df_export.to_csv(output_csv, index=False, encoding='utf-8')
    print(f"CSV backup saved to {output_csv}")


if __name__ == "__main__":
    scan_target = r"D:\Cong viec\2026"
    save_target = r"E:\Dropbox\Apps\remotely-save\LIFE\Report"
    
    if len(sys.argv) > 1:
        scan_target = sys.argv[1]

    if not os.path.exists(scan_target):
        print(f"Path does not exist: {scan_target}")
        # sys.exit(1) # Don't exit, just warn? Or maybe use current dir as fallback?
        # For now, let's keep exit if user provided arg that doesn't exist.
        if len(sys.argv) > 1: sys.exit(1)
        # If default doesn't exist, maybe fallback to save_target?
        scan_target = save_target

    df = extract_product_logs(scan_target)
    print(f"\nExtracted {len(df)} product log entries.")

    if not df.empty:
        # Show summary
        print(f"\nColumns: {list(df.columns)}")
        print(f"\nContracts found: {df['Mã HĐ'].nunique()}")
        print(f"Unique Mã SP: {df[df['Mã SP'] != '']['Mã SP'].nunique()}")

        # Show first 15 rows
        print("\nFirst 15 entries:")
        print(df.head(15).to_string(index=False))

        # Show footer count like UI
        total = len(df)
        print(f"\nHiển thị {min(15, total)} / {total} bản ghi")

        # Save to Report folder
        save_product_logs(df, save_target)


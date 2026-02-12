
import sys
import os
from fastapi import APIRouter, Query
from typing import Optional

# Add project root (Report/) to path so we can import src modules
# products.py -> endpoints -> api -> app -> backend -> Report
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.extract_product_table import extract_product_logs

router = APIRouter()

# Default data root
DEFAULT_ROOT = r"D:\Cong viec\2026"


@router.get("/details")
def get_product_details(root: Optional[str] = Query(None, description="Root folder path")):
    """
    Returns individual product log entries extracted from Excel files.
    Each entry includes: id, sp, name, item, mahieu, size, qty, time, note, category.
    """
    data_root = root or DEFAULT_ROOT

    import pandas as pd
    
    # Try reading from Parquet cache first (fastest), then CSV, then live extraction
    parquet_path = os.path.join(PROJECT_ROOT, 'product_log.parquet')
    csv_path = os.path.join(PROJECT_ROOT, 'product_log_v2.csv')
    
    df = None
    if os.path.exists(parquet_path):
        try:
            df = pd.read_parquet(parquet_path, engine='pyarrow')
            df = df.fillna('')
        except Exception as e:
            print(f"Error reading Parquet cache: {e}")
    
    if df is None and os.path.exists(csv_path):
        try:
            df = pd.read_csv(csv_path)
            df = df.fillna('')
            for col in df.columns:
                df[col] = df[col].astype(str)
        except Exception as e:
            print(f"Error reading CSV cache: {e}")
    
    if df is None:
        df = extract_product_logs(data_root)

    # Map column names (handles both new English CSV and old extract_product_logs Vietnamese output)
    records = []
    
    # DEBUG: Print columns of first row
    if not df.empty:
        print(f"DEBUG: DataFrame Columns: {list(df.columns)}")

    for _, row in df.iterrows():
        # Helper to get value from either English or Vietnamese key
        def get_val(keys):
            for k in keys:
                if k in row: return str(row[k])
            return ""

        records.append({
            "id": get_val(['contract_id', 'Mã HĐ']),
            "sp": get_val(['product_code', 'Mã SP']),
            "name": get_val(['product_name', 'Tên SP']),
            "item": get_val(['item_name', 'Tên hàng']),
            "mahieu": get_val(['reference_code', 'Mã hiệu']),
            "size": get_val(['size', 'Kích thước']),
            "unit": get_val(['unit', 'Đơn vị']),
            "qty": get_val(['quantity', 'Số lượng']),
            "time": get_val(['timestamp', 'Thời gian']),
            "note": get_val(['note', 'Ghi chú']),
            "category": get_val(['category', 'Loại']),
        })

    return records

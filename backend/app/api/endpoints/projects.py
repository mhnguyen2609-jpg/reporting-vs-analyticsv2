
import sys
import os
from fastapi import APIRouter, Query
from typing import Optional
import pandas as pd

# Add project root (Report/) to path so we can import src modules
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from src.extract_product_table import extract_product_logs, save_product_logs
from src.core.constants import SHOP_NOTE_KEYWORDS
from backend.app.core.calculator import ProjectCalculator

router = APIRouter()

DEFAULT_ROOT = r"D:\Cong viec\2026"


@router.get("/list")
def list_projects():
    """
    Returns a list of project folders within the DEFAULT_ROOT.
    """
    if not os.path.exists(DEFAULT_ROOT):
        return {"error": "Root directory not found", "path": DEFAULT_ROOT}
    
    projects = []
    try:
        for item in os.listdir(DEFAULT_ROOT):
            full_path = os.path.join(DEFAULT_ROOT, item)
            if os.path.isdir(full_path) and not item.startswith('.') and not item.startswith('_'):
                projects.append({
                    "name": item,
                    "path": full_path,
                    "mtime": os.path.getmtime(full_path)
                })
        
        # Sort by name or modification time? Name is safer for now.
        projects.sort(key=lambda x: x['name'])
    except Exception as e:
        return {"error": str(e)}
        
    return projects

@router.get("/overview")
def get_project_overview(root: Optional[str] = Query(None, description="Root folder path")):
    """
    Returns metrics for ALL project subfolders in the workspace.
    Returns { projects: [ {contract_id, categories, volumes}, ... ] }
    """
    workspace = root or DEFAULT_ROOT
    
    # --- Load product log cache ONCE ---
    df_all = _load_product_log(workspace)
    
    # --- Find project subfolders ---
    subfolders = []
    if os.path.isdir(workspace):
        for item in sorted(os.listdir(workspace)):
            fp = os.path.join(workspace, item)
            if os.path.isdir(fp) and not item.startswith('.') and not item.startswith('_'):
                subfolders.append(fp)
    
    if not subfolders:
        # Treat workspace itself as a single project
        subfolders = [workspace]
    
    results = []
    for idx, proj_path in enumerate(subfolders):
        try:
            proj = _compute_single_project(proj_path, df_all, idx + 1)
            results.append(proj)
        except Exception as e:
            results.append({
                "contract_id": os.path.basename(proj_path),
                "error": str(e),
                "categories": {}
            })
    
    return {"projects": results}


def _load_product_log(workspace):
    """Load product log from cache or extract live."""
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
        df = extract_product_logs(workspace)
    
    return df


def _compute_single_project(data_root, df_all, index=1):
    """Compute metrics for a single project folder."""
    from collections import defaultdict
    
    folder_name = os.path.basename(data_root)
    # Strip numeric prefix like "1. " to match derive_contract_id logic
    if '. ' in folder_name and folder_name.split('. ')[0].isdigit():
        contract_id = folder_name.split('. ', 1)[1]
    else:
        contract_id = folder_name
    
    # --- FILE-BASED METRICS (CNC, VAN) ---
    calc = ProjectCalculator(data_root)
    all_files = []
    for dirpath, _, filenames in os.walk(data_root):
        for fn in filenames:
            if fn.lower().endswith(('.xlsx', '.xls')) and not fn.startswith('~$'):
                all_files.append(os.path.join(dirpath, fn))
    
    calc_result = calc.calculate_metrics(all_files)
    cnc_dk = calc_result["CNC"]["DK"]
    cnc_tt = calc_result["CNC"]["TT"]
    van_dk = calc_result["VAN"]["DK"]
    van_tt = calc_result["VAN"]["TT"]
    
    # --- ROW-BASED METRICS (filter df_all by contract_id) ---
    cat_col = 'category' if 'category' in df_all.columns else 'Loại'
    id_col = 'contract_id' if 'contract_id' in df_all.columns else 'Mã HĐ'
    
    # Filter to this project's rows
    df = df_all[df_all[id_col].astype(str).str.strip() == str(contract_id).strip()] if id_col in df_all.columns else pd.DataFrame()
    
    # Column helpers
    def get_col(row, keys):
        for k in keys:
            if k in row: return row[k]
        return ""
    
    qty_col = 'quantity' if 'quantity' in df.columns else 'Số lượng'
    item_name_col = 'item_name' if 'item_name' in df.columns else 'Tên hàng'
    sp_col = 'product_name' if 'product_name' in df.columns else 'Tên SP'
    
    def pct(tt, dk):
        return round((tt / dk * 100), 1) if dk > 0 else 0.0
    
    # --- SHOP / CAD ---
    shop_types = ['SHOP_TC', 'SHOP_DK']
    shop_df = df[df[cat_col].isin(shop_types)] if cat_col in df.columns else pd.DataFrame()
    
    shop_tt_unique = set()
    shop_dk_unique = set()
    if not shop_df.empty:
        for _, row in shop_df.iterrows():
            ma_sp = str(get_col(row, ['product_code', 'Mã SP'])).strip()
            if not ma_sp or ma_sp.lower() in ['nan', 'none', '']:
                continue
            loai = str(get_col(row, ['category', 'Loại']))
            if loai == 'SHOP_TC':
                shop_tt_unique.add(ma_sp)
            elif loai == 'SHOP_DK':
                shop_dk_unique.add(ma_sp)
    
    item_note_categories = defaultdict(set)
    for _, row in shop_df.iterrows():
        ma_sp = str(get_col(row, ['product_code', 'Mã SP'])).strip()
        if not ma_sp or ma_sp.lower() in ['nan', 'none', '']:
            continue
        note = str(get_col(row, ['note', 'Ghi chú'])).strip().lower()
        if any(kw in note for kw in SHOP_NOTE_KEYWORDS['ORDERED']):
            item_note_categories[ma_sp].add('ORDERED')
        elif any(kw in note for kw in SHOP_NOTE_KEYWORDS['EXTRA']):
            item_note_categories[ma_sp].add('EXTRA')
        elif any(kw in note for kw in SHOP_NOTE_KEYWORDS['REDUCED']):
            item_note_categories[ma_sp].add('REDUCED')
    
    conflict_errors = [f"Lỗi {sp}" for sp, cats in item_note_categories.items() if len(cats) > 1]
    
    item_status = {}
    for sp, cats in item_note_categories.items():
        if len(cats) == 1:
            item_status[sp] = next(iter(cats))
    
    for sp in (shop_tt_unique | shop_dk_unique):
        if sp not in item_status and sp not in item_note_categories:
            if sp in shop_tt_unique:
                item_status[sp] = 'PRODUCTION'
    
    ordered = sum(1 for v in item_status.values() if v == 'ORDERED')
    extra = sum(1 for v in item_status.values() if v == 'EXTRA')
    reduced = sum(1 for v in item_status.values() if v == 'REDUCED')
    production = sum(1 for v in item_status.values() if v == 'PRODUCTION')
    shop_dk_count = len(shop_dk_unique)
    shop_done = production + ordered + extra + reduced
    
    # --- VT ---
    vt_nhap_df = df[df[cat_col] == 'VT_NHAP'] if cat_col in df.columns else pd.DataFrame()
    vt_xuat_df = df[df[cat_col] == 'VT_XUAT'] if cat_col in df.columns else pd.DataFrame()
    vt_dk_items = vt_nhap_df[item_name_col].nunique() if not vt_nhap_df.empty and item_name_col in vt_nhap_df.columns else 0
    vt_tt_items = vt_xuat_df[item_name_col].nunique() if not vt_xuat_df.empty and item_name_col in vt_xuat_df.columns else 0
    vt_dk_qty = vt_nhap_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not vt_nhap_df.empty else 0
    vt_tt_qty = vt_xuat_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not vt_xuat_df.empty else 0
    
    # --- CNC SP counts ---
    cnc_sp_dk = df[df[cat_col] == 'NESTING'][sp_col].replace(['', 'nan', 'None'], pd.NA).dropna().nunique() if cat_col in df.columns else 0
    cnc_sp_tt = df[df[cat_col] == 'CAT'][sp_col].replace(['', 'nan', 'None'], pd.NA).dropna().nunique() if cat_col in df.columns else 0
    
    return {
        "index": index,
        "contract_id": contract_id,
        "total_items": len(df),
        "categories": {
            "CAD": {
                "dk": shop_dk_count, "tt": production, "ordered": ordered,
                "extra": extra, "reduced": reduced, "done": shop_done,
                "percent": pct(shop_done, shop_dk_count), "errors": conflict_errors
            },
            "CNC": {
                "dk": float(cnc_dk), "tt": float(cnc_tt), "percent": pct(cnc_tt, cnc_dk),
                "sp_dk": cnc_sp_dk, "sp_tt": cnc_sp_tt, "percent_sp": pct(cnc_sp_tt, cnc_sp_dk)
            },
            "VAN": {
                "dk": float(van_dk), "tt": float(van_tt), "percent": pct(van_tt, van_dk)
            },
            "VT": {
                "items_dk": vt_dk_items, "items_tt": vt_tt_items,
                "qty_dk": float(vt_dk_qty), "qty_tt": float(vt_tt_qty),
                "percent_items": pct(vt_tt_items, vt_dk_items),
                "percent_qty": pct(vt_tt_qty, vt_dk_qty)
            }
        },
        "volumes": {
            "production": production, "ordered": ordered,
            "extra": extra, "reduced_extra": reduced
        }
    }


@router.post("/refresh")
def refresh_project_data(root: Optional[str] = Query(None, description="Root folder path")):
    """
    Triggers a full Scan & Extraction of product logs.
    Overwrites the cache files (Parquet/CSV).
    Returns success status.
    """
    try:
        data_root = root or DEFAULT_ROOT
        
        # 1. Re-run extraction
        # Note: This might take time. Ideally, use background task.
        # But for now, we do synchronous wait (user expects it).
        df = extract_product_logs(data_root)
        
        # 2. Save new cache to PROJECT_ROOT (where get_overview looks)
        save_product_logs(df, PROJECT_ROOT)
        
        return {
            "status": "success", 
            "message": f"Successfully refreshed data. Found {len(df)} items.",
            "total_items": len(df)
        }
    except Exception as e:
        import traceback
        traceback.print_exc()
        return {"status": "error", "message": f"Failed to refresh: {str(e)}"}


"""
Diagnostic: replicate exactly what projects.py does and print detailed breakdown.
"""
import sys, os
import pandas as pd

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, PROJECT_ROOT)

from src.extract_product_table import extract_product_logs

DEFAULT_ROOT = r"E:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03"

# --- Load data (same as projects.py) ---
parquet_path = os.path.join(PROJECT_ROOT, 'product_log.parquet')
csv_path = os.path.join(PROJECT_ROOT, 'product_log_v2.csv')

df = None
if os.path.exists(parquet_path):
    df = pd.read_parquet(parquet_path, engine='pyarrow').fillna('')
    print(f"Loaded Parquet: {len(df)} rows")
elif os.path.exists(csv_path):
    df = pd.read_csv(csv_path).fillna('')
    print(f"Loaded CSV: {len(df)} rows")
else:
    df = extract_product_logs(DEFAULT_ROOT)
    print(f"Live extraction: {len(df)} rows")

print(f"\nColumns: {list(df.columns)}")

# Determine column names
cat_col = 'category' if 'category' in df.columns else 'Loại'
qty_col = 'quantity' if 'quantity' in df.columns else 'Số lượng'
item_col = 'item_name' if 'item_name' in df.columns else 'Tên hàng'

print(f"Category col: {cat_col}")
print(f"Quantity col: {qty_col}")

# Show category distribution
print(f"\n=== CATEGORY DISTRIBUTION ===")
print(df[cat_col].value_counts().to_string())

# --- SHOP / CAD ---
def get_col(row, keys):
    for k in keys:
        if k in row: return row[k]
    return ""

shop_types = ['SHOP_TC', 'SHOP_DK']
shop_df = df[df[cat_col].isin(shop_types)]

shop_tt_unique = set()
shop_dk_unique = set()
for _, row in shop_df.iterrows():
    ma_sp = str(get_col(row, ['product_code', 'Mã SP'])).strip()
    if not ma_sp or ma_sp.lower() in ['nan', 'none', '']:
        continue
    loai = str(get_col(row, ['category', 'Loại']))
    if loai == 'SHOP_TC':
        shop_tt_unique.add(ma_sp)
    elif loai == 'SHOP_DK':
        shop_dk_unique.add(ma_sp)

print(f"\n=== SHOP ANALYSIS ===")
print(f"SHOP_TT unique items: {len(shop_tt_unique)}")
print(f"SHOP_DK unique items: {len(shop_dk_unique)}")
print(f"Overlap (both TT & DK): {len(shop_tt_unique & shop_dk_unique)}")
print(f"Only in TT (not DK): {len(shop_tt_unique - shop_dk_unique)}")
print(f"Only in DK (not TT): {len(shop_dk_unique - shop_tt_unique)}")

# Note classification
item_status = {}
for _, row in shop_df.iterrows():
    ma_sp = str(get_col(row, ['product_code', 'Mã SP'])).strip()
    if not ma_sp or ma_sp.lower() in ['nan', 'none', '']:
        continue
    note = str(get_col(row, ['note', 'Ghi chú'])).strip().lower()
    if 'đặt hàng' in note:
        item_status[ma_sp] = 'ORDERED'
    elif 'phát sinh' in note and ma_sp not in item_status:
        item_status[ma_sp] = 'EXTRA'
    elif any(kw in note for kw in ['bỏ', 'cđt', 'không làm']):
        if item_status.get(ma_sp) not in ('ORDERED', 'EXTRA'):
            item_status[ma_sp] = 'REDUCED'

# Production = in SHOP_TT and no note
all_shop_items = shop_tt_unique | shop_dk_unique
for sp in all_shop_items:
    if sp not in item_status:
        if sp in shop_tt_unique:
            item_status[sp] = 'PRODUCTION'

ordered = sum(1 for v in item_status.values() if v == 'ORDERED')
extra = sum(1 for v in item_status.values() if v == 'EXTRA')
reduced = sum(1 for v in item_status.values() if v == 'REDUCED')
production = sum(1 for v in item_status.values() if v == 'PRODUCTION')
pending = len(all_shop_items) - len(item_status)

print(f"\n--- Item Classification ---")
print(f"  Production: {production}")
print(f"  Ordered:    {ordered}")
print(f"  Extra:      {extra}")
print(f"  Reduced:    {reduced}")
print(f"  Pending:    {pending} (in DK only, no note, not in TT)")
print(f"  Total classified: {len(item_status)}")

shop_dk_count = len(shop_dk_unique) if shop_dk_unique else len(all_shop_items)
shop_done = production + ordered + extra + reduced
def pct(tt, dk):
    return round((tt / dk * 100), 1) if dk > 0 else 0.0
cad_pct = pct(shop_done, shop_dk_count)

print(f"\n--- CAD Summary (sent to frontend) ---")
print(f"  dk (SHOPT unique):  {shop_dk_count}")
print(f"  tt (production):    {production}")
print(f"  ordered:            {ordered}")
print(f"  extra:              {extra}")
print(f"  reduced:            {reduced}")
print(f"  done (total):       {shop_done}")
print(f"  percent:            {cad_pct}%")

# --- CNC ---
nesting_df = df[df[cat_col] == 'NESTING']
cat_cut_df = df[df[cat_col] == 'CAT']
cnc_dk = nesting_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not nesting_df.empty else 0
cnc_tt = cat_cut_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not cat_cut_df.empty else 0

print(f"\n=== CNC ===")
print(f"  DK (NESTING qty sum): {cnc_dk}")
print(f"  TT (CAT qty sum):     {cnc_tt}")
print(f"  Percent:               {pct(cnc_tt, cnc_dk)}%")

# --- VÁN ---
van_nhap_df = df[df[cat_col] == 'VAN_NHAP']
van_xuat_df = df[df[cat_col] == 'VAN_XUAT']
van_dk = van_xuat_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not van_xuat_df.empty else 0
van_tt = van_nhap_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not van_nhap_df.empty else 0

print(f"\n=== VÁN ===")
print(f"  DK (VAN_XUAT qty sum): {van_dk}")
print(f"  TT (VAN_NHAP qty sum): {van_tt}")
print(f"  Percent:                {pct(van_tt, van_dk)}%")
print(f"  Note: process.md says filter by unit='tấm'. Currently NO unit filter applied!")

# Check if unit filter matters
if not van_xuat_df.empty:
    unit_col = 'unit' if 'unit' in van_xuat_df.columns else ('don_vi' if 'don_vi' in van_xuat_df.columns else 'Đơn vị')
    if unit_col in van_xuat_df.columns:
        print(f"  VAN_XUAT units: {van_xuat_df[unit_col].value_counts().to_string()}")
if not van_nhap_df.empty:
    unit_col = 'unit' if 'unit' in van_nhap_df.columns else ('don_vi' if 'don_vi' in van_nhap_df.columns else 'Đơn vị')
    if unit_col in van_nhap_df.columns:
        print(f"  VAN_NHAP units: {van_nhap_df[unit_col].value_counts().to_string()}")

# --- VT ---
vt_nhap_df = df[df[cat_col] == 'VT_NHAP']
vt_xuat_df = df[df[cat_col] == 'VT_XUAT']
vt_dk_items = vt_nhap_df[item_col].nunique() if not vt_nhap_df.empty and item_col in vt_nhap_df.columns else 0
vt_tt_items = vt_xuat_df[item_col].nunique() if not vt_xuat_df.empty and item_col in vt_xuat_df.columns else 0
vt_dk_qty = vt_nhap_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not vt_nhap_df.empty else 0
vt_tt_qty = vt_xuat_df[qty_col].apply(pd.to_numeric, errors='coerce').fillna(0).sum() if not vt_xuat_df.empty else 0

print(f"\n=== VẬT TƯ ===")
print(f"  DK items (VT_NHAP unique): {vt_dk_items}")
print(f"  TT items (VT_XUAT unique): {vt_tt_items}")
print(f"  DK qty (VT_NHAP sum):      {vt_dk_qty}")
print(f"  TT qty (VT_XUAT sum):      {vt_tt_qty}")
print(f"  Percent items:              {pct(vt_tt_items, vt_dk_items)}%")
print(f"  Percent qty:                {pct(vt_tt_qty, vt_dk_qty)}%")

# Show some sample notes
print(f"\n=== SAMPLE NOTES (first 20 non-empty) ===")
note_col = 'note' if 'note' in shop_df.columns else 'Ghi chú'
if note_col in shop_df.columns:
    non_empty = shop_df[shop_df[note_col].astype(str).str.strip().ne('') & shop_df[note_col].astype(str).str.lower().ne('nan')]
    for _, row in non_empty.head(20).iterrows():
        print(f"  {get_col(row, ['product_code', 'Mã SP']):20s} | {get_col(row, ['note', 'Ghi chú'])}")

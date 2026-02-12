
path = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\verify_process_standalone.py"
with open(path, 'r', encoding='utf-8') as f:
    content = f.read()

# Replace Table Print
old_print = 'print(f"{\'CNC (SX)\':<15} | {cnc_tc:<15,.2f} | {cnc_tt:<15,.2f} | {\'-\':<10} | {\'-\':<10} | {\'-\':<10} | {calc_pct(cnc_tt, cnc_tc):<10} | {self.notes.get(\'CNC\',\'\')}")'
new_print = 'print(f"{\'CNC (SX)\':<15} | {cnc_dk:<15,.2f} | {cnc_tt:<15,.2f} | {\'-\':<10} | {\'-\':<10} | {\'-\':<10} | {calc_pct(cnc_tt, cnc_dk):<10} | {self.notes.get(\'CNC\',\'\')}")'
content = content.replace(old_print, new_print)

# Replace Categories List
old_cat = 'categories = ["SHOP_TC", "SHOP_DK", "VAN_NHAP", "VAN_XUAT", "VT_NHAP", "VT_XUAT", "NESTING", "CAT", "OTHER"]'
new_cat = 'categories = ["SHOP_TT", "SHOP_DK", "VAN_NHAP", "VAN_XUAT", "VT_NHAP", "VT_XUAT", "NESTING", "CAT", "OTHER"]'
content = content.replace(old_cat, new_cat)

# Replace Summary Loop
old_loop = 'for cat in ["SHOP_TC", "SHOP_DK", "VAN_NHAP", "VAN_XUAT", "VT_NHAP", "VT_XUAT", "CAT", "NESTING"]:'
new_loop = 'for cat in ["SHOP_TT", "SHOP_DK", "VAN_NHAP", "VAN_XUAT", "VT_NHAP", "VT_XUAT", "CAT", "NESTING"]:'
content = content.replace(old_loop, new_loop)

with open(path, 'w', encoding='utf-8') as f:
    f.write(content)
print("Replacements applied.")

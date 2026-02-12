
path = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\verify_process_standalone.py"
with open(path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

with open(path, 'w', encoding='utf-8') as f:
    for line in lines:
        # Fix Table Print
        if 'CNC (SX)' in line and 'cnc_tc' in line:
            line = line.replace('cnc_tc', 'cnc_dk')
        
        # Fix Label assignment
        if 'label = "SHOP_TC"' in line:
             line = line.replace('"SHOP_TC"', '"SHOP_TT"')
        
        # Fix Categories List
        if 'categories =' in line and 'SHOP_TC' in line:
            line = line.replace('SHOP_TC', 'SHOP_TT')

        # Fix Summary Loop
        if 'for cat in' in line and 'SHOP_TC' in line:
            line = line.replace('SHOP_TC', 'SHOP_TT')

        f.write(line)
print("Robust replacements applied.")


import os
import sys

# Set stdout to UTF-8
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

ROOT = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\3. 251230_R02_BD_ECO_92_NAM Ô S01 S03"

print(f"Scanning {ROOT}...")
count = 0
for root, dirs, files in os.walk(ROOT):
    for f in files:
        if f.endswith('.xlsx'):
            print(f"File: {f} (in {os.path.basename(root)})")
            count += 1
            if count >= 20: break
    if count >= 20: break
if count == 0:
    print("No Excel files found.")

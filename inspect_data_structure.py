
import os

ROOT = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\Data"

print(f"Scanning {ROOT}...")
try:
    if not os.path.exists(ROOT):
        print("ROOT path does not exist!")
    else:
        for root, dirs, files in os.walk(ROOT):
            print(f"Root: {root}")
            print(f"Dirs: {dirs}")
            for f in files:
                if f.endswith('.xlsx'):
                    print(f"File: {f}")
except Exception as e:
    print(f"Error: {e}")

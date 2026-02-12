
import os
import glob

class FileScanner:
    """
    Scans the directory structure for relevant Excel files.
    """
    def __init__(self, root_dir):
        self.root_dir = root_dir

    def scan_all(self):
        pattern = os.path.join(self.root_dir, "**", "*.xlsx")
        files = glob.glob(pattern, recursive=True)
        # Exclude temporary files
        files = [f for f in files if "~$" not in f]
        return files

    def scan_shop(self):
        pattern = os.path.join(self.root_dir, "**", "*SHOP*", "*.xlsx")
        return [f for f in glob.glob(pattern, recursive=True) if "~$" not in f]

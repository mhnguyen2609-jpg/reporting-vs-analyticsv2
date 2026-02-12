
import os
import sys

# Set stdout to UTF-8
if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except AttributeError:
        pass

FILE = r"e:\Dropbox\Apps\remotely-save\LIFE\Report\Skills\process.md"

with open(FILE, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Indices are 0-based. Line 34 is index 33. Line 64 is index 63.
start_idx = 33
end_idx = 63

# Verify content matches expectation partly
print(f"Line 34: {lines[start_idx]}")
print(f"Line 64: {lines[end_idx]}")

# Restored content
restored_block = [
    "*File CNC thô thường gộp Mã và Tên. Hệ thống sử dụng logic chuyên biệt để tách:*\n",
    "\n",
    "1.  **Tools:** `process_cat_file.py` & `process_nesting_file.py`.\n"
]

# New content to append
new_section = [
    "\n",
    "---\n",
    "\n",
    "## 5. Product Log Logic (Nhật ký Sản phẩm)\n",
    "\n",
    "### A. Data Extraction Strategy (`extract_product_table.py`)\n",
    "-   **Source**: Scans all Excel files in the project folder recursively.\n",
    "-   **Raw Columns**: `Mã HĐ` (Folder Name), `Mã SP`, `Tên SP`, `Tên hàng`, `Mã hiệu`, `Kích thước`, `Số lượng`, `Thời gian`, `Ghi chú`, `Loại` (Source Type).\n",
    "-   **\"Lần xx\" Extraction Logic**:\n",
    "    -   Extracts Batch info (Lần/Đợt) from filename.\n",
    "    -   **Regex**: \n",
    "        1. Prefix: `^(\\d+)\\.\\s` (e.g., `1. Filename` -> `L1`).\n",
    "        2. Suffix: `(?:L(?:[A-ZÀ-Ỹ]+)?|DOT|ĐỢT)\\s*(\\d+)` (e.g., `...SX LẦN 1.xlsx` -> `L1`, `...SX L1` -> `L1`).\n",
    "    -   Appends to Time column: `yyyy-mm-dd - Lxx`.\n",
    "\n",
    "### B. Display Logic (Frontend Grouping)\n",
    "To transform the detailed log into an Inventory Summary, the frontend (`App.jsx`) applies the following transformations:\n",
    "\n",
    "1.  **Grouping (Gộp nhóm):**\n",
    "    -   Rows are grouped by unique combination of: `Contract ID` + `Mã SP` + `Tên SP` + `Mã hiệu` + `Kích thước` + `Đơn vị`.\n",
    "\n",
    "2.  **Column Splitting (Tách cột):**\n",
    "    -   **Classification**:\n",
    "        -   **Import (Nhập)**: Category contains `NHAP`, `SHOP`, `NESTING`.\n",
    "        -   **Export (Xuất)**: Category contains `XUAT`, `CAT`.\n",
    "    -   **Quantity**: Summed separately into `Nhập` and `Xuất` sub-columns.\n",
    "    -   **Time**: Collected unique values into `Nhập` and `Xuất` sub-columns.\n",
    "\n",
    "3.  **UI Formatting**:\n",
    "    -   **Multi-line Display**: Time and Note values are joined by newlines (`\\n`) to show as a vertical list.\n",
    "    -   **Column Width**: Time columns set to 120px to prevent unwanted wrapping of single entries.\n"
]

# Splicing
new_lines = lines[:start_idx] + restored_block + lines[end_idx+1:] + new_section

with open(FILE, 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("Fixed process.md")

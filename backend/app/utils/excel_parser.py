
import pandas as pd
import warnings

warnings.filterwarnings("ignore")

class ExcelParser:
    """
    Handles reading and normalizing Excel files with fuzzy header detection.
    """
    def parse_file(self, file_path):
        try:
            # Read first 20 rows to find header
            df_temp = pd.read_excel(file_path, nrows=20, header=None)
            header_idx = -1
            
            for idx, row in df_temp.iterrows():
                row_str = " ".join([str(x).lower() for x in row.values])
                if 'stt' in row_str and ('tên' in row_str or 'mã' in row_str):
                    header_idx = idx
                    break
            
            if header_idx == -1: return None # No valid header found

            # Read with correct header
            df = pd.read_excel(file_path, header=header_idx)
            df = self.normalize_header(df)
            
            # Find relevant column: Item Code
            item_col = self.find_column(df, ['mã sp', 'mã sản phẩm', 'code'])
            if not item_col:
                 # Try exclusion logic (Mã but not Mã hiệu)
                 item_col = next((c for c in df.columns if 'mã' in c and 'hiệu' not in c), None)

            if not item_col: return None
            
            # Extract valid codes
            codes = set()
            for val in df[item_col].dropna().unique():
                s = str(val).strip()
                if s and s.lower() != 'nan' and len(s) > 1:
                    codes.add(s)
            
            return codes
        except Exception as e:
            return None

    def normalize_header(self, df):
        df.columns = [str(c).lower().strip() for c in df.columns]
        return df

    def find_column(self, df, keywords):
        for kw in keywords:
            for col in df.columns:
                if kw in col:
                    return col
        return None

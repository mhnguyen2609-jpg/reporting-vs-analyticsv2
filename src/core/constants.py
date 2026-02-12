import os

DEFAULT_ROOT_PATH = r'e:\Dropbox\Apps\remotely-save\LIFE\Report\Data'

NamingKeywords = {
    'SHOP_DK': ['SHOPT'],
    'SHOP_TC': ['SHOP'],
    'VAN_NHAP': ['DMVTN-VAN'],
    'VT_NHAP': ['DMVTN'],
    'VAN_XUAT': ['DMVT-VAN', 'DMVN-VAN'],
    'VT_XUAT': ['DMVT'],
    'NESTING': ['NESTING'],
    'CAT': ['CAT']
}

EXCEL_EXTENSIONS = ['.xlsx', '.xls', '.xlsm']

# Keywords for classifying Shop items based on Note content (lowercase)
SHOP_NOTE_KEYWORDS = {
    'ORDERED': ['đặt hàng'],
    'EXTRA': ['phát sinh'],
    'REDUCED': ['bỏ', 'cđt', 'không làm', 'sg']
}

# Process & Business Logic (ETL) / Quy trình & Logic Nghiệp vụ

## 1. Data Extraction Pipeline / Quy trình Trích xuất Dữ liệu
The system uses a "Context-Aware" scanning strategy to identify and categorize Excel files from unstructured folders.
*Hệ thống sử dụng chiến lược quét "Nhận thức Ngữ cảnh" để nhận diện và phân loại file Excel từ các thư mục không có cấu trúc.*

### Identification Logic (`file_scanner.py`) / Logic Nhận diện
Files are identified based on filename keywords and their parent folder context.
*File được nhận diện dựa trên từ khóa trong tên file và ngữ cảnh thư mục cha.*

**Folder-Based Identification / Nhận diện theo Thư mục:**
1.  **`SHOP` & `SHOPT` Files**: Located in `VT\CNC\SHOP`.
    -   **`SHOP_TT` (Actual)**: Filename contains `SHOP` (excluding `SHOPT`).
    -   **`SHOP_DK` (Planned)**: Filename contains `SHOPT`.
2.  **`VAN_NHAP`, `VT_NHAP` & `VT_XUAT`**: Located in `VT\DMVT`.
    -   **VAN_NHAP (Ván Nhập):** Filename contains `DMVT-VAN`.
    -   **VT_NHAP (Vật tư Nhập):** Filename contains `DMVTN`.
    -   **VT_XUAT (Vật tư Xuất):** Filename contains `DMVT`.
3.  **`NESTING`**: Located in `VT\CNC\NESTING`.
4.  **`CAT` & `VAN_TT`**: Located in `VT\CNC\CAT`.
    -   **VAN_TT (Ván Xuất/Thực tế):** Calculated from Sum Sheet of **ALL** files in this folder.
    *(Tính toán từ Sheet Sum của TẤT CẢ file trong thư mục này.)*


### Excel Normalization (`excel_parser.py`) / Chuẩn hóa Excel
Because user input is unpredictable, the parser uses **Fuzzy Header Detection**:
*Do đầu vào người dùng không dự đoán được, bộ phân tích sử dụng **Nhận diện Header Mờ**:*
-   Scans first 20 rows to find a valid header row.
-   **Column Mapping:** `quantity`, `don_vi`, `ma_sp`, `ten_hang`.
-   **Date Extraction:** From Cell **C8** (normalized to `dd/mm/yyyy`).

### CNC Data Pre-processing (Label Splitting) / Xử lý Sơ bộ Dữ liệu CNC
Raw CNC files (CAT/NESTING) often combine Item Code and Name in a single `Label` column. The system uses a specialized logic to split them:
*File CNC thô thường gộp Mã và Tên. Hệ thống sử dụng logic chuyên biệt để tách:*

1.  **Tools:** `process_cat_file.py` & `process_nesting_file.py`.
2.  **Logic:**
    -   **Step 1 (Shop Lookup):** Scan all SHOP files to build a dictionary of valid `Mã SP`.
    -   **Step 2 (Matching):** Check if `Label` starts with any known Shop Code.
        -   *Match:* Split `Label` -> `Mã SP` + `Tên SP`.
    -   **Step 3 (Fallback):** If no Shop match, try splitting by underscore `_`.
        -   *Example:* `T1S1-SP01_Hậu` -> `T1S1-SP01` (Code) | `Hậu` (Name).
3.  **Output:** Generates `*_PROCESSED.xlsx` with standardized columns: `Mã SP`, `Tên SP`, `Quy cách`, `Số lượng`.
    *(Tạo file `_PROCESSED` với các cột chuẩn hóa.)*

---

## 2. Smart Caching System (`cache_manager.py`) / Hệ thống Cache Thông minh
To optimize performance and avoid re-reading thousands of Excel files, the system uses a **Hybrid Parquet Cache**.
*Để tối ưu hiệu năng và tránh đọc lại hàng ngàn file Excel, hệ thống sử dụng **Cache Parquet Lai**.*

### Architecture / Kiến trúc
1.  **Parquet Storage (Fast I/O) / Lưu trữ Parquet (I/O Nhanh):**
    -   `overview_{YEAR}.parquet`: Aggregated data for the main table.
        *(Dữ liệu tổng hợp cho bảng chính.)*
    -   `matrix_{YEAR}.parquet`: Detailed product status matrix.
        *(Ma trận trạng thái chi tiết của sản phẩm.)*
    -   `timeline_{YEAR}.parquet`: Timeline milestones.
        *(Dữ liệu các mốc thời gian.)*

2.  **Cloud Sync (Persistence) / Đồng bộ Đám mây (Lưu trữ Bền vững):**
    -   Parquet files are uploaded to Google Drive (Year Folder).
        *(Các file Parquet được tải lên thư mục Năm trên Google Drive.)*
    -   **Timestamps (`timestamps_{YEAR}.json`)**: Tracks modification time of every contract folder to allow **Incremental Updates**.
        *(Theo dõi thời gian sửa đổi của từng thư mục hợp đồng để cho phép **Cập nhật Tăng cường**.)*

3.  **Legacy Backup / Sao lưu Cũ:**
    -   Overview data is also synced to a Google Sheet (`CACHE_DB_{YEAR}`) for easy manual viewing.
        *(Dữ liệu tổng quan cũng được đồng bộ lên Google Sheet để xem thủ công dễ dàng.)*

### Sync Workflow / Quy trình Đồng bộ
-   **Check / Kiểm tra:** Compare local/drive timestamps with cached timestamps.
    *(So sánh dấu thời gian trên ổ cứng/Drive với trong cache.)*
-   **Incremental Reload / Tải lại Tăng cường:** Only re-process contracts that have changed.
    *(Chỉ xử lý lại các hợp đồng có thay đổi.)*
-   **Instant Load / Tải Tức thì:** If no changes, load Parquet directly into RAM (< 1s).
    *(Nếu không có thay đổi, tải trực tiếp Parquet vào RAM dưới 1 giây.)*

---

## 3. Data Transformation & Analytics (`calculator.py`) / Chuyển đổi & Phân tích Dữ liệu

### A. Aggregation Rules (Overview Table) / Quy tắc Tổng hợp (Bảng Tổng quan)
The Overview Table displays aggregated metrics per contract, with columns organized as follows:
*Bảng Tổng quan hiển thị chỉ số tổng hợp theo từng hợp đồng, với các cột như sau:*

**Column Structure / Cấu trúc Cột:**
| Column Group | Sub-columns | Description |
| :--- | :--- | :--- |
| **MÃ HỢP ĐỒNG** | - | Contract ID and Customer Name |
| **DANH MỤC** | CAD, CNC, VÁN, VẬT TƯ, VẬT TƯ ƯU TIÊN | Category type |
| **CHI TIẾT** | Nhóm hàng, Số lượng | Detail level |
| **KHỐI LƯỢNG** | Sản xuất, Đặt hàng, Phát sinh, Phát sinh giảm | Quantity breakdown |
| **HOÀN THÀNH** | - | Completed quantity |
| **%** | - | Completion percentage |

**Quantity (KHỐI LƯỢNG) Sub-columns / Các cột con Khối lượng:**
*(Note: All metrics below are calculated as **Count of Unique Items** / Tất cả chỉ số dưới đây tính theo **Đếm Mã SP Duy nhất**)*

-   **Đặt hàng (Ordered):** Items ordered from suppliers.
    *(Các mục đặt hàng từ nhà cung cấp.)*
    -   **Logic:** Items in `SHOP` files where `Ghi chú` column contains "Đặt hàng".
-   **Phát sinh (Extra):** Additional items added after initial plan.
    *(Các mục phát sinh thêm sau kế hoạch ban đầu.)*
    -   **Logic:** Items in `SHOP` files where `Ghi chú` column contains "Phát sinh".
-   **Phát sinh giảm (Reduced Extra):** Items removed or reduced from the plan.
    *(Các mục giảm bớt khỏi kế hoạch.)*
    -   **Logic:** Items in `SHOP` files where `Ghi chú` column contains "Bỏ", "CĐT", or "CĐT cấp".
-   **Sản xuất (Production):** Items produced in-house.
    *(Các mục sản xuất nội bộ.)*
    -   **Logic:** Remaining items in `SHOP` files (excludes Ordered/Extra/Reduced).

**Calculation Logic / Logic Tính toán:**
| Category | TC (Planned) | TT (Actual) | Source |
| :--- | :--- | :--- | :--- |
| **CAD (Shop)** | `SHOP_DK` | `SHOP_TT` | **SHOP_DK**: Count Unique Items in `SHOPT` files. <br> **SHOP_TT**: Count Unique Production Items (Global Priority). |

**Duplicate Handling Logic / Logic Xử lý Trùng lặp:**
-   **Scope:** Across **ALL** identified SHOP/SHOPT files.
-   **Priority Rule:** If *any* instance has a Note (Ordered/Extra/Reduced), the item is classified by that Note.
-   **Production Rule:** An item is "Production" ONLY if *all* its instances have **NO Note**.

### 3. Output Table (Bảng Tổng Hợp)

| CATEGORY | DK (Dự Kiến) | TT (Thực Tế) | Ordered | Extra | Reduced | % COMPLETE | Ghi chú (Notes) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **CAD (Shop)** | Unique SHOPT | Unique Prod. | Count | Count | Count | Formula | |
| **CNC (SX)** | Sum Qty (NESTING) | Sum Qty (CAT) | - | - | - | TT / TC | |
| **VÁN (tấm)** | Sum Qty (NHAP)* | Sum Qty (CAT Sum)* | - | - | - | TT / TC | Ignored files count |
| **VẬT TƯ (Items)** | Count Unique (NHAP) | Count Unique (XUAT)| - | - | - | TT / TC | |
| **VẬT TƯ (Qty)** | Sum Qty (NHAP) | Sum Qty (XUAT) | - | - | - | TT / TC | |

*   *Note for VÁN:*
    -   **DK (Dự Kiến)**: Sum of `VAN_NHAP` (File `DMVT-VAN` in `DMVT` folder).
    -   **TT (Thực Tế)**: Sum of `Sum Sheet` from **ALL** files in `CAT` folder.
    -   Only sum Quantity where Unit (ĐVT) contains "tấm".
Matrix Logic (Product Details) / Logic Ma trận
Builds a comprehensive status grid for every product (`Mã SP`).
*Xây dựng bảng trạng thái chi tiết cho từng sản phẩm (`Mã SP`).*

1.  **Master Key:** Union of all `Mã SP` from SHOP, CNC, and VT files.
    *(Hợp nhất tất cả `Mã SP` từ các file Shop, CNC và Vật tư.)*
2.  **Columns & Priority / Các Cột & Ưu tiên:**
    -   **CAD/CNC:** Pairs of TC/TT columns. *(Các cặp cột TC/TT.)*
    -   **ĐẶT HÀNG:** Items marked "đặt hàng" in Note (Highest Priority).
        *(Các mục có ghi chú "đặt hàng" - Ưu tiên cao nhất.)*
    -   **VẬT TƯ ƯU TIÊN:** Items in priority list (sắt, inox, da, nỉ, kính, gương, đá, nhôm, alumi, mica) AND not "đặt hàng".
        *(Các mục trong danh sách ưu tiên (sắt, inox...) VÀ không phải đặt hàng.)*
    -   **VẬT TƯ:** Standard items. *(Các mục thông thường.)*
3.  **Delta Calculation / Tính Delta:** `Delta = TC - TT`.
4.  **UI Representation (Frontend):**
    -   The `Matrix` view in `trang tổng quan` will render this data as a detailed grid or list, expanding from the Project Overview.
    *(View Matrix trong trang tổng quan sẽ hiển thị dữ liệu này dạng lưới hoặc danh sách chi tiết, mở rộng từ Tổng quan dự án.)*

### C. Timeline Logic / Logic Trục Thời gian
Visualizes progress over time based on file dates.
*Hiển thị tiến độ theo thời gian dựa trên ngày tháng của file.*

1.  **Sources:** Extracts dates and quantities from all file types.
    *(Trích xuất ngày và số lượng từ mọi loại file.)*
2.  **Cumulative Sum:** Calculates cumulative progress (S-Curve) for Shop, Van, SX, VT.
    *(Tính tổng lũy kế (Đường cong S) cho Shop, Ván, SX, VT.)*
3.  **Milestone Generation:** Creates milestones when statistics change (e.g., "Shop: 10/50").
    *(Tạo các mốc khi số liệu thay đổi.)*
4.  **Manual Milestones:** Users can manually add/edit milestones via the UI (stored in Session State).
    *(Người dùng có thể thêm/sửa mốc thủ công qua giao diện (lưu trong Session State).)*

### D. Material Statistics Logic (`material_aggregator.py`) / Logic Thống kê Vật tư
Aggregates material usage across all products.
*Tổng hợp mức sử dụng vật tư trên toàn bộ sản phẩm.*

1.  **Group By:** `Item Name` (Tên hàng).
2.  **Formulas / Công thức:**
    -   **Used (Số lượng):** Sum of `VT_XUAT` (Actual). *(Tổng Xuất - Thực tế).*
    -   **Plan (Định mức):** Sum of `VT_NHAP`. *(Tổng Nhập - Kế hoạch).*
    -   **Remaining (Tồn):** `Plan - Used` (`VT_NHAP - VT_XUAT`).
3.  **Status / Trạng thái:**
    -   `Tồn > 0`: **Thiếu** (Missing) - *Yellow (Vàng)*
    -   `Tồn < 0`: **Phát sinh** (Extra) - *Red (Đỏ)*
    -   `Tồn == 0`: **Hoàn thành** (Done) - *Green (Xanh)*

---

## 4. Application Runtime Flow (`app.py`) / Luồng chạy Ứng dụng

### Application Runtime Flow (FastAPI + React Client) / Luồng chạy Ứng dụng (Client-Server)

### Initialization / Khởi tạo
-   **Backend:** FastAPI server starts, loads configuration, initializes the `CacheManager`, and warms up the Parquet cache into memory.
    *(Backend: Server FastAPI khởi động, tải cấu hình, khởi tạo CacheManager và nạp cache Parquet vào RAM.)*
-   **Frontend:** React app loads, fetches initial configuration and user session data.
    *(Frontend: React app tải, lấy thông tin cấu hình và session người dùng.)*

### Data Loading Strategy (API Driven) / Chiến lược Tải Dữ liệu
1.  **API Request:** Frontend sends requests (e.g., `GET /api/projects/overview`) to the Backend.
    *(API Request: Frontend gửi request xuống Backend.)*
2.  **Cache/Compute:** Backend checks memory cache.
    -   If data matches valid timestamps, returns cached JSON.
    -   If data is stale, triggers a background re-scan or calculates on-the-fly (depending on strategy).
    *(Cache/Compute: Backend kiểm tra cache, trả về JSON hoặc tính toán lại nếu cần.)*
3.  **Response:** Returns structured JSON data for the UI components.
    *(Response: Trả về dữ liệu JSON có cấu trúc cho UI.)*

### User Interaction / Tương tác Người dùng
-   **Project Overview (Trang Tổng quan `/`):**
    -   Displays the Master Table aggregated by Contract.
    -   Table structure: Mã Hợp đồng | Danh mục | Chi tiết | Khối lượng (Sản xuất, Đặt hàng, Phát sinh, Phát sinh giảm) | Hoàn thành | %
    -   **API:** `GET /api/projects` (Returns list with progress status for CAD, CNC, VAN, VT).
-   **Product Log (Nhật ký Sản phẩm `/products`):**
    -   Displays a searchable, filterable log of all product activities.
    -   Columns: Mã hợp đồng | Mã SP | Tên SP | Tên hàng | Số lượng | Thời gian | Ghi chú
    -   **API:** `GET /api/products/logs` (Supports filtering by date range, contract, or product name).
-   **Timeline:**
    -   Visualizes progress milestones.
    -   **API:** `GET /api/timeline` & `POST /api/timeline` (for creating manual milestones).


---

## 5. Product Log Logic (Nhật ký Sản phẩm)

### A. Data Extraction Strategy (`extract_product_table.py`)
-   **Source**: Scans all Excel files in the project folder recursively.
-   **Raw Columns**: `Mã HĐ` (Folder Name), `Mã SP`, `Tên SP`, `Tên hàng`, `Mã hiệu`, `Kích thước`, `Số lượng`, `Thời gian`, `Ghi chú`, `Loại` (Source Type).
-   **"Lần xx" Extraction Logic**:
    -   Extracts Batch info (Lần/Đợt) from filename.
    -   **Regex**: 
        1. Prefix: `^(\d+)\.\s` (e.g., `1. Filename` -> `L1`).
        2. Suffix: `(?:L(?:[A-ZÀ-Ỹ]+)?|DOT|ĐỢT)\s*(\d+)` (e.g., `...SX LẦN 1.xlsx` -> `L1`, `...SX L1` -> `L1`).
    -   Appends to Time column: `yyyy-mm-dd - Lxx`.

### B. Display Logic (Frontend Grouping)
To transform the detailed log into an Inventory Summary, the frontend (`App.jsx`) applies the following transformations:

1.  **Grouping (Gộp nhóm):**
    -   Rows are grouped by unique combination of: `Contract ID` + `Mã SP` + `Tên SP` + `Mã hiệu` + `Kích thước` + `Đơn vị`.

2.  **Column Splitting (Tách cột):**
    -   **Classification**:
        -   **Import (Nhập)**: Category contains `NHAP`, `SHOP`, `NESTING`.
        -   **Export (Xuất)**: Category contains `XUAT`, `CAT`.
    -   **Quantity**: Summed separately into `Nhập` and `Xuất` sub-columns.
    -   **Time**: Collected unique values into `Nhập` and `Xuất` sub-columns.

3.  **UI Formatting**:
    -   **Multi-line Display**: Time and Note values are joined by newlines (`\n`) to show as a vertical list.
    -   **Column Width**: Time columns set to 120px to prevent unwanted wrapping of single entries.

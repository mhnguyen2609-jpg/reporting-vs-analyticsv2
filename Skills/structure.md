# System Architecture & Directory Structure / Kiến trúc Hệ thống & Cấu trúc Thư mục

## 1. High-Level Architecture / Tổng quan Kiến trúc
The project follows a **Modularized ETL (Extract-Transform-Load)** pattern integrated into a Streamlit application.
*Dự án tuân theo mô hình **ETL (Extract-Transform-Load) module hóa**, được tích hợp vào ứng dụng Streamlit.*

-   **Frontend (UI):** React Single Page Application (SPA) served via Vite.
    *(Dashboard React SPA phục vụ qua Vite.)*
-   **Backend (Core):** FastAPI Server handling Data Aggregation, Caching, and Business Logic.
    *(Server FastAPI xử lý Tổng hợp dữ liệu, Cache và Logic nghiệp vụ.)*
-   **Infrastructure (Utils):** Connectors for Google Drive API and Local File System.
    *(Kết nối API Google Drive và Hệ thống tệp tin nội bộ.)*

## 1.1 Environment Configuration / Cấu hình Môi trường
To run the server, the following setup is required in `.env`:
*(Để chạy server, cần cấu hình `.env` như sau:)*

```ini
# Server Config
PORT=8000
HOST=0.0.0.0
ENV=development

# Google Drive API
GOOGLE_CREDENTIALS_PATH=backend/credentials.json
DRIVE_ROOT_FOLDER_ID=1x2y3z...  # ID of the root folder to scan

# Caching
CACHE_DIR=backend/data/cache
```

## 2. Directory Structure / Cấu trúc Thư mục

```text
project/
├── backend/                    # [Server] FastAPI Application / Ứng dụng Backend
│   ├── app/
│   │   ├── api/                # [Endpoints] API Route Handlers / Xử lý API
│   │   │   ├── endpoints/
│   │   │   │   ├── projects.py # Project-related endpoints / API Dự án
│   │   │   │   └── products.py # Product-related endpoints / API Sản phẩm
│   │   │   └── api.py          # API Router configuration / Cấu hình Router
│   │   ├── core/               # [Business Logic] Domain Logic / Logic Nghiệp vụ
│   │   │   ├── cache_manager.py# Smart Caching System / Hệ thống Cache
│   │   │   ├── calculator.py   # Data Processing / Xử lý Dữ liệu
│   │   │   ├── config.py       # App Configuration / Cấu hình
│   │   │   └── material_aggregator.py
│   │   ├── utils/              # [Helpers] Utility Functions / Tiện ích
│   │   │   ├── drive_adapter.py
│   │   │   ├── excel_parser.py
│   │   │   ├── file_scanner.py
│   │   │   └── extract_product_table.py # Product Log Extractor
│   │   └── main.py             # [Entry Point] FastAPI App Entry / Điểm nhập App
│   ├── requirements.txt
│   └── .env                    # Environment Variables / Biến môi trường
│
├── frontend/                   # [Client] React application / Ứng dụng Client
│   ├── src/
│   │   ├── components/         # [UI] Reusable Components / Component tái sử dụng
│   │   │   ├── common/         # Buttons, Inputs, Tables
│   │   │   └── layout/         # Sidebar, Header, Footer
│   │   ├── pages/              # [Views] Main Pages / Các trang chính
│   │   │   ├── Dashboard.jsx   # Project Overview / Tổng quan
│   │   │   └── ProductLog.jsx  # Detail View / Chi tiết
│   │   ├── services/           # [API] API Client Services / Services gọi API
│   │   │   └── api.js
│   │   └── App.jsx             # Main React Component / Component chính
│   ├── index.html
│   ├── vite.config.js
│   └── package.json
│
├── Skills/                     # [Documentation] Technical Specifications / Tài liệu
│   ├── process.md
│   ├── structure.md
│   └── trang tổng quan.md      # [Design] UI/UX Specifications / Đặc tả Giao diện
└── README.md
```

## 3. Module Responsibilities / Trách nhiệm Module

### A. Core Modules (`src/core`)
-   **`cache_manager.py`**: The "Brain" of data loading.
    *("Bộ não" của việc tải dữ liệu)*
    -   Manages **Shared Cache** (accessible by all users via Google Drive/Sheets).
        *(Quản lý **Shared Cache** (truy cập chung qua Drive/Sheets).)*
    -   Implements **Smart Reloading**: Checks modification timestamps on Drive.
        *(Thực hiện **Tải lại Thông minh**: Kiểm tra thời gian sửa đổi trên Drive.)*
    -   Handles **Dual-Layer Caching**: `st.session_state` (Memory) -> Local JSON (Speed) -> Google Sheets (Persistence).
        *(Xử lý **Cache 2 lớp**: RAM -> Local JSON (Tốc độ) -> Google Sheets (Bền vững).)*

-   **`calculator.py`**: The "Engine" of data processing.
    *("Động cơ" xử lý dữ liệu)*
    -   `calculate_aggregates()`: Computes TC/TT/Percent for dashboards.
        *(Tính toán TC/TT/% cho dashboard. Áp dụng logic Đếm Mã Duy Nhất và Ưu tiên Ghi chú cho file SHOP.)*
    -   `build_matrix_table()`: Joins data from multiple sources to create the Matrix view.
        *(Ghép nối dữ liệu nhiều nguồn để tạo view Ma trận.)*
    -   `get_all_product_details()`: Flattens detailed row data for UI expansion.
        *(Làm phẳng dữ liệu chi tiết để hiển thị mở rộng.)*

-   **`material_aggregator.py`**:
    -   Specialized logic for the "Material Statistics" view.
        *(Logic chuyên biệt cho view "Thống kê Vật tư".)*
    -   Groups materials by name and calculates "Remaining" (Tồn = Plan - Actual).
        *(Nhóm vật tư theo tên và tính Tồn = Kế hoạch - Thực tế.)*

### B. UI Modules (`frontend/src`)
-   **`components/common`**: Reusable UI elements.
    *(Các phần tử giao diện tái sử dụng.)*
    -   `Table.jsx`: Styled data tables.
    -   `Card.jsx`: Dashboard widgets.
    
-   **`pages`**: Main application views.
    *(Các view chính của ứng dụng.)*
    -   `Dashboard.jsx`: Consumes `GET /projects` to render the Master Table.
        *(Gọi API lấy dữ liệu render bảng tổng quan.)*
    -   `ProductLog.jsx`: Consumes `GET /products/logs` to render detailed logs.
        *(Gọi API render nhật ký chi tiết.)*

### C. Backend Modules (`backend/app`)
-   **`main.py`**: FastAPI app entry point, handles CORS and Middleware.
    *(Điểm nhập app FastAPI, xử lý CORS và Middleware.)*
-   **`api/`**: Contains Route definitions.
    *(Chứa định nghĩa Route.)*
    -   Decouples API interface from business logic in `core`.
        *(Tách biệt giao diện API khỏi logic nghiệp vụ trong core.)*

### C. Infrastructure Modules (`src/utils`)
-   **`drive_adapter.py`**: Robust Google Drive Client.
    *(Client Google Drive mạnh mẽ.)*
    -   Handles Authentication (Service Account / OAuth / Secrets).
        *(Xử lý xác thực.)*
    -   Abstracts Drive v3 and Sheets v4 API calls.
        *(Trừu tượng hóa gọi API Drive v3 và Sheets v4.)*
    -   Supports Batch Requests for fetching metadata efficiently.
        *(Hỗ trợ Batch Request lấy metadata hiệu quả.)*

-   **`file_scanner.py` & `excel_parser.py`**:
    -   Implements **Strict Folder & Filename Matching** for identifying file types (e.g., `NHAP/DMVTN-VAN` vs `CAT/Sum_Sheet`).
        *(Thực hiện **Khớp Thư mục & Tên file Chặt chẽ** để nhận diện loại file.)*

-   **`extract_product_table.py`**:
    -   Product Log Extractor. Supports extracting raw data from `CAT` Sum Sheets for detailed logs.
        *(Trích xuất Nhật ký Sản phẩm. Hỗ trợ lấy dữ liệu thô từ Sheet Sum của file CAT.)*

# Frontend Design Specification / Đặc tả Giao diện Frontend

## 1. Overview / Tổng quan
The frontend will be a **Single Page Application (SPA)** built with **React** and **Vite**, using **TailwindCSS** for styling. It interacts with the FastAPI backend to display real-time project status.
*(Frontend là ứng dụng SPA xây dựng bằng React và Vite, dùng TailwindCSS. Tương tác với FastAPI backend để hiển thị trạng thái dự án thời gian thực.)*

## 2. Design System / Hệ thống Thiết kế
-   **Theme:** Dark Mode (Default).
-   **Color Palette:**
    -   `Primary`: Blue (`#135bec`, `#0ea5e9`)
    -   `Background`: Pure Black (`#000000`)
    -   `Surface`: Slate (`#334155`, `#1e293b`)
    -   `Status`: Green (Online/Done), Yellow (Warning/Missing), Red (Error/Extra).
-   **Typography:** Inter (Google Fonts).
-   **Icons:** Material Symbols Outlined.

## 3. Component Structure / Cấu trúc Component

### A. Layout (App Shell)
-   **Sidebar**: Persistent navigation (Left, 256px width).
    -   Links: Tổng quan (`/`), Chi tiết (`/products`), Timeline, Cài đặt.
    -   User Profile: Admin display with avatar.
    -   Actions: "LÀM MỚI DỮ LIỆU" button.
-   **Header**: Context-aware top bar.
    -   Page Title (e.g., "Admin Dashboard Overview").
    -   Global Search Input.
    -   System Status Indicator (Online/Offline with pulse animation).
-   **Tab Navigation**: DỰ ÁN | SẢN PHẨM | System Health.

### B. Pages / Các Trang

#### 1. Project Overview (`/`) - `DashboardOverview.jsx`
| CATEGORY        | DK              | TT              | Ordered    | Extra      | Reduced    | % COMPLETE | Ghi chú (Notes)               |
|-----------------|-----------------|-----------------|------------|------------|------------|------------|-------------------------------|
| CAD (Shop)      | {shop_dk}       | {shop_tt}       | {ordered}  | {extra}    | {reduced}  | {pct}      |                               |
| CNC (SX)        | {cnc_dk}        | {cnc_tt}        | -          | -          | -          | {pct}      | Exclude `_PROCESSED`          |
| VÁN (tấm)       | {van_dk}        | {van_tt}        | -          | -          | -          | {pct}      |                               |
| VẬT TƯ (Items)  | {vt_dk_total}   | {vt_tt_total}   | -          | -          | -          | {pct}      |                               |
| VẬT TƯ (Qty)    | {vt_dk_qty}     | {vt_tt_qty}     | -          | -          | -          | {pct}      |                               |
| | **Đặt hàng** | Items ordered from suppliers (**Unique Count** - Note: "Đặt hàng") |
| | **Phát sinh** | Additional items added (**Unique Count** - Note: "Phát sinh") |
| | **Phát sinh giảm** | Items removed/reduced (**Unique Count** - Note: "Bỏ/CĐT") |
| HOÀN THÀNH | - | Completed quantity |
| % | - | Completion percentage (highlighted blue) |

**Note on Calculation:**
-   Values in "KHỐI LƯỢNG" (CAD Selection) are **Count of Unique Items** (`Mã SP`).
-   **Priority Rule:** If a `Mã SP` appears multiple times, any Note (Ordered/Extra/Reduced) overrides "No Note".
-   **SHOPT Files**: Included in `SHOP_DK` (Total Unique) and breakdown analysis.
-   **% Complete Formula**: `(SHOP_TT + Ordered + Extra + Reduced) / SHOP_DK * 100%`
-   **VÁN (tấm)**:
    -   **TT (Thực tế):** Sum of boards from `Sum Sheet` of **ALL** files in `CAT` folder.
    -   **DK (Dự kiến):** Sum of boards from `VAN_NHAP` files (`DMVT-VAN` in `DMVT` folder).

**Row Structure per Contract:**
1. CAD (colspan 2)
2. CNC (colspan 2)
3. VÁN (colspan 2)
4. VẬT TƯ - Nhóm hàng
5. VẬT TƯ - Số lượng
6. VẬT TƯ ƯU TIÊN - Nhóm hàng
7. VẬT TƯ ƯU TIÊN - Số lượng

---

#### 2. Product Log (`/products`) - `ProductPage.jsx`
*Nhật ký Sản phẩm*

**Header Controls:**
-   Search Input: "Tìm kiếm mã hợp đồng, người thực hiện..."
-   Date Range Picker: From/To date inputs.
-   Filter Button.

**Table Columns:**
| Column | Width | Description |
| :--- | :--- | :--- |
| Mã hợp đồng - Tên khách hàng | 220px | Contract identifier |
| Mã SP | 80px | Product code |
| Tên SP | 100px | Product name |
| Tên hàng | 120px | Item name |
| Mã hiệu | 100px | Mark/Sign |
| Kích thước | 100px | Size |
| Đơn vị | 60px | Unit |
| Số lượng | 2x60px | Split: Nhập / Xuất |
| Thời gian | 2x120px | Split: Nhập / Xuất (Multi-line) |
| Ghi chú | 150px | Notes (Multi-line) |

---

## 4. API Integration / Tích hợp API

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/api/projects` | GET | List all projects with summary stats (KHỐI LƯỢNG breakdown). |
| `/api/products/logs` | GET | Get filtered product activity logs. Query params: `from`, `to`, `search`. |
| `/api/timeline` | GET | Get milestone data for the timeline view. |

## 5. API Response Schemas / Cấu trúc Phản hồi API

### A. Project Overview (`GET /api/projects`)
```json
[
  {
    "contract_id": "TC251230_NAM_Ô_T2_S03",
    "customer_name": "NAM Ô T2 S03",
    "categories": {
      "CAD": { "sl": 4, "done": 4, "percent": 100.0 },
      "CNC": { "sl": 0, "done": 0, "percent": 0.0 },
      "VAN": { "sl": 0, "done": 0, "percent": 0.0 },
      "VT": { "items": 35, "done": 35, "percent": 100.0 },
      "VT_PRIORITY": { "items": 3, "done": 3, "percent": 100.0 }
    },
    "volumes": {
        "production": 4,      // Sản xuất (Unique Items, No Note)
        "ordered": 0,         // Đặt hàng (Unique Items)
        "extra": 0,           // Phát sinh (Unique Items)
        "reduced_extra": 0    // Phát sinh giảm (Unique Items)
    }
  }
]
```

### B. Product Log (`GET /api/products/logs`)
```json
{
  "total": 120,
  "page": 1,
  "page_size": 50,
  "data": [
    {
      "timestamp": "2023-10-27 12:10:05",
      "contract_id": "TC251205_NAM_Ô_TH",
      "product_code": "SP-005",
      "product_name": "Bàn Ăn",
      "item_name": "Chân bàn",
      "quantity": 6,
      "note": "Hoàn thành gia công"
    }
  ]
}
```

## 5. Reference Implementation
See [trang1.md](file:///e:/Dropbox/Apps/remotely-save/LIFE/Report/Skills/trang1.md) for the working React prototype code.
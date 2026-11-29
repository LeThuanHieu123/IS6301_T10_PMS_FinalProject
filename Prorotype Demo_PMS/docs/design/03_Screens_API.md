# 03. Danh mục màn hình và API (P2)

> Nguồn: `spec/menu.yaml` (Menu_Structure: menu, phạm vi theo role, Overview, D1 - D10), docx 5.1. Mỗi màn hình dùng một trong 4 khuôn trang: **L** = danh sách có bộ lọc, **T** = chi tiết theo tab, **B** = board, **D** = dashboard.
> Chuẩn UI/UX cho mọi màn hình (CR-008): `docs/design/06_UI_Standard.md`.
> Wireframe low-fi: 4 khuôn trang dựng thật bằng shadcn/ui ở P3, trang `/demo/layouts` trong vùng Demo tools. Bro xem khung này cùng lúc với demo INC-1.

## 1. Khung chung (P3)

| Màn hình | Khuôn | Ai | Ghi chú |
|---|---|---|---|
| Đăng nhập demo | - | Tất cả | Chọn 1 trong 62 tài khoản, mật khẩu demo chung |
| Khung ứng dụng | - | Tất cả | Thanh trên: người dùng, role, **ngày hệ thống**, chuông. Menu trái theo role |
| Demo tools | - | Khi bật demo mode | Đồng hồ demo (chỉ tiến), đổi người dùng, HRMS giả lập, achievement giả lập (và nút Đồng bộ), scenario, reset-demo, `/demo/layouts` |

## 2. Theo menu

| Menu | Màn hình | Khuôn | Role (phạm vi) | Increment |
|---|---|---|---|---|
| 1.1 | Overview theo actor (đa role: 2 tab) | D | Tất cả | INC-9 |
| 1.2 | D1 - D10 | D | Theo role và phạm vi | INC-9 |
| 2.1 | KRA - KPI Library: danh sách; chi tiết KPI | L, T | CHR (sửa), CAHR (xem KPI Active) | INC-3 |
| 2.2 | Template Library: danh sách; tạo / sửa template (trang riêng); chi tiết (Thông tin / KRA & KPI và trọng số / Rubric / Campus / History) | L, T | CHR (bản gốc); CAHR xem template Published, Revoked với status campus mình (DR-04) | INC-3 |
| 2.2 | Bản campus: chi tiết, Theo / Giữ, Apply, gửi duyệt, Withdraw; tab Chờ duyệt (CHR) | T, L | CAHR (campus mình), CHR (duyệt) | INC-4 |
| 3 | Goal sheet: danh sách (lọc status, kết quả giao: đã giao / chưa có template / trùng template); nút Apply Template Library to Employee; chi tiết (mục tiêu, rubric; comment Mid-Year; gia hạn; trao đổi Year-End) | L, T | CHR, CAHR, L1 (xem), EMP | INC-5, 6, 7 |
| 4 | Calibration Board: pool, bell curve, thẻ theo mức, mức gợi ý, Post Norm, publish; nút **Settings**: guideline distribution (tỷ lệ chuẩn, dung sai), danh mục mức -15% … +15%, số người tối thiểu của pool | B, T | CHR | INC-8 |
| 5 | Team Appraisal Review: danh sách direct report (nhãn "Làm thay cho …"); chi tiết 2 tab Mid-Year / Year-End | L, T | L1, backup | INC-6, 7 |
| 6 | My Appraisal Rating & Review: 2 tab Mid-Year / Year-End | T | EMP | INC-6, 7, 8 |
| 7.1 | Org Structure: cây HQ → campus → department, "Show details" mở org chart, panel thông tin người (mã, họ tên, đơn vị, department, designation, Reports To, backup resource, trạng thái; không có email, tài khoản (cả hai không hiện ở 7.1, 7.2; tài khoản xem ở 8.3, decision 0009 P3, Q1); functional manager chỉ ở 7.2); department, designation từ HRMS, chỉ xem; tab Designation: Corporate HR chỉ bật / tắt PMS eligible (Q-11, PM-40) | T | Tất cả xem tổng quan; org chart theo người theo PM-02 (Q-16) | INC-1 |
| 7.2 | Employee Directory (chỉ xem, nguồn HRMS) | L | CHR và người làm ở HQ (mọi campus); CAHR, L1, EMP làm ở campus (campus mình; L1 thêm direct report); theo PM-02 v9.4 | INC-1 |
| 8.1 | Appraisal Policy: danh sách kèm toggle; chi tiết (field, campus, History) | L, T | CHR (sửa), CAHR (xem) | INC-2 |
| 8.2 | Appraisal Cycle: danh sách; chi tiết (mốc, ngày khóa, tham số policy chỉ đọc) | L, T | CAHR (campus mình), CHR (xem) | INC-2 |
| 8.3 | Access Management: tạo / khóa tài khoản, gán role, campus phụ trách, xem phạm vi dữ liệu của từng role, sơ đồ phân cấp | L, T | CHR | INC-1 |
| 8.4 | Notification: loại thông báo, mẫu, lịch nhắc | L, T | CHR sửa; CAHR, L1, EMP chỉ xem (v21, CR-024) | INC-2 |

## 3. Nhóm API (REST, tiền tố `/api`)

| Nhóm | Ví dụ endpoint | Increment |
|---|---|---|
| auth | `POST /auth/login`, `GET /auth/me` (role, menu, ngày hệ thống; phạm vi dữ liệu do backend áp, không gửi cho frontend) | P3 |
| demo | `GET/POST /demo/clock`, `POST /demo/reset`, `POST /demo/scenarios/{id}`, `POST /demo/hrms/...`, `POST /demo/achievements/...` | P3 (+ từng INC) |
| notifications | `GET /notifications`, `POST /notifications/{id}/read` | P3 |
| org | `GET /org-units`, `GET /departments`, `GET /designations`, `PATCH /designations/{code}/pms-eligible`, `GET /org-chart?org=&dept=`, `GET /employees`, `GET /employees/{code}` (Q-11: không có POST / PATCH department, designation, employee) | INC-1 |
| accounts | `GET/POST/PATCH /accounts`, `POST /accounts/{username}/lock`, `GET /roles/scopes` | INC-1 |
| policies, cycles, notification-settings | CRUD, `POST /policies/{code}/toggle`, `POST /cycles/{id}/activate` | INC-2 |
| library | `/kras`, `/kpis`, `/templates`, `/templates/{code}/publish`, `/revoke`, `/rubrics/...` | INC-3 |
| campus-templates, requests | `/campus-templates/{tpl}/{org}`, `/apply`, `/requests`, `/approve`, `/reject`, `/withdraw` | INC-4 |
| goal-sheets | `/goal-sheets?status=&assign_result=`, `POST /goal-sheets/apply` (Apply Template Library to Employee), `/goal-sheets/{id}`, `/submit`, `/reassign` | INC-5 |
| mid-year | `/goal-sheets/{id}/my/self`, `/my/l1`, `/comments` | INC-6 |
| year-end | `/goal-sheets/{id}/ye/self`, `/ye/l1`, `/ye/thread`, `/extension` | INC-7 |
| normalization | `/pools`, `/pools/{org}/board`, `/normalization-records`, `/pools/{org}/publish`, `GET/PUT /normalization/settings` | INC-8 |
| dashboard | `/dashboard/overview`, `/dashboard/d1` … `/d10`, `/dashboard/{d}/export` | INC-9 |

Mọi API chi tiết và từng dòng của API danh sách trả `allowed_actions`. Mã lỗi: 401 AUTH, 403 PM-xx, 409 BR-xx.y / DR-xx / TR, 422 VALIDATION (04 mục 2).

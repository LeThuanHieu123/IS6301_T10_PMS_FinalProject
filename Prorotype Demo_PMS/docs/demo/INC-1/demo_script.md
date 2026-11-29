# Kịch bản demo INC-1 Organization + Access (5 - 10 phút)

Cho BA lead xem sau increment INC-1. Menu 7.1, 7.2, 8.3 và vùng Demo tools → HRMS giả lập.

## Chuẩn bị (1 phút, trước khi bắt đầu)
- Bật DB, chạy app: `scripts/db-start.ps1` → `scripts/dev.ps1` → mở http://localhost:5173.
- Đăng nhập Corporate HR **Lê Minh Tuấn (EMP-003)** bằng mật khẩu demo chung (`backend/.env`).
- Demo tools → **Reset demo** để có dữ liệu sạch (78 nhân viên, 62 tài khoản, ngày hệ thống 01/01/2026).
- Ảnh tham khảo: `01_org_chart_C02_vi_tri_trong.jpg`, `02_directory_campus_hr_ca_nguoi_da_nghi.jpg`, `03_hrms_gia_lap.jpg`, `04_panel_employee_sau_khi_co_coordinator_moi.jpg`, `05_chan_8_3_tu_bo_chr.jpg` (ảnh 02 chụp trước DR-38: cột Reports To giờ ghi tên người đã nghỉ cho HR).

## 1. 7.1 Org Structure: tổng quan cho mọi người (1 phút)
- Mở **7. Organization → Org Structure**.
- Chỉ ra: cây VietGrowth Group → HQ → 5 campus → department, có số người (HQ 16, C01 19, C02 9…). Không hiện tên người (PM-01).
- Corporate HR thấy nút **Show details** ở mọi department và **Org chart cả đơn vị** ở mọi đơn vị (BR-12.1).
- Bấm **Show details** ở C01 · Campus Academic: org chart vẽ theo Reports To; 2 Coordinator nằm trên cùng, dòng "Báo cáo cho: Trương Hoàng Phát" (DR-01).
- Bấm một giáo viên: panel có mã, họ tên, đơn vị, department, designation, Reports To (L1), backup resource, trạng thái. Không có functional manager (chỉ ở 7.2). Email và tài khoản không hiện ở 7.1, 7.2 (tài khoản xem ở 8.3).
- Tab **Designation**: 24 chức danh, category, PMS eligible. Corporate HR chỉ có công tắc PMS eligible; không có nút tạo / sửa (Q-11, PM-40).

## 2. Kịch bản "EMP-037 nghỉ việc" (TS-33.1, 3 phút)
- Demo tools → **HRMS giả lập** → bộ "EMP-037 nghỉ việc" → **Chạy**.
  - Thông báo: 1 thay đổi, tự khóa `huy.hg.037@…` (BR-30.3).
- Về 7.1 → C02 → **Org chart cả đơn vị**:
  - Không còn Hoàng Gia Huy (EMP-037) (BR-30.1).
  - Dưới Principal Phạm Văn Toàn có ô vàng nét đứt **"Vị trí trống · Backup đang làm thay: Phạm Văn Toàn (EMP-036)"**; 3 giáo viên EMP-038/039/040 vẫn nằm dưới ô này.
  - Bấm ô vị trí trống: panel ghi vị trí Segment Coordinator và backup EMP-036.
  - Bấm Huỳnh Minh Châu (EMP-038): Reports To ghi "Vị trí trống · Backup đang làm thay…", backup là Phan Trọng Nghĩa (EMP-039) như HRMS (BR-45.1).
- Mở **7.2 Employee Directory** (Corporate HR): dòng EMP-038, cột Reports To ghi **"EMP-037 Hoàng Gia Huy (đã nghỉ) · Backup đang làm thay: Phạm Văn Toàn (EMP-036)"** (DR-38); org chart và panel 7.1 vẫn ghi "Vị trí trống".
- Mở **8.3 Access Management**: tài khoản EMP-037 **Locked**, ghi "HRMS: đã nghỉ việc", **không có nút Mở khóa** (Q-12).
- (Tùy chọn) Đăng xuất, thử đăng nhập EMP-037: bị từ chối (BR-30.2).

## 3. Coordinator mới thay EMP-037 (1,5 phút)
- HRMS giả lập → bộ "Coordinator mới thay EMP-037" → **Chạy**: HRMS gửi hồ sơ EMP-073 Mai Đức Khang (từ onboarding) và đổi Reports To của 3 giáo viên.
- 7.1 → C02 · Campus Academic → **Show details**: Mai Đức Khang đứng đầu, 3 giáo viên dưới; ô "Vị trí trống" biến mất.
- 8.3 → **Tạo tài khoản** → chọn EMP-073 → không tick role nào → **Tạo tài khoản**.
  - Dòng mới: Role hiện có = **Employee, L1 Manager** (hệ thống tự gán theo Reports To và chức danh).

## 4. Phạm vi theo role (2 phút)
- Demo tools → **Đổi người dùng** → **Trần Quốc Bảo (EMP-002, L1 ở HQ)** (decision 0008):
  - 7.1: HQ là văn phòng tập đoàn nên mọi đơn vị đều có Show details; mở C01 → thấy Principal Đinh Thị Kim, bấm vào xem panel.
  - 7.2: thấy người Active của mọi campus, không có bộ lọc trạng thái (L1 chỉ thấy người Active).
- Demo tools → **Đổi người dùng** → **Võ Phương Thảo (EMP-041, Campus HR C02)**:
  - 7.1: chỉ C02 có Show details; campus khác chỉ có số người.
  - 7.2: chỉ người C02; có bộ lọc **Trạng thái** → chọn "Tất cả" thấy EMP-037 Inactive (DR-37).
  - Menu không có 8.3.
- Đổi sang **Phạm Văn Toàn (EMP-036, L1 + Employee)** hoặc **Vũ Thùy Dung (EMP-040, Employee)**:
  - 7.2: chỉ người Active của C02, **không có** bộ lọc trạng thái; EMP-037 không xuất hiện (DR-37).
  - 7.1: org chart C02 xem được; bấm vào người xem panel.
- (Nếu còn thời gian) Corporate HR mở 8.3 → **Sửa role** Phạm Đức Long (EMP-004) → bỏ Corporate HR → Lưu → đổi sang EMP-004:
  - Menu chỉ còn **Overview** ("Chưa có việc") và **Org Structure** (tổng quan, không có Show details, không có tab Designation) (DR-32, AC-12).

## 5. Chặn ở 8.3 (decision 0008, AC-13, 1 phút)
- Corporate HR EMP-003 → 8.3 → tìm EMP-003:
  - dòng của chính mình **không có nút Khóa**;
  - **Sửa role**: ô Corporate HR bị khóa, ghi "không bỏ được: chính bạn hoặc Corporate HR cuối cùng"; vẫn đổi được campus phụ trách.
- Sửa role của Trần Quốc Bảo (EMP-002, HQ): ô Campus HR bị khóa ("chỉ cho nhân viên thuộc campus").
- Gọi API thẳng vẫn bị chặn (409 `DEC-0008`).

## 6. 8.3 Phạm vi dữ liệu của role (30 giây)
- Corporate HR → 8.3 → tab **Phạm vi dữ liệu của role**:
  - Sơ đồ phân cấp: Corporate HR, Campus HR (gán tay ở 8.3) → L1 Manager, Employee (hệ thống tự gán).
  - Ma trận quyền Role_Permission, chỉ xem.

## Điểm cần BA lead cho ý kiến
- L1 ở campus có direct report ở campus khác (chưa có trong dữ liệu mẫu): thấy người đó ở 7.2 và panel, không mở org chart cả campus kia.
- Ô vị trí trống khi backup không dùng được (EMP-002 nghỉ, backup là CEO chưa có tài khoản): ghi "Vị trí trống · Chưa có backup làm thay được"; panel ghi tên backup kèm "chưa có tài khoản PMS dùng được".
- Org chart có thêm chế độ "cả đơn vị" (giống Hình 3, Hình 4 của docx) bên cạnh "Show details" theo department.
- Coordinator mới là hồ sơ dựng cho demo (EMP-073 Mai Đức Khang), không có trong xlsx.
- Tới INC-5, role Employee vẫn theo quy tắc tạm (đọc cờ PMS eligible), nên **demo không bấm tắt cờ** ở tab Designation; màn hình ghi "Goal sheet đã giao giữ nguyên (áp dụng từ INC-5)" (DR-19, DoR của INC-5).
- Kết thúc: Demo tools → **Reset demo** để trả dữ liệu về ban đầu.

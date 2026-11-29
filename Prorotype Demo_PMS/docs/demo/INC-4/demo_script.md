# Kịch bản demo INC-4 Template bản campus (5 - 10 phút)

Cho BA lead xem sau increment INC-4 (cập nhật theo CR-018 và CR-020, docs bản 19). Menu 2.2 phía Campus HR (bản campus của campus mình, chỉ template áp cho campus mình) và tab **Yêu cầu sửa đổi** của cả 2 role.

## Chuẩn bị (1 phút)
- Double-click `Chạy Demo PMS.bat` (trình duyệt tự mở http://localhost:5173). Xem từ xa: bản xem web (artifact, chỉ xem).
- Demo tools → scenario **`S-REQ2026`**: hệ thống dựng lại từ reset rồi chạy thật tới **25/04/2026**:
  - 10/01: C02 gửi **REQ-001** (rubric COM-01 hạ 1 bậc), EMP-007 duyệt; 12/01: C04 gửi **REQ-002** (KRA-03 40%, KRA-01 40%), EMP-011 từ chối; 14/01: C04 gửi **REQ-003** (COM-02 60%, COM-01 40%), EMP-012 duyệt;
  - 14/01: Campus HR mỗi campus **Apply** mọi template; C02 (TPL-TCH) và C04 (TPL-AST) bấm **Apply bản đã duyệt**. Mỗi lần Apply hệ thống giao mục tiêu luôn (43 goal sheet: Principal, Vice Principal không được đánh giá, DR-52; decision 0022 B1);
  - 20/03: C05 gửi **REQ-004** (bỏ OPS-02), 25/03 tự rút; 20/04: C03 gửi **REQ-005** (thêm ACA-05), còn chờ.
  - Mã yêu cầu theo thứ tự gửi (DR-44): yêu cầu của C05 là REQ-004, của C03 là REQ-005 (khớp xlsx bản 18).

## 1. Campus HR xem bản campus của campus mình (2 phút)
- Đăng nhập Campus HR C02 **Võ Phương Thảo (EMP-041)** → **Designation Based Template Library**:
  - góc phải đầu trang là bộ chọn chu kỳ, ô chọn ghi **Appraisal Year 2026** (bộ lọc chủ đạo, không có nhãn ngoài); dưới là 3 thẻ số **Tất cả template / Academic / Non-Academic**, bấm thẻ để lọc (decision 0024 B3);
  - cột Status là status của **C02** trong CYC-2026 (mọi template **Applied**); cột **Global Version áp dụng** riêng, không gộp vào status.
- Mở **TPL-TCH**: badge **Applied**; dòng dưới tên "C02 · CYC-2026 | bản đang dùng v1 + phần riêng (1)".
  - Tab **KRA & KPI**: mở KRA-03, thẻ COM-01 ghi Rubric "Riêng C02". Tab **Rubric**: COM-01 ghi "Riêng C02", 1A từ 4.6, 3A đúng 4.0.
  - Tab **Campus**: chỉ dòng C02 (BR-10.1). Tab **History** chỉ có thay đổi bản đang dùng của C02 (DR-51, TS-39.2): "Nhận version v1 (Corporate HR publish)" ngày 05/01, "REQ-001 được duyệt: chờ Campus HR bấm Apply bản đã duyệt" ngày 10/01 và "Apply bản đã duyệt REQ-001 · bản đang dùng của C02 đổi" ngày 14/01 (dòng Rubric COM-01). Yêu cầu không còn ở History.
- Quay về danh sách, tab **Yêu cầu sửa đổi**: chỉ dòng TPL-TCH với REQ-001 Approved của C02; badge hiện **0** màu xám (C02 không có yêu cầu đang chờ).

## 2. Đề xuất thay đổi, gửi duyệt, Withdraw (2 phút)
- **TS-06.2:** đăng nhập Campus HR C04 **Thái Ngọc Hân (EMP-060)** → **TPL-AST** → **Đề xuất thay đổi** (drawer rộng): khung KRA - KPI giống form template, target / cách đo chỉ đọc, không có "Tạo KPI mới" (BR-10.1, BR-10.2). Bản đang dùng của C04 đã có COM-02 60%, COM-01 40% (REQ-003); đổi COM-01 = 50 → tổng KPI trong KRA-03 = 110% → **Gửi duyệt**: báo đỏ "KRA-03 Parent & Student Engagement: tổng trọng số KPI 110%, cần 100%", không tạo yêu cầu, không lưu nháp (BR-02.3, BR-41.2).
- Quay lại C02, **TPL-TCH** → **Đề xuất thay đổi** → KRA-01 = 35, KRA-02 = 30 → **Gửi duyệt** → hộp xác nhận liệt kê 3 dòng do backend tính: KRA-01, KRA-02 "Mới đề xuất", Rubric COM-01 "Đã duyệt trước" → **Gửi duyệt**: badge **Waiting Approval**, bản đang dùng vẫn v1 + phần riêng (BR-40.3).
- **⋮ → Withdraw** (lý do không bắt buộc; mở yêu cầu thì có nút **Withdraw** ở đầu trang): yêu cầu thành **Withdrawn** (status của yêu cầu, badge xám), template ở C02 về status trước khi gửi là **Applied** (BR-41.1, BR-41.3).

## 3. Corporate HR duyệt / từ chối (2 phút)
- Demo tools → chạy lại scenario **`S-REQ2026`** (25/04/2026, REQ-005 của C03 đang chờ), để bỏ các thao tác của mục trước (REQ-006 C02 vừa gửi rồi rút ở mục 2).
- **TS-39.1:** đăng nhập Corporate HR **Phan Văn Nam (EMP-007)** → 2.2 có 2 tab **Template | Yêu cầu sửa đổi** với badge **1** (số template đang có yêu cầu chờ, không phải số yêu cầu). Tab Yêu cầu sửa đổi là danh sách lồng, header riêng cho dòng template và dòng yêu cầu: **TPL-TCH** (REQ-005 C03 Waiting Approval, REQ-001 C02 Approved; mở sẵn vì đang chờ), **TPL-AST** (REQ-003, REQ-002), **TPL-NAS** (REQ-004 Withdrawn).
- **TS-07.1 (trên REQ-005):** mở REQ-005: trang "Yêu cầu sửa đổi: Teacher Template" hiện **cả template** theo 3 tab Thông tin, KRA & KPI, Rubric; tab có phần đổi gắn chấm (decision 0018 B4).
  - Tab **KRA & KPI**: KRA-01 có 3 thẻ đóng khung Indigo chip "Có thay đổi": ACA-05 (New 30% trong KRA-01, Old —), ACA-01 (New 50%), ACA-02 (New 20%); Old đóng mở được. Các KRA, KPI khác hiện bình thường.
  - Tab **Thông tin**: mục **Tóm tắt thay đổi (3)** (Bản gốc v1 | Đề xuất của C03 | Ghi nhận); dòng ACA-05 → ⋮ **Xem rubric** (rubric mặc định của KPI campus thêm).
  - Đầu trang: **Từ chối** (drawer: lý do bắt buộc + lý do từng dòng, BR-11.1) → Rejected; C03 sửa rồi gửi lại; Corporate HR khác mở yêu cầu cũ thấy "đã được xử lý bởi …" (DR-06). **Duyệt** cả yêu cầu, không duyệt từng phần (BR-11.2).
  - **Sau khi duyệt (CR-020):** TPL-TCH ở C03 thành **Approved** = đã duyệt, chờ Apply; bản đang dùng chưa đổi. Campus HR C03 nhận thông báo "Yêu cầu được duyệt". Campus HR C03 **Trương Hồng Nhung (EMP-050)** → TPL-TCH: dòng "REQ-005 đã được duyệt: bấm Apply bản đã duyệt…" → **Apply bản đã duyệt** → hộp xác nhận: "thành Applied và hệ thống giao mục tiêu", dòng "1 nhân viên … phải Submit lại" (BR-39.5) → Apply: badge **Applied**.

## 4. Revoke và version mới (2 phút)
- Demo tools → chạy lại scenario **`S-REQ2026`** (25/04/2026, REQ-005 của C03 đang chờ), để bỏ các thao tác của mục trước (ở mục 3 REQ-005 đã bị từ chối hoặc được duyệt).
- **TS-24.1:** Corporate HR **Bùi Thị Thảo (EMP-011)** → TPL-TCH → **Revoke** (lý do): tab Campus: **C01 - C05 đều Revoked**, kể cả C03 đang chờ (BR-41.4); **REQ-005 thành Withdrawn**, lý do tự điền "Corporate HR đã revoke template", Campus HR C03 nhận thông báo ở chuông; badge trên tab Yêu cầu sửa đổi về **0** màu xám (không còn template nào chờ). Campus HR C01 mở TPL-TCH: dòng "Template đang Revoked …", không có nút Đề xuất (BR-38.4).
- **TS-24.3:** Corporate HR sửa description rubric ACA-02 rồi **Publish**: v2, mọi campus trong Cơ sở áp dụng (C01 - C05) **New**, bản đang dùng giữ v1.
- **TS-26.1:** Campus HR C01 (EMP-027) → TPL-TCH: dải báo "Bản gốc v2 có 1 thay đổi…" → **Xem thay đổi v2**: chỉ **Rubric ACA-02** (Đang dùng | Bản gốc v2 | Theo / Giữ) → **Tiếp tục** → "Apply bản gốc v2? … thành **Applied**" → Apply. Campus HR C02: cùng thao tác → cũng thành **Applied** (rubric COM-01 riêng vẫn giữ, không cần duyệt lại, BR-40.4; bản 19 không còn "Approved" cho trường hợp này). Chọn **Giữ** thì hộp xác nhận thành "Gửi duyệt" (BR-40.5).

## 5. Ngày khóa (1 phút)
- Demo tools → chạy lại scenario **`S-REQ2026`** (25/04/2026, REQ-005 của C03 đang chờ), để bỏ các thao tác của mục trước (ở mục 4 TPL-TCH đã revoke và lên v2).
- **TS-27.2 / TS-27.3:** Demo tools → đẩy ngày tới **02/05/2026** (ngày khóa của CYC-2026): yêu cầu còn chờ bị hệ thống **tự Rejected**, lý do "Tự từ chối ngày 02/05/2026: đã tới ngày khóa điều chỉnh mục tiêu của CYC-2026 (C03) …", Campus HR của campus nhận thông báo (BR-39.7). Campus HR C03 mở TPL-TCH: dòng đỏ "Từ ngày khóa …", nút Đề xuất tắt, không Apply được (BR-39.6). Riêng template chưa Apply lần nào ở campus thì lần Apply đầu vẫn bấm được tới hết 31/07 (BR-39.11, xem kịch bản INC-5 mục 6).

## 6. Cơ sở áp dụng (1 phút, TS-38.2)
- Corporate HR **Phạm Đức Long (EMP-004)** → **TPL-DRAFT** (Draft, Cơ sở áp dụng **C01, C03**) → ⋮ **Sửa**: bỏ trống Cơ sở áp dụng, KRA-07 = 90 (tổng KRA 100%) → **Lưu template** (Draft để trống được) → **Publish** bị chặn với câu "Chọn ít nhất một campus ở Cơ sở áp dụng" (BR-38.6, TS-38.1 của INC-3).
- ⋮ **Sửa**: chọn lại **C01, C03** → **Lưu template** → **Publish**: hộp xác nhận ghi "Cơ sở áp dụng (C01, C03)"; tab Campus chỉ 2 dòng C01, C03 (New).
- Campus HR C02 **Võ Phương Thảo (EMP-041)** → 2.2: không có TPL-DRAFT. Campus HR C01 **EMP-027**: thấy TPL-DRAFT, status New (BR-38.9). Corporate HR thấy cả 8 template (không có bộ chọn chu kỳ), có cột và bộ lọc **Cơ sở áp dụng**.
- Ô không có dữ liệu ở mọi bảng và trang chi tiết chỉ hiện "—" (decision 0018 B6).

## 7. Chu kỳ mới mang bản của campus sang (1 phút, TS-40.1, BR-40.7, CR-020)
- Demo tools → chạy lại scenario **`S-REQ2026`** (25/04/2026).
- Corporate HR **Phan Văn Nam (EMP-007)** → 8.1 → **POL-2027** → bật **Active**.
- Campus HR C02 **Võ Phương Thảo (EMP-041)** → 8.2 → tạo chu kỳ từ CYC-2026, năm **2027** → **Kích hoạt**.
- 2.2: bộ chọn Chu kỳ tự sang **CYC-2027**; mọi template của C02 là **New**. Mở TPL-TCH: dòng "Chu kỳ mới: C02 mang sẵn bản của chu kỳ trước (v1 + phần riêng (1)); bấm Apply là dùng lại, không cần duyệt" → **Apply**: **Applied**, hệ thống giao goal sheet 2027 cho giáo viên C02.
- Bộ chọn Chu kỳ → **CYC-2026**: TPL-TCH vẫn Applied, chỉ xem (nút tắt, lý do "chỉ xem").

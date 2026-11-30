# Kịch bản demo INC-2 Appraisal Policy, Appraisal Cycle, Notification (5 - 10 phút)

Cho BA lead xem sau increment INC-2. Menu 8.1, 8.2, 8.4.

## Chuẩn bị (1 phút)
- Double-click `Chạy Demo PMS.bat` (hoặc `scripts/db-start.ps1` → `scripts/dev.ps1`), mở http://localhost:5173.
- Demo tools → **Reset demo**: ngày hệ thống 01/01/2026; có sẵn 4 policy, 5 chu kỳ CYC-2025 (Closed), 18 loại thông báo. Chưa có CYC-2026 (để làm TS-21.1 tại chỗ).
- Đăng nhập Corporate HR **Bùi Thị Thảo (EMP-011)** bằng mật khẩu demo chung (`backend/.env`).
- Ảnh tham khảo (cùng thư mục): `01_8_1_danh_sach_policy.png`, `02_8_1_history_pol_2026.png`, `03_8_1_clone_bi_chan_trung_campus.png`, `04_8_2_moc_thoi_gian_cyc_2026_c01.png`, `05_8_2_policy_da_chot.png`, `07_8_2_corporate_hr_tao_chu_ky_chon_campus.png` (CR-009), `06_8_4_notification.png`.

## 1. 8.1 Appraisal Policy (2 phút)
- **8. Configuration → Appraisal Policy**: 4 policy như sheet Appraisal_Cycle A. Cột Status là công tắc Active / Inactive (chỉ Corporate HR có).
- Mở **POL-2026** → tab **History**: v1 là bản clone từ POL-2025 (20 : 80), v2 "Tăng phần self lên 30%" với Old → New 20 → 30, 80 → 70 (BR-35.9).
- **TS-23.1:** bấm **Clone** → ô mã ghi "Tự sinh" → **Tạo bản clone**. Policy mới là **POL-2026-02** (mã do hệ thống sinh, DR-44), Inactive; công tắc bị khóa, ghi "C01, C02, C03, C04, C05 đã thuộc POL-2026" (BR-35.3).
  - Về danh sách, bật **POL-2027** và **POL-2027-C05**: bật được vì không trùng campus.
  - Mở POL-2027 → **Sửa** → tick thêm C05 → ghi lý do → **Lưu policy**: báo dưới ô campus "C05 đã thuộc POL-2027-C05".
- **TS-30.1:** vẫn trong form POL-2027, thử từng ca: Submit lại 30 khi khóa 30; tỷ lệ self 105; khóa 0; xóa hạn đánh giá tối đa của L1. Mỗi ca báo đúng lý do dưới ô (BR-35.4). Bấm **Hủy**.

## 2. 8.2 Appraisal Cycle (3 phút)
- Demo tools → **Đổi người dùng** → Campus HR C01 **Quách Thị Phương (EMP-027)**.
- **TS-21.1:** 8.2 chỉ thấy chu kỳ của C01. Dòng CYC-2025 → **Clone**: các mốc dời sang 2026 (01/06/2026, 31/10/2026...) → **Tạo bản clone** (Draft, chưa có policy) → **Kích hoạt**.
  - Tab **Mốc thời gian**: đường thời gian có ngày khóa điều chỉnh **02/05/2026** ("cửa sổ điều chỉnh tới hết 01/05/2026") và dấu "Hôm nay" (BR-39.3).
  - Tab **Policy đã chốt**: POL-2026, 30 : 70, chỉ đọc; không dùng POL-2025 (BR-35.5).
  - Bấm **Sửa**: chỉ còn sửa tên và ngày mở Mid-Year (DR-42, docx v12 mục 8 dòng 62).
- **Một campus một chu kỳ mỗi năm (DR-41, Q1 bro đã chốt):** về danh sách, dòng CYC-2025 → **Clone** lần nữa → **Tạo bản clone**: chu kỳ mới là **CYC-2026-02**, tạo được ở Draft, nhưng nút **Kích hoạt** bị tắt, dưới tiêu đề ghi "Chưa kích hoạt được: C01 đã có CYC-2026 năm 2026 đang chạy (Active) ...".
- **TS-21.2:** **Tạo chu kỳ** năm 2028 (nhập 12 mốc năm 2028; mã CYC-2028 do hệ thống sinh) → **Kích hoạt**: báo đỏ "Chưa có Appraisal Policy Active cho C01 năm 2028 ... Đã báo Corporate HR".
  - Đổi sang Corporate HR phụ trách C01 **Phạm Đức Long (EMP-004)** hoặc **Lê Minh Tuấn (EMP-003)**: chuông có thông báo này. EMP-011 phụ trách C04 nên không nhận (DR-43, dòng 63).

- **Corporate HR tạo chu kỳ (DR-45, CR-009):** đổi lại Corporate HR **Bùi Thị Thảo (EMP-011)** → 8.2 → **Tạo chu kỳ**: có ô **Campus** → chọn **C03**, nhập 12 mốc năm 2027 → **Tạo chu kỳ**: được **CYC-2027** của C03 (Draft); Corporate HR cũng thấy nút Clone ở mọi dòng.

## 3. Khóa theo giai đoạn (2 phút)
- Demo tools → **Scenario** `S-CYC2026` (5 campus clone và kích hoạt CYC-2026 ngày 02/01/2026). Đăng nhập lại EMP-011.
- **TS-21.5:** 8.1 → công tắc POL-2026 bị khóa; mở POL-2026 thấy "Không tắt được: còn 5 chu kỳ chưa Closed đã chốt policy này" (BR-35.8).
- **TS-21.4:** POL-2026 → **Sửa** → tỷ lệ self 35 → lý do → **Lưu policy**: lên v3. Demo tools → đồng hồ sang **01/10/2026**: 5 chu kỳ sang Year-End; mở lại POL-2026, tỷ lệ, số ngày gia hạn, hạn đánh giá tối đa L1 ghi "Khóa: CYC-2026 ... đã sang Year-End" và không còn ô nhập (BR-35.7).
- (Tùy chọn) Đồng hồ sang **01/12/2026**: chu kỳ sang Normalization, Corporate HR nhận "Bắt đầu chuẩn hóa" đúng một lần mỗi chu kỳ (DR-26).

## 4. 8.4 Notification (1 phút)
- 18 loại, chia "Theo sự kiện" và "Nhắc hạn" (Bộ lọc → Nhóm). Người nhận chỉ xem (DR-33, dòng 48).
- **Sửa** "Nhắc tự đánh giá Year-End": danh sách biến dùng được; lịch -3, 0 (ngày so với hạn).
- Tắt "Chưa có Appraisal Policy để kích hoạt chu kỳ": từ lúc đó kích hoạt CYC-2028 không còn gửi chuông (DR-33).
- **Bản 21 (CR-024):** đăng nhập Employee **Quách Minh Quân (EMP-022)** → menu 8 chỉ có 8.4: thấy 21 loại, cột Status "Đang bật / Đang tắt", không có công tắc; ⋮ → **Xem chi tiết**: mọi ô khóa, chỉ nút Đóng. Campus HR và L1 cũng vậy; chỉ Corporate HR bật / tắt và sửa.

## Đã chốt sau review (decision 0010)
- Reviewer G4.2 Q1: bro chốt mỗi campus mỗi năm chỉ chạy một chu kỳ (DR-41); xem bước "Một campus một chu kỳ mỗi năm" ở mục 2.
- Docx định hướng bản 12 ghi các điểm này ở mục 5.1.2 và mục 8 dòng 48, 61 - 63.
- CR-009 (bản 13): mã do hệ thống sinh (docx mục 7.1, dòng 64); Corporate HR tạo chu kỳ cho mọi campus (dòng 65).

# 0020 - Đóng G4.4, mở INC-5; dữ liệu mẫu giao mục tiêu 2026; template chưa Apply ở campus; mở lại rubric sau khi áp lại | 24/11/2026 | Đã chốt

Bối cảnh: BA lead báo INC-4 đã ổn và bảo làm tiếp INC-5 (menu 3 Employee Goal Setting). Khi chi tiết hóa brief INC-05, mình gặp 3 chỗ tài liệu chưa nói rõ và hỏi trước khi code.

## A. Lời gốc của BA lead (24/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Mở INC-5 | > "INC-4 đã ổn -> nhờ bro tiếp tục build INC-5" · "remember to be consistent across the entire system & có blockers or unclear thì consult tui ngay" · "make no mistake" | B1 |
| A2 | Ai chưa nộp mục tiêu tới 28/02 trong dữ liệu mẫu 2026 | > "Còn 3 người (Recommended)" (EMP-022 Cao Minh Quân để BA lead tự bấm Submit khi demo; EMP-031, EMP-032 thuộc TPL-NAS C01 để TS-27.1 có cả người đã nộp lẫn chưa nộp; 46 người còn lại nộp rải từ 02/02 tới 27/02) | B2 |
| A3 | Template campus mới nhận lần đầu (New) chưa Apply ở 2.2, chưa có bản đang dùng | > "Vào ngoại lệ thiếu template" (tạo goal sheet Exception "chưa có template" và báo Corporate HR như người không có template) | B3 |
| A4 | Áp lại xong thì phải mở lại rubric nào trước khi Submit lại | > "Chỉ KPI có thay đổi (Recommended)" (ví dụ TS-27.1: chỉ mở lại rubric OPS-01) | B4 |

## B. Quyết định

### B1. Đóng G4.4, mở INC-5
- Snapshot `G4.4` (đóng gate) và `before-INC-5`.
- Làm theo brief INC-05 (viết chi tiết trước khi code). Chỗ tự diễn giải ghi ở brief; chỗ chưa rõ thì hỏi BA lead trước.

### B2. Dữ liệu mẫu giao mục tiêu 2026 (scenario `S-GOAL2026`)
- Chạy sau `S-CAMPUS2026` (14/01/2026). Ngày 15/01/2026, Campus HR đầu tiên của mỗi campus bấm "Apply Template Library to Employee" ở menu 3; hệ thống giao goal sheet cho 49 người.
- 46 người Submit mục tiêu rải từ 02/02 tới 27/02/2026. Tới hạn 28/02 còn 3 người chưa Submit: **EMP-022** (Cao Minh Quân, người mẫu của Sample_Calculation, để BA lead tự bấm Submit khi demo), **EMP-031**, **EMP-032** (TPL-NAS C01).
- `S-REQ2026` chạy sau `S-GOAL2026`, nên DB demo ngày 25/04/2026 đã có goal sheet.
- TS-27.1 (TPL-NAS v2, áp lại 8 goal sheet TPL-NAS của C01 ngày 15/03) là scenario riêng, không nằm trên chuỗi chính, vì publish TPL-NAS v2 làm mọi campus về New và đổi dữ liệu Local_Config_CR của REQ-004 (C05, 20/03).

### B3. Template của chức danh chưa có bản đang dùng ở campus
- Ví dụ: Corporate HR vừa thêm TPL-XYZ cho C03 (status New ở C03), C03 chưa Apply ở 2.2. Campus HR C03 bấm Apply ở menu 3.
- Người thuộc TPL-XYZ vào goal sheet **Exception "chưa có template"** (lọc "chưa có template"), hệ thống báo Corporate HR (`NO_TEMPLATE`), như người không có template (BR-14.2). Dòng goal sheet ghi rõ lý do: "TPL-XYZ chưa có bản đang dùng ở C03 (Apply ở 2.2)".
- Campus Apply TPL-XYZ ở 2.2 xong, Campus HR bấm Apply ở menu 3 lần nữa: goal sheet Exception sang Assigned (transition `auto_assign_goal` từ Exception).
- Người khác của campus vẫn được giao bình thường.

### B4. Mở lại rubric sau khi áp lại (BR-15.1, BR-15.2)
- Goal sheet được áp lại (BR-39.4) thì khi Submit lại, nhân viên chỉ phải mở lại rubric của **KPI có thay đổi**: KPI mới thêm, KPI đổi trọng số trong KRA, đổi rubric, đổi thuộc tính (target, cách đo…), tức các dòng KPI có New / Old.
- KPI không đổi thì giữ dấu "đã xem", không bắt mở lại. Chỉ trọng số KRA đổi thì không có KPI nào phải mở lại.
- Ví dụ TS-27.1: TPL-NAS v2 chỉ đổi description rubric OPS-01, nên nhân viên chỉ phải mở lại rubric OPS-01 rồi Submit lại.

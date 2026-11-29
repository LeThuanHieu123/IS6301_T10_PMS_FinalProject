# Kịch bản demo INC-5 Employee Goal Setting (menu 3, 8 - 10 phút)

Cho BA lead xem sau increment INC-5 (cập nhật theo CR-020 - CR-023, docs bản 20). Một màn hình cho mọi role (DR-36): Campus HR xem và giao lại các dòng trùng template (mục tiêu được giao khi campus bấm Apply ở 2.2), nhân viên xem rubric và Submit, L1 và Corporate HR xem; áp lại trong cửa sổ điều chỉnh; người mới vào giữa chu kỳ. Chu kỳ 2025 (đã đóng) có sẵn mục tiêu của 43 người (Principal, Vice Principal không được đánh giá, DR-52).

## Chuẩn bị (1 phút)
- Double-click `Chạy Demo PMS.bat` (trình duyệt tự mở http://localhost:5173). Xem từ xa: bản xem web (artifact, chỉ xem).
- Scenario dùng trong demo (Demo tools, hệ thống dựng lại từ reset rồi chạy thật):
  - **`S-GOAL2026`** (01/03/2026): sau `S-CAMPUS2026` (14/01 Campus HR mỗi campus bấm **Apply** ở 2.2, hệ thống giao 43 goal sheet); 40 người Submit từ 02/02 tới 27/02; còn **EMP-022, EMP-031, EMP-032** chưa Submit (decision 0020 B2, 0022 B1).
  - **`S-REQ2026`** (25/04/2026): như INC-4, nay chạy sau `S-GOAL2026` nên đã có goal sheet.
  - **`S-REAPPLY2026`** (15/03/2026, TS-27.1): TPL-NAS v2 (sửa description 3A của OPS-01), Campus HR C01 Apply ngày 15/03.

## 1. Nhân viên xem mục tiêu và Submit (2 phút, SP4, BR-15.1)
- Scenario **`S-GOAL2026`**. Đăng nhập **Cao Minh Quân (EMP-022)** → **Employee Goal Setting**: một dòng GS-2026-022, status **Assigned**, cột Nộp mục tiêu "Hạn 28/02/2026 · quá hạn" (đỏ; 28/02 chỉ để nhắc, vẫn Submit được tới 31/07).
- Bộ chọn chu kỳ (góc phải, ô ghi **Appraisal Year 2026**) → **Appraisal Year 2025**: GS-2025-022 Goal Submitted (dữ liệu nạp chu kỳ 2025, chỉ xem).
- Mở GS-2026-022: nút **Submit mục tiêu** tắt, dòng "Mở rubric của 11 KPI còn lại trước khi Submit …". Tab **Mục tiêu**: thẻ "Rubric đã xem 0 / 11"; bảng KRA (trọng số KRA), mở KRA ra thẻ KPI (trọng số trong KRA, hiệu lực, target, cách đo, Auto Rating), chip **Chưa xem rubric**.
- Bấm **Xem rubric** từng KPI (10 mức: range, description) → chip thành **Đã xem rubric**; đủ 11 / 11 thì nút bật → **Submit mục tiêu** → hộp xác nhận → **Goal Submitted**; tab **History**: "Giao mục tiêu tự động" (14/01, lý do ghi Campus HR bấm Apply ở 2.2) và "Submit mục tiêu".
- Chuông của EMP-022: "Nhắc: nộp mục tiêu CYC-2026, hạn 28/02/2026" ngày 25/02 và 28/02 (CR-021, `GOAL_SUBMIT_REMINDER`).

## 2. L1, Campus HR, Corporate HR xem (1 phút, PM-17, DR-36, TS-37.1)
- **Lâm Thị Thu (EMP-020)** (L1 + Employee): GS của mình đứng đầu, có chip **Của tôi** sau tên; 3 direct report bên dưới (không còn cột Quan hệ, decision 0024 B5); mở GS-2026-022 chỉ xem (không có Submit, không thấy chip đã xem rubric của nhân viên).
- **Trương Hoàng Phát (EMP-018)** (Vice Principal C01, chỉ L1): 2 Coordinator, không có goal sheet của mình (DR-52).
- **Quách Thị Phương (EMP-027)** (Campus HR C01): 17 dòng: không có goal sheet của Tạ Thị Ngọc Ánh (EMP-074), Lưu Thị Thanh Tuyền (EMP-075) (BR-36.9); goal sheet của chính mình đứng đầu, chip "Của tôi", chỉ quyền Employee. Gõ thẳng `/goal-setting/GS-2026-075`: "Không mở được goal sheet" (403).
- **Phạm Đức Long (EMP-004)** (Corporate HR): góc phải có bộ chọn **Tất cả campus** cạnh bộ chọn chu kỳ; đủ 43 nhân viên; 4 thẻ số **Tất cả nhân viên 43 / Chưa giao - Trùng 0 / Assigned 3 / Đã nộp mục tiêu 40**, bấm **Assigned** thì bảng còn 3 dòng, bấm lại thì bỏ lọc; hàng tab trong khung **Tất cả / Academic / Non-Academic**; status ở Bộ lọc. Chọn **C02**: thẻ Tất cả nhân viên 6. Bảng rộng hơn khung thì cuộn ngang, cột Nhân viên và Thao tác đứng yên. Menu 3 không có nút Apply (decision 0022 B1).

## 3. Campus HR giao mục tiêu, ngoại lệ (2 phút, SP3, TS-08.1)
- Scenario **`S-TPL2026`** (05/01/2026: 7 template Published, mọi campus **New**, chưa ai được giao).
- Dữ liệu TS-08 (Corporate HR **EMP-004**, menu 2.2): TPL-TCH → **Revoke** → ⋮ Sửa: thêm chức danh **Senior Teacher** → Publish (DES-SRT nay ở 2 template); TPL-AST → Revoke → Sửa: bỏ **Assistant Teacher** → Publish.
- Demo tools → đẩy ngày tới **14/01/2026**.
- Campus HR C03 **Trương Hồng Nhung (EMP-050)** → menu 3: mọi dòng **Chưa giao** (Goal sheet "—"), thẻ "Chưa giao - Trùng" = tất cả; dải báo "… template của họ ở campus chưa Apply … bấm Apply ở menu 2.2".
- 2.2 → **TPL-TCH** → **Apply** → hộp xác nhận do backend tính: "Hệ thống giao goal sheet CYC-2026: … người", "Trùng template (Campus HR giao lại ở menu 3): 1 người (EMP-047 … TPL-SRT, TPL-TCH)", "Chưa có template (báo Corporate HR và Campus HR): 1 người (EMP-049)", "Chờ campus Apply template khác: … người (chưa giao)" → **Apply**: TPL-TCH **Applied**, giáo viên C03 có goal sheet ngay.
- Apply tiếp **TPL-SRT** (và các template còn New) ở 2.2.
- Menu 3: dòng **Dương Thị Hạnh (EMP-047)**: Kết quả giao **Trùng template**, cột Template "⚠ TPL-SRT, TPL-TCH" → tích ô ở cột đầu → **Giao lại template** (badge 1) → drawer: chọn **TPL-SRT** → **Giao** → **Đã giao**, Assigned. Nhiều dòng trùng thì tích nhiều dòng, giao một lần.
- Dòng EMP-049: **Chưa có template**; Corporate HR phụ trách C03 **và** Campus HR C03 nhận `NO_TEMPLATE` ở chuông (decision 0022 B4). Dòng này không có ô chọn (chờ Corporate HR bổ sung, BR-14.2).
- 8.1 POL-2026 và 8.2 CYC-2026 (C03): **Số ngày khóa**, **Số ngày Submit lại**, **Ngày mở Mid-Year** đã khóa, lý do "đã bắt đầu giao mục tiêu (BR-35.10)" (TS-21.3).

## 4. Áp lại trong cửa sổ điều chỉnh (2 phút, TS-27.1, BR-39.4, BR-39.5)
- Scenario **`S-REQ2026`** (25/04). Corporate HR **Bùi Thị Thảo (EMP-011)** → 2.2 tab Yêu cầu sửa đổi → **REQ-005** → **Duyệt**: TPL-TCH ở C03 thành **Approved** (chờ Apply), goal sheet chưa đổi.
- Campus HR C03 **EMP-050** → TPL-TCH → **Apply bản đã duyệt**: hộp xác nhận có dòng "1 nhân viên đang có goal sheet TPL-TCH ở C03 sẽ phải Submit lại, hạn 02/05/2026" (BR-39.5) → Apply: goal sheet của Lý Nhật Minh (EMP-048) về **Assigned**, có thêm ACA-05.
- Scenario **`S-REAPPLY2026`** (15/03). Corporate HR (EMP-004) → menu 3, lọc Campus **C01**, Template **TPL-NAS**: 8 dòng **Assigned**, cột Nộp mục tiêu "Submit lại 22/03/2026", kể cả người đã Submit trước đó và 3 Campus HR (BR-36.9). Campus HR C01 (EMP-027) thấy 6 dòng (không thấy EMP-074, EMP-075).
- Đăng nhập **Mai Thị Diễm (EMP-019)** → GS-2026-019: dải báo "Goal sheet được áp lại ngày 15/03/2026 theo TPL-NAS v2 (C01, Applied): 1 mục có thay đổi … Submit lại trước 22/03/2026"; thẻ OPS-01 khung indigo "Có thay đổi"; chỉ OPS-01 phải mở lại rubric (decision 0020 B4): popup rubric hiện **New** ở trên, **Old** (trước khi áp lại) đóng mở được → **Submit lại mục tiêu**.
- Demo tools → đẩy ngày tới **25/03**: ai chưa Submit lại nhận `RESUBMIT_OVERDUE` ngày 23/03 và 25/03, Campus HR C01 cũng nhận (goal sheet của Campus HR: Corporate HR nhận, DR-29).

## 5. Người vào giữa chu kỳ (1 phút, TS-35.1, BR-13.2, BR-13.3)
- Scenario **`S-GOAL2026`** → Demo tools đẩy ngày tới **15/06/2026** → HRMS giả lập → **Giáo viên A vào C03** (EMP-080 Vũ Thảo Nguyên): chưa có tài khoản nên chưa có goal sheet.
- Corporate HR **Phan Văn Nam (EMP-007)** → 8.3 → tạo tài khoản cho EMP-080 → menu 3 (Campus HR C03): **GS-2026-080** Assigned, hạn nhắc **22/06/2026** (15/06 + 7), theo bản đang dùng của C03.
- Đẩy ngày tới 05/08 → **Giáo viên B vào C03** → tạo tài khoản: không có goal sheet 2026 (vào sau 31/07, BR-13.3).
- Người vừa đủ điều kiện (CR-020): tài khoản bị khóa lúc campus Apply thì chưa được giao; Corporate HR mở khóa ở 8.3 (trước 31/07) thì hệ thống giao ngay, không cần bấm gì ở menu 3. Bật PMS eligible = Y cho một chức danh ở menu 7 cũng vậy.

## 6. Campus quên Apply một template (1 phút, TS-41.1, decision 0023)
- Scenario **`S-TPL2026`** → đẩy ngày tới **14/01/2026** → Campus HR C03 **Trương Hồng Nhung (EMP-050)** Apply ở 2.2 mọi template **trừ TPL-NAS**.
- Đẩy ngày tới **25/02/2026**: chuông của Campus HR C03 có **"Nhắc Apply template"** ("Còn 2 nhân viên ở C03 … TPL-NAS (2)"); danh sách 2.2 có dải báo vàng cùng nội dung; menu 3 có 2 dòng **Chưa giao**.
- Đẩy ngày tới **10/05/2026** (đã qua ngày khóa 02/05): mở TPL-NAS, dòng báo "lần Apply đầu vẫn bấm được tới hết ngày đóng Mid-Year" → **Apply**: 2 người có goal sheet, hạn **17/05/2026**.
- Nếu tới **01/08** vẫn chưa Apply: menu 3 giữ 2 dòng với kết quả **Không được giao** và lý do; Apply bị chặn (DR-24). Thẻ **Không được giao** (đỏ) hiện ra với số 2, không còn đếm ở "Chưa giao - Trùng" (decision 0024 B4); trước 31/07 không có thẻ này.

## Ghi chú
- Mid-Year, Year-End, gia hạn là INC-6, INC-7. Chu kỳ 2025 đang ở Goal Submitted cho tới khi INC-6 - INC-8 nạp tiếp.
- Role Employee nay theo quy tắc thật: có goal sheet trong chu kỳ mới nhất của campus đã có goal sheet (design 04 §3). Tài khoản tạo trước lần giao đầu của campus (ví dụ EMP-073 ở kịch bản TS-33 ngày 01/01) chỉ có role L1 cho tới khi được giao goal sheet.

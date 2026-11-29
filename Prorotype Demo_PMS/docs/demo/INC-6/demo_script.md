# Kịch bản demo INC-6 Mid-Year (menu 5, 6 và tab Mid-Year của menu 3, 8 - 10 phút)

Cho BA lead xem sau increment INC-6. Nhân viên tự đánh giá giữa năm, L1 chấm, mọi người comment chung và theo KPI; hệ thống nhắc hạn, tự đóng Mid-Year hết 31/07 và nộp mục tiêu thay cho người chưa nộp. Mid-Year chỉ để định hướng, không tính điểm (BR-33.2). Chu kỳ 2025 (đã đóng) có sẵn Mid-Year của 43 người.

## Chuẩn bị (1 phút)
- Double-click `Chạy Demo PMS.bat`. Xem từ xa: bản xem web (artifact, chỉ xem).
- Scenario dùng trong demo (Demo tools → Scenario):
  - **`S-MY2026`** (01/07/2026): Mid-Year đang chạy. 38 người đã tự đánh giá (06/06 - 19/06), L1 đã chấm 20 người; **EMP-022 chưa tự đánh giá** (để demo TS-36.1); EMP-038, EMP-040 chưa tự đánh giá (TS-31.1); EMP-031, EMP-032 chưa nộp mục tiêu. Comment TS-09.1 ở C02. Số của LMS cho COM-03 của EMP-022 = 15 giờ.
  - **`S-MYCLOSE2026`** (01/08/2026): Mid-Year đã đóng; 43 goal sheet MY Completed, 3 người có cờ "Mid-Year chưa hoàn tất".
  - **`S-TS31`** (01/08/2026): như trên nhưng EMP-048 (C03) chưa nộp mục tiêu tới 31/07 (TS-31.1).

## 1. Nhân viên tự đánh giá (3 phút, SP5, TS-36.1, BR-17)
- Scenario **`S-MY2026`**. Đăng nhập **Cao Minh Quân (EMP-022)** → **6. My Appraisal Rating & Review**: bộ chọn chu kỳ góc phải (**Appraisal Year 2026**), badge **Goal Submitted**, tab **Mid-Year** / **Year-End**.
- Dải báo: "Hạn tự đánh giá 20/06/2026, hạn L1 chấm 15/07/2026 (hạn để nhắc); Submit được tới hết 31/07/2026" (BR-43.1: trễ vẫn được).
- 4 thẻ số: Tự đánh giá 0 / 11, L1 chấm "—" (người chấm: Lâm Thị Thu), Comment, Hạn.
- KPI **COM-03** (Cộng dồn trong năm, Automation): ô Achievement (Emp.) đã có **15 giờ** từ LMS; dòng "**Tiến độ giữa năm 100% · Đạt mốc giữa năm · Cả năm: 15 / 30 giờ (50%) · Gợi ý: 3A**" (BR-17.5, BR-17.6). Cột **L1 chấm** ghi "Hiện sau khi công bố" (BR-36.7).
- KPI **ACA-01** (không cộng dồn): gõ **80** → "Progress 100% · Gợi ý: 3A" (backend tính, so với target cả năm).
- Chọn một mức khác gợi ý (ví dụ ACA-02 chọn 1A) → ô Nhận xét có dấu \* đỏ "Khác mức gợi ý 3A: ghi lý do"; bấm **Submit tự đánh giá** khi chưa ghi thì báo đỏ ngay dưới KPI đó (DR-18). Gõ nhận xét (chữ thường, đếm 0 / 1000, decision 0026 B3).
- **Tài liệu**: "Tải file" một file PDF (≤ 5 MB; file .exe bị chặn kèm lý do, BR-46.3).
- **Lưu nháp** → **Submit tự đánh giá** → hộp xác nhận → badge **MY Self-Rated**, phần tự đánh giá khóa.

## 2. L1 chấm (2 phút, SP6, TS-36.2)
- **Lâm Thị Thu (EMP-020)** → **5. Team Appraisal Review**: thẻ lọc **Tất cả / Chờ tự đánh giá / Chờ tôi chấm / Đã chấm**; bảng: Nhân viên, Goal sheet, Tự đánh giá MY, L1 chấm MY, Comment, Tạo, Cập nhật, Status, Thao tác.
- Mở **Cao Minh Quân**: cột nhân viên hiện số, mức, nhận xét, file của EMP-022. Ô **Achievement (Manager)** đã điền sẵn (KPI Manual: số của nhân viên, BR-18.2; COM-03: số LMS).
- COM-03 sửa ô của L1 thành **12** → "**Tiến độ giữa năm 80% · Chưa đạt mốc giữa năm · Cả năm: 12 / 30 giờ (40%) · Gợi ý: 4B**".
- Chọn mức các KPI → **Submit rating Mid-Year** → **MY Manager-Rated**. Chuông của EMP-022: "L1 đã Submit rating Mid-Year"; EMP-022 mở menu 6 thấy cột L1 (số, mức, nhận xét, file), thanh progress theo ô của L1 (BR-17.4).

## 3. Comment chung và theo KPI (2 phút, TS-09.1, BR-16)
- **Phan Trọng Nghĩa (EMP-039, C02)** → menu 6: ACA-01 có 2 comment (L1 Hoàng Gia Huy, nhân viên trả lời); **Comment chung** có L1, Campus HR Võ Phương Thảo, nhân viên. Mỗi comment ghi tên, role, giờ; không có nút Yes / No; status không đổi.
- L1 đã chọn **3B** cho ACA-01 (khác gợi ý) kèm nhận xét, nhân viên thấy sau khi L1 Submit.
- **Võ Phương Thảo (EMP-041, Campus HR C02)** → **3. Employee Goal Setting** → GS-2026-039 → tab **Mid-Year**: phần chấm chỉ xem, comment được. Viết một comment chung → chuông của Nghĩa và thầy Huy (người trong cuộc, decision 0026 B2).
- Thử Campus HR C01 mở goal sheet của Campus HR khác (`/goal-setting/GS-2026-075?tab=mid-year`): không mở được (BR-36.9).

## 4. Hệ thống đóng Mid-Year (1 phút, TS-31.1, BR-43)
- Scenario **`S-TS31`** (01/08/2026). **Huỳnh Minh Châu (EMP-038)** → menu 6: chip đỏ **Mid-Year chưa hoàn tất**, dải báo "Mid-Year đã đóng ngày 31/07/2026 · Comment mở tới hết 30/09/2026", nút Lưu nháp tắt kèm lý do.
- **Hoàng Gia Huy (EMP-037)** → menu 5: thẻ đỏ "Mid-Year chưa hoàn tất 1"; Vũ Thùy Dung (tự đánh giá 25/07, L1 chấm 30/07) **MY Completed** không cờ.
- **Trương Hồng Nhung (EMP-050, Campus HR C03)** → menu 3 → GS-2026-048 → tab Thông tin: Người Submit **Hệ thống nộp thay** (BR-43.6); tab History "Đóng Mid-Year".
- Demo tools đẩy ngày tới **01/10/2026**: comment khóa ("Comment đã khóa từ 01/10/2026"), chỉ xem.

## 5. Backup làm thay và Demo tools (1 phút, BR-45.2)
- Scenario **`S-MY2026`**, Demo tools → **HRMS giả lập** → "EMP-037 nghỉ việc". **Phạm Văn Toàn (EMP-036)** → menu 5: 3 người với chip "**Làm thay cho Hoàng Gia Huy**"; comment / chấm của thầy Toàn ghi "L1 Manager · Làm thay cho Hoàng Gia Huy".
- Demo tools → **Achievement giả lập**: ghi số cho một KPI Automation (ví dụ COM-03 của một giáo viên), bấm **Đồng bộ Mid-Year**: ô nào bên đó đã tự sửa hoặc đã Submit thì không bị ghi đè (BR-18.1).

# Kịch bản demo INC-6 Mid-Year (menu 5, 6 và tab Mid-Year của menu 3, 10 - 12 phút; cập nhật theo CR-026)

Cho BA lead xem sau increment INC-6. Nhân viên tự đánh giá giữa năm, L1 đánh giá, mọi người comment chung và theo KPI; hệ thống nhắc hạn, tự đóng Mid-Year hết 31/07 và nộp mục tiêu thay cho người chưa nộp. Mid-Year chỉ để định hướng, không tính điểm (BR-33.2). Chu kỳ 2025 (đã đóng) có sẵn Mid-Year của 43 người.

## Chuẩn bị (1 phút)
- Double-click `Chạy Demo PMS.bat`. Xem từ xa: bản xem web (artifact, chỉ xem).
- Scenario dùng trong demo (Demo tools → Scenario):
  - **`S-MY2026`** (01/07/2026): Mid-Year đang chạy. 38 người đã tự đánh giá (06/06 - 19/06), L1 đã đánh giá 20 người; **EMP-022 chưa tự đánh giá** (để demo TS-36.1); EMP-038, EMP-040 chưa tự đánh giá (TS-31.1); EMP-031, EMP-032 chưa nộp mục tiêu. Comment TS-09.1 ở C02, có trả lời tới tầng 3 (TS-09.2), một comment kèm ảnh (TS-09.4) và cảm xúc (TS-09.3), Tổng kết của EMP-039 và L1 của anh (TS-42). Số của LMS cho COM-03 của EMP-022 = 15 giờ.
  - **`S-MYCLOSE2026`** (01/08/2026): Mid-Year đã đóng; 43 goal sheet Mid-Year Completed, 3 người có cờ "Mid-Year chưa hoàn tất".
  - **`S-TS31`** (01/08/2026): như trên nhưng EMP-048 (C03) chưa nộp mục tiêu tới 31/07 (TS-31.1).

## 1. Nhân viên tự đánh giá (4 phút, SP5, TS-36.1, BR-17)
- Scenario **`S-MY2026`**. Đăng nhập **Cao Minh Quân (EMP-022)** → **6. My Appraisal Rating & Review**: bộ chọn chu kỳ góc phải (**Appraisal Year 2026**), badge **Goal Submitted** (xanh dương), tab **Mid-Year** / **Year-End**.
- **Thanh hạn** xanh dương "Hạn đánh giá Mid-Year" (ba dòng: tự đánh giá trước 20/06, L1 đánh giá trước 15/07, Submit được tới hết 31/07; bấm **X** thì ẩn, nút **Xem hạn** ở đầu màn hiện lại), rồi **thanh bước** "Tự đánh giá → L1 đánh giá → Hoàn tất" (bước đang chờ viền Rose kèm hạn để nhắc 20/06, 15/07; bước cuối "Đóng 31/07/2026"). Hàng dưới: thanh "Đã đánh giá 0 / 11 KPI", nút **Comment** (badge số), nút **Submit tự đánh giá**.
- Tab **KPI (11)**: bảng KRA (5 KRA, mở một dòng ra bảng KPI: Target, Achievement (Emp.), Achievement (Manager), Tự đánh giá, L1 đánh giá, Comment; không có cột Tiến độ). Cột L1 ghi "L1 chưa đánh giá" (BR-36.7).
- **Double-click** một dòng KPI (hoặc bấm tên, hoặc ⋮ → **Đánh giá**): drawer rộng 896 px trượt từ phải. Khung **KRA** đóng sẵn (bấm thì mở: tên, mã, Trọng số KRA, mô tả, Số KPI); khung **KPI** mở sẵn, mỗi nhóm thông tin một dòng. KPI **COM-03** (Cộng dồn, Automation): ô Achievement (Emp.) đã có **15 giờ** từ LMS; khối Progress có thanh to "100%" và mỗi ý một dòng: "**Tiến độ giữa năm: 100%**", "**Mốc giữa năm: Đạt**", "**Cả năm: 15 / 30 giờ (50%)**" (BR-17.5, BR-17.6). Dòng "Rubric đánh giá" ghi **Default** hoặc **Customized** kèm nút **Xem**. Khối **Tự đánh giá** có ô chọn mức, ngay dưới là "Mức gợi ý: 3A · Meets Expectations". Khối **L1 đánh giá** nền tím nhạt ghi "L1 chưa đánh giá".
- KPI **ACA-01**: gõ **80** → "Progress 100%", chọn mức **3A** → thẻ mức hiện mô tả; tab "Đánh giá" có dấu ✓ xanh. Bấm **Sau ›**: tự lưu nháp ("Đã lưu nháp ACA-01") rồi sang KPI 2 / 11; **‹ Trước** quay lại thì số vừa nhập còn đó.
- ACA-02 gõ một số rồi bấm **Hủy**: hộp "Bỏ thay đổi chưa lưu?". Chọn mức khác gợi ý mà chưa ghi nhận xét rồi **Submit** → dòng KPI đó tô đỏ nhạt "Cần nhận xét" (DR-18); bấm vào mở đúng KPI. Nhận xét chữ thường, đếm 0 / 1000 (decision 0026 B3).
- **Tài liệu**: "Tải file" một file PDF (≤ 5 MB; file .exe bị chặn kèm lý do, BR-46.3).
- Tab **Tổng kết** (BR-47): 5 ô (Thành tích nổi bật, Điểm mạnh, Khó khăn gặp phải, Cần cải thiện, Kế hoạch nửa cuối năm), tải một file, **Lưu**; thẻ "L1 đánh giá" ghi "L1 chưa đánh giá"; bảng **Kết quả Mid-Year** chỉ có chip mức, dưới bảng "Điểm tổng tính ở Year-End".
- **Submit tự đánh giá** → hộp xác nhận → badge **Self Rated** (vàng hổ phách), phần tự đánh giá (KPI và Tổng kết) khóa.

## 2. L1 đánh giá (2 phút, SP6, TS-36.2, TS-42.2)
- **Lâm Thị Thu (EMP-020)** → **5. Team Appraisal Review**: thẻ lọc **Tất cả / Chờ tự đánh giá / Chờ tôi đánh giá / Đã đánh giá**; bảng: Nhân viên, Goal sheet, Tự đánh giá, L1 đánh giá, Comment, Tạo, Cập nhật, Status (Self Rated, Manager Rated...), Thao tác. **Double-click** một dòng mở trang đánh giá của người đó.
- Mở **Cao Minh Quân**: cột nhân viên hiện số, mức, nhận xét, file của EMP-022; tab **Tổng kết** hiện phần của EMP-022 (2 ô và file). Ô **Achievement (Manager)** đã điền sẵn (KPI Manual: số của nhân viên, BR-18.2; COM-03: số LMS).
- COM-03 sửa ô của L1 thành **12** → "**Tiến độ giữa năm: 80%**", "**Mốc giữa năm: Chưa đạt**", "**Cả năm: 12 / 30 giờ (40%)**", "Mức gợi ý: 4B" dưới ô chọn mức.
- Chọn mức các KPI (lưu từng KPI hoặc Sau ›), điền **Điểm mạnh**, **Cần cải thiện** ở tab Tổng kết → **Submit đánh giá Mid-Year** → **Manager Rated** (tím). Chuông của EMP-022: "L1 đã Submit rating Mid-Year"; EMP-022 mở menu 6 thấy cột L1 (số, mức, nhận xét, file), thanh progress theo ô của L1 (BR-17.4) và phần Tổng kết của L1; Campus HR C01 cũng thấy từ lúc này.

## 3. Comment kiểu mạng xã hội: trả lời 3 tầng, file và cảm xúc (4 phút, TS-09.1, TS-09.2, TS-09.3, TS-09.4, BR-16)
- **Phan Trọng Nghĩa (EMP-039, C02)** → menu 6 → nút **Comment** (drawer): bộ lọc **Tất cả / Comment chung / từng KPI**. Mỗi comment có avatar chữ cái, tên, role, giờ, bong bóng; không có nút Yes / No; status không đổi.
- Comment ACA-01 của L1 Hoàng Gia Huy có chuỗi trả lời **3 tầng**: Nghĩa trả lời (tầng 1), thầy Huy trả lời tiếp (tầng 2), Nghĩa trả lời tiếp (tầng 3), rồi thầy Huy trả lời câu tầng 3 thì câu mới vẫn nằm ở **tầng 3** và có dòng nhỏ "**trả lời Phan Trọng Nghĩa**" (đây không phải gắn tên, không gửi thông báo riêng; BR-16.5). Mỗi tầng thụt 40 px, đường kẻ dọc nối các câu. Bấm **Trả lời** → ô mở ngay dưới câu đó, dòng "Đang trả lời Hoàng Gia Huy ×", Ctrl + Enter để gửi. Chip **ACA-01** mở drawer của KPI đó ở tab Comment.
- **Comment kèm file** (TS-09.4, BR-16.7): comment "Em gửi thầy ảnh lịch dự giờ…" của Nghĩa có **ảnh nhỏ** ngay trong bong bóng (bấm mở ảnh to). Tự gửi một comment: nút **Ảnh** (JPG / PNG) và **Tệp** (PDF, Word, Excel, PowerPoint), file chọn hiện thành ảnh nhỏ / chip có nút ×, đếm "2/5 file". Thử file thứ 6, file trên 5 MB, file .zip → bị chặn ngay kèm lý do và comment không được lưu. Comment phải có chữ hoặc ít nhất 1 file.
- **Cảm xúc**: bấm "Cảm xúc" → 5 biểu tượng (Thích, Yêu thích, Hoan hô, Wow, Buồn); chọn một, bấm lại thì bỏ, chọn loại khác thì đổi. Góc bong bóng hiện tối đa 3 biểu tượng và tổng, bấm xem ai thả gì. Cảm xúc không gửi thông báo, không tính vào số comment (BR-16.6).
- L1 đã chọn **3B** cho ACA-01 (khác gợi ý) kèm nhận xét, nhân viên thấy sau khi L1 Submit.
- **Võ Phương Thảo (EMP-041, Campus HR C02)** → **3. Employee Goal Setting** → GS-2026-039 → tab **Mid-Year**: phần đánh giá chỉ xem, comment, trả lời và thả cảm xúc được. Viết một comment chung → chuông của Nghĩa và thầy Huy (người trong cuộc, decision 0026 B2); thả cảm xúc thì không ai nhận thông báo.
- Thử Campus HR C01 mở goal sheet của Campus HR khác (`/goal-setting/GS-2026-075?tab=mid-year`): không mở được (BR-36.9).

## 4. Hệ thống đóng Mid-Year (1 phút, TS-31.1, BR-43)
- Scenario **`S-TS31`** (01/08/2026). **Huỳnh Minh Châu (EMP-038)** → menu 6: chip đỏ **Mid-Year chưa hoàn tất**, dải chữ "Mid-Year đã đóng ngày 31/07/2026 · Comment mở tới hết 30/09/2026" (không còn thanh hạn), nút Submit tắt kèm lý do.
- **Hoàng Gia Huy (EMP-037)** → menu 5: thẻ đỏ "Mid-Year chưa hoàn tất 1"; Vũ Thùy Dung (tự đánh giá 25/07, L1 đánh giá 30/07) **Mid-Year Completed** (xanh lá) không cờ.
- **Trương Hồng Nhung (EMP-050, Campus HR C03)** → menu 3 → GS-2026-048 → tab Thông tin: Người Submit **Hệ thống nộp thay** (BR-43.6); tab History "Đóng Mid-Year".
- Demo tools đẩy ngày tới **01/10/2026**: comment khóa ("Comment Mid-Year đã khóa từ 01/10/2026 ...: chỉ xem"), không còn ô viết, nút Trả lời, nút Cảm xúc.

## 5. Backup làm thay và Demo tools (1 phút, BR-45.2)
- Scenario **`S-MY2026`**, Demo tools → **HRMS giả lập** → "EMP-037 nghỉ việc". **Phạm Văn Toàn (EMP-036)** → menu 5: 3 người với chip "**Làm thay cho Hoàng Gia Huy**"; comment / đánh giá / Tổng kết của thầy Toàn ghi "L1 Manager · Làm thay cho Hoàng Gia Huy".
- Demo tools → **Achievement giả lập**: ghi số cho một KPI Automation (ví dụ COM-03 của một giáo viên), bấm **Đồng bộ Mid-Year**: ô nào bên đó đã tự sửa hoặc đã Submit thì không bị ghi đè (BR-18.1).

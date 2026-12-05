# 0030 - Chốt Q1 - Q4 của INC-8, câu hỏi Calibration_Pool, kế hoạch merge PR #3 và tiêu chí INC-9 | 03/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 03/12/2026, trả lời 5 câu hỏi mở của PR #3 (mục "Câu hỏi mở chờ BA lead" trong `docs/PROGRESS.md` trên branch `quochung`). Số 0029 đã được PR #4 dùng (chưa chốt), nên file này lấy số 0030.

## A. Lời gốc
- **A1 (Q1 + câu Calibration_Pool):** "như bro recommended -> sheet chỉ là sample còn lúc demo thì còn tuỳ vào tình huống thao tác / script sẵn chứ ko ép gì nhé (risk break functional flow)".
- **A2:** "ko cần viết cái câu của bro vào báo cáo đâu (cái sheet hiện tại bro đang làm là over gòi vì ban đầu tui chỉ cần cái sheet đó chứa các master data only thôi ha ha)".
- **A3 (Q2, Q3, Q4):** "chốt như bro recommended".
- **A4 (PR #3):** "a Hưng Tăng làm vượt quyền cho phép vì tui yêu cầu due to deadline gấp --> tui plan sau khi feedback INC-6 cho bro sửa done gòi -> merge code dô main để bro sửa tiếp INC-7 theo INC-6 cho consistent 1 vài chỗ về UI/UX if required (INC-8 thì là normalization thì tui đã đưa sample UI trước đó cho anh Hưng Tăng gòi)".
- **A5 (INC-9):** "INC-9 thì chỉ cần thoả điều kiện là (1) intuitive, clear và creative về UI/UX & (2) đảm bảo meaningful and accurate data visualization là ổn chứ tui sẽ ko review gì nhiều INC-9".
- **A6:** "tui vẫn chưa xem demo của cả 3 phần (INC-7a & b và INC-8)"; "protect main lun nhé"; "lời mời của 26848079-huy ignore cx được".

## B. Quyết định
- **B1 Q1 + Calibration_Pool (A1, A2):**
  - Số liệu chuẩn hóa trong demo tính từ dữ liệu thật của scenario. Không ép dữ liệu demo khớp sheet Calibration_Pool, vì ép sẽ phá các tình huống ngoại lệ (TS-18.1, TS-32.1).
  - Ví dụ pool C01 trong demo có điểm trung bình 6.58 (sheet 6.76) vì EMP-027, EMP-074 bị 5B phần tự đánh giá; pool C04 còn 5 người vì EMP-059 chưa có L1 đánh giá. Mức gợi ý 5 pool vẫn như sheet.
  - Không ghi câu giải thích chênh lệch này vào báo cáo. Sheet Calibration_Pool chỉ là dữ liệu mẫu; không sửa docx / xlsx.
- **B2 Q2 (A3):** giữ nút ↑ ↓ trên Final Rating ở menu 4 như docx. Mỗi lần bấm đổi mức riêng của người đó một bước 5% trong khoảng −15% … +15% và bắt buộc ghi lý do.
- **B3 Q3 (A3):** sau publish, L1 và Campus HR thấy điểm sau chuẩn hóa dạng số lẻ (ví dụ EMP-022: 6.5943 cạnh 2B), có nhãn "Điểm sau chuẩn hóa" (DR-14). Nhân viên vẫn chỉ thấy mức (BR-36.5).
- **B4 Q4 (A3):** giữ tab "Lịch sử chuẩn hóa" trong menu 4. Không thêm menu.
- **B5 Quy trình PR #3 (A4):**
  - BA lead chấp nhận việc Quốc Hưng làm cả INC-7b và INC-8 do hạn gấp.
  - Thứ tự: BA lead gửi góp ý INC-6 → agent của BA lead sửa xong → merge PR #3 vào `main` → agent của BA lead chỉnh INC-7 cho thống nhất giao diện với INC-6 nếu cần.
  - INC-8 đã theo UI mẫu BA lead gửi Quốc Hưng.
  - BA lead chưa xem demo INC-7a, INC-7b, INC-8.
- **B6 INC-9 (A5):** đạt khi (1) giao diện dễ hiểu, rõ ràng, sáng tạo và (2) biểu đồ, số liệu có ý nghĩa và chính xác. BA lead không review sâu INC-9.
- **B7 Repo (A6):**
  - Nhánh `main` có ruleset "Protect main" (03/12/2026): không xóa, không force push. Chỉ chủ repo (admin) được cập nhật `main`; thành viên mở PR, BA lead merge.
  - Lời mời 26848079-huy để nguyên, không xử lý.

## C. Bổ sung cùng ngày (03/12/2026)
- **A7 (decision 0029 của PR #4):** "tui ko chốt gì với anh Huy cả"; sau khi nghe giải thích: "tui đồng ý với đề xuất từ anh Huy nhé bro".
- **A8 (script demo):** "chỉ cần đảm bảo là có các script demo straightforward toàn bộ flow của cả appraisal year mà ko dính phải exception / edge cases nào là được (mỗi script chừa 1 hoặc 2 người cần review để demo cho cô "Cao Thị Nhạn" - giảng viên của tui thấy thôi là được)"; sau khi nghe cách hiểu: "bro hiểu đúng ý tui về script demo straightforward happy case gòi đó -> khi nào mọi thứ thỏa thì triển đi nhé bro".
- **B8 Phạm vi cảnh báo Dashboard (A7):**
  - BA lead đồng ý nội dung decision 0029 / CR-027 của PR #4: ở Overview và D7, cảnh báo lệch guideline tính trên những người người xem được phép xem. Corporate HR: cả 43 người; Campus HR Quách Thị Phương (EMP-027) ở C01: 16 người (bỏ 3 goal sheet của Campus HR, BR-36.9); L1: team của mình.
  - Decision 0029 lúc Huy viết chưa có lời BA lead. Khi merge PR #4, agent của BA lead ghi thêm lời gốc A7 vào 0029, rồi đồng bộ câu BR-27.2 (xlsx) và docx mục 5.1.1 theo CR-027 qua `_build_scripts`, sau đó cập nhật spec theo quy trình drift.
- **B9 Script demo trọn năm (A8):**
  - Mỗi mốc của chu kỳ (tạo chu kỳ → giao mục tiêu → Mid-Year → Year-End → L1 đánh giá → chuẩn hóa → công bố) có một script đi thẳng, không dính ngoại lệ / edge case.
  - Mỗi script chừa 1 - 2 người chưa làm bước của mốc đó để BA lead thao tác trực tiếp khi demo cho giảng viên.
  - Làm sau khi CR-028 (góp ý INC-6) xong và PR #3 đã merge vào `main` (cần code INC-7, INC-8). Đây là phần P5 (TS-01.1 EMP-022, TS-02.1 EMP-029).

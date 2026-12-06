# 0035 - Góp ý INC-8: publish bằng popup xác nhận, bell curve 3 đường, tab Cài đặt, chữ "campus" | 06/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 06/12/2026 khi xem INC-8 trên bản deploy từ `main` (a4d362e), kèm 3 ảnh (thanh tab menu 3 có nút "Xem hạn" nằm riêng dưới khung bước; lịch sử chuẩn hóa của EMP-034 (+5 %, −15 %, +15 %) ra 3B; bảng Calibration Board campus C01 với thanh "Chưa publish được", thẻ mức và bell curve). Opus soát BR và trả lời cùng ngày; BA lead duyệt: "okay các đề xuất của bro are all good nhưng tui có vài yêu cầu nhỏ … còn lại okay gòi --> triển đi bro / make no mistake". Việc cụ thể: `docs/change_requests/CR-033.md`. Số 0035 / CR-033 chưa ai dùng.

## A. Lời gốc (rút gọn, giữ chữ của BA lead)
- **A1 Menu 3:** "nút nhắc hạn còn nằm trước thanh progress bar … rà gòi update giúp tui".
- **A2 Đóng chu kỳ:** "tại sao lại có nút đóng chu kỳ ở đây vậy … chu kỳ ở đây tự động close khi corp hr publish mà nhỉ? hay tui nhớ sai". Sau khi Opus trích Q-06: "okay giữ nguyên nút đóng chu kỳ ở menu 8.2".
- **A3 Logic chuẩn hóa:** (a) "tui nhớ là đã chốt scale up down tính từ điểm gốc"; (b) "đơn vị người mà để số thập phân … phải để số nguyên"; (c) "cho publish luôn cũng được … chỉ cần khi publish thì hiển thị popup xác nhận kèm số lượng emp chưa normalize / no change". Duyệt đề xuất: "okay với đề xuất và khi thiết kế cái popup nhớ đừng nhét 1 dòng nha bro --> if possible thì ưu tiên tách dòng các ý để dễ nhìn".
- **A4 Bell curve:** "lúc chưa normalize anyone thì lại ko hiển thị cái line xanh lá cho Actual"; "label … to và rõ hơn và thêm khoảng cách". Duyệt: "tên nhãn update lại thành "Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm)" và ensure với tui đường actual luôn vẽ trên cùng ở đây là vẽ đè lên đường final post norm khi chưa normalize gì -> còn khi view sau publish mà ko có normalize gì (no change) thì hãy vẽ final post norm đè lên".
- **A5 Settings:** "phải place as a nav tab … ordering là Bảng chuẩn hóa (đổi tên từ calibration board) > Cài đặt chuẩn hóa > Lịch sử chuẩn hóa".
- **A6 Bộ chọn và chữ "pool":** "appraisal year thì là năm mà campus thì là pool … follow theo [menu 3] cho consistent". Duyệt: "tài liệu nghiệp vụ ở đây là nội bộ (như file master data & định hướng) chứ lúc làm báo cáo thì vẫn dùng chuẩn campus chứ đừng dùng pool gây khó hiểu cho cô".
- **A7 Thẻ từng mức:** lệch khi xem trên màn 15,6 / 16 inch; "Ideal (Standard)"; cùng format người · %; cần cue cho format; màu cảnh báo đậm hơn (giữ kiểu).
- **A8 Thanh "Chưa publish được":** bỏ, thay bằng popup; không liệt kê mã nhân viên, chỉ số lượng.
- **A9 Thanh lệch guideline:** icon cảnh báo cùng màu ở tab Bảng chuẩn hóa; bấm thì hiện ngay dưới hàng tab (như thanh nhắc hạn, không có nút nhắc hạn), đóng được.

## B. Quyết định
- **B1 Menu 3 (A1):** nút "Xem hạn Mid-Year / Year-End" đặt ở bên phải hàng tab của trang goal sheet (cùng hàng), không còn dòng riêng dưới khung bước. Rà mọi chỗ dùng `ReviewHeader` để không còn chỗ nào nút đứng một mình.
- **B2 Đóng chu kỳ (A2):** giữ như Q-06 (10/11/2026): publish chuyển chu kỳ sang Published; Corporate HR bấm "Đóng chu kỳ" ở menu 8.2 khi mọi campus đã publish. Không đổi gì.
- **B3 Logic tính (A3a):** đúng BR-23.1, không đổi: mỗi vòng tính lại từ điểm gốc trước chuẩn hóa. Vd EMP-034 điểm gốc 4.2 (4A), vòng cuối +15 %: 4.2 × 1.15 = 4.83 → 5 điểm = 3B (cộng dồn 3 vòng ra 4.31 = 4A). Thêm cue trên giao diện: chỗ ghi mức đã áp của một người nêu "tính từ điểm gốc 4.2000".
- **B4 Số người là số nguyên (A3b):** số người theo chuẩn = tỷ lệ chuẩn × số người của campus, làm tròn half-up về số nguyên ở mọi chỗ hiện (thẻ mức, thanh lệch, tooltip). Cách tính cảnh báo lệch (BR-27.1, so % ) giữ nguyên.
- **B5 Publish bằng popup (A3c, A8):** nút Publish luôn bấm được khi chu kỳ của campus đang ở Normalization và người xem có quyền PM-34. Bấm thì mở popup, mỗi ý một dòng:
  - Campus và số người: "19 người trong campus C01".
  - "1 người đã áp mức".
  - "18 người chưa áp mức → giữ nguyên điểm (No Change 0%)" kèm link "Xem trong bảng" (lọc bảng người theo "Chưa áp mức", không liệt kê mã).
  - Ô "Lý do giữ nguyên điểm" bắt buộc (BR-24.2), chỉ hiện khi còn người chưa áp mức.
  - Câu cuối: "Sau publish nhân viên thấy kết quả, không chuẩn hóa lại được."
  - Bấm Publish: trong cùng một lệnh, backend áp No Change 0% với lý do đó cho những người chưa áp mức (campus chưa có mức chung → áp No Change cho cả campus, một dòng lịch sử; campus đã có mức chung → áp No Change riêng cho từng người vào sau, vì mức chung không tự áp cho họ, DR-25) rồi publish. Đúng DR-25 / BR-44.4: Corporate HR chủ động áp mức có lý do trước publish; không sửa docx / xlsx / spec.
  - Còn chặn thật duy nhất (BR-44.5): còn người chờ L1 trong hạn tối đa. Khi đó popup chỉ báo "Chưa publish được" với số người và hạn (vd "2 người chưa có L1 rating · L1 còn hạn tới 15/12/2026"), nút Đóng. Backend vẫn từ chối lệnh publish trong trường hợp này.
  - Thanh "Chưa publish được" trên bảng bỏ hẳn.
- **B6 Bell curve (A4):** 3 đường, nhãn "Ideal (Standard)", "Actual (Pre Norm)", "Final (Post Norm)"; cùng tên ở thẻ mức và thanh lệch.
  - Thứ tự vẽ: trước publish, Actual vẽ trên cùng (đè Final khi trùng); sau publish, Final vẽ trên cùng (đè Actual khi trùng, vd campus No Change). Final luôn có mặt.
  - Chú thích và nhãn trục to, rõ, cách nhau rộng (chú thích 14 px, các mục cách nhau rộng; nhãn trục 13 px).
- **B7 Tab menu 4 (A5):** "Bảng chuẩn hóa" → "Cài đặt chuẩn hóa" → "Lịch sử chuẩn hóa". Tab Cài đặt hiện guideline, bảng mức, số người tối thiểu (chỉ đọc) và nút "Sửa" mở drawer cài đặt hiện có; bỏ nút Settings trên đầu trang. Tab Cài đặt xem được cả khi campus chưa mở chuẩn hóa (cài đặt là cấu hình chung).
- **B8 Bộ chọn và chữ "campus" (A6):** đầu trang menu 4 dùng đúng bộ chọn của menu 3: "Campus" ("C01 · <tên campus>") rồi "Chu kỳ" (tên chu kỳ). Mọi chữ "pool" người dùng nhìn thấy trên giao diện và trong thông báo lỗi của menu 4 đổi thành "campus". Tài liệu nội bộ (docx định hướng, xlsx master data, spec) giữ chữ "pool"; **báo cáo nộp cô dùng "campus"**.
- **B9 Thẻ từng mức (A7):**
  - 10 thẻ một hàng chỉ ở màn rất rộng (≥ 1536 px); màn 15,6 / 16 inch (1366 - 1535 px) và nhỏ hơn: 2 hàng × 5 thẻ.
  - 3 dòng cùng khuôn "số người · %": "Ideal (Standard)", "Actual (Pre Norm)", "Final (Post Norm)". Cue: số người đậm kèm chữ "người", % màu nhạt; nhãn dòng đặt trên giá trị khi thẻ hẹp để không vỡ dòng.
  - Số ở góc ghi "Lệch +35,4%".
  - Thẻ lệch guideline: cùng kiểu, đậm hơn (viền hổ phách dày / đậm hơn, nền hổ phách nhạt, chữ "Lệch" đậm), vẫn trong bảng màu.
- **B10 Thanh lệch guideline (A9):** tab "Bảng chuẩn hóa" có icon cảnh báo hổ phách kèm số mức lệch. Thanh hiện ngay dưới hàng tab (kiểu thanh nhắc hạn, không có nút nhắc), mở sẵn, có nút X để đóng, bấm icon ở tab thì mở lại. Mỗi mức lệch một dòng, số nguyên, vd "2B: Ideal 2 người (12%) · Actual 9 người (47,4%) · Final 9 người (47,4%)". Câu "chỉ cảnh báo, không chặn publish" giữ (BR-27.1).
- **B11 Cách làm:** phiên sửa Opus mới thuộc session chính (clear trước khi giao); không chạy 3 skill thiết kế, tự kiểm theo `06_UI_Standard.md` mục 10; không dựng lại bản web; xong check_all INC-8 rồi push `main` (BA lead xem trên bản deploy từ `main`).

## C. Chỗ Opus tự diễn giải (BA lead soát khi xem demo)
- **C1** Popup khi campus đã có mức chung mà còn người vào sau: thêm một dòng "Mức chung đang áp: <mức> (không tự áp cho người vào sau)", để Corporate HR biết có thể Hủy và áp lại mức chung thay vì No Change.
- **C2** Lý do giữ nguyên điểm do Corporate HR gõ (không tự điền sẵn), vì BR-24.2 đòi lý do của người áp mức.
- **C3** Sau publish thẻ mức vẫn hiện đủ 3 dòng; thanh lệch vẫn hiện (chỉ đọc).

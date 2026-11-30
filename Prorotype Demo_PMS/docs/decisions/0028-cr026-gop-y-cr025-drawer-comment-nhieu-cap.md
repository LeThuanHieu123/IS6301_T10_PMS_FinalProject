# 0028 - Góp ý sau CR-025: drawer đánh giá thoáng như cũ, comment nhiều cấp có file, thanh nhắc hạn | 29/11/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead tối 29/11/2026 sau khi xem kết quả CR-025 (kèm 4 ảnh: thanh nhắc hạn, ảnh mẫu thanh thông báo, khối KRA và khối KPI trong drawer), và 4 câu trả lời cùng tối. Việc cụ thể: `docs/change_requests/CR-026.md`. CR-025 chưa đóng: CR-025 và CR-026 được review chung một lượt.

## A. Lời gốc
- **A1:** "UI/UX tuy đã cải thiện nhưng ko match 100% with my expectation".
- **A2:** ""progress" vs "tiến độ" -> sonnet xài từ consistent (có lúc việt hóa có lúc ko) nhưng cái này rà soát & sửa sau cùng khi đã done hết các INC cũng được".
- **A3:** "dải thanh dài nhắc các hạn rating như attached image cần làm nổi bật & có thể close được như attached sample UI lun".
- **A4:** "ko hiển thị progress bar ở ngoài list KRA - KPI (hiển thị điểm là đủ chứ thêm progress có thể dễ bị rối với achievement)".
- **A5:** "slide drawer cho phần rating & comment đang bị compact quá --> cần giãn thêm".
- **A6:** "Comment UI/UX cần thêm line như cái sample UI tui gửi trước đó vậy -> để dễ thấy cấp độ trả lời (allow trả lời nhiều cấp - tối đa 3) & cần allow up ảnh & file (maximum mỗi comment is the same with upload file upon rating)".
- **A7:** "phần KRA như attached image in slide drawer có thể expand được chứ ko phải fixed cứng như vậy - tương tự với KPI also (sonnet miss point này từ sample UI)".
- **A8:** "sonnet usually ko xuống dòng mà cứ nhét thành 1 dòng như attached image".
- **A9:** "sonnet bỏ bao khung kpi in slide drawer đánh giá dẫn đến việc thể hiện status ở dưới gây khó nhìn như attached image".
- **A10:** "cái description ngắn gọn ko bị truncate mà sonnet vẫn để xem thêm/thu gọn như attached image (useless vãi bro)".
- **A11:** "cái "10 mức" nữa bro -> mình chỉ có default với customized rubric thôi mà và nó còn nhét cái mức gợi ý bên canh nữa".
- **A12:** "UI cũ trước CR thì bro làm mọi thứ spacious & dễ nhìn thì tui muốn sonnet khi apply UI mới theo sample UI tui gửi với CR này cũng phải như thế".
- **A13:** "sửa xong hết theo feedback của tui rồi hẵng start reviewer with opus".
- **A14 (trả lời câu hỏi):**
  - Cấp trả lời: "Gốc + 3 tầng trả lời".
  - Rubric: "Rubric + gợi ý ở ô mức".
  - Chữ khi chưa thấy L1 ở Mid-Year: "đồng ý với recommendation từ bro nhưng phrase đổi sẽ là "L1 chưa đánh giá"".
  - Thanh nhắc hạn: "đồng ý với recommendation từ bro nhưng nhớ note lại để nhớ và màu cũng phải tuân thủ theo design system (cấn quá thì dùng màu khác nhưng đảm bảo về ý nghĩa của màu như các màu khác nhau của statuses vậy)".

- **A15 (30/11/2026, sau khi CR-026 xong):** "bây giờ ko đủ token để start review hay gì đâu bro"; "push main cho tui luôn đi nhé bro for everyone to have the latest version"; "INC-6 tạm ổn nhưng tui còn một vài feedback sẽ nhờ agents của các thành viên khác pull về gòi sửa sau theo agent and contributing rules chứ cũng ko đủ để sửa bây giờ". Câu hỏi drift: chọn "Stamp từng mục rồi push".

## B. Quyết định
- **B1 Bố cục chung (A8, A9, A12):**
  - Trong drawer, thẻ và trang chi tiết, mỗi dòng chỉ một nhóm thông tin. Nhãn nằm trên giá trị. Không nối nhiều thông tin khác loại bằng dấu "·" trên cùng một dòng.
  - Mỗi khối có khung viền riêng. Khoảng cách rộng như giao diện trước CR-025.
  - Luật "không xuống dòng khi còn chỗ" (CR-016) chỉ áp cho ô bảng.
- **B2 Drawer KPI (A5, A7, A9, A10):**
  - Rộng hơn trước. Có hai khung KRA và KPI, mỗi khung đóng / mở được như ảnh mẫu 3: KRA mặc định đóng, KPI mặc định mở.
  - Phần Tự đánh giá và L1 đánh giá nằm bên trong khung KPI, mỗi phần một khối nền nhạt.
  - "Xem thêm" chỉ hiện khi chữ thật sự bị cắt.
- **B3 Rubric (A11, A14):**
  - Thay dòng "10 mức · Xem · Mức gợi ý" bằng dòng "Rubric đánh giá: Default / Customized" kèm nút Xem.
  - Mức gợi ý (DR-18) chỉ hiện dưới ô chọn mức, trong khối của bên đang đánh giá.
- **B4 Bảng KRA - KPI (A4):**
  - Bỏ cột Tiến độ. Thanh progress chỉ còn trong drawer.
  - Thanh "Đã đánh giá x/y KPI" ở đầu trang vẫn giữ, vì nó đếm số KPI đã đánh giá chứ không phải tiến độ KPI.
- **B5 Comment (A6, A14):**
  - Comment gốc cộng tối đa 3 tầng trả lời. Trả lời một câu ở tầng 3 thì câu mới nằm ở tầng 3, có dòng nhỏ "trả lời <tên>" (không phải gắn tên @, không gửi thông báo riêng).
  - Có đường kẻ nối các tầng như ảnh mẫu 10.
  - Comment và câu trả lời kèm được ảnh và file theo BR-46.3: tối đa 5 file mỗi comment, mỗi file tối đa 5 MB, cùng loại file. Comment phải có chữ hoặc ít nhất 1 file. File gửi cùng comment, sau đó không thêm / xóa.
  - Đây là luật nghiệp vụ mới (BR-16.5 sửa, BR-16.7 mới), nên docx / xlsx lên bản 23 trước khi code.
- **B6 Chữ khi nhân viên chưa thấy phần của L1 (A14):**
  - Mid-Year ghi "L1 chưa đánh giá".
  - Year-End giữ "Hiện sau khi công bố".
  - Sửa BR-36.7 ở bản 23.
- **B7 Thanh nhắc hạn (A3, A14):**
  - Dùng thành phần chung `NoticeBanner`: icon, tiêu đề đậm, mỗi hạn một dòng, nút X để đóng. Đã đóng thì có nút "Xem hạn" để mở lại.
  - Màu theo nghĩa, giống màu status: xanh dương là thông tin / nhắc hạn, hổ phách là cảnh báo, đỏ là lỗi / chặn.
  - Giá trị màu nằm một chỗ. `06_UI_Standard.md` ghi đây là ngoại lệ có cùng nghĩa với luật "màu trạng thái chỉ cho trạng thái".
  - Áp ngay ở màn Mid-Year (menu 3, 5, 6).
- **B8 Việc để dọn cuối, sau increment cuối (A2, A14).** Ghi ở `docs/PROGRESS.md` mục "Dọn giao diện cuối":
  - thống nhất "Progress" / "Tiến độ";
  - đổi các dải ghi chú khác trong hệ thống sang `NoticeBanner`, màu theo nghĩa.
- **B9 Review (A13):** sửa xong CR-026 mới mở một session reviewer Opus mới, review chung CR-025 và CR-026.
- **B10 Chưa review (A15):** chưa mở reviewer cho CR-025 + CR-026 vì hết token tuần. B9 để lại, làm khi BA lead cho.
- **B11 Drift (A15):** BA lead cho stamp 95 ref đang chờ (spec đổi theo docx / xlsx bản 22 và 23 của CR-025, CR-026). Stamp từng ref có lý do, không `--stamp-all`.
- **B12 Git (A15):** đẩy toàn bộ lên `main` để cả nhóm có bản mới nhất. Góp ý INC-6 còn lại do agent của các thành viên làm theo `AGENTS.md` / `CONTRIBUTING.md`.

## C. Chỗ Opus tự quyết (BA lead xem lại khi duyệt)
- **C1:** Comment phải có chữ hoặc ít nhất 1 file. Comment chỉ có ảnh vẫn gửi được, giống mạng xã hội.
- **C2:** File của comment lưu ở bảng riêng `comment_attachment`. File không tính vào giới hạn 5 file của KPI. Ai xem được comment thì xem và tải được file.
- **C3:** Thanh nhắc hạn đã đóng được nhớ theo từng người, từng goal sheet và từng đợt, ngay trên trình duyệt.
- **C4:** Ba câu hỏi Sonnet nêu ở điểm dừng 2 của CR-025:
  - Mô tả KPI đọc từ library hiện hành: chấp nhận.
  - Lời gốc của BA lead ở `00_SDLC_Plan.md` mục 13: trả lại nguyên văn.
  - Câu lỗi chuyển status: dùng tên hiển thị.

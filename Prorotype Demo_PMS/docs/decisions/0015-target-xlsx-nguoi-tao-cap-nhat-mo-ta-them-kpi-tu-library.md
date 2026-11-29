# 0015 - Target mẫu trong xlsx, nút Tạo KPI, người / thời gian tạo và cập nhật, Mô tả có định dạng, nút quay lại, tab KRA & KPI và popup thêm KPI từ library | 20/11/2026 | Đã chốt

Bối cảnh: BA lead xem CR-014 (bản xem web bản 5). Bro trả lời câu hỏi điền target trong xlsx và góp thêm 6 ý về màn hình, kèm 6 ảnh UI mẫu (danh sách KRA có nút New KPI, đầu trang chi tiết có mũi tên quay lại, tab KRA & KPI có 2 thẻ số và nút Add KRA & KPIs, popup chọn KPI từ library 2 bước).

## A. Lời gốc của BA lead (20/11/2026)

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Điền target của ACA-06, COM-04 trong xlsx mẫu | > "chốt fill in the target for ACA-06 and COM-04 in the sample xlsx lun nhé -> cho sau này khỏi mismatches nữa" | B1; CR-015 mục 1 |
| A2 | Nút Tạo KPI cạnh trái nút Tạo KRA ở 2.1; form chọn KRA | > "ở trang list KRA-KPI library cần nút "Tạo KPI" đứng cạnh bên trái nút "Tạo KRA" nữa nha bro -> khi click nút này thì vẫn ra form tạo KPI chỉ có điều user phải chọn KRA" | B2; CR-015 mục 2 |
| A3 | Đưa lại người / thời gian tạo, cập nhật vào bảng, bộ lọc và form; hệ thống tự ghi như field mã | > "nên mang lại cột "thời gian tạo" / "thời gian cập nhật" và cột "người tạo" / "người cập nhật" luôn nhé -> bổ sung vào filter luôn vì cái này vẫn mang lại value cho user (make it consistent across form & table / list) -> vì người / thời gian tạo / cập nhật sẽ được hệ thống tự ghi nhận sau khi lưu thành công -> behavior của mấy field này như các field "mã" vậy" | B3; CR-015 mục 3 |
| A4 | Thiếu field Mô tả / Ghi chú; có trình soạn chữ định dạng; không bắt buộc | > "bro vẫn thiếu field data cho "mô tả" / "ghi chú" --> cái này là sai sót basic luôn đấy bro; và field "mô tả" / "ghi chú" này tích hợp thêm cái rich text editor hoặc cái gì tương tự nữa nhé (field này optional)" | B4; CR-015 mục 4 |
| A5 | Nút quay lại ở mọi trang chi tiết | > "khi navigate back and forth vào ra template, KRA details, KPI details, etc ... thì luôn cần cái icon button "back" như sample UI tui attach" | B5; CR-015 mục 5 |
| A6 | Tab KRA & KPI: 2 thẻ số, danh sách giống 2.1, mỗi KPI có nút Xem rubric | > "tab "KRA & KPI" trong template details cần có 2 card thống kê để cho dễ track và cái UI cho list cũng cần consistent như list của KRA - KPI library (khác ở chỗ mỗi KPI có thêm nút "View" để view trực tiếp được rubric của nó)" | B6; CR-015 mục 6 |
| A7 | Thêm KRA - KPI ngay ở tab, không qua Sửa, bằng popup lớn | > "tab "KRA & KPI" trong template details cần có thêm luồng add KRA - KPI directly mà ko cần thông qua edit như các sample UI tui attach nữa nhé (popup bự chứ ko phải side drawer)" | B7; CR-015 mục 7 |

## B. Quyết định

- **B1 (A1): xlsx bản 16.1.** Sheet KPI_Library điền Target: ACA-06 = **80** (điểm / 100), COM-04 = **4** (sự kiện), khớp Data_Dictionary (target bắt buộc). Chỉ xlsx đổi; docx giữ bản 16 (docx không ghi target của 2 KPI này). Dùng số 16.1, không dùng 17, vì bản 17 đã hủy ở decision 0014. Prototype bỏ phần tự điền khi nạp dữ liệu (CR-014 mục 2), nay đọc thẳng từ xlsx.
- **B2 (A2):** 2.1 có nút viền **Tạo KPI** bên trái nút **Tạo KRA**. Bấm thì mở form tạo KPI như cũ, ô **KRA \*** để trống cho người dùng chọn (chỉ KRA Active, CR-014 diễn giải 2). Nút "Tạo KPI" trong KRA đang mở vẫn giữ, KRA chọn sẵn.
- **B3 (A3): người tạo, thời gian tạo, người cập nhật, thời gian cập nhật** của KRA, KPI, template, policy, chu kỳ, tài khoản; thiết lập thông báo chỉ có phần cập nhật (danh mục cố định, không ai tạo):
  - Hệ thống ghi khi lưu thành công: lưu lần đầu ghi cả 4; mỗi lần người dùng lưu hoặc đổi status sau đó ghi lại người / thời gian cập nhật. Việc hệ thống tự chạy (job chuyển giai đoạn) không đổi "cập nhật", vẫn có ở History.
  - Bảng: 2 cột **Tạo** và **Cập nhật**, mỗi ô 2 dòng: thời gian rồi tên người. Bộ lọc thêm Người tạo, Tháng tạo, Người cập nhật, Tháng cập nhật.
  - Form: 4 ô chỉ đọc như ô mã; bản ghi mới ghi "Hệ thống tự ghi khi lưu". Trang chi tiết: dòng Tạo, Cập nhật lần cuối ở tab Thông tin và trên đầu trang.
  - Data_Dictionary chỉ có `created_by / updated_by / updated_at` của Appraisal Policy và `updated_by` của Notification Setting. Các cột còn lại là field prototype (`physical_overrides.yaml`), không đổi xlsx.
- **B4 (A4): Mô tả / Ghi chú có định dạng** (đậm, nghiêng, gạch chân, danh sách chấm, danh sách số), đếm số ký tự chữ:
  - Thêm: KRA **Mô tả** (tối đa 1.000 ký tự), chu kỳ **Mô tả** (1.000), tài khoản **Ghi chú** (500). Đều không bắt buộc; là field prototype.
  - Đổi sang có định dạng: Mô tả của KPI (500, vẫn bắt buộc theo Data_Dictionary), template (1.500), policy (500).
  - Hệ thống chỉ giữ 5 kiểu định dạng trên; mọi thứ khác (liên kết, ảnh, mã lệnh) bị bỏ khi lưu.
- **B5 (A5):** mọi trang chi tiết (template, KRA, KPI, policy, chu kỳ) có nút ← trước tên. Bấm thì về trang vừa mở trước đó (ví dụ từ template mở KPI rồi bấm ← là về template); mở thẳng bằng đường dẫn thì về danh sách. Dưới tên là một dòng: mã · version (nếu có) · Cập nhật lần cuối. Thanh breadcrumb ở trang chi tiết bỏ (org chart 7.1 giữ). KRA có trang chi tiết mới.
- **B6 (A6): tab KRA & KPI** của template: 2 thẻ số (Số KRA; Số KPI và tổng trọng số KRA), bảng KRA giống 2.1 (mở KRA ra thẻ KPI, 2 thẻ một hàng). Mỗi thẻ KPI có trọng số, target, rubric và nút **Xem** mở rubric 10 mức của KPI đó.
- **B7 (A7): nút Thêm KRA & KPI** trên tab (Corporate HR, template Draft / Revoked), mở **popup lớn 2 bước**: (1) chọn KPI từ library theo KRA, (2) nhập trọng số rồi Xác nhận thêm. Lưu như nút Lưu của form Sửa: cùng các bước kiểm của backend.
- Chi tiết từng mục ở `docs/change_requests/CR-015.md`.

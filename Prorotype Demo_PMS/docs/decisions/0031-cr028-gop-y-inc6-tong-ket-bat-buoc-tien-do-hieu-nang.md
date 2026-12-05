# 0031 - Góp ý INC-6 ngày 03/12: Tổng kết bắt buộc, khối tiến độ, comment, hiệu năng | 03/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 03/12/2026 (9 ý, kèm 4 ảnh: khung comment mẫu có nút tải file, ba khối Progress trong drawer đánh giá). Ảnh để ngoài repo: `../../_build_scripts/ref_ui/inc6_gop_y_0312/`. Việc cụ thể: `docs/change_requests/CR-028.md`. Số 0029 và CR-027 đã có PR của thành viên dùng (chưa chốt), số 0030 do session chính dùng, nên file này lấy số 0031.

Theo decision 0030 B5: sửa xong góp ý INC-6 này thì session chính mới merge PR #3 (INC-7, INC-8) vào `main` và chỉnh INC-7 cho thống nhất với INC-6.

## A. Lời gốc
- **A1:** "cái thanh progress bar là ý tưởng tốt để biết nhanh rating progress nhưng hiện tại về UI/UX đang khá xấu, ko nổi bật và placement ko tốt -> bro dựa vào các skills UI/UX installed để improve nhé".
- **A2:** "all data fields trong tab tổng kết đều là mandatory field hết nha bro --> hiện tại ko bắt required và để NULL các data fields này đang là sai critical".
- **A3:** "ui/ux cho data fields trong tab tổng kết để tách dòng như sample UI tui đã gửi chứ 2 items 1 dòng vậy sau này fill content dô rất khó nhìn".
- **A4:** "ui/ux overall trong tab tổng kết cần cải thiện chứ nhìn khá bland".
- **A5:** "trong phần comment, khung type comment cần bao luôn các option cho upload như sample UI từ facebook nè bro; except nút "gửi" thì place ngoài khung và có màu primary highlight như vậy giữ vẫn okay nhé".
- **A6:** "hiện tại càng ngày prototype càng có thiên hướng giật lag --> cái này do các file ngày càng nặng hay sao dị bro & có cách nào smooth thêm ko (đặc biệt là đối với các animations)".
- **A7:** "phần KRA trong rating drawer khi expand là vẫn thấy được mô tả nữa chứ (đang bị thiếu)".
- **A8:** "in rating drawer, đang có nhiều inconsistent error như các attached image --> lúc thì xài progress; lúc thì xài tiến độ giữa năm, lúc thì có xuống dòng, lúc thì nhồi nhét 1 dòng; và sao lại có 4.2% là sao vậy bro --> này check lại data hay BR liên quan thử đi bro".
- **A9:** "in rating drawer > section tự đánh giá, đổi chữ "Nhận xét" thành "Tự nhận xét" cho hợp lý".

## B. Quyết định
- **B1 Thanh tiến độ đánh giá (A1):**
  - Thanh "Đã đánh giá x / y KPI" ở đầu màn Mid-Year thành một khung riêng "Tiến độ đánh giá", đặt cùng hàng với nút Comment và Submit (như UI mẫu: tiến độ nằm cạnh nút Submit).
  - Trong khung: số "x / y KPI" to, màu Indigo (màu số liệu); thanh dày hơn; dòng dưới cho biết còn bao nhiêu KPI chưa đánh giá; một dòng "Tổng kết: n / 5 ô" (vì 5 ô giờ bắt buộc, B2).
- **B2 Tổng kết bắt buộc (A2):**
  - 5 ô Tổng kết của mỗi bên (Thành tích nổi bật, Điểm mạnh, Khó khăn gặp phải, Cần cải thiện, Kế hoạch nửa cuối năm) là bắt buộc khi Submit bên đó (Tự đánh giá, L1 đánh giá).
  - Backend từ chối Submit khi còn ô trống (ô chỉ có dấu cách cũng là trống), báo đúng tên từng ô; nếu còn KPI thiếu thì báo chung một lần ("Chưa Submit được: 2 KPI và 3 ô Tổng kết cần bổ sung").
  - Form có dấu \* đỏ ở 5 ô và lỗi đỏ dưới ô; tab Tổng kết có dấu báo khi còn ô trống.
  - Dữ liệu mẫu: mọi bên đã Submit (Mid-Year 2025 và các scenario 2026) đều có đủ 5 ô.
  - Tài liệu đang ghi ngược lại: BR-47.1 "không bắt buộc; Submit không kiểm các ô này", Data_Dictionary `Review Summary | achievements / … / action_plan` cột Required = N. Session chính sửa docx / xlsx khi BA lead cho (CR-028 mục D).
- **B3 Tách dòng (A3):** mỗi ô Tổng kết một dòng, cả khi nhập lẫn khi xem; không còn lưới 2 cột.
- **B4 Tab Tổng kết bớt nhạt (A4):** mỗi bên một khung có thanh màu ở tiêu đề (như UI mẫu), avatar chữ cái, tình trạng ("Nháp" / "Đã Submit dd/mm/yyyy"), "Đã điền n / 5 ô"; mỗi ô có biểu tượng nhỏ; giá trị khi xem nằm trong nền nhạt.
- **B5 Khung viết comment (A5):** khung bo tròn bao cả chữ, ảnh / tệp đã chọn và hàng nút Ảnh, Tệp, số file, số chữ; nút "Gửi" ở ngoài khung, bên phải, màu chính (Rose).
- **B6 Hiệu năng (A6):** đo trước rồi sửa, không đổi hành vi (CR-028 mục 6 có số đo):
  - Launcher (`Chạy Demo PMS.bat`) chạy bản build thay cho bản dev; build lỗi thì tự quay về bản dev.
  - Mỗi màn hình một file (tải khi mở lần đầu); thư viện lớn tách file riêng.
  - Bỏ hiệu ứng làm mờ nền khi mở drawer / hộp thoại; thanh tiến độ chạy bằng transform.
  - Gõ chữ trong drawer không vẽ lại bảng KRA / KPI và drawer Comment phía sau.
- **B7 Mô tả KRA (A7):** khung KRA mở ra luôn có dòng "Mô tả KRA" (nhãn trên giá trị; trống thì "—"). Câu hỏi về dữ liệu mẫu: mục D.
- **B8 Khối tiến độ trong drawer (A8):**
  - Một khuôn cho mọi loại KPI, một chữ "Tiến độ" (KPI cộng dồn ở Mid-Year: "Tiến độ giữa năm" theo BR-17.6). Không còn chữ "Progress" trong drawer.
  - Dòng đầu: chữ "Tiến độ" bên trái, số bên phải; dưới là thanh; dưới nữa là lưới nhãn trên giá trị, cùng cột với lưới Target / Achievement: "Tính theo", "So với target" (KPI cộng dồn: "So với target cả năm"), "Mốc giữa năm" kèm nhãn "Đạt mốc giữa năm" / "Chưa đạt mốc giữa năm" (BR-17.6).
  - KPI Number: số bên phải là kết quả kèm đơn vị ("4,2 điểm / 5"), không có dấu %, vì BR-17.1 ghi progress của KPI Number = achievement. "4.2%" cũ là lỗi code giao diện (CR-028 mục 8).
- **B9 Chữ (A9):** khối Tự đánh giá ghi "Tự nhận xét"; khối L1 đánh giá giữ "Nhận xét".

## C. Chỗ Opus tự quyết (BA lead xem lại khi duyệt)
- **C1:** Lưu nháp Tổng kết vẫn được khi còn ô trống (để điền dần); chỉ Submit mới bắt đủ 5 ô. Không thêm cột hay migration: 5 cột đã là `NOT NULL`, trống là chuỗi rỗng.
- **C2:** Lỗi Submit khi chỉ thiếu ô Tổng kết dùng mã `BR-47.1`; còn KPI thiếu thì giữ mã cũ (`BR-19.1` / `DR-18`) và báo thêm các ô Tổng kết trong cùng lần.
- **C3:** Chữ mẫu Tổng kết (ô scenario không tự viết) là câu chung, không có con số, xoay theo mã nhân viên (`backend/app/data/seed/summary_text.py`).
- **C4:** Ý A1 hiểu là thanh "Đã đánh giá x / y KPI" ở đầu màn ("rating progress"); khối Progress trong drawer làm ở B8.
- **C5:** Launcher build mỗi lần bật (vài giây). Ai cần bản dev (sửa code xem ngay) đặt `PMS_LAUNCHER_DEV=1`.

## D. Câu hỏi chờ BA lead (CR-028 mục 10)
- Q1 tài liệu cho B2, Q2 "Cả năm" của KPI càng thấp càng tốt, Q3 mô tả KRA mẫu: xem CR-028 mục 10.

## E. BA lead chốt câu hỏi và góp ý vòng 2 (04/12/2026)
- **Lời gốc:**
  - E-A1 (Q1 - Q4): "1. sửa lại docx/xlsx nhé 2. cứ giữ như bây giờ 3. thêm đi bro 4. có luôn nhé - cái này phải sửa lại hết khi merge PR #3".
  - E-A2 (tag KPI, kèm ảnh): "cái tag KPI (e.g: cộng dồn trong năm, automation) cần nổi bật và để trên khung KPI - cạnh thao tác expand / thu gọn chứ bro - cái này quan trọng nhé".
  - E-A3 (kèm ảnh thanh bước Tự đánh giá → L1 đánh giá → Hoàn tất): "thanh progress visualize rating process -> bro likely to mismatch ý tui nên vẫn chưa có cải thiện gì for it"; "còn lại mọi thứ đã okay".
- **E1 (Q1):** sửa docx / xlsx cho khớp B2: BR-47.1 thành "5 ô bắt buộc khi Submit"; Data_Dictionary `Review Summary | achievements / … / action_plan` Required = Y; TS-42.1 / 42.2 ghi "điền đủ 5 ô". Session chính sửa qua `_build_scripts`, rồi cập nhật spec và stamp đúng các ref này.
- **E2 (Q2):** KPI càng thấp càng tốt (vd OPS-02 Work Errors) giữ dòng "Cả năm" như hiện nay: "đã dùng 2 / 3 lỗi cho phép cả năm (66,67%)".
- **E3 (Q3):** thêm cột "Mô tả" vào sheet KRA của xlsx, có mô tả mẫu cho 9 KRA; seed nạp mô tả này để khung KRA trong drawer hiện mô tả thật.
- **E4 (Q4):** Year-End cũng bắt đủ 5 ô Tổng kết khi Submit. Year-End nằm trong PR #3 nên sửa sau khi merge PR #3; tài liệu ghi luôn cho cả Mid-Year và Year-End.
- **E5 Tag KPI (E-A2):** tag loại KPI (vd "Cộng dồn trong năm", "Automation") nổi bật hơn và nằm ở dòng tiêu đề khung KPI, cạnh nút mở rộng / thu gọn.
- **E6 Thanh bước đánh giá (E-A3):** C4 hiểu sai ý A1. "Rating progress" là thanh bước Tự đánh giá → L1 đánh giá → Hoàn tất (`ReviewStepper`); thanh này cần nổi bật hơn, dễ thấy đang ở bước nào, đặt chỗ hợp lý, theo skill UI/UX. Khung "Tiến độ đánh giá" (x / y KPI) đã làm vẫn giữ.

## F. Góp ý vòng 3, cuối cho INC-6 (04/12/2026)
- **Nguồn:** tin nhắn BA lead ngày 04/12/2026, kèm 2 ảnh (màn đánh giá của Quách Thị Phương GS-2026-027; hàng tab "Tất cả / Academic / Non-Academic" của menu 3). Ảnh để ngoài repo: `../../_build_scripts/ref_ui/inc6_gop_y_0412b/`.
- **Lời gốc:**
  - F-A1: "cái nav tab "KPI" & "Tổng kết" --> phải là secondary nav bar tương tự nav bar bên employee goal setting đó bro".
  - F-A2: "cái nav tab "Mid-Year" & "Year-End" cần prominent hơn / larger nữa chứ hiện tại đang nhỏ quá bro --> chỉnh xong thì check qua mấy menu khác có nav bar với style tương tự thì chỉnh luôn kích cỡ cho consistent across system nhé".
  - F-A3: "cái nút comment và Submit vẫn phải ngang hành với title bự nhất chứ ko được nhét bên cạnh card report như dị bro".
  - F-A4: "(1) nút xem hạn hay để gọn thành icon button thôi chứ hong cần chữ diễn giải (hover vào mới thấy diễn giải) và (2) về placement đang hơi bị lạc quẻ --> để nó cạnh nav tab "Mid-Year" & "Year-End" (sau khi resize) thì bro thấy có hợp lý ko".
- **F1 (F-A1):** tab "KPI" / "Tổng kết" dùng đúng kiểu hàng tab phụ của menu 3 (chữ, số trong badge, gạch chân màu chính ở tab đang chọn, kẻ ngang dưới cả hàng), không còn kiểu ô bo tròn.
- **F2 (F-A2):** nút chọn "Mid-Year" / "Year-End" to và nổi hơn; sau đó mọi nút chọn cùng kiểu ở các menu khác dùng chung một cỡ.
- **F3 (F-A3):** nút Comment và Submit nằm cùng hàng với tiêu đề lớn của trang ("Đánh giá: …" / tiêu đề menu 6), bên phải. Khung "KPI đã đánh giá / Tổng kết đã điền" không còn chia hàng với hai nút. Thay một phần B1.
- **F4 (F-A4):** "Xem hạn" thành nút chỉ có icon, rê chuột mới hiện chữ (tooltip, có `aria-label`). Đặt ngay bên phải nút chọn Mid-Year / Year-End. Opus đồng ý chỗ này: hạn đi theo giai đoạn đang chọn (Mid-Year có hạn khác Year-End), nên đặt cạnh nút chọn giai đoạn là dễ hiểu nhất.

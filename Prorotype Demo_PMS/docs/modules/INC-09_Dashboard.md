# INC-09 Dashboard (menu 1: Overview theo actor, D1 - D10)

- **Nguồn:** docx 5.1.1 (Dashboard theo actor, Bảng 3); xlsx Menu_Structure (Overview, D1 - D10); BR-36 (vế Dashboard), BR-45 (vế D1).
- **Phụ thuộc:** dữ liệu của INC-1 - INC-8.
- **Trạng thái brief:** chi tiết cho triển khai và kiểm thử.

## Màn hình
- **Overview theo actor:** người có nhiều role thì Overview có 2 tab; thẻ số liệu; việc cần làm; bấm thẻ để mở trang D tương ứng.
- **D1 - D10:** bộ lọc, theo phạm vi dữ liệu và quy tắc xem theo giai đoạn; xuất Excel.
- **Chạy lại trên Dashboard:** TS-20 và các bước về quyền xem của TS-22.

## Không làm
- Báo cáo ngoài D1 - D10.

## Acceptance criteria

- **AC-d1 (PM-37, DR-36, OV-CHR/CAHR/L1/EMP):** chỉ Overview xuất hiện trong menu Dashboard. Overview có nhóm công việc, tiến độ và báo cáo theo vai trò, có tab cá nhân khi người dùng có cả quyền đánh giá người khác và quyền Employee. Báo cáo kiểm tra quyền ở API trước khi chạy bộ lọc hoặc xuất tệp.
- **AC-d2 (D1, D2, BR-45.5):** hiển thị tám bước tiến độ, tỷ lệ theo campus, phòng ban và L1, việc trễ hạn, cờ đánh giá và ngoại lệ giao mục tiêu. Dùng tên người đánh giá hiện tại hoặc “Chưa có người đánh giá” khi không có backup dùng được. Phân biệt thiếu template, trùng template và phải nộp lại.
- **AC-d3 (D3, D4):** hiển thị trạng thái template, yêu cầu và thời gian chờ. D4 lấy hạn riêng, lý do gia hạn, tình trạng đã nộp hoặc bị tính 5B từ goal sheet.
- **AC-d4 (D5, D6, D8, BR-36.6):** chênh lệch mức, xu hướng L1 và phân tích KPI/KRA chỉ dùng kết quả được phép xem, loại nháp. D5 tính 5B phần tự đánh giá khi đã khóa theo BR-34. D6 và D8 đối chiếu mức L1 với mức gợi ý từ engine có sẵn.
- **AC-d5 (D7, BR-27.2, DR-14, DR-34):** phân bố trước và sau chuẩn hóa có nhãn rõ, hỗ trợ lọc và so sánh 2025/2026. Cảnh báo dùng cả chu kỳ trong phạm vi người xem được phép, trước bộ lọc báo cáo (decision 0029). Corporate HR xem được trong lúc chuẩn hóa, Campus HR và L1 thấy phần sau công bố theo phạm vi có quyền.
- **AC-d6 (D9, PM-35, DR-31, DR-34):** lịch sử hiển thị chu kỳ 2025 Closed và 2026. L1 hiện tại mở lịch sử của direct report hiện tại; tên L1 đã chốt tại publish giữ nguyên. Điểm, mức và nhận xét trả về theo BR-36.
- **AC-d7 (D10, BR-36.9):** Corporate HR xem mức áp pool/người và lịch sử, Campus HR chỉ thấy sau publish và loại dữ liệu đánh giá của Campus HR. Employee chỉ mở D9.
- **AC-d8 (D1 - D10):** lọc theo chu kỳ và các chiều phù hợp với báo cáo. Xuất Excel dùng cùng kết quả đã lọc, cùng quyền với màn hình. Kiểm API, đường dẫn trực tiếp, dữ liệu rỗng, giao diện và cả hai giai đoạn trước/sau publish.
- **Dữ liệu kiểm:** seed 2025; năm 2026 dùng S-YELATE2026 và S-PUB2026, TS-33 cho backup, TS-37 cho loại goal sheet của Campus HR. Mẫu toàn chu kỳ của TS-13.2 được đối chiếu riêng với tập 43 mức của Calibration_Pool.

## API

- `GET /api/dashboard/overview`: năm, tab theo vai trò, thẻ số, việc cần làm và liên kết báo cáo được mở.
- `GET /api/dashboard/reports/{report_id}`: bộ lọc và các bảng báo cáo. `GET /api/dashboard/reports/{report_id}/export` tải dữ liệu tương ứng dạng XLSX.
- Dashboard dùng lại quyền và bảng hiện có. D7/D9 đọc dữ liệu nền 2025 đã nạp ở INC-8.

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-9 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 28 mục. Gate G4 của INC-9 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-9`).

**Vế BR**

- `BR-27.2` Ở Overview và trang D7, cảnh báo lệch guideline tính trên cả chu kỳ (mọi pool), ghi kèm số người lệch. Cả 43 người trước chuẩn hóa: 2B +18.23, 3A -11.37, 4A -5.02 điểm phần trăm; 1B lệch đúng -5.00 thì không cảnh báo (chỉ cảnh báo khi lệch quá dung sai); sau khi áp mức gợi ý cho 5 pool không còn mức nào lệch quá 5. _(v10 (CR-006): 49 người; v20 (decision 0024 B7): 43 người, mức gợi ý 5 pool không đổi; ranh giới 1B theo CR004_1 finding 4.)_
- `BR-36.6` Các quy tắc xem trên áp cho Dashboard (Overview, D1 - D10) theo bảng 3 docx 5.1.1.
- `BR-36.9@INC-9` Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì Campus HR không xem (mục tiêu, tự đánh giá, rating, điểm, nhận xét, tài liệu), không comment, không trao đổi với L1. Mọi việc HR trên goal sheet của Campus HR do Corporate HR làm. Apply, giao tự động, áp lại trong cửa sổ điều chỉnh cho cả campus vẫn gồm các goal sheet này. Số liệu Dashboard của Campus HR không tính goal sheet của Campus HR. _(Decision 0009 O1 (CR004_2 Q1, BA lead 18/11/2026). Ví dụ EMP-027 không thấy điểm trước chuẩn hóa 8.10 (2A) của EMP-075; Corporate HR thấy. TS-37.)_
- `BR-45.5` Goal sheet không có backup dùng được hiện 'chưa có người đánh giá' ở D1.

**Rule chỉ có trong docx**

- `DR-14` Sau publish, Dashboard của Campus HR và L1 hiện cả điểm trước và sau chuẩn hóa, ghi rõ nhãn.
- `DR-31@INC-9` Goal sheet đã Published giữ L1 lúc publish; L1 hiện tại vẫn xem D9 (lịch sử) của direct report hiện tại.
- `DR-34` Chu kỳ 2025 là chu kỳ đã Closed (POL-2025, tỷ lệ 20 : 80): cùng 43 người được đánh giá và bộ KRA - KPI hiện tại, đủ mục tiêu, Mid-Year, Year-End, đã chuẩn hóa và publish, chỉ xem. D7 so sánh được 2025 với 2026; D9 có final rating của 2025; điểm 2025 do hệ thống tự tính từ mức đánh giá sinh sẵn.
- `DR-36@INC-9` Người nhiều role: menu 3 là một danh sách gộp có bộ lọc 'Quan hệ' (Của tôi / Direct report / Campus mình); goal sheet của chính mình có dấu 'Của tôi' và đứng đầu (v20, CR-022, không còn cột Quan hệ); nút theo quan hệ với từng dòng; D1 - D10 lấy phạm vi rộng nhất; Overview vẫn 2 tab.

**Bước TS**

- `TS-13.2` Mở Overview và D7 trước và sau khi áp mức gợi ý cho 5 pool. → Cảnh báo tính trên cả chu kỳ, kèm số người lệch: trước chuẩn hóa lệch quá 5 điểm phần trăm ở 2B (+18.23), 3A (-11.37), 4A (-5.02); 1B lệch đúng -5.00 không bị cảnh báo; sau khi áp mức gợi ý cho 5 pool không còn mức nào.
- `TS-20.1` Campus HR C02 EMP-041, L1 EMP-020, Employee EMP-022 mở Overview; từ thẻ, biểu đồ và danh sách 'Tất cả báo cáo' mở D1, D5, D7 trước và sau publish; ở D7, D9 đổi ô chọn chu kỳ sang 2025. → Thanh menu của Dashboard chỉ có Overview, các trang D1 - D10 mở từ Overview; D7 so sánh được chu kỳ 2025 (đã Closed) với 2026, D9 có final rating của 2025; Campus HR chỉ thấy C02; L1 chỉ thấy team; Employee không mở được D5; trước publish D7 của Campus HR, L1 chỉ có phân bố trước chuẩn hóa.
- `TS-33.4` Biến thể trên, mở D1. → 3 goal sheet của EMP-037, EMP-041, EMP-076 hiện 'chưa có người đánh giá'.
- `TS-37.3` EMP-027 và Corporate HR mở Dashboard, thẻ '% đã tự đánh giá Year-End' của C01. → Thẻ của Campus HR tính trên 16 người (không tính 3 Campus HR), của Corporate HR tính trên 19 người.

**Chuyển status**

- (không có)

**Quyền (Role_Permission)**

- `PM-35@INC-9` Xem điểm cuối cùng | SP8 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team, EMP: R/self (có ghi chú 'đã điều chỉnh khi chuẩn hóa' khi final rating khác mức tự tính, BR-36.8)
- `PM-37` Xem Dashboard Overview và trang báo cáo D1 - D10 | Tất cả | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team, EMP: R/self _(Số liệu của Campus HR không tính goal sheet của Campus HR (BR-36.9).)_

**Ai thấy gì (docx Bảng 3)**

- (không có)

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- `OV-CHR` Overview của Corporate HR: thẻ: Giai đoạn hiện tại của chu kỳ và số ngày tới hạn; % hoàn thành từng giai đoạn của cả tập đoàn; số yêu cầu campus chờ duyệt; số template đang Revoked; số nhân viên chưa có template; số pool sẵn sàng chuẩn hóa | việc cần làm: Duyệt yêu cầu của campus (ưu tiên campus mình phụ trách); publish lại template đang Revoked; bổ sung template cho chức danh còn thiếu; trả lời trao đổi của L1 ở Year-End; chuẩn hóa và publish các pool đã đủ điểm (mọi người đã có L1 rating, hoặc đã qua hạn đánh giá tối đa của L1) | biểu đồ: Tiến độ 5 campus đặt cạnh nhau; bell curve toàn tập đoàn (Actual so với Ideal); cảnh báo mức lệch guideline quá ±5% tính trên cả chu kỳ, kèm số người lệch; campus / L1 trễ hạn nhiều nhất | mở: D1, D2, D3, D5, D6, D7, D8, D10
- `OV-CAHR` Overview của Campus HR: thẻ: Của campus mình (không tính goal sheet của Campus HR, BR-36): % đã giao mục tiêu, % đã nộp mục tiêu, % đã tự đánh giá, % L1 đã đánh giá; số ngoại lệ khi giao; số template ở status New, Approved và Rejected; số ngày còn lại của cửa sổ điều chỉnh mục tiêu | việc cần làm: Xử lý template New (Apply hoặc gửi duyệt) và template Approved (bấm Apply); xử lý ngoại lệ giao mục tiêu; nhắc nhân viên Submit lại mục tiêu; gia hạn tự đánh giá Year-End cho người xin (tối đa số ngày của Appraisal Policy); nhắc L1 và nhân viên trễ hạn (L1 đánh giá trễ tối đa tới 15/12); comment Mid-Year; trao đổi với L1 ở Year-End | biểu đồ: Tiến độ theo department và theo L1; danh sách người trễ hạn; phân bố điểm Year-End trước chuẩn hóa của campus (người L1 đã Submit); sau khi publish: phân bố final rating | mở: D1, D2, D3, D4, D5, D6, D7, D8, D9, D10 (sau publish)
- `OV-L1` Overview của L1 Manager: thẻ: Số direct report; số bản tự đánh giá chờ xem; số người chờ đánh giá Year-End và hạn đánh giá; số người đang được gia hạn tự đánh giá | việc cần làm: Xem tự đánh giá và comment ở Mid-Year; đánh giá Mid-Year; xem tự đánh giá Year-End, đánh giá Year-End trước hạn; trả lời trao đổi của Campus HR / Corporate HR | biểu đồ: Bảng trạng thái từng người trong team; chênh lệch self và L1 của team (sau khi đánh giá); phân bố điểm Year-End trước chuẩn hóa của team; sau khi publish: final rating của team | mở: D1 (team), D4 (team), D5 (team), D7 (team), D9 (direct report)
- `OV-EMP` Overview của Employee: thẻ: Giai đoạn hiện tại và hạn của mình; status goal sheet; KRA và trọng số của mình; đã / chưa tự đánh giá; hạn gia hạn nếu có | việc cần làm: Nộp mục tiêu (và Submit lại nếu được điều chỉnh); tự đánh giá Mid-Year và Year-End; comment với L1 và HR ở Mid-Year | biểu đồ: Kết quả Mid-Year (để định hướng); self rating Year-End của mình (luôn xem được); sau khi publish: final rating, điểm self, điểm L1, nhận xét của L1 | mở: D9 (bản thân)
- `D1` D1 Tiến độ chu kỳ: Phễu theo giai đoạn: giao mục tiêu → nộp mục tiêu → MY tự đánh giá → MY L1 đánh giá → YE tự đánh giá → YE L1 đánh giá → chuẩn hóa → publish. % hoàn thành theo campus / department / L1; danh sách trễ hạn; số goal sheet có cờ "Mid-Year chưa hoàn tất", "Thiếu L1 rating" và goal sheet "chưa có người đánh giá" (L1 đã nghỉ việc, không có backup dùng được) | CHR: Mọi campus, so sánh 5 campus, CAHR: Campus mình, theo department và L1, L1: Direct report, EMP: -
- `D2` D2 Giao mục tiêu và ngoại lệ: Số goal sheet đã giao / đã nộp / chưa có template / trùng template / được áp lại và chưa Submit lại; danh sách cần xử lý, theo chức danh | CHR: Mọi campus, CAHR: Campus mình, L1: -, EMP: -
- `D3` D3 Template và phê duyệt: Template theo status (Draft / Published / Revoked); status của từng campus; số yêu cầu chờ duyệt và số ngày chờ; số yêu cầu Withdrawn; KRA - KPI và trọng số campus đổi nhiều nhất | CHR: Mọi campus, CAHR: Campus mình, L1: -, EMP: -
- `D4` D4 Tự đánh giá Year-End và gia hạn: Ai đã nộp, ai đang được gia hạn (tới ngày nào, lý do), ai quá hạn và bị tính 5B phần self (BR-34) | CHR: Mọi campus, CAHR: Campus mình, L1: Direct report, EMP: -
- `D5` D5 Chênh lệch Self và L1: Chênh lệch trung bình (theo mức) giữa self rating và L1 rating theo campus / department / L1; KPI chênh nhiều nhất; danh sách người chênh từ 2 mức trở lên | CHR: Mọi campus, CAHR: Campus mình, L1: Direct report (sau khi đánh giá), EMP: -
- `D6` D6 Xu hướng đánh giá của L1: Điểm L1 trung bình của từng L1 so với trung bình campus; phân bố mức theo L1; tỷ lệ L1 đổi mức hệ thống gợi ý. Dùng làm đầu vào cho calibration | CHR: Mọi campus, CAHR: Campus mình (xem), L1: -, EMP: -
- `D7` D7 Phân bố rating (bell curve): Phân bố trước / sau chuẩn hóa so với Ideal, theo pool (campus), category, department; cảnh báo mức lệch guideline quá ±5% của cả chu kỳ, kèm số người lệch; so sánh 2 chu kỳ 2025 và 2026 | CHR: Luôn xem được (cả lúc đang chuẩn hóa), CAHR: Campus mình: phân bố trước chuẩn hóa bất cứ lúc nào; phân bố sau chuẩn hóa chỉ khi đã publish, L1: Team: như Campus HR, EMP: -
- `D8` D8 Phân tích KPI / KRA: Điểm trung bình từng KPI / KRA giữa các campus; tỷ lệ 1A và 5B của từng KPI; KPI hay bị L1 đổi mức gợi ý. Dùng để chỉnh target và rubric | CHR: Mọi campus, CAHR: Campus mình, L1: -, EMP: -
- `D9` D9 Kết quả và lịch sử cá nhân: Final rating từng chu kỳ (2025, 2026); điểm self, điểm L1, điểm Year-End, mức chuẩn hóa; điểm KRA; Mid-Year so với Year-End | CHR: Mọi người, CAHR: Người trong campus (mức chuẩn hóa, final rating: sau publish), L1: Direct report (điểm self, L1, Year-End khi đã Submit; final rating: sau publish), EMP: Bản thân: self rating luôn xem được; điểm L1 và final rating sau publish
- `D10` D10 Tác động chuẩn hóa: Mức áp cho từng pool / người, số người lên / xuống mức, lý do, người thực hiện, thời điểm | CHR: Mọi pool, CAHR: Campus mình, sau khi publish (xem), L1: -, EMP: -

<!-- AUTO:END -->

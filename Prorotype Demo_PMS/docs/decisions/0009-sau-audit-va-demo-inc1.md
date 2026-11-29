# 0009 - Chốt sau audit (Fable) và sau khi BA lead xem demo INC-1 | 16/11/2026 | Đã chốt; F1 - F3 bro đã trả lời (mục G); H1, H2 bro đã trả lời ngày 17/11/2026 (mục I); cách xử lý người vào giữa chu kỳ bro đã chốt (mục J, K, L); gợi ý mức Mid-Year cho KPI cộng dồn, số Campus HR, tên phiên bản bro đã chốt (mục M, N); câu Q1, Q2 của reviewer CR004_2 bro đã chốt (mục O); bộ màu mới và chuẩn giao diện của CR-008 bro đã chốt ngày 18/11/2026 (mục P, thay C8); câu Q1 - Q3 của reviewer CR008_1 bro đã chốt (mục Q)

Bối cảnh: ngày 16/11/2026 tui (Fable 5.2) audit tài liệu nghiệp vụ, master data và plan (không audit code), báo 20 finding F-01 - F-20. BA lead trả lời cùng ngày. File này chỉ ghi lời gốc và việc đã chốt; chưa sửa docx / xlsx / plan / code.

## A. Đã chốt (lời gốc của BA lead, 16/11/2026)

| # | Việc | Lời gốc | Nơi sẽ ghi |
|---|---|---|---|
| A1 | Hạn nộp dời tới hết tuần 16 - 22/11/2026. Không lập phương án dự phòng. | > "hạn là hết tuần này nên giờ bro chỉ cần tập trung vào những gì cần giải quyết tiếp theo hoi (ko cần phương án dự phòng hay gì tương tự như plan để tốn thêm token đâu) -> chỉ cần rõ được các step, process cần làm để build với code clean, hạn chế bug, mismatch tối đa là ổn" | plan mục 6.1, 11 (bản 0.5) |
| A2 | Prototype này là sản phẩm demo chính, không còn là bản dự phòng. | > "anh Huy chưa làm app gì cả -> mọi thứ depend vào tui thui nên nếu nếu failed thì tui và cả nhóm sẽ rớt môn hic" | plan mục 0 |
| A3 | Làm đủ 9 increment, giữ nguyên quy trình đã chốt (gate, reviewer, CR, tài liệu trước code). | > "cứ làm đủ và bám sát theo plan, process đã chuẩn chỉnh / đã chốt để làm mọi thứ vẫn quy củ, dễ track, dễ sửa (tránh tối đa phát sinh bug, error, mismatches of all sort)" | plan |
| A4 | 6 chức danh chỉ có ở HQ đổi PMS eligible = N: DES-DACA, DES-HRD, DES-CHRM, DES-CHRE, DES-FC, DES-FINS. | > "Nếu trên HQ toàn corporate HR, country head / director, etc ... thì những level cao như thế không có Individual KPI (tức ko có bất kỳ đánh giá nào cho họ đâu bro - PMS eligible = N)"; > "đổi các chức danh sang không eligible như ý trên tui mentioned" | xlsx Designation, Template_Library (cột Designation áp dụng); CR-004 |
| A5 | Điểm bị tính 5B phần self ở Year-End (BR-34) vẫn tính vào điểm trung bình pool. | > "vẫn tính vào trung bình pool nhé (nếu đó là điểm phạt từ self rating ở year end review)" | BR-25 / BR-26; CR-004 |
| A6 | Template đổi (kể cả chỉ thêm chức danh) rồi áp lại: chỉ nhân viên đang có goal sheet của template đó phải Submit lại, không phải cả campus. | > "nếu có bất kỳ thay đổi nào về template (dù là chỉ thêm designation - chức danh) thì khi apply lại -> employees được assign said template phải submit lại hàng loạt (chứ không phải employee toàn campus submit lại)" | Đã đúng với BR-39 hiện tại; không sửa rule |
| A7 | Nhân viên thấy ghi chú "đã điều chỉnh khi chuẩn hóa" khi final rating khác mức tự tính (F-15). | > "okay bổ sung giúp tui" | docx mục 8 dòng 37, BR-36; CR-004; INC-8 |
| A8 | Không có khiếu nại sau publish. Chỉ có comment / trả lời ở Mid-Year. | > "ko có khiếu nại chỉ có feedback / respond ở mid year review"; > "không cần quy trình khiếu nại vì sẽ gây rối, vỡ hệ thống nghiệp vụ hiện tại và kéo theo rất nhiều việc" | docx mục phạm vi; CR-004 |
| A9 | Người vào giữa chu kỳ hoặc nghỉ việc giữa chu kỳ không được rating trong chu kỳ đó. | > "ko có rating cho employee vào giữa chu kỳ / nghỉ việc ngang" | docx mục phạm vi; CR-004 |
| A10 | Bổ sung các trang Dashboard chưa được truy vết vào RTM (F-10); viết acceptance criteria cho brief INC-02 - INC-09 trước từng increment (F-09); cập nhật `PROGRESS.md` (F-18). | > "okay bổ sung giúp tui"; > "bro bổ sung AC giúp tui nhé --> còn gì chưa clear để viết được thì consult tui"; > "okay bro bổ sung giúp tui để dễ track" | spec, brief, PROGRESS |
| A11 | Snapshot giữ ở `D:\DevTools\snapshots`, không sao lưu ra ngoài máy. | > "tạm thời đừng lo về snapshot placement -> cứ giữ như hiện tại & no need to backup ngoài máy" | plan mục 11 |
| A12 | Mọi thay đổi chưa rõ hoặc chưa được duyệt: giải thích và hỏi BA lead trước. | > "còn lại có bất kỳ thay đổi hay bổ sung nào còn chưa rõ, chưa được approve từ tui thì consult & explain cho tui lại ngay" | Luật làm việc |

Góp ý sau khi xem demo INC-1 ghi thành CR-001, CR-002, CR-003 (`docs/change_requests/`).

## B. Các điểm hỏi ở lượt 1 (đã có trả lời ở mục C; phần còn mở chuyển sang mục D)

| # | Điểm | Đề xuất của tui |
|---|---|---|
| B1 (F-04) | Lấy điểm Year-End của 42 người còn lại cho INC-8 bằng cách nào | Sinh mức chấm chi tiết từng KPI sao cho ra đúng điểm tổng trong Calibration_Pool, rồi chạy qua đúng luồng tự đánh giá / L1 chấm; không ghi thẳng điểm vào DB |
| B2 (F-06) | Việc HR trên goal sheet của chính Campus HR | Corporate HR gia hạn và giao lại; Campus HR chỉ có quyền Employee với goal sheet của mình |
| B3 (F-11) | Cảnh báo lệch guideline ±5% tính trên nhóm nào | Toàn bộ người được đánh giá của chu kỳ (docx 6.7 và bảng Overview đã tả như vậy) |
| B4 (F-13) | KPI Manual lúc nhân viên tự chấm | Nhân viên chỉ chọn mức và ghi nhận xét; không nhập achievement |
| B5 (F-02) | E2E ở gate increment | Mỗi increment một bài Playwright đi theo kịch bản demo; đủ TS-01 - TS-33 ở P5 |
| B6 | Ngày, giờ nộp chính xác | Chờ bro |
| B7 | CR-001: chỗ nào đang NULL; CR-002: bro muốn sửa gì ở org chart | Chờ bro |

## C. Trả lời lượt 2 của BA lead (tối 16/11/2026)

| # | Việc đã chốt | Lời gốc | Nơi sẽ ghi |
|---|---|---|---|
| C1 (B6) | Hạn nộp: Chủ nhật 22/11/2026. | > "hạn nộp là chủ nhật 22/11 nên bro chỉ cần tập trung làm cho xong" | plan mục 6.1 (bản 0.5) |
| C2 (B2) | Việc HR trên goal sheet của chính Campus HR do Corporate HR làm; Campus HR chỉ có quyền Employee với goal sheet của mình. | > "okay chốt" | CR-004 dòng 7 |
| C3 (B1) | Dữ liệu demo: (a) một bộ dữ liệu cả năm, mọi nhân viên campus đã có self rating và L1 rating ở Mid-Year và Year-End; (b) trong Demo tools có chức năng sinh dữ liệu cho những người còn lại, sau khi bro tự chấm mẫu một người và đổi ngày demo, để demo chuẩn hóa. | > "chuẩn bị trước cho tui 1 năm dữ liệu (nơi mà mọi employee của campus đã có trước các đánh giá cả self rating và manager rating cho cả mid year & year end)"; > "chuẩn bị sẵn script sinh sẵn dữ liệu cho cái "chức năng demo" để khi mà tui thực hiện demo với cô nhạn tui sẽ chỉ làm mẫu chấm nhanh self rating và manager rating 1 lần xong sau đó tự chuyển ngày demo gòi thực hiện gen dữ liệu demo cho remaining employees để demo phần normalization" | CR-001; plan mục 4 (scenario); brief INC-05 - INC-08 |
| C4 (B4) | Mỗi KPI có hai ô achievement: nhân viên nhập khi tự đánh giá (menu 6), L1 nhập khi chấm (menu 5). Thay cho đề xuất cũ của tui (nhân viên không nhập achievement). | > "self rating và manager rating ở 2 nơi riêng biệt (2 menu khác nhau: "team appraisal review" vs "my appraisal rating & review") và cách rating trên từng KPI rồi tổng hợp lại cho KRA thì khá giống nhau -> bro coi image đính kèm là hiểu (có cả achievement from Employee self rating & from Manager rating) --> cập nhật lại memory, rules, master data accordingly & đề xuất lại giúp tui (nếu cần) nhé" | CR-004 dòng 9; chi tiết chờ bro duyệt (D2) |
| C5 (B5) | Giữ nguyên luật E2E của plan mục 8: mỗi TS của increment có đường chính chạy bằng Playwright; viết bù cho INC-1. | > "tui vẫn chưa hiểu tại sao bro không đề xuất cách còn lại tuy nó tốn thêm time nhưng nó chắc hơn mà nhỉ" (tui rút đề xuất nhẹ hơn) | plan mục 8 không đổi |
| C6 | CR-001: các library và danh sách khác đang trống; cần nạp sẵn dữ liệu mẫu. | > "ý tui là dữ liệu các library và các thứ khác vẫn là danh sách trống (chưa được nạp sẵn sample)" | CR-001 |
| C7 | CR-002: làm lại giao diện org structure / org chart theo 2 ảnh mẫu bro gửi. | > "UI rất khó nhìn và UX tui chưa thích lắm -> bro coi thêm từ 2 cái image sample chart tui đính kèm" | CR-002 |
| C8 | Giao diện dùng 3 màu chủ đạo; màu status giữ đúng ý nghĩa. Primary: Porcelain White `#EFE8DA`; secondary: Terracotta Brown `#9A5B3B`; tertiary: Cobalt Blue `#2D5BE8`. **Đã thay bằng P1 (18/11/2026).** | > "UI sẽ có 3 màu chủ đạo ngoại trừ status cần màu đúng ý nghĩa của nó -> Primary: porcelain white (#EFE8DA), secondary: Terracotta Brown (#9A5B3B), tertiary: Cobalt Blue (#2D5BE8)" | CR-005 |

## D. Các điểm hỏi ở lượt 2 (đã có trả lời ở mục E)

| # | Điểm | Đề xuất của tui |
|---|---|---|
| D1 (B3) | Cảnh báo lệch ±5%. Bro nhớ đúng: bell curve trên Calibration Board là của từng pool (campus), và vẫn phải có cảnh báo. Số liệu mẫu: cả 43 người, trước chuẩn hóa 3 mức lệch quá 5 (2B +18, 3A -7, 4A -5), sau chuẩn hóa không còn mức nào; từng pool thì trước và sau đều còn 4 - 7 mức lệch (pool 6 người, một người = 16.7%). | Cảnh báo ở cả hai nơi, tính trên nhóm đang xem: từng pool trên Calibration Board, toàn chu kỳ ở Overview và D7; ghi kèm số người lệch. Không thêm luật mới |
| D2 (B4) | Chi tiết hai ô achievement (KPI Automation, điền sẵn cho L1, ai thấy ô của L1, thanh progress, Mid-Year) | 5 điểm ở CR-004 dòng 9 |
| D3 (F-07) | Bro viết "hệ thống chỉ cần cover đến notify / alert reminder". Các luật tự động đã chốt (tính 5B khi quá hạn tự đánh giá, tự đóng Mid-Year 31/07, khóa L1 sau 15/12) | Giữ nguyên cả ba luật (decision 0002, 0003, BR-34); không thêm xử lý trễ nào khác |
| D4 (C3) | "1 năm dữ liệu" là chu kỳ 2026 hay thêm một chu kỳ 2025 | Chu kỳ 2026 (docx mục 8 đã chốt không dựng dữ liệu 2025) |

Lời gốc của bro cho D1, D3: > "tui nhớ là bell curve toàn tập đoàn ở đây là cho từng campus mà nhỉ với phần trăm lệch này tui nhớ là vẫn phải có warning để notify"; > "mấy cái trễ này hệ thống chỉ cần cover đến mấy cái notify / alert reminder (nhắc hạn) thui còn xa hơn nữa như bỏ hẳn hay quá trễ / quá hạn là do yếu tố con người gòi -> không thể cover được nữa".

## E. Trả lời lượt 3 của BA lead (đêm 16/11/2026)

| # | Việc đã chốt | Lời gốc | Nơi sẽ ghi |
|---|---|---|---|
| E1 (B1) | Cách làm dữ liệu demo ở C3 được duyệt. | > "B1: okay" | CR-001 |
| E2 (B2) | Giữ luật gia hạn như đã ghi. Đã kiểm tài liệu v9.4b: số ngày gia hạn tối đa do Corporate HR đặt ở Appraisal Policy (menu 8.1, field "Số ngày làm việc gia hạn tự đánh giá tối đa", POL-2026 = 5); người bấm gia hạn cho từng nhân viên là Campus HR (BR-34, BR-35, docx 5.1.2, bảng thuật ngữ). Với goal sheet của chính Campus HR thì Corporate HR bấm (docx mục 8 dòng 44 đã ghi; CR-004 dòng 7 chép vào BR và Role_Permission). Không phải sửa gì thêm. | > "đã hiểu và chốt theo hướng đề xuất but hãy check lại các tài liên quan nhé vì hình như hồi trước tui chốt với opus là cái rule gia hạn self rating này do corporate HR configure trong menu 8" | Không sửa thêm |
| E3 (D1) | Cảnh báo lệch ±5% có ở cả hai nơi, tính trên nhóm đang xem (từng pool trên Calibration Board; cả chu kỳ ở Overview và D7), ghi kèm số người lệch. Không thêm luật mới. | > "B3: chốt đề xuất D1"; > "D1: không thêm luật như tui chốt ở trên" | CR-004 dòng 8 |
| E4 (B4) | Tỷ lệ Self : L1 lấy từ Appraisal Policy do Corporate HR đặt (2026 là 30 : 70, 2025 là 20 : 80). Tài liệu đã ghi đúng (BR-33, BR-35, docx 6.5); phần viết mới ghi "theo tỷ lệ của policy", không ghi cứng 30 / 70 trong code. | > "cách tính điểm ở đây regarding mức 30% self và 70% L1 -> cái này do corp hr configure ở appraisal policy (trong tài liệu cũng mentioned đủ gòi thì phải)" | Không sửa rule |
| E5 (B4) | Thêm tính năng nhân viên tải tài liệu lên từng KPI khi tự đánh giá. | > "thêm cái tính năng cho phép up tài liệu đi bro" | CR-004 dòng 11; chi tiết chờ xác nhận (F2) |
| E6 (D2) | Hai ô achievement: (a) KPI Automation: cả hai ô lấy số đồng bộ, nhân viên sửa được ô của mình, L1 sửa được ô của mình; (b), (c), (e) như đề xuất; (d) đúng, và nhân viên phải thấy cả 2 ô (cách hiểu chờ xác nhận, F1). | > "a. nhân viên vẫn sửa được (self rating vẫn tương tự như manager rating như tui mentioned)"; > "b. đúng"; > "c. đúng"; > "d. đúng nhưng employee phải được thấy cả 2 ô chứ"; > "e. đúng" | CR-004 dòng 9 |
| E7 (D3) | Giữ nguyên 3 luật tự động (tính 5B khi quá hạn tự đánh giá, tự đóng Mid-Year hết 31/07, khóa phần chấm của L1 sau hạn tối đa). | > "D3: đúng" | Không sửa |
| E8 (D4) | "1 năm dữ liệu" là chu kỳ 2025 (đã xong). Chu kỳ 2026 là năm demo: bro chấm mẫu một người rồi sinh dữ liệu cho những người còn lại. Thay cho docx mục 8 dòng 49 (không dựng dữ liệu 2025). | > "1 năm dữ liệu ở đây là năm 2025 -> còn năm 2026 sẽ là năm demo với cô và cần chuẩn bị sinh dữ liệu sau khi rate xong 1 employee như tui mentioned" | CR-001; CR-004 dòng 12; chi tiết chờ xác nhận (F3) |
| E9 | CR-002: org chart có thêm kiểu xếp dọc (gốc ở trên, cấp dưới ở hàng bên dưới) theo ảnh bro gửi lượt này; 2 ảnh lượt trước là kiểu xếp ngang. | > "update plan làm thêm view vertical như hình tui gửi nữa nha bro (cái tui đưa bro là horizontal)" | CR-002 |
| E10 | Giữ luật E2E gốc (C5); CR-001, CR-003, CR-005 được duyệt. | > "B5: okay bro"; > "mấy cái CR còn lại tui okay với bro" | plan 0.5 |
| E11 (F-17) | Đọc hết tài liệu trước khi vá. Đã làm ngày 16/11/2026: toàn bộ phần chữ và 44 bảng của docx v9.4b (mục 1 - 8, trừ bảng đối chiếu task BPMN ở Phụ lục A). | > "đọc nốt các mục còn lại đi để nắm rõ hết trước khi vá nha bro" | - |

## F. Cách hiểu của tui, đã gửi bro xác nhận trước khi build tài liệu v9.5 (trả lời ở mục G)

| # | Điểm | Tui sẽ ghi vào tài liệu như sau |
|---|---|---|
| F1 (E6 d) | Nhân viên thấy ô Achievement (Manager) lúc nào | Màn hình của nhân viên (menu 6) luôn có cả hai ô. Ô của L1 chỉ hiện số khi nhân viên được thấy rating của L1: Year-End là sau publish, Mid-Year là khi L1 Submit; trước đó ô ghi "Hiện sau khi công bố". Lý do: BR-36 (bro chốt 06/11) không cho nhân viên thấy gì của L1 trước publish, mà ô của L1 lại điền sẵn số của nhân viên, nên thấy sớm là biết L1 có đổi số của mình hay không |
| F2 (E5) | Chi tiết tính năng tải tài liệu | Nhân viên tải file lên từng KPI trong lúc tự đánh giá (Mid-Year và Year-End, mỗi đợt một bộ file riêng), không bắt buộc. Thêm / xóa được khi bản tự đánh giá còn nháp và còn hạn; Submit hoặc quá hạn thì khóa. Ai thấy self rating thì thấy và tải về được file (L1 hoặc người làm thay, Campus HR của campus, Corporate HR: từ lúc nhân viên Submit). L1 không tải file. Tối đa 5 file mỗi KPI mỗi đợt, mỗi file tối đa 5 MB; loại file: PDF, Word, Excel, PowerPoint, ảnh JPG / PNG. Không ảnh hưởng điểm. Thêm BR-46, 1 kịch bản test mới (TS-34); BPMN không đổi |
| F3 (E8) | Bộ dữ liệu 2025 | Master data đã có sẵn 5 chu kỳ CYC-2025 ở status Closed và POL-2025 tỷ lệ 20 : 80, nên 2025 là chu kỳ đã đóng: đủ mục tiêu, Mid-Year, Year-End, đã chuẩn hóa, đã publish, chỉ xem. Dùng cùng 43 người được đánh giá và cùng bộ KRA - KPI của template hiện tại (không dựng lại lịch sử template, yêu cầu, nhân sự của 2025). Điểm 2025 do hệ thống tự tính từ mức chấm sinh sẵn (bộ sinh có seed cố định nên lần nào nạp cũng ra cùng kết quả); không ghi 43 dòng điểm 2025 vào xlsx. Hiện ở ô chọn chu kỳ của menu 3, 4, 5, 6 (chỉ xem), D7 (so sánh 2 chu kỳ), D9 (lịch sử cá nhân). Chu kỳ 2026: có các mốc nạp sẵn (đã nộp mục tiêu; xong Mid-Year; đang mở Year-End) để bro mở demo đúng giai đoạn, cộng nút sinh dữ liệu cho người còn lại |


## G. Trả lời của BA lead cho mục F (đêm 16/11/2026; ghi vào file ngày 17/11/2026 từ `docs/HANDOVER_Opus_5.5.md` mục 3)

| # | Việc đã chốt | Lời gốc | Nơi sẽ ghi |
|---|---|---|---|
| G1 (F1) | Đúng như đề xuất ở F1: màn hình của nhân viên (menu 6) luôn có cả hai ô achievement; ô của L1 chỉ hiện số khi nhân viên được thấy rating của L1 (Year-End: sau publish; Mid-Year: khi L1 Submit); trước đó ô ghi "Hiện sau khi công bố". | > "F1: bro đang hiểu đúng và không cần sửa gì thêm" | CR-004 dòng 9 điểm d |
| G2 (F2) | Tải tài liệu lên KPI: **cả nhân viên và L1 đều tải được file (không bắt buộc) trên từng KPI.** Thay cho câu "L1 không tải file" ở F2. Phần còn lại của F2 (phía nhân viên) đúng như đề xuất: tải ở menu 6 khi tự đánh giá; Mid-Year và Year-End mỗi đợt một bộ file riêng; thêm / xóa được khi bản tự đánh giá còn nháp và còn hạn, Submit hoặc quá hạn thì khóa; ai thấy self rating thì thấy và tải về được file; tối đa 5 file mỗi KPI mỗi đợt, mỗi file tối đa 5 MB; loại PDF, Word, Excel, PowerPoint, ảnh JPG / PNG; không ảnh hưởng điểm; BR-46, TS-34; BPMN không đổi. | > "both employee and manager can upload files (optional) for each KPI"; > "còn lại bro hiểu đúng gòi nhé" | CR-004 dòng 11; chi tiết phía L1 ở H1 |
| G3 (F3) | Bộ dữ liệu 2025 đúng như đề xuất ở F3. | > "F3: bro hiểu đúng gòi nhé" | CR-001; CR-004 dòng 12 |

## H. Điểm đã hỏi bro ngày 17/11/2026 (bro đã trả lời, xem mục I; đề xuất H2 không còn dùng)

| # | Điểm | Đề xuất của tui |
|---|---|---|
| H1 (G2) | Chi tiết tải file phía L1 (bro mới chốt "L1 cũng tải được", chưa nói lúc nào, ai thấy) | L1 (hoặc người làm thay) tải ở menu 5 khi đang chấm, mỗi đợt một bộ file riêng; thêm / xóa được tới khi L1 Submit, Submit thì khóa (giống rating của L1, BR-37); cùng giới hạn 5 file mỗi KPI mỗi đợt, 5 MB mỗi file, cùng loại file. Ai thấy file của L1 thì theo luật xem rating của L1 (BR-36): Campus HR, Corporate HR thấy khi L1 Submit; nhân viên thấy ở Year-End sau publish, ở Mid-Year khi L1 Submit |
| H2 (A9) | "Vào giữa chu kỳ" tính từ mốc nào. docx v9.4b còn 2 câu cho nhân viên mới vào nhận goal sheet (mục 5.2 E) và mục 8 dòng 40 cho giao goal sheet Exception tới hết 31/07 | Mốc là lúc hệ thống giao mục tiêu của chu kỳ (SP3, tháng 1/2026): ai lúc đó đủ điều kiện (Active, PMS eligible = Y, có tài khoản) thì có goal sheet 2026. Ai được HRMS thêm vào sau đó thì không có goal sheet 2026, không được rating, bắt đầu từ chu kỳ 2027. Ai nghỉ việc trước khi publish thì không có final rating của chu kỳ. Mục 8 dòng 40 giữ nguyên (chỉ nói về người đã có mặt từ đầu nhưng goal sheet bị Exception); 2 câu ở mục 5.2 E bỏ phần "nhân viên mới vào" |
| H3 | docx mục 1.1 và bảng phân công còn ghi ứng dụng demo do Huy làm (0009 A2: Huy chưa làm app) | Không sửa nếu bro không bảo |

## I. Trả lời của BA lead cho mục H (17/11/2026)

| # | Việc đã chốt | Lời gốc | Nơi sẽ ghi |
|---|---|---|---|
| I1 (H1) | Chi tiết tải file phía L1: đúng như đề xuất ở H1. | > "chốt đề xuất point #1 của bro" | CR-004 dòng 11; BR-46, TS-34 |
| I2 (H2) | **Không theo đề xuất H2.** Nhân viên vào giữa chu kỳ vẫn được giao mục tiêu, xem và Submit mục tiêu tới hết mốc 31/07; vào sau mốc đó thì không có rating của chu kỳ. Người vào giữa năm vẫn được rating ở Year-End, vì Mid-Year không tính vào final rating. BA lead cho tui đề xuất thêm cách xử lý (mục J). | > "nếu employee onboard ngang thì allow them to view and submit assigned goal cho tới khi hạn cuối của manager rating ở mid year review (mốc gốc mà không tính ngày gia hạn là 31/07) vì mid year không tính điểm final rating -> nên sau mốc này thì ko có rating cho employee onboard"; > "tui muốn concept ở đây là các employee onboard mới giữa năm thì vẫn eligible for rating ở year end review nên bro có thể đề xuất thêm về handler cho case onboard ngang này" | CR-004 dòng 5; BR-13, TS-35; docx mục 1.5, mục 8 dòng 57 |
| I3 (H2) | Người nghỉ việc giữa chu kỳ: đúng như đề xuất ở H2 (nghỉ trước khi publish thì không có final rating của chu kỳ). | > "còn lại bro hiểu đúng về case handler khi có employee nghỉ ngang" | CR-004 dòng 5; BR-13 |

Đối chiếu mốc trong docx v9.4b (BA lead bảo coi lại: "tui cần bro coi lại các mốc trong file docx định hướng latest"):
- Mid-Year: tự đánh giá 01/06 - 20/06, L1 chấm 21/06 - 15/07. Hai hạn này chỉ để hệ thống nhắc; cả hai vẫn Submit trễ được tới hết **31/07**, rồi hệ thống tự đóng Mid-Year (mục 1.5, BR-43). Mid-Year không có nút gia hạn.
- Vậy mốc "31/07" trong lời BA lead là **ngày hệ thống đóng Mid-Year**, không phải hạn L1 chấm (15/07). Tài liệu ghi mốc của I2 là "ngày đóng Mid-Year (31/07)", cùng mốc với mục 8 dòng 40 (goal sheet Exception giao được tới hết 31/07).
- Hạn nộp mục tiêu 28/02 cũng chỉ là hạn để nhắc: goal sheet còn Assigned tới hết 31/07 thì sang MY Completed, có cờ, vẫn đánh giá Year-End (BR-43, TS-31).
- Hai câu về "nhân viên mới vào" ở mục 5.2 E giữ nguyên (người mới nhận bản đang dùng của campus lúc giao).

## J. Cách xử lý người vào giữa chu kỳ (đề xuất gửi bro ngày 17/11/2026; bro đã chốt J1, J2, J4, J6, J7, J8; **J3, J5 chưa chốt**, xem mục K)

| # | Điểm | Đề xuất của tui | Gốc |
|---|---|---|---|
| J1 | Ai giao goal sheet cho người mới | Hệ thống tự giao theo chức danh ngay khi hồ sơ từ HRMS vào PMS (Active, PMS eligible = Y, có tài khoản), tới hết 31/07; dùng bản đang dùng của campus lúc giao. Trùng / thiếu template thì thành Exception như thường | BR-13, BR-14, mục 5.2 E, mục 8 dòng 40 (đã có) |
| J2 | Hạn nộp mục tiêu của người mới | Submit được tới hết 31/07 (I2). Hạn để hệ thống nhắc = ngày muộn hơn giữa 28/02 và ngày giao + số ngày Submit lại của policy (7 ngày), không quá 31/07 | Mới; dùng lại công thức của BR-39 |
| J3 | Người mới chưa Submit mục tiêu tới hết 31/07 | Giống người cũ chưa Submit: goal sheet sang MY Completed, có cờ "Mid-Year chưa hoàn tất", vẫn đánh giá Year-End | BR-43, TS-31 (đã có) |
| J4 | Mid-Year của người mới | Còn kịp trong 01/06 - 31/07 thì tự đánh giá và L1 chấm như thường; không kịp thì có cờ, không chặn Year-End | BR-43 (đã có) |
| J5 | Year-End của người mới | Như mọi người; vào calibration pool của campus. KPI, target, trọng số theo template, không chia theo số tháng làm việc; L1 cân nhắc khi chọn mức (L1 được chọn khác mức gợi ý, kèm nhận xét) | Mới (câu "không chia theo số tháng"); BR-18 |
| J6 | Vào sau 31/07 | Không có goal sheet của chu kỳ, không rating, bắt đầu từ chu kỳ sau; nếu là L1 thì vẫn chấm cho direct report | I2; BR-29 |
| J7 | Người nghỉ việc (chi tiết của I3) | HRMS chuyển Inactive trước khi pool publish: goal sheet giữ status lúc nghỉ, không vào chuẩn hóa (đang ở trong pool thì ra khỏi pool, mức gợi ý tính lại), không có final rating; nghỉ sau publish thì giữ kết quả đã công bố | I3; BR-30 |
| J8 | Kiểm thử | Thêm TS-35: một người vào 15/06 (có goal sheet, có final rating), một người vào 05/08 (không có goal sheet), một người nghỉ ngày 10/12 trước publish (ra khỏi pool) | Mới |

Nơi ghi (v9.5, không gồm J3, J5): BR-13 (viết lại), BR-45 (câu cuối), TS-35 (mới), README của xlsx; docx mục 1.2 (bảng phạm vi), mục 1.5 (thêm một gạch đầu dòng), mục 3 (câu "PMS chỉ cover tới đây"), mục 8 dòng 11 và dòng 57. Không thêm field, không thêm status, không đổi BPMN.

## K. Trả lời của BA lead cho mục J (17/11/2026) và kết quả kiểm J3, J5

| # | Việc đã chốt | Lời gốc |
|---|---|---|
| K1 | J1, J2, J4, J6, J7, J8: chốt như đề xuất. | > "còn point còn lại tui chốt" |
| K2 | Build v9.5 ngay, không chờ J3, J5. Bản v9.5 không ghi câu nào của J3, J5. | > "tạm thời bro build v9.5 trước đi còn 2 points J3 và J5 phải check gòi consult tui thêm" |
| K3 | J3 chưa chốt: BA lead nhớ là có rule tự động nộp mục tiêu, bảo kiểm lại. | > "J3: ủa tui nhớ là có rule tự động nộp mục tiêu mà nhỉ -> bro check lại xem" |
| K4 | J5 chưa chốt: BA lead bảo kiểm xem target của KPI đang đặt cho cả năm hay cho mỗi 6 tháng. | > "J5: \"người vào tháng 6 vẫn dùng target cả năm\" -> bro nêu point này làm tui thấy hổng nghiệp vụ gòi"; > "check lại cho tui hiện tại nghiệp vụ đang theo hướng nào khi tạo KRA KPI library thì target đang set theo cho cả năm hay cho mỗi 6 tháng để chia ra cho mid year rating và year end rating" |

Kết quả kiểm (17/11/2026, trên nguồn build v9.4b, BPMN và `docs/decisions/`):
- **J3:** không có rule nào tên "tự động nộp mục tiêu". BPMN chỉ có "Automatically Assign Goal" (hệ thống tự **giao**) và "Submit Goal" (nhân viên tự bấm). Ba luật tự động đã chốt là: tính 5B khi quá hạn tự đánh giá, tự đóng Mid-Year hết 31/07, khóa phần chấm của L1 sau 15/12 (mục D3, E7). Luật gần nhất với ý của BA lead là BR-43: hết 31/07, goal sheet còn Assigned (chưa nộp mục tiêu) tự sang MY Completed, có cờ, và vẫn đánh giá Year-End (TS-31).
- **J5:** mỗi KPI trong KRA - KPI library chỉ có **một** target, không gắn với kỳ nào (Data_Dictionary: KPI.target; BR-42). Mid-Year và Year-End dùng chung target đó; achievement lưu riêng từng đợt. Mô tả KPI cho thấy target là của cả năm (COM-03: "Số giờ đào tạo chuyên môn hoàn thành trong năm", target 30 giờ). KPI dạng tỷ lệ hoặc điểm trung bình (ACA-01, ACA-02, COM-01, VB-01 ...) không bị ảnh hưởng; KPI dạng cộng dồn (ACA-05, COM-03, ADM-01, FIN-01, OPS-02, LDR-03) thì ở Mid-Year và với người vào giữa năm, achievement nửa năm bị so với target cả năm.
- Hai điểm này sẽ hỏi lại BA lead (mỗi điểm một đề xuất) sau khi build v9.5.

## L. Trả lời của BA lead ngày 18/11/2026 (J3, J5, câu Q1 của reviewer CR004_1, gia hạn tự đánh giá)

Ghi bởi Opus 5.5 (nhận việc từ Fable ngày 18/11/2026).

| # | Việc đã chốt | Lời gốc |
|---|---|---|
| L1 (J3) | Luật "tự động nộp mục tiêu khi hết 31/07" chính là BR-43, ghi rõ thêm: hết 31/07 mà goal sheet chưa Submit mục tiêu thì hệ thống nộp thay bằng đúng mục tiêu đang được giao, ghi "Hệ thống nộp thay", goal sheet sang MY Completed có cờ "Mid-Year chưa hoàn tất", vẫn đánh giá Year-End. Áp cho mọi người (người cũ và người vào giữa chu kỳ). 28/02 chỉ là hạn để nhắc, không tự nộp | > "okay tui chốt đề xuất cho J3" |
| L2 (J5) | Mỗi KPI một target cho cả năm; không thêm target 6 tháng. Người vào giữa năm không chia target theo số tháng làm việc; L1 cân nhắc khi chọn mức (chọn khác mức gợi ý thì ghi nhận xét, BR-18). BA lead đề xuất thêm cách gợi ý mức ở Mid-Year: xem mục M (chờ chốt) | > "đề xuất J5 okay nhưng thử suy nghĩ và đánh giá thêm cái đề xuất của tui" |
| L3 (Q1) | Campus có 2 Campus HR: người này không gia hạn, không giao lại goal sheet của người kia; mọi goal sheet của Campus HR do Corporate HR xử lý (khớp docx mục 8 dòng 44) | > "đề xuất Q1 okay" |
| L4 | Số ngày gia hạn tự đánh giá Year-End tối đa do Corporate HR đặt ở Appraisal Policy (menu 8.1, field `self_ext_max_days`); "5 ngày làm việc" là giá trị của POL-2026. Không đổi luật: BR-34 đã ghi đúng | > "\"tối đa 5 ngày\" ở đây chỉ là ví dụ chứ đúng là số ngày tối đa phải do corp hr configure trong appraisal policy đúng ko bro" |

Kết quả kiểm theo yêu cầu của BA lead:
- **Số HR đã chốt** (xlsx User_Account, docx mục 3 và bảng tài khoản demo, mục 8 dòng 9). Corporate HR có 12 người ở HQ: Director HR (phụ trách tất cả) và mỗi campus 1 Manager + 1 - 2 Executive phụ trách chính (C01: 3 người, C02 - C05: 2 người); ai cũng quản lý được mọi campus. Campus HR: mỗi campus 1 người (C01 Quách Thị Phương EMP-027, C02 Võ Phương Thảo EMP-041, C03 Trương Hồng Nhung EMP-050, C04 Thái Ngọc Hân EMP-060, C05 Hoàng Thị Mai Anh EMP-069). Không có quyết định nào giới hạn số Campus HR mỗi campus; trường hợp của L3 chỉ xảy ra khi Corporate HR gán thêm một Campus HR ở menu 8.3.
- **Gia hạn (L4).** BR-34, docx 4.9, bảng Thuật ngữ và bảng Appraisal Policy đã ghi số ngày lấy từ policy. Còn 4 câu ghi "tối đa 5 ngày làm việc" như số cố định: docx mục 1.5 (câu trong ảnh BA lead gửi), mô tả menu 3 (bảng 17), Overview Campus HR (bảng 19), mục 8 dòng 17. Sửa chữ ở bản v9.5a thành "tối đa số ngày làm việc của Appraisal Policy (POL-2026: 5 ngày, muộn nhất 06/11/2026)".

## M. Đề xuất của BA lead cho gợi ý mức ở Mid-Year (18/11/2026) và đánh giá của tui (bro đã chốt, mục N)

Lời gốc:
> "ở mid year nếu progress (tính ra từ target và achievement) là 50% thì hệ thống hiểu là 100% vì đang đúng tiến độ nên vẫn gợi ý mức điểm ứng với 100% theo rubric -> cái này sẽ có cue gì đó để tránh hiểu nhầm hoặc hiển thị thẳng là 100% kèm cue đúng tiến độ chẳng hạn"

Đánh giá:
- Ý này đúng cho KPI **cộng dồn trong năm**, sai cho KPI dạng tỷ lệ hoặc điểm trung bình. Ví dụ ACA-01 (điểm dự giờ, target 80/100): ở Mid-Year thầy Cao Minh Quân được 80 điểm, nếu so với một nửa target (40) thì ra 200% và gợi ý 1A, sai.
- KRA - KPI library hiện chỉ có Progress type (Percentage / Number) và Direction (Higher / Lower); không có thuộc tính nào cho hệ thống biết KPI nào cộng dồn. Nên cần một thuộc tính mới.
- 5 KPI đang dùng là dạng cộng dồn: ACA-05 (2 sáng kiến), COM-03 (30 giờ), ADM-01 (120 hồ sơ), FIN-01 (1.500 triệu, càng thấp càng tốt), OPS-02 (3 lỗi, càng thấp càng tốt). LDR-03 không cộng dồn (số học sinh đang học là số tại một thời điểm; mục K ghi nhầm LDR-03 vào nhóm này).

Đề xuất:
- **M1.** Thêm thuộc tính KPI "Cộng dồn trong năm" (Y / N) vào KRA - KPI library. Chỉ Corporate HR đặt, khóa trong template Published như target (BR-42). Master data: Y cho 5 KPI trên, N cho các KPI còn lại.
- **M2.** Ở Mid-Year, với KPI cộng dồn = Y: mốc giữa năm = 50% target (Mid-Year xét nửa đầu năm). Progress = achievement ÷ mốc giữa năm × 100 (KPI càng thấp càng tốt: mốc ÷ achievement × 100), rồi so với rubric để gợi ý mức như thường. Áp cho cả hai ô achievement. KPI cộng dồn = N, và mọi KPI ở Year-End: giữ như hiện tại (so với target cả năm).
- **M3.** Hiển thị ở Mid-Year cho KPI cộng dồn: thanh progress ghi "Tiến độ giữa năm" và % so với mốc; dòng phụ ghi số so với cả năm; nhãn "Đạt mốc giữa năm" khi từ 100% trở lên, "Chưa đạt mốc giữa năm" khi dưới 100%. Ví dụ COM-03 của Cao Minh Quân học 15 giờ: "Tiến độ giữa năm 100% · Đạt mốc giữa năm · Cả năm: 15 / 30 giờ (50%)", gợi ý 3A. FIN-01 chi 700 triệu: mốc 750 triệu, progress 107.14%, "Đạt mốc giữa năm".
- Người vào giữa năm dùng cùng mốc 50%; L1 cân nhắc thời gian làm việc khi chọn mức (L2).
- **Tác động:** tài liệu gom vào bản v9.5a: KPI_Library (cột mới), Data_Dictionary (KPI), BR-17 (một câu), BR-42 (thuộc tính bị khóa), docx phần library và Mid-Year, một bước TS Mid-Year dùng COM-03 của Cao Minh Quân. Code: INC-3 (library có thêm ô Y / N), INC-6 (gợi ý mức Mid-Year). Hai increment này chưa build nên không phải sửa code cũ. Điểm final, chuẩn hóa, Sample_Calculation không đổi (Mid-Year không tính điểm).

## N. Trả lời của BA lead ngày 18/11/2026 (mục M, số Campus HR, tên phiên bản)

| # | Việc đã chốt | Lời gốc |
|---|---|---|
| N1 | M1 - M3 chốt như đề xuất (thuộc tính KPI "Cộng dồn trong năm"; Mid-Year so với mốc giữa năm = 50% target; nhãn "Đạt / Chưa đạt mốc giữa năm") | > "chốt đề xuất M1 đến M3 nhé bro -> nhờ bro làm tiếp giúp tui" |
| N2 | Mỗi campus có 2 - 3 Campus HR (vì nhiều việc). Bổ sung vào org chart, master data và mọi chỗ khác phải cập nhật theo (CR-006) | > "mỗi campus cũng cho từ 2 đến 3 campus HR đi vì nhiều việc mà bro -> cái này thì chắc phải bổ sung vào org chart và master data (còn cần update cái nào nữa thì cứ triển nhé bro)" |
| N3 | Bản build tài liệu tiếp theo tên là **v10** (không dùng v9.5a) | > "build v9.5a -> đừng để tên version dài thế -> cho lên version 10 luôn đi nhé" |

Cách tui làm N2 (BA lead giao "cứ triển"; chi tiết và số liệu ở `docs/change_requests/CR-006.md`, BA lead muốn khác thì CR):
- C01 có 3 Campus HR, C02 - C05 mỗi campus 2 (giống cách chia Corporate HR: C01 là campus demo nên đông hơn). Thêm 6 người.
- 6 người mới thêm ở cuối danh sách nhân viên, mã EMP-074 - EMP-079 (EMP-073 đã dùng cho Coordinator mới trong kịch bản HRMS giả lập của INC-1). Mã, tên, L1, backup của 72 người cũ giữ nguyên, nên mọi ví dụ cũ (Cao Minh Quân EMP-022, Lâm Thị Thu EMP-020, Lý Nhật Minh EMP-048 ...) không đổi.
- Mỗi người mới giống Campus HR đang có: chức danh Executive, Human Resources (Campus), Reports To = Principal, quan hệ chuyên môn với Corporate HR Manager phụ trách campus, có tài khoản, role Campus HR + Employee, được đánh giá. Backup = Campus HR đang có của campus.
- Luật L3 áp dụng: Campus HR không gia hạn, không giao lại goal sheet của Campus HR khác; Corporate HR làm.

## O. Trả lời của BA lead ngày 18/11/2026 (câu Q1, Q2 của reviewer CR004_2, `docs/reviews/CR004_2_recheck.md` mục 5)

| # | Việc đã chốt | Lời gốc |
|---|---|---|
| O1 | Q1: Campus HR không xem và không làm gì trên goal sheet của Campus HR khác, kể cả cùng campus (không xem mục tiêu, tự đánh giá, L1 rating, điểm, nhận xét, tài liệu; không comment Mid-Year; không trao đổi với L1). Với goal sheet của chính mình vẫn chỉ có quyền Employee. Mọi việc HR trên goal sheet của Campus HR do Corporate HR làm | > "okay chốt làm 2 đề xuất cho Q1 và Q2 nhưng phải update docx để khỏi quên nha bro ơi (đừng chủ quan nhé) -> còn lại tiếp tục làm như bro đã plan" |
| O2 | Q2: thuộc tính "Cộng dồn trong năm" chỉ đặt Y được với KPI cách đo Percentage; KPI Number luôn là N. Form KRA - KPI (INC-3) chặn | (cùng lời gốc) |
| O3 | Ghi vào docx / xlsx ngay (bản v11), không để tới lần build sau | (cùng lời gốc) |

Cách tui làm (chi tiết ở `docs/change_requests/CR-007.md`; BA lead muốn khác thì CR):
- O1 áp như luật "goal sheet của chính mình" đã có ở BR-36 ("Áp cho Dashboard và mọi màn hình"): phạm vi của Campus HR trên dữ liệu đánh giá = goal sheet của campus mình trừ goal sheet của Campus HR. Nên số liệu Dashboard, báo cáo D1 - D10 của Campus HR cũng không tính các goal sheet này; Corporate HR thấy đủ. Ví dụ C01 (21 người được đánh giá, 3 Campus HR): thẻ "% đã tự đánh giá Year-End" của Campus HR tính trên 18 người, của Corporate HR trên 21 người.
- Việc chạy chung cho cả campus theo template (Apply, giao tự động, áp lại trong cửa sổ điều chỉnh) vẫn gồm goal sheet của Campus HR, như với goal sheet của chính mình từ trước (TS-27: cả 8 goal sheet TPL-NAS của C01 về Assigned).
- Trao đổi Year-End trên goal sheet của Campus HR: chỉ L1 (Principal) với Corporate HR. Ví dụ Quách Thị Phương (EMP-027) không thấy điểm trước chuẩn hóa 8.10 (2A) của Lưu Thị Thanh Tuyền (EMP-075); Corporate HR thấy.
- O2: 5 KPI cộng dồn đang có (ACA-05, COM-03, ADM-01, FIN-01, OPS-02) đều là Percentage, nên master data không đổi; script build kiểm lại điều này mỗi lần chạy.
- Nơi ghi: BR-36, BR-42, Role_Permission, Menu_Structure, Data_Dictionary, KPI_Library, TS-29, TS-37 (mới); docx mục 3, 4.3, 5.1.1 (Bảng 3), 6.3, mục 8 dòng 19, 44, 59, 60; Hình 5. Spec: PM-17, 19, 20, 21, 22, 27, 31, 35, 37, 44; BR-36.9, BR-42.3; TS-29.2, TS-37.1 - 37.3. Code: chưa phải sửa (INC-3, INC-5 trở đi chưa build).

## P. Trả lời của BA lead ngày 18/11/2026 về giao diện (CR-008 lượt 4 - 5)

| # | Đã chốt | Lời gốc | Nơi ghi |
|---|---|---|---|
| P1 | Bộ 3 màu mới, thay C8: Primary Deep Rose `#BE185D`, Secondary Emerald `#047857`, Tertiary Indigo `#3730A3`. Bro đưa 2 bộ (Rose + Emerald + Indigo; Vivid Pink + Teal + Violet), giao tui chọn; tui chọn bộ thứ nhất (lý do ở CR-008 mục "Lượt 5"). | > "tui vẫn chưa ưng bộ màu bro đề xuất nhưng tui có 2 đề xuất final như 2 ảnh tui đính kèm -> bro thấy bộ nào okay hơn thì triển nhé" | CR-008, `docs/design/06_UI_Standard.md` mục 2 |
| P2 | Bộ lọc một kiểu cho cả hệ thống: ô tìm + nút "Bộ lọc" chứa hết các trường lọc + chip lọc đang bật. | > "còn các points còn lại tui okay chốt nhé" (trả lời 4 điểm ở CR-008 mục "Góp ý lượt 4") | `06_UI_Standard.md` mục 7 |
| P3 | Employee Directory chỉ giữ một trạng thái (Active / Inactive của nhân viên); bỏ cột Tài khoản và ô lọc "Có tài khoản". | (cùng lời gốc P2) | `06_UI_Standard.md` mục 6 |
| P4 | Dựng design system thật: font Be Vietnam Pro, trạng thái trong bảng là chấm màu + chữ, bộ component dùng chung, trang mẫu trong Demo tools; cài plugin `frontend-design` và `Design` của Anthropic. | (cùng lời gốc P2) | `06_UI_Standard.md` |
| P5 | Cài và áp GSAP skill, Taste skill cho các INC sau. | > "cài thêm và áp dụng "Gsap skill" & "Taste skill" cho các INC sau lun nhé" | CR-008 mục "Lượt 5" (GSAP đã cài; Taste skill: xem ghi chú ở đó) |

## Q. Trả lời của BA lead ngày 18/11/2026 về câu hỏi của reviewer CR008_1

| # | Đã chốt | Lời gốc | Nơi ghi |
|---|---|---|---|
| Q1 | 7.1 và 7.2 không hiện email công việc; ô Nhân viên ở 7.2 là tên + mã (như lượt 5). Tài khoản chỉ xem ở 8.3. | > "sửa hết" (trả lời câu hỏi "sửa hết 10 finding, chọn Q1 - Q3 theo đề xuất của reviewer, rồi recheck") | brief INC-01, `03_Screens_API.md`, `06_UI_Standard.md` mục 6 |
| Q2 | Trạng thái "xong / đạt" (Active, Approved…) dùng xanh lá `green`, khác Emerald thương hiệu, để chấm trạng thái không trùng màu chip số đếm. | (cùng lời gốc Q1) | `frontend/src/lib/status.ts`, `06_UI_Standard.md` mục 2 |
| Q3 | Checklist giao diện đo thêm khổ 1280 x 800 (laptop demo, menu mở rộng). | (cùng lời gốc Q1) | `06_UI_Standard.md` mục 10 |

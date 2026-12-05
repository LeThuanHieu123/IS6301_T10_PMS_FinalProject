# INC-07 Year-End (menu 5 và 6 tab Year-End; menu 3 để gia hạn và HR trao đổi với L1)

- **Nguồn:** docx 4.9 (SP7), 5.1.1 (Bảng 3), 6.2 - 6.5 (thang, rubric, tính điểm); xlsx Sample_Calculation; BR-08 (vế tra mức), BR-09 (vế chọn mức), BR-17 - BR-21, BR-29 (vế đổi L1), BR-32 (Calculate), BR-33, BR-34, BR-36 (vế Year-End), BR-37, BR-44 (vế đánh giá trễ, khóa), BR-45 (vế Year-End); decision 0003, 0004.
- **Phụ thuộc:** INC-6 (MY Completed); INC-2 (policy: tỷ lệ, số ngày gia hạn, hạn đánh giá tối đa của L1; lịch nhắc).
- **Trạng thái brief:** khung. Chi tiết hóa trước khi bắt đầu INC-7.

## Màn hình
- **Menu 6, tab Year-End (Employee):** tự đánh giá; thấy hạn và hạn gia hạn; trước publish không thấy L1.
- **Menu 5, tab Year-End (L1 / backup):**
  - nhận xét từng KPI; achievement Manual hoặc Automation (giả lập); gợi ý mức; chọn mức; Submit (Submit xong thì khóa);
  - khung trao đổi nội bộ với HR;
  - sau Submit vẫn thấy điểm L1 và điểm Year-End trước chuẩn hóa của team.
- **Menu 3:** Campus HR gia hạn tự đánh giá (kèm lý do); Campus HR, Corporate HR trao đổi với L1.
- **Engine tính điểm trước chuẩn hóa:**
  - golden test: 7.758 → 2A; 5.634 → 3A; 7.49 / 7.50; self 0% → 7.62;
  - ranh giới range: 100% / 100.5% / 130%.
- **Job:**
  - hết hạn tự đánh giá (theo từng người): YE Self-Missing, 5B;
  - hết hạn đánh giá tối đa của L1: YE Manager-Missing.

## Đã chốt (10/11/2026, decision 0007)
- Q-02: bắt buộc nhận xét, cho cả L1 và nhân viên (DR-22).
- Q-09: một lần ngày 01/12; L1 Submit trễ sau đó thì báo có người mới vào pool (DR-26).
- Q-10a: có, nhân viên cũng không chọn được (DR-27).
- Q-01: chỉ là mốc kế hoạch; hệ thống chỉ chặn ở ngày có trong BR / Data_Dictionary (DR-21).

## Không làm
- Calibration Board, publish (INC-8).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-7 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 94 mục. Gate G4 của INC-7 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-7`).

**Vế BR**

- `BR-08.3` Tra mức theo progress dùng đúng quy tắc range: 100% → 3A, 100.5% → 2B, 130% → 1A (default rubric).
- `BR-09.2` Mức đã tắt không chọn được khi L1 đánh giá; gợi ý mức dùng range đã gộp; khi nhân viên tự đánh giá cũng không chọn được. _(Vế khi nhân viên tự đánh giá: Q-10a chốt 10/11/2026 (DR-27).)_
- `BR-13.4@INC-7` Người vào giữa chu kỳ (tới hết 31/07) được đánh giá Year-End như mọi người và vào calibration pool của campus, vì Mid-Year không tính điểm (BR-33).
- `BR-13.6` Target của KPI không chia theo số tháng làm việc: người vào giữa năm dùng target cả năm như mọi người; L1 cân nhắc thời gian làm việc khi chọn mức (chọn khác mức gợi ý thì ghi nhận xét, BR-18). _(BA lead chốt 18/11/2026 (decision 0009 L2).)_
- `BR-17.1` Progress của từng ô achievement: Percentage = achievement ÷ target × 100 (KPI càng thấp càng tốt: target ÷ achievement × 100; achievement = 0 thì gợi ý mức cao nhất đang bật của rubric, DR-35); Number = achievement.
- `BR-17.2` Hệ thống so progress của từng ô với achievement range để gợi ý mức cho từng bên. Achievement chỉ để gợi ý mức: điểm tính từ mức hai bên chọn (BR-20).
- `BR-17.3@INC-7` Mỗi KPI có hai ô achievement: Achievement (Emp.) do nhân viên nhập khi tự đánh giá (menu 6), Achievement (Manager) do L1 nhập khi đánh giá (menu 5); Mid-Year và Year-End lưu riêng. _(BA lead chốt 16/11/2026 (decision 0009 C4, E6, G1).)_
- `BR-17.4` Thanh progress trên màn hình tính theo ô của L1 khi người xem thấy được số đó (BR-36), còn không thì theo ô của nhân viên.
- `BR-17.5@INC-7` Mỗi KPI có một target cho cả năm, dùng chung cho Mid-Year và Year-End. Ở Mid-Year, KPI có cumulative = Y (cộng dồn trong năm) so với mốc giữa năm = 50% target: progress = achievement ÷ (target × 50%) × 100 (KPI càng thấp càng tốt: (target × 50%) ÷ achievement × 100), áp cho cả hai ô; KPI không cộng dồn và mọi KPI ở Year-End so với target cả năm. _(BA lead chốt 18/11/2026 (decision 0009 L2, N1).)_
- `BR-18.1` Auto Rating On: hệ thống đồng bộ số từ hệ thống ngoài (giả lập) vào cả hai ô achievement và gợi ý mức; nhân viên sửa được ô của mình, L1 sửa được ô của mình.
- `BR-18.2` Auto Rating Off: nhân viên nhập ô của mình; ô của L1 được điền sẵn bằng số của nhân viên và L1 sửa được; nhân viên bị tính 5B vì thiếu self-rating thì ô của L1 để trống cho L1 nhập.
- `BR-18.3` Ở cả hai chế độ, nhân viên và L1 đều chọn được mức khác mức gợi ý của mình; chọn khác thì bắt buộc ghi nhận xét. Nhận xét của nhân viên lưu cùng self rating; L1, Campus HR, Corporate HR thấy khi nhân viên Submit. _(Chọn mức khác mức gợi ý thì bắt buộc nhận xét: Q-02 chốt 10/11/2026 (DR-22).)_
- `BR-19.1` Nhân viên phải tự đánh giá đủ mọi KPI có trọng số hiệu lực > 0 mới Submit self rating; L1 cũng phải đánh giá đủ mới Submit.
- `BR-20.1` Điểm của mức: 1A = 10, 1B = 9, 2A = 8, 2B = 7, 3A = 6, 3B = 5, 4A = 4, 4B = 3, 5A = 2, 5B = 1.
- `BR-20.2` Điểm KPI Year-End = self% × điểm mức self + L1% × điểm mức L1; điểm KRA = Σ(điểm KPI × trọng số KPI trong KRA) ÷ 100; điểm Year-End = Σ(điểm KRA × trọng số KRA) ÷ 100. Cao Minh Quân: 7.758.
- `BR-21.1` Làm tròn half-up (dưới .5 xuống, từ .5 lên) sau khi làm tròn 6 chữ số; backend giữ số lẻ; giao diện hiện mức đã làm tròn ở mọi tầng; điểm tổng tính từ số lẻ. 7.49 → 2B, 7.50 → 2A.
- `BR-29.3` Year-End: HRMS đổi Reports To thì người mới làm các bước còn lại; rating, nhận xét của L1 và trao đổi L1 ↔ HR đã có giữ nguyên, lưu người đã làm.
- `BR-32.6` SP7: Notify to Manager khi nhân viên Submit tự đánh giá Year-End.
- `BR-32.7` SP8: Notify Corp HR to start Normalization là system task. _(Q-09 chốt 10/11/2026 (DR-26): một lần ngày 01/12; L1 Submit trễ sau đó thì báo có người mới vào pool. docx 4.10 sửa ở v9.3.)_
- `BR-32.3` Calculate Score pre Normalization là system task, chạy khi L1 Submit.
- `BR-33.1` Final rating chỉ lấy từ Year-End; tỷ lệ Self : L1 lấy từ Appraisal Policy đã chốt vào chu kỳ (POL-2026 30 : 70).
- `BR-34.1` Hạn tự đánh giá Year-End 31/10; Campus HR gia hạn cho từng người tối đa self_ext_max_days ngày làm việc của policy (POL-2026: 5, muộn nhất 06/11/2026), bắt buộc lý do; chỉ gia hạn được khi hạn hiện tại chưa qua; gia hạn nhiều lần được nếu tổng không quá số ngày tối đa; ngày làm việc = thứ Hai tới thứ Sáu, chưa tính ngày lễ (DR-30). Goal sheet của Campus HR (kể cả Campus HR khác cùng campus) thì Corporate HR gia hạn (DR-29, 0009 L3).
- `BR-34.2` Hết hạn (kể cả gia hạn) mà chưa Submit (kể cả đã lưu nháp): khóa, phần self = 5B ở mọi KPI, cờ 'Thiếu self-rating', status YE Self-Missing; L1 vẫn đánh giá bình thường. Cao Minh Quân: 5.634 → 3A.
- `BR-36.1` Trước publish, Employee không thấy mức L1, điểm L1, điểm Year-End, final rating; self rating của mình luôn xem được.
- `BR-36.2` Campus HR (campus mình) và L1 (direct report) xem L1 rating đã Submit và điểm Year-End trước chuẩn hóa bất cứ lúc nào; L1 rating chưa Submit chỉ người đang đánh giá thấy (L1, hoặc backup / L1 mới làm thay). _(Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee (DR-29); goal sheet của Campus HR khác: BR-36.9.)_
- `BR-36.4` Nhận xét của L1 ở Year-End: Campus HR, Corporate HR thấy khi L1 Submit.
- `BR-36.7@INC-7` Ô Achievement (Manager) đi theo L1 rating: màn hình của nhân viên luôn có cả hai ô achievement; ô của L1 chỉ hiện số khi nhân viên được thấy rating của L1 (Year-End: sau publish; Mid-Year: khi L1 Submit), trước đó ô ghi 'Hiện sau khi công bố' ở Year-End và 'L1 chưa đánh giá' ở Mid-Year. Áp cho cả ô Achievement (Manager), khối 'L1 đánh giá' và ô trong bảng KPI mà nhân viên thấy. _(CR-026 (decision 0028 B6): chữ 'L1 chưa đánh giá' ở Mid-Year.)_
- `BR-36.9@INC-7` Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì Campus HR không xem (mục tiêu, tự đánh giá, rating, điểm, nhận xét, tài liệu), không comment, không trao đổi với L1. Mọi việc HR trên goal sheet của Campus HR do Corporate HR làm. Apply, giao tự động, áp lại trong cửa sổ điều chỉnh cho cả campus vẫn gồm các goal sheet này. Số liệu Dashboard của Campus HR không tính goal sheet của Campus HR. _(Decision 0009 O1 (CR004_2 Q1, BA lead 18/11/2026). Ví dụ EMP-027 không thấy điểm trước chuẩn hóa 8.10 (2A) của EMP-075; Corporate HR thấy. TS-37.)_
- `BR-37.1` Year-End không có trao đổi giữa Employee và L1; L1 ghi nhận xét trên từng KPI.
- `BR-37.2` Trao đổi nhiều vòng chỉ giữa L1 và Campus HR / Corporate HR trên goal sheet, trong Year-End tới khi publish; nội bộ, Employee không bao giờ thấy.
- `BR-37.3` L1 Submit thì rating khóa; trao đổi không mở lại rating; HR muốn điều chỉnh thì qua chuẩn hóa.
- `BR-43.5` Cờ 'Mid-Year chưa hoàn tất' không chặn Year-End: người đó tự đánh giá và được đánh giá Year-End bình thường.
- `BR-44.1` Hạn L1 đánh giá Year-End 30/11; tới hết hạn đánh giá tối đa của policy (POL-2026: 15/12/2026) L1 vẫn đánh giá và Submit được, không ai phải bấm gia hạn; tab Year-End của L1 vẫn mở dù chu kỳ đã sang chuẩn hóa.
- `BR-44.2` Hệ thống chỉ báo hạn và nhắc (L1, kèm báo Campus HR) theo lịch ở 8.4; không tự đánh giá thay.
- `BR-44.3` Quá hạn tối đa mà L1 chưa Submit: khóa phần đánh giá, goal sheet sang YE Manager-Missing, cờ 'Thiếu L1 rating', không vào chuẩn hóa, không có final rating.
- `BR-45.3` Như BR-45.2 ở Year-End, kể cả bản L1 đang đánh giá dở và trao đổi với HR.
- `BR-45.6` Year-End: HRMS đổi Reports To sang L1 mới thì backup thôi quyền, L1 mới làm tiếp.
- `BR-46.1@INC-7` Nhân viên (khi tự đánh giá ở menu 6) tải được file lên từng KPI, không bắt buộc, không ảnh hưởng điểm; Mid-Year và Year-End mỗi đợt một bộ file riêng; thêm / xóa được khi bản tự đánh giá còn nháp và còn hạn, Submit hoặc quá hạn thì khóa. _(BA lead chốt 16/11/2026 (decision 0009 E5, G2).)_
- `BR-46.2@INC-7` L1 hoặc người làm thay (khi đánh giá ở menu 5) tải được file lên từng KPI, không bắt buộc; thêm / xóa được tới khi Submit rating, Submit thì khóa (BR-37). _(BA lead chốt 17/11/2026 (decision 0009 G2, I1).)_
- `BR-46.3@INC-7` Mỗi bên tối đa 5 file mỗi KPI mỗi đợt, mỗi file tối đa 5 MB; loại file: PDF, Word, Excel, PowerPoint, ảnh JPG / PNG; file sai loại, quá dung lượng hoặc quá số lượng bị chặn kèm lý do.
- `BR-46.4@INC-7` Ai thấy rating của bên nào thì thấy và tải về được file của bên đó: file của nhân viên theo self rating (L1 hoặc người làm thay, Campus HR của campus, Corporate HR thấy từ lúc nhân viên Submit); file của L1 theo L1 rating (BR-36: Campus HR, Corporate HR thấy khi L1 Submit; nhân viên thấy ở Year-End sau publish, ở Mid-Year khi L1 Submit).
- `BR-47.5` Year-End dùng lại tab Tổng kết, ô thứ 5 tên là Kế hoạch năm tới; Submit Year-End (tự đánh giá và L1 đánh giá) cũng bắt đủ 5 ô như BR-47.1. _(Decision 0031 E4: làm sau khi merge PR #3 (code Year-End).)_

**Rule chỉ có trong docx**

- `DR-18` Hai ô achievement trên mỗi KPI, Mid-Year làm giống Year-End: hệ thống gợi ý mức cho từng bên ở mọi KPI; nhân viên vẫn chọn được mức khác kèm nhận xét (giống L1). Ở Mid-Year, KPI cộng dồn so với mốc giữa năm (BR-17.5). _(Bắt buộc nhận xét khi chọn khác mức gợi ý, cho cả nhân viên và L1 (Q-02 chốt 10/11/2026, DR-22).)_
- `DR-11` Self rating Year-End đã Submit thì khóa; L1 không sửa được self rating.
- `DR-12` Hiện cả mức gợi ý và mức L1 chọn, để Corporate HR thấy chỗ L1 đổi.
- `DR-21@INC-7` Mốc 'từ ngày' trong bảng mốc chỉ là mốc kế hoạch; hệ thống chỉ chặn / chuyển giai đoạn ở ngày có trong BR / Data_Dictionary (01/06, 31/07, 01/10, hạn tự đánh giá, 15/12, ngày khóa, 01/12).
- `DR-22` Chọn khác mức hệ thống gợi ý thì bắt buộc nhận xét (L1 và nhân viên); nhận xét của nhân viên lưu cùng self rating Year-End, L1 / Campus HR / Corporate HR thấy khi nhân viên Submit.
- `DR-27` Mức đã tắt Enable Rating thì nhân viên cũng không chọn được khi tự đánh giá.
- `DR-29@INC-7` Campus HR với goal sheet của chính mình chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì không xem, không comment, không trao đổi với L1; mọi việc HR trên goal sheet của Campus HR (giao lại, gia hạn, comment Mid-Year, trao đổi Year-End với L1) do Corporate HR làm; Apply, giao tự động, áp lại cho cả campus vẫn gồm các goal sheet này (BR-36.9).
- `DR-30` Gia hạn tự đánh giá chỉ trước khi hạn hiện tại qua; nhiều lần được nếu tổng không quá số ngày tối đa của policy; ngày làm việc = thứ Hai tới thứ Sáu, chưa tính ngày lễ.
- `DR-35` KPI càng thấp càng tốt mà achievement = 0: gợi ý mức cao nhất đang bật của rubric; nhân viên và L1 vẫn chọn mức khác được.
- `DR-40@INC-7` Mỗi campus có 2 - 3 Campus HR (C01: 3, C02 - C05: 2); ai cũng có đủ quyền Campus HR của campus mình; không ai xem hay làm việc HR trên goal sheet của Campus HR khác (Corporate HR làm, DR-29). _(CR-006; seed 6 người EMP-074 - EMP-079 kiểm ở INC-1. Số 2 - 3 là dữ liệu mẫu: menu 8.3 không giới hạn số Campus HR của một campus (CR004_2 finding 7).)_

**Bước TS**

- `TS-05.2` Đánh giá một KPI của goal sheet TPL-AST. → Không chọn được 1A.
- `TS-10.1` EMP-022 mở menu 6: COM-03 (Automation) đã đồng bộ 36 giờ ở ô Achievement (Emp.), COM-02 (Manual) nhập 95%; thử chọn mức khác mức gợi ý mà không ghi nhận xét; chọn mức theo gợi ý rồi Submit. → COM-03 gợi ý 1B, COM-02 gợi ý 3A; chọn khác mức gợi ý mà thiếu nhận xét thì bị chặn; trước publish ô Achievement (Manager) ghi 'Hiện sau khi công bố'.
- `TS-10.2` L1 EMP-020 mở menu 5: COM-03 đã có 36 giờ, COM-02 điền sẵn 95%; L1 sửa COM-02 thành 90%, đổi 4A → 3B kèm nhận xét. → COM-03 gợi ý 1B; COM-02 sau khi sửa gợi ý 4A, lưu mức 3B kèm nhận xét; điểm tính từ mức chọn, không từ achievement.
- `TS-11.1` Default rubric: achievement đúng 100%, 100.5%, 130%. → 3A, 2B, 1A.
- `TS-12.1` Theo Sample_Calculation: đổi mức self chọn và mức L1 chọn để điểm tổng = 7.49 và 7.50. → 7.49 → 2B, 7.50 → 2A; điểm tổng tính từ số lẻ, không từ KRA đã làm tròn.
- `TS-17.1` Theo Sample_Calculation: đổi mức self của ACA-01 từ 1B xuống 2A; đổi tỷ lệ self sang 0%. → Điểm KPI = 0.3 × S + 0.7 × L; mặc định 7.758; self 0% thì Year-End = điểm L1 tổng 7.62. _(Kiểm ở mức engine tính điểm với tỷ lệ là tham số (như ô vàng của Sample_Calculation); không sửa POL-2026 đang khóa.)_
- `TS-18.1` Campus HR EMP-027 gia hạn EMP-022 tới 04/11 kèm lý do, rồi gia hạn tiếp tới 06/11; thử gia hạn tới 09/11; Campus HR thử gia hạn goal sheet của chính mình và của Campus HR thứ hai của C01 (EMP-074), rồi Corporate HR EMP-004 gia hạn hai goal sheet đó; để hết hạn không Submit (đã lưu nháp); hạn đã qua thì thử gia hạn lần nữa. → Gia hạn hai lần được vì tổng không quá 5 ngày làm việc (số ngày tối đa của POL-2026); không cho quá 5 ngày làm việc; Campus HR không gia hạn được goal sheet của chính mình và của Campus HR khác, Corporate HR gia hạn được; hạn đã qua thì không gia hạn được; hết hạn: khóa, YE Self-Missing, self = 5B, cờ Thiếu self-rating; Year-End 5.634 → 3A; ô Achievement (Manager) để trống cho L1 nhập.
- `TS-28.1` L1 EMP-020 nhận xét COM-02 của EMP-022 rồi Submit; Campus HR EMP-027 hỏi về COM-02; L1 trả lời; L1 thử sửa mức COM-02; Employee mở tab Year-End. → L1 không sửa được rating sau Submit; trước publish Employee không thấy nhận xét và trao đổi.
- `TS-31.2` Ngày 01/10/2026 mở Year-End; EMP-038 (có cờ Mid-Year chưa hoàn tất) và EMP-040 tự đánh giá Year-End. → Cả hai tự đánh giá Year-End bình thường; cờ Mid-Year không chặn.
- `TS-32.1` C04: L1 EMP-056 chưa đánh giá tới 30/11; 10/12 Submit EMP-057, EMP-058; để EMP-059 tới hết 15/12/2026. → Từ 01/12 nhắc L1, báo Campus HR C04 theo lịch 8.4; 16/12 EMP-059 sang YE Manager-Missing (cờ Thiếu L1 rating), L1 không đánh giá được nữa.
- `TS-33.2` Dựng trạng thái 05/11/2026 (L1 đã đánh giá dở 1 người); EMP-037 Inactive; backup EMP-036 mở menu 5, làm tiếp bản dở, Submit 2 người; HRMS đổi Reports To sang Coordinator mới; Coordinator mới mở menu 5. → Backup thấy 3 giáo viên với nhãn 'Làm thay cho' L1 cũ, thấy bản dở, Submit được; rating lưu người Submit là backup; sau khi đổi: backup thôi thấy, Coordinator mới thấy cả 3 và đánh giá người còn lại; 2 rating đã Submit giữ nguyên.
- `TS-33.3` Biến thể: HRMS chuyển EMP-002 (backup của 5 Principal) sang Inactive, rồi chuyển Principal C02 EMP-036 (L1 của EMP-037, EMP-041, EMP-076; backup EMP-002) sang Inactive. → Backup EMP-002 đã nghỉ (tài khoản Locked) nên không ai làm thay được 3 goal sheet của EMP-037, EMP-041, EMP-076. _(v20 (decision 0024 B7): Principal không được đánh giá, ví dụ cũ (5 goal sheet của Principal) không còn.)_
- `TS-34.1` EMP-022 mở menu 6, tab Year-End: tải file PDF 1 MB lên ACA-01; thử tải file 6 MB, file .exe và file thứ 6 trên cùng KPI; xóa một file; Submit khi KPI khác không có file; thử thêm / xóa file sau Submit. → Tải được file đúng loại, tối đa 5 MB, tối đa 5 file mỗi KPI mỗi đợt; file sai loại, quá dung lượng hoặc quá số lượng bị chặn kèm lý do; không có file vẫn Submit được; sau Submit (hoặc quá hạn) không thêm / xóa được.
- `TS-34.2` L1 EMP-020 mở menu 5: xem và tải về file của nhân viên, tải một file lên ACA-01, Submit, thử xóa file. Campus HR C01 EMP-027 mở goal sheet ở menu 3. → L1 và Campus HR thấy file của nhân viên từ lúc nhân viên Submit; sau khi L1 Submit, L1 không thêm / xóa được; Campus HR thấy file của L1 từ lúc L1 Submit; điểm không đổi.
- `TS-36.3` Year-End: COM-03 có 36 giờ. → So với target cả năm: 36 giờ = 120%, gợi ý 1B.
- `TS-37.2` EMP-027 mở thẳng đường dẫn goal sheet của EMP-075 và thử viết trao đổi Year-End; Corporate HR mở goal sheet đó và viết trao đổi Year-End với L1. → EMP-027 bị chặn, không thấy 8.10 (2A), không viết được; Corporate HR thấy 8.10 (2A) và viết được. _(Điều kiện đầu: Year-End, L1 EMP-017 đã Submit rating của EMP-075 (điểm trước chuẩn hóa 8.10).)_

**Chuyển status**

- `TR-goal_sheet.submit_ye_self>ye_self_rated` Goal Sheet: MY Completed → YE Self-Rated (submit_ye_self, EMP)
- `TR-goal_sheet.date_self_due_passed>ye_self_missing` Goal Sheet: MY Completed → YE Self-Missing (date_self_due_passed, SYS) _(Hết hạn của từng người (31/10 hoặc hạn gia hạn); self = 5B mọi KPI.)_
- `TR-goal_sheet.submit_ye_l1>ye_manager_rated` Goal Sheet: YE Self-Rated/YE Self-Missing → YE Manager-Rated (submit_ye_l1, L1) _(L1 đánh giá Year-End sau khi self đã Submit hoặc đã bị tính 5B (theo thứ tự status của Status_Catalog).)_
- `TR-goal_sheet.calculate_score_pre_normalization>pre_normalized` Goal Sheet: YE Manager-Rated → Pre-Normalized (calculate_score_pre_normalization, SYS) _(Căn cứ docx 4.10: hai system task ở lane L1 vì được kích hoạt ngay khi L1 nộp điểm. YE Manager-Rated chỉ tồn tại thoáng qua; D1 đếm người L1 đã đánh giá theo Pre-Normalized trở đi.)_
- `TR-goal_sheet.date_l1_max_passed>ye_manager_missing` Goal Sheet: YE Self-Rated/YE Self-Missing → YE Manager-Missing (date_l1_max_passed, SYS)

**Quyền (Role_Permission)**

- `PM-10@INC-7` Appraisal Policy: tạo / sửa / clone / bật tắt (menu 8.1) | SP2 | CHR: CRU/all, CAHR: R/campus, L1: R/team, EMP: R/self, SYS: X _(CAHR chỉ thấy policy Active hoặc đã chốt vào chu kỳ của campus mình. Ô L1 và EMP (EMP thấy tỷ lệ ở tab Year-End) test ở INC-7.)_
- `PM-18@INC-7` Tự đánh giá (Mid-Year, Year-End): nhập Achievement (Emp.), chọn mức, ghi nhận xét; điền phần Tổng kết Mid-Year | SP5, SP7 | EMP: CU/self (tới khi Submit hoặc hết hạn)
- `PM-19@INC-7` Xem tự đánh giá của nhân viên | SP5, SP7 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team _(CR004_2 Q1, decision 0009 O1.)_
- `PM-21` Nhận xét của L1 trên từng KPI (Year-End) | SP7 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: CU/team (tới khi Submit), EMP: R/self (sau publish) _(Ô EMP (sau publish) test ở INC-8.)_
- `PM-22` Trao đổi Year-End nội bộ L1 ↔ HR | SP7, SP8 | CHR: CR/all, CAHR: CR/campus (trừ goal sheet của Campus HR), L1: CR/team _(CR004_2 Q1, decision 0009 O1: trên goal sheet của Campus HR chỉ Corporate HR trao đổi với L1.)_
- `PM-23` Gia hạn tự đánh giá Year-End (tối đa số ngày làm việc của Appraisal Policy) | SP7 | CHR: RX/all (X chỉ với goal sheet của Campus HR), CAHR: X/campus (trừ goal sheet của Campus HR), L1: R/team, EMP: R/self _(DR-29.)_
- `PM-24` Khóa tự đánh giá quá hạn, ghi 5B phần self | SP7 | SYS: X
- `PM-26` Khóa phần đánh giá của L1 quá hạn đánh giá tối đa | SP7 | SYS: X
- `PM-27@INC-7` Làm thay L1 đã nghỉ việc (backup resource) | SP5 - SP7 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: X/team (khi là backup của L1 đã nghỉ việc), SYS: X
- `PM-28@INC-7` Nhập / sửa Achievement (Manager), chọn mức điểm KPI; điền phần Tổng kết Mid-Year | SP6, SP7 | L1: CU/team (tới khi Submit), EMP: R/self (khi được thấy rating của L1, BR-36) _(Mid-Year và Year-End đều có ô Achievement (Manager) (BR-17.3, BR-36.7).)_
- `PM-29` Đồng bộ achievement vào hai ô, gợi ý mức (Auto Rating = On) | SP5 - SP7 | L1: R/team, EMP: R/self, SYS: X
- `PM-30@INC-7` Tính điểm trước / sau chuẩn hóa, gợi ý mức chuẩn hóa | SP8 | CHR: R/all, SYS: X _(Vế tính điểm trước chuẩn hóa test ở INC-7 (BR-32.3).)_
- `PM-31` Xem L1 rating đã Submit và điểm Year-End trước chuẩn hóa | SP7, SP8 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR; mọi lúc), L1: R/team (mọi lúc), EMP: R/self sau publish: mức L1, điểm L1 tổng, số ở ô Achievement (Manager); không thấy điểm Year-End trước chuẩn hóa _(Ô EMP test ở INC-8 (Q-04 chốt 10/11/2026).)_
- `PM-42@INC-7` Tải / xóa tài liệu trên KPI hoặc phần Tổng kết khi tự đánh giá (BR-46, BR-47) | SP5, SP7 | EMP: CU/self (tới khi Submit hoặc hết hạn)
- `PM-43@INC-7` Tải / xóa tài liệu trên KPI hoặc phần Tổng kết khi đánh giá (BR-46, BR-47) | SP6, SP7 | L1: CU/team (tới khi Submit)
- `PM-44@INC-7` Xem, tải về tài liệu trên KPI (BR-46) | SP5 - SP8 | CHR: R/all (file của bên nào thì từ lúc bên đó Submit), CAHR: R/campus (trừ goal sheet của Campus HR; file của bên nào thì từ lúc bên đó Submit), L1: R/team (file của mình; file của nhân viên từ lúc nhân viên Submit), EMP: R/self (file của mình; file của L1 khi được thấy rating của L1)

**Ai thấy gì (docx Bảng 3)**

- `VIS-2` Self rating Year-End đã Submit | CHR: Xem, CAHR: Xem, L1: Xem, EMP: Xem (cả bản nháp)
- `VIS-3` L1 rating đang đánh giá dở (chưa Submit) | CHR: Không, CAHR: Không, L1: Xem, sửa (người đang đánh giá: L1 hoặc người làm thay), EMP: Không
- `VIS-4` L1 rating đã Submit, điểm L1 tổng, điểm Year-End trước chuẩn hóa (30 : 70) | CHR: Xem, CAHR: Xem, bất cứ lúc nào, L1: Xem, bất cứ lúc nào, EMP: Không, tới khi publish. Sau publish: mức L1 từng KPI và điểm L1 tổng; không bao giờ thấy điểm Year-End trước chuẩn hóa _(Q-04 chốt 10/11/2026.)_
- `VIS-5` Nhận xét của L1 trên từng KPI (Year-End) | CHR: Xem khi L1 Submit, CAHR: Xem khi L1 Submit, L1: Viết, sửa tới khi Submit, EMP: Không, tới khi publish
- `VIS-6` Trao đổi Year-End nội bộ L1 ↔ HR | CHR: Xem, viết, CAHR: Xem, viết, L1: Xem, viết, EMP: Không bao giờ

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

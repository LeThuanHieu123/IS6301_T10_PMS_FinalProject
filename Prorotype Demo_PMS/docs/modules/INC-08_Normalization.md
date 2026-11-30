# INC-08 Normalization (menu 4) và kết quả sau publish (menu 5, 6)

- **Nguồn:** docx 4.10 (SP8), 6.6 - 6.7 (bell curve, chuẩn hóa); xlsx Normalization, Calibration_Pool; BR-19 (vế vào chuẩn hóa), BR-22 - BR-28, BR-32 (Re-Calculate), BR-36 (vế chuẩn hóa, publish), BR-37 (vế publish), BR-44 (vế pool, publish).
- **Phụ thuộc:** INC-7 (Pre-Normalized, điểm trước chuẩn hóa); INC-2 (chu kỳ sang Normalization ngày 01/12).
- **Trạng thái brief:** khung. Chi tiết hóa trước khi bắt đầu INC-8.

## Màn hình
- **Calibration Board:**
  - chọn pool (campus); bell curve Ideal / Actual; thẻ theo mức; mức gợi ý;
  - Scale Up / No Change / Scale Down theo pool hoặc từng người, bắt buộc lý do;
  - xem trước Post Norm; cảnh báo lệch guideline.
- **Settings (nút ở menu 4):** guideline distribution (tỷ lệ chuẩn, dung sai từng mức), danh mục mức chuẩn hóa, số người tối thiểu của pool (BR-25.2, BR-27.1).
- **Publish theo pool:** theo điều kiện BR-44.5.
- **Sau publish:** menu 6 hiện final rating, điểm self, điểm L1, nhận xét của L1; người YE Manager-Missing thấy "Chưa có kết quả: thiếu L1 rating".
- **Golden test:** gợi ý của 5 pool (-15 / 0 / -5 / +15 / +5); 7.758 × 0.85 = 6.594 → 2B; không cộng dồn.

## Đã chốt (10/11/2026, decision 0007)
- Q-01: chỉ là mốc kế hoạch; hệ thống chỉ chặn ở ngày có trong BR / Data_Dictionary (DR-21).
- Q-04: final rating, điểm self / L1 tổng, mức self / L1 từng KPI, nhận xét của L1; không thấy điểm Year-End trước chuẩn hóa và mức % chuẩn hóa (VIS-4, VIS-8, PM-31).
- Q-05: hệ thống đặt Confirmed khi Corporate HR publish pool (DR-23).
- Q-06: Corporate HR đóng chu kỳ ở 8.2 khi mọi pool đã publish (PM-41).
- Q-08: không tự nhận mức; Corporate HR áp mức rồi mới publish (DR-25).
- Q-10b: làm tròn ra xa 0, -7.5% thành -10% (DR-28).

## Không làm
- Dashboard D7, D10 (INC-9).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-8 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 62 mục. Gate G4 của INC-8 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-8`).

**Vế BR**

- `BR-13.4` Người vào giữa chu kỳ (tới hết 31/07) được đánh giá Year-End như mọi người và vào calibration pool của campus, vì Mid-Year không tính điểm (BR-33).
- `BR-13.5` Người nghỉ việc (HRMS chuyển Inactive) trước khi pool publish: goal sheet giữ status lúc nghỉ, không vào chuẩn hóa (đang ở trong pool thì ra khỏi pool, mức gợi ý tính lại), không có final rating của chu kỳ; nghỉ sau publish thì giữ kết quả đã công bố. _(BA lead chốt 17/11/2026 (decision 0009 A9, I3, K1).)_
- `BR-19.2` Chỉ người đã có L1 rating Submit (và self đã Submit hoặc đã bị tính 5B) mới vào chuẩn hóa; YE Manager-Missing thì không.
- `BR-22.1` Điểm sau chuẩn hóa = MIN(10, MAX(1, điểm Year-End số lẻ × (1 + mức %))); final rating = làm tròn điểm này; mức self, mức L1 của từng KPI giữ nguyên. 7.758 × 0.85 = 6.594 → 2B.
- `BR-23.1` Mức chuẩn hóa -15% .. +15%, bước 5%, có No Change (0%); chuẩn hóa lại luôn tính từ điểm trước chuẩn hóa, không cộng dồn.
- `BR-23.2` Mức theo người ghi đè mức theo pool.
- `BR-24.1` Chỉ Corporate HR được chuẩn hóa và công bố.
- `BR-24.2` Chuẩn hóa bắt buộc ghi lý do; chỉnh riêng từng người phải có lý do riêng.
- `BR-25.1` Pool = mọi nhân viên được đánh giá của một campus trong chu kỳ; Academic và Non-Academic chung pool; category chỉ để lọc.
- `BR-25.2` Pool có ít người hơn số người tối thiểu của pool (Settings của menu 4, mặc định 5) thì không có mức gợi ý tự động.
- `BR-26.1` Mức gợi ý của pool = (điểm TB của bell curve chuẩn ÷ điểm TB pool) - 1, làm tròn tới bước 5% (rơi đúng giữa hai bước thì làm tròn ra xa 0: -7.5% thành -10%), giới hạn ±15%. Điểm TB của bell curve chuẩn = Σ(tỷ lệ chuẩn × điểm của mức) theo guideline đang cấu hình (mặc định 5.50); điểm TB pool = trung bình điểm Year-End số lẻ của người trong pool (C01: 128.46 ÷ 19 = 6.761 → 5.50 ÷ 6.761 - 1 = -18.7% → -15%). _(Rơi đúng giữa hai bước 5%: làm tròn ra xa 0 (Q-10b chốt 10/11/2026, DR-28).)_
- `BR-26.2` Điểm TB pool tính trên mọi người đang ở trong pool, kể cả người bị tính 5B phần self (BR-34).
- `BR-27.1` Guideline distribution (Corporate HR cấu hình ở Settings của menu 4) chỉ để tham chiếu: cảnh báo khi tỷ lệ người ở một mức lệch khỏi tỷ lệ chuẩn quá dung sai của mức (tolerance, mặc định 0.05 = 5 điểm phần trăm), không chặn công bố. Trên Calibration Board, cảnh báo tính trên pool đang xem và ghi kèm số người lệch.
- `BR-28.1` Calibration Board hiện rating đã làm tròn; Corporate HR xem được điểm số lẻ (tooltip / cột phụ) và xem trước Post Norm trước khi lưu.
- `BR-28.2` Nhân viên chỉ thấy rating cuối cùng.
- `BR-32.4` Re-Calculate Rating Score là system task, chạy khi Corporate HR chọn mức chuẩn hóa.
- `BR-36.3` Dữ liệu chuẩn hóa (mức % pool / người, mức gợi ý, Post Norm, phân bố sau chuẩn hóa) chỉ Corporate HR thấy trước publish.
- `BR-36.5` Sau publish, Employee thấy final rating, điểm self tổng, điểm L1 tổng, mức self / L1 từng KPI, nhận xét của L1 và số ở ô Achievement (Manager); không thấy điểm Year-End số lẻ trước chuẩn hóa và mức % chuẩn hóa. _(Q-04 chốt 10/11/2026: thêm mức self / L1 từng KPI; không thấy điểm Year-End trước chuẩn hóa và mức % chuẩn hóa (VIS-4, VIS-8).)_
- `BR-36.8` Sau publish, khi final rating khác mức tính từ điểm self tổng và điểm L1 tổng theo tỷ lệ của policy thì màn hình của nhân viên ghi chú 'đã điều chỉnh khi chuẩn hóa'.
- `BR-36.9@INC-8` Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì Campus HR không xem (mục tiêu, tự đánh giá, rating, điểm, nhận xét, tài liệu), không comment, không trao đổi với L1. Mọi việc HR trên goal sheet của Campus HR do Corporate HR làm. Apply, giao tự động, áp lại trong cửa sổ điều chỉnh cho cả campus vẫn gồm các goal sheet này. Số liệu Dashboard của Campus HR không tính goal sheet của Campus HR. _(Decision 0009 O1 (CR004_2 Q1, BA lead 18/11/2026). Ví dụ EMP-027 không thấy điểm trước chuẩn hóa 8.10 (2A) của EMP-075; Corporate HR thấy. TS-37.)_
- `BR-37.4` Publish thì đóng trao đổi L1 ↔ HR; Employee thấy nhận xét của L1, không thấy đoạn trao đổi.
- `BR-39.9` Chặn của BR-39.6 kéo dài tới khi chu kỳ Closed. _(Q-06 chốt 10/11/2026: Corporate HR đóng ở menu 8.2 khi mọi pool đã publish (PM-41).)_
- `BR-44.4` Người được L1 đánh giá trễ vào pool khi L1 Submit; mức gợi ý của pool tính lại; pool đã có mức chuẩn hóa thì người mới vào ở Pre-Normalized, không tự nhận mức của pool, Corporate HR áp mức (có lý do) rồi mới publish được (DR-25). _(Q-08 chốt 10/11/2026 (DR-25): không tự nhận mức; Corporate HR áp mức rồi mới publish.)_
- `BR-44.5` Corporate HR publish một pool khi mọi người trong pool đã có L1 rating hoặc đã qua hạn đánh giá tối đa.
- `BR-44.6` Sau publish, nhân viên YE Manager-Missing thấy 'Chưa có kết quả: thiếu L1 rating' ở menu 6.
- `BR-46.4@INC-8` Ai thấy rating của bên nào thì thấy và tải về được file của bên đó: file của nhân viên theo self rating (L1 hoặc người làm thay, Campus HR của campus, Corporate HR thấy từ lúc nhân viên Submit); file của L1 theo L1 rating (BR-36: Campus HR, Corporate HR thấy khi L1 Submit; nhân viên thấy ở Year-End sau publish, ở Mid-Year khi L1 Submit).

**Rule chỉ có trong docx**

- `DR-13` Người bị tính 5B phần self có cờ 'Thiếu self-rating' trên Calibration Board.
- `DR-23` Normalization Record sang Confirmed khi Corporate HR publish pool; không có nút riêng.
- `DR-25` L1 đánh giá trễ khi pool đã có mức: người mới ở Pre-Normalized, không tự nhận mức; Corporate HR áp mức (có lý do) rồi mới publish được.
- `DR-26` Báo Corporate HR bắt đầu chuẩn hóa một lần ngày 01/12; L1 Submit trễ sau ngày đó thì báo có người mới vào pool.
- `DR-28` Mức gợi ý rơi đúng giữa hai bước 5% thì làm tròn ra xa 0 (-7.5% thành -10%).
- `DR-31` Goal sheet đã Published giữ L1 lúc publish; L1 hiện tại vẫn xem D9 (lịch sử) của direct report hiện tại.
- `DR-43@INC-8` Thông báo chưa có policy để kích hoạt chu kỳ và thông báo bắt đầu chuẩn hóa gửi Corporate HR có campus đó trong campus phụ trách; không ai phụ trách thì gửi mọi Corporate HR. _(Ví dụ C01: EMP-003 (Director HR, mọi campus), EMP-004, EMP-005, EMP-006; EMP-011 chỉ phụ trách C04 thì không nhận.)_

**Bước TS**

- `TS-13.1` Calibration_Pool: xem gợi ý C01 -15%, C04 +15%; áp dụng; xem bell curve và cảnh báo lệch guideline của từng pool trên Calibration Board; lọc Academic / Non-Academic. → Điểm sau = điểm × (1 + mức); KPI không đổi; cảnh báo ghi kèm số người lệch và tính trên pool đang xem; từng pool trước và sau chuẩn hóa đều còn mức lệch (pool C02 - C05 có 6 người, một người = 16.7%); cảnh báo không chặn publish; lọc category không đổi mức gợi ý của pool.
- `TS-14.1` Pool C01: vòng 1 -5% → vòng 2 -10%; chỉnh riêng EMP-022 về 0% kèm lý do; thử không ghi lý do. → Vòng 2 tính từ điểm trước chuẩn hóa; mức theo người ghi đè; thiếu lý do thì chặn.
- `TS-15.1` Pool C02 (gợi ý 0%): chọn No Change rồi publish. → Điểm sau = điểm trước; vẫn ghi Normalization Record 0%.
- `TS-18.2` Chuẩn hóa pool C01 khi EMP-022 bị tính 5B phần self. → Điểm 5.634 của EMP-022 vẫn tính vào điểm trung bình pool C01.
- `TS-22.1` Corporate HR thử -15% cho pool C01 (chưa publish); Campus HR EMP-027, L1 EMP-020, Employee EMP-022 mở D7, D9, D10 / màn hình tương ứng; L1 thử sửa rating đã Submit; rồi publish. → Campus HR, L1 thấy 7.758 (2A), không thấy 2B hay mức %; Employee chưa thấy điểm L1; L1 không sửa được; sau publish cả 3 thấy 2B; Employee thấy thêm ghi chú 'đã điều chỉnh khi chuẩn hóa' và số ở ô Achievement (Manager). _(D7, D9, D10 là màn hình Dashboard (INC-9); ở INC-8 kiểm bằng API và màn hình menu 4, 5, 6; INC-9 chạy lại trên Dashboard (TS-20).)_
- `TS-28.2` Sau publish, Employee EMP-022 mở tab Year-End. → Thấy nhận xét của L1 ở COM-02; không thấy đoạn trao đổi L1 ↔ HR.
- `TS-32.2` Board pool C04 sau 10/12; Corporate HR thử publish pool C04 ngày 12/12 và 16/12; EMP-059 mở menu 6 sau publish. → 2 người Submit 10/12 vào board ở Pre-Normalized, mức gợi ý tính lại (pool đã có mức thì 2 người này không tự nhận mức của pool, Corporate HR áp mức kèm lý do rồi mới publish được); publish 12/12 bị chặn, 16/12 được; EMP-059 không có final rating, thấy 'Chưa có kết quả: thiếu L1 rating'. _(publish_start 21/12 chỉ là mốc kế hoạch (Q-01 chốt 10/11/2026, DR-21).)_
- `TS-34.3` EMP-022 mở lại tab Year-End trước và sau publish. → Nhân viên chỉ thấy file của L1 sau publish.
- `TS-35.3` Tới Year-End A tự đánh giá, L1 đánh giá; ngày 10/12 HRMS chuyển EMP-048 (đã có L1 rating Year-End, pool C03 chưa publish) sang Inactive; Corporate HR mở board pool C03 rồi publish. → A vào pool C03 và có final rating; B không được rating; EMP-048 ra khỏi pool C03, mức gợi ý tính lại, goal sheet giữ status lúc nghỉ, không có final rating, tài khoản tự Locked.

**Chuyển status**

- `TR-appraisal_cycle.publish_pool>published` Appraisal Cycle: Normalization → Published (publish_pool, CHR) _(Một pool = một campus = một chu kỳ.)_
- `TR-appraisal_cycle.close_cycle>closed` Appraisal Cycle: Published → Closed (close_cycle, CHR) _(Q-06 (chốt 10/11/2026): Corporate HR bấm Đóng chu kỳ ở menu 8.2 khi mọi pool đã publish (PM-41).)_
- `TR-goal_sheet.recalculate_rating_score>normalized` Goal Sheet: Pre-Normalized/Normalized → Normalized (recalculate_rating_score, SYS)
- `TR-goal_sheet.publish_pool>published` Goal Sheet: Normalized → Published (publish_pool, CHR) _(Pre-Normalized chỉ đi tiếp sang Normalized (Status_Catalog); muốn giữ nguyên điểm thì chọn No Change 0% (TS-15).)_
- `TR-normalization_record.choose_level>draft` Normalization Record: - → Draft (choose_level, CHR)
- `TR-normalization_record.recalculate_rating_score>applied` Normalization Record: Draft → Applied (recalculate_rating_score, SYS)
- `TR-normalization_record.redo>draft` Normalization Record: Applied → Draft (redo, CHR)
- `TR-normalization_record.publish_pool>confirmed` Normalization Record: Applied → Confirmed (publish_pool, SYS) _(Status_Catalog: Satisfied? = Yes. Theo nguyên tắc của BA lead, Yes / No ở BPMN là sự hài lòng của con người, không phải nút. Q-05 chốt 10/11/2026 (DR-23): hệ thống đặt Confirmed khi Corporate HR publish pool.)_

**Quyền (Role_Permission)**

- `PM-21@INC-8` Nhận xét của L1 trên từng KPI (Year-End) | SP7 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: CU/team (tới khi Submit), EMP: R/self (sau publish) _(Ô EMP (sau publish) test ở INC-8.)_
- `PM-30` Tính điểm trước / sau chuẩn hóa, gợi ý mức chuẩn hóa | SP8 | CHR: R/all, SYS: X _(Vế tính điểm trước chuẩn hóa test ở INC-7 (BR-32.3).)_
- `PM-31@INC-8` Xem L1 rating đã Submit và điểm Year-End trước chuẩn hóa | SP7, SP8 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR; mọi lúc), L1: R/team (mọi lúc), EMP: R/self sau publish: mức L1, điểm L1 tổng, số ở ô Achievement (Manager); không thấy điểm Year-End trước chuẩn hóa _(Ô EMP test ở INC-8 (Q-04 chốt 10/11/2026).)_
- `PM-32` Calibration Board (bell curve, pool, mức gợi ý, Post Norm) trước publish | SP8 | CHR: RU/all
- `PM-33` Chuẩn hóa (Scale Up / No Change / Scale Down) | SP8 | CHR: X/all
- `PM-34` Công bố điểm cuối cùng | SP8 | CHR: X/all
- `PM-35` Xem điểm cuối cùng | SP8 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team, EMP: R/self (có ghi chú 'đã điều chỉnh khi chuẩn hóa' khi final rating khác mức tự tính, BR-36.8)
- `PM-36` Cấu hình guideline distribution, mức chuẩn hóa | SP8 | CHR: CRU/all
- `PM-41` Đóng chu kỳ (Published → Closed, menu 8.2) khi mọi pool của chu kỳ đã publish | SP8 | CHR: X/all, CAHR: R/campus _(Q-06 chốt 10/11/2026.)_
- `PM-44@INC-8` Xem, tải về tài liệu trên KPI (BR-46) | SP5 - SP8 | CHR: R/all (file của bên nào thì từ lúc bên đó Submit), CAHR: R/campus (trừ goal sheet của Campus HR; file của bên nào thì từ lúc bên đó Submit), L1: R/team (file của mình; file của nhân viên từ lúc nhân viên Submit), EMP: R/self (file của mình; file của L1 khi được thấy rating của L1)

**Ai thấy gì (docx Bảng 3)**

- `VIS-7` Đang chuẩn hóa: mức % pool / từng người, mức gợi ý, Post Norm, phân bố sau chuẩn hóa | CHR: Xem, sửa, CAHR: Không, L1: Không, EMP: Không
- `VIS-8` Sau publish: final rating, mức chuẩn hóa đã áp, phân bố sau chuẩn hóa (D7, D10) | CHR: Xem, CAHR: Xem, L1: Xem (team), EMP: Xem final rating, điểm self tổng, điểm L1 tổng, mức self / L1 từng KPI, nhận xét của L1; không thấy mức % chuẩn hóa _(Q-04 chốt 10/11/2026.)_

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

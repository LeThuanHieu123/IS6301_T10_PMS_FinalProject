# INC-07 Year-End (menu 5 và 6 tab Year-End; menu 3 để gia hạn và HR trao đổi với L1)

- **Nguồn:** docx 4.9 (SP7), 5.1.1 (Bảng 3), 6.2 - 6.5 (thang, rubric, tính điểm); xlsx Sample_Calculation; BR-08 (vế tra mức), BR-09 (vế chọn mức), BR-17 - BR-21, BR-29 (vế đổi L1), BR-32 (Calculate), BR-33, BR-34, BR-36 (vế Year-End), BR-37, BR-44 (vế đánh giá trễ, khóa), BR-45 (vế Year-End); decision 0003, 0004.
- **Phụ thuộc:** INC-6 (MY Completed); INC-2 (policy: tỷ lệ, số ngày gia hạn, hạn đánh giá tối đa của L1; lịch nhắc).
- **Trạng thái brief:** khung chung của INC-7. Lát **INC-7a** (phía nhân viên) và lát **INC-7b** (phía L1, tính điểm) đã chi tiết hóa (DoR) ngày 30/11/2026 ở mục "INC-7a", "INC-7b" dưới đây.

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

## INC-7a: Year-End phía nhân viên (DoR 30/11/2026)
- **Ai làm, ai cho phép:** thành viên Quốc Hưng (agent của Quốc Hưng, branch riêng + PR, `../AGENTS.md`). BA lead cho chạy 7a ngày 30/11/2026 ("uki a chạy trước ik"); 7b là việc của thành viên khác.
- **Phạm vi (plan 0.5 mục 7):** menu 6 tab Year-End; menu 3 nút gia hạn. Tự đánh giá, ô Achievement (Emp.) Manual / Automation (giả lập), gợi ý mức, chọn khác gợi ý thì nhận xét, tải tài liệu lên KPI, Tổng kết phần nhân viên, Submit, gia hạn, hết hạn thì 5B. Không làm phần nào của L1 (xem "Không làm ở 7a").
- **Tài khoản dùng trong TS:** C01 Employee EMP-022 Cao Minh Quân `quan.cm.022` (TS-10.1, TS-18.1, TS-34.1, TS-36.3), L1 EMP-020 Lâm Thị Thu, Campus HR EMP-027 Quách Thị Phương và EMP-074 Tạ Thị Ngọc Ánh (C01), Corporate HR EMP-004 Phạm Đức Long; C02 EMP-038 Huỳnh Minh Châu (cờ Mid-Year chưa hoàn tất), EMP-040 Vũ Thùy Dung (TS-31.2); TPL-AST (Assistant Teacher, 1A tắt): EMP-023 Tạ Thị Vân (TS-05.2).

### Khái niệm
- **Cửa sổ tự đánh giá Year-End của một goal sheet:** chu kỳ ở giai đoạn Year-End (từ ngày mở Year-End của chu kỳ, CYC-2026: 01/10), goal sheet **MY Completed** (cờ "Mid-Year chưa hoàn tất" không chặn, BR-43.5), tới hết **hạn của người đó** = `self_due_date` nếu đã gia hạn, không thì hạn chung của chu kỳ (`ye_self_due`, 31/10) (BR-34.1; statuses.yaml guard `submit_ye_self`). Ngày mở Year-End, hạn của người, ngày đóng là ngày hệ thống chặn (DR-21).
- **Hai ô achievement Year-End** (BR-17.3): Achievement (Emp.) = `ye_self_achievement`, Achievement (Manager) = `ye_l1_achievement`; lưu riêng Mid-Year. Progress so với **target cả năm**, kể cả KPI cộng dồn (BR-17.5); ví dụ COM-03 của EMP-022: 36 giờ ÷ 30 = 120% → gợi ý 1B (TS-36.3). Cùng hàm `services/rating/progress.py` với Mid-Year.
  - **KPI Automation** (BR-18.1): số Year-End từ hệ thống ngoài (Demo tools, đợt Year-End) vào cả hai ô qua nút **Đồng bộ Year-End**, như Mid-Year: ô nào bên đó đã tự sửa hoặc đã Submit thì không ghi đè (cờ `ye_*_ach_edited`). Ô Emp. mở tới khi nhân viên Submit hoặc bị khóa; ô Manager mở tới khi L1 Submit (phần L1 Submit là 7b).
  - **KPI Manual** (BR-18.2): nhân viên nhập ô của mình; lúc nhân viên Submit, ô Manager được điền sẵn số của nhân viên nếu L1 chưa tự sửa. Bị tính 5B vì thiếu self-rating thì ô Manager để trống cho L1 nhập.
- **Mức và nhận xét** (BR-18.3, DR-18, DR-22, DR-27, DR-35): chọn trong các mức đang bật của rubric trên goal line; khác mức gợi ý thì bắt buộc nhận xét (chữ thường, tối đa 1.000 chữ). Nhận xét lưu ở Feedback loại `YE-SELF` (đã có trong `physical_overrides.yaml` enum_values), một dòng mỗi KPI.
- **Submit** (BR-19.1, DR-11): đủ achievement và mức ở mọi KPI (mọi goal line có trọng số hiệu lực > 0); khác gợi ý mà thiếu nhận xét thì chặn. Submit: MY Completed → **YE Self-Rated** (`submit_ye_self`), khóa phần tự đánh giá (KPI, Tổng kết, file); điền sẵn ô Manager của KPI Manual; báo người đánh giá `YE_SELF_SUBMITTED` (BR-32.6). Thời điểm Submit đọc từ audit log (sự kiện `submit_ye_self`), không thêm cột.
- **Tổng kết Year-End phần nhân viên** (BR-47.1 ghi chú: "Year-End dùng lại tab này ở INC-7; ô thứ 5 khi đó tên là Kế hoạch năm tới"): 5 ô như Mid-Year, đợt `YE` của `review_summary`, lưu được tới khi Submit hoặc hết hạn. Bảng Kết quả kèm điểm Year-End là 7b.
- **Tài liệu** (BR-46.1, BR-46.3, BR-46.4, PM-42): bộ file Year-End riêng (`kpi_attachment.phase = YE`), thêm / xóa khi bản tự đánh giá còn nháp và còn hạn; Submit hoặc quá hạn thì khóa. 5 file mỗi KPI, 5 MB mỗi file, PDF / Word / Excel / PowerPoint / JPG / PNG.
- **Gia hạn** (BR-34.1, DR-29, DR-30, PM-23): ở menu 3. Campus HR gia hạn goal sheet trong campus mình, trừ goal sheet của Campus HR (kể cả của chính mình); goal sheet của Campus HR thì Corporate HR gia hạn (Corporate HR không gia hạn goal sheet khác). Điều kiện: goal sheet MY Completed, chu kỳ ở Year-End, **hạn hiện tại chưa qua**; hạn mới sau hạn hiện tại; tổng số ngày làm việc từ hạn chung 31/10 tới hạn mới không quá `self_ext_max_days` của policy đã chốt vào chu kỳ (POL-2026: 5 → muộn nhất 06/11/2026, `core/dates.add_working_days`); lý do bắt buộc. Gia hạn nhiều lần được. Ghi `self_due_date`, `self_ext_reason`, `self_ext_by` (lần gần nhất) và một dòng audit log `extend_ye_self` kèm lý do (lịch sử đủ các lần, tab History của menu 3).
- **Hết hạn** (BR-34.2, PM-24): job khóa (thứ tự 20) chạy ngày sau hạn của từng người: goal sheet MY Completed chưa Submit → **YE Self-Missing** (`date_self_due_passed`), `self_missing = Y` (cờ "Thiếu self-rating"), mức tự đánh giá = 5B ở mọi KPI. Bản nháp (số, nhận xét, file, Tổng kết) giữ nguyên và khóa, chỉ nhân viên thấy. Chọn theo trạng thái nên nhảy đồng hồ xa không sót, chạy lại không làm hai lần.
- **Nhắc** `YE_SELF_REMINDER` (job thứ tự 40, lịch 8.4: −3, 0 ngày quanh hạn của từng người, gồm hạn đã gia hạn): nhân viên có goal sheet MY Completed chưa Submit.
- **Tỷ lệ Self : L1** (PM-10 ô EMP, BR-33.1): tab Year-End ghi "Tỷ lệ tính điểm Year-End: Tự đánh giá 30% · L1 70%" từ policy đã chốt vào chu kỳ.

### Ai thấy gì ở 7a (`core/visibility.py`, Bảng 3 VIS-2, BR-36.1, BR-36.7, BR-46.4)
| Dữ liệu | Nhân viên | Người đánh giá / Campus HR / Corporate HR |
|---|---|---|
| Tự đánh giá Year-End (Achievement (Emp.), progress, gợi ý, mức, nhận xét, file, Tổng kết) | Luôn (cả bản nháp) | Từ khi nhân viên Submit (YE Self-Rated trở đi) |
| Goal sheet YE Self-Missing | Bản nháp đã khóa + mức 5B | Mức 5B mọi KPI và cờ "Thiếu self-rating"; không thấy bản nháp |
| L1 rating Year-End | Không, tới khi publish: ô Achievement (Manager), khối L1 đánh giá ghi "Hiện sau khi công bố" | Làm ở 7b |

### Màn hình
1. **Menu 6, tab Year-End** (`/my-review`, khối Year-End dùng chung giao diện với khối Mid-Year, `06_UI_Standard.md` mục 12): tab mặc định là Year-End khi chu kỳ đã sang Year-End. Khác Mid-Year: không có nút và drawer Comment, không có tab Comment trong drawer KPI (BR-37.1: Year-End không trao đổi giữa nhân viên và L1); thanh hạn "Hạn tự đánh giá Year-End" (hạn của người, ghi "đã gia hạn từ 31/10/2026" khi có); thanh bước "Tự đánh giá → L1 đánh giá → Công bố"; dòng tỷ lệ 30 : 70; cờ "Thiếu self-rating"; khối L1 đánh giá của nhân viên ghi "Hiện sau khi công bố"; nút **Submit tự đánh giá Year-End**. Trước 01/10 hoặc goal sheet chưa MY Completed: dải chữ lý do (không mở được).
2. **Menu 3:** tab **Year-End** ở chi tiết goal sheet (chỉ xem phần tự đánh giá theo bảng "Ai thấy gì", mở bằng `?tab=year-end`; 7b thêm phần L1 và trao đổi với HR). ⋮ của dòng và đầu trang chi tiết goal sheet thêm **Gia hạn tự đánh giá** (chỉ hiện với người có quyền và khi điều kiện đúng; còn quyền mà bị chặn thì nút tắt kèm lý do backend). Drawer phải (form mục 9): Hạn hiện tại (ô khóa) · Hạn mới \* (ngày) · Lý do \* (chữ thường ≤ 1.000) · dòng "Đã dùng x / 5 ngày làm việc, muộn nhất 06/11/2026". Lưu xong báo "Đã gia hạn tới dd/mm/yyyy".
3. **Demo tools → Achievement giả lập:** ô chọn đợt Mid-Year / Year-End khi ghi số giả lập; nút **Đồng bộ Year-End** cạnh nút Đồng bộ Mid-Year.

### API (prefix `/api`)
- `GET /goal-sheets/{id}/year-end` → khối Year-End, **cùng khuôn với khối Mid-Year** (`MidYear` schema) để dùng chung giao diện: `self` của mỗi KPI theo bảng "Ai thấy gì", `l1` = `null` ở 7a, `comments` rỗng, `summary.l1` = `null`; thêm `phase = YE`, `ye` = {hạn của người, hạn chung, hạn muộn nhất, đã gia hạn, lý do, tỷ lệ self / L1, cờ thiếu self-rating}. Quyền đọc như `GET /goal-sheets/{id}` (PM-17).
- `POST /goal-sheets/{id}/year-end/suggest {side: Employee, kpi_code, achievement}`; `PUT /goal-sheets/{id}/year-end/self {revision, lines}` (Lưu nháp, PM-18); `POST …/year-end/self/submit` (lưu rồi Submit); `PUT …/year-end/self/summary` (5 ô).
- `POST /goal-sheets/{id}/year-end/attachments {kpi_code?, side: Employee, file_name, content_base64}` và `DELETE /year-end/attachments/{aid}` (trả khối Year-End; PM-42); tải về vẫn `GET /attachments/{aid}` (PM-44, theo bảng "Ai thấy gì").
- Khối Year-End là schema `YearEnd` = `MidYear` + `phase` (`YE`) + `ye` {`self_due`, `base_due`, `last_due`, `extended`, `ext_reason`, `ext_by`, `ext_days_used`, `ext_days_max`, `self_weight`, `l1_weight`, `self_missing`}.
- `POST /goal-sheets/{id}/year-end/extend {revision, due_date, reason}` (PM-23); `allowed_actions` của menu 3 thêm `extend_ye_self`.
- Demo: `POST /demo/achievements {…, phase: MY | YE}`, `POST /demo/achievements/sync {phase}`.
- Lệnh ghi mang revision cũ: 409 `DR-05`. Lỗi luật: 409 kèm mã BR / DR và `fields` theo KPI.

### Dữ liệu
- **Không bảng, cột, migration mới:** dùng cột có sẵn `goal_line.ye_self_*`, `goal_sheet.self_due_date / self_ext_reason / self_ext_by / self_missing`, `feedback.phase = YE-SELF`, `kpi_attachment.phase = YE`, `review_summary.phase = YE`, `achievement_feed.phase = YE`. Không đổi `spec/`, không có drift chờ stamp.
- **Scenario `S-YE2026` (15/10/2026)**, nối tiếp `S-MYCLOSE2026`: 01/10 job mở Year-End; 05/10 hệ thống ngoài ghi số Year-End cho mọi KPI Automation của 2026 (COM-03 của EMP-022 = 36 giờ, TS-10.1, TS-36.3) rồi Đồng bộ; 06/10 - 14/10 mọi người tự đánh giá Year-End và Submit (bộ sinh như Mid-Year, mức = gợi ý), **trừ** EMP-022 (để BA lead tự làm TS-10.1, TS-34.1), EMP-023 (TS-05.2), EMP-027 và EMP-074 (TS-18.1); EMP-038 và EMP-040 tự đánh giá ngày 10/10 (TS-31.2). File riêng `scenarios/inc7a_yearend.py`, `scenarios/yearend_steps.py` (không sửa scenario cũ).
- **Scenario `S-YEDUE2026` (07/11/2026)**, nối tiếp `S-YE2026`: 28/10 Campus HR EMP-027 gia hạn EMP-022 tới 04/11 (lý do "Nghỉ ốm 3 ngày, có giấy"), 03/11 gia hạn tiếp tới 06/11; 29/10 Corporate HR EMP-004 gia hạn EMP-074 tới 03/11; EMP-022 lưu nháp nhưng không Submit; 01/11 EMP-027 (không gia hạn) sang YE Self-Missing; 04/11 EMP-074 sang YE Self-Missing; 07/11 EMP-022 sang YE Self-Missing (5B, cờ). EMP-023 tự đánh giá đúng hạn 20/10.

### Acceptance criteria (7a)
- **AC-a1 Cửa sổ (BR-34.1, BR-43.5, DR-21, TS-31.2):** trước 01/10 hoặc goal sheet chưa MY Completed thì không tự đánh giá được (lý do); từ 01/10 người có cờ Mid-Year chưa hoàn tất vẫn tự đánh giá bình thường; qua hạn của người thì khóa.
- **AC-a2 Tự đánh giá (BR-17.1, BR-17.2, BR-17.5, BR-18.1 - 18.3, BR-08.3, BR-09.2, DR-18, DR-22, DR-27, DR-35, PM-18, PM-29, TS-10.1, TS-11.1, TS-36.3, TS-05.2):** nhập / sửa ô Emp., gợi ý mức so target cả năm, chọn mức đang bật, nhận xét bắt buộc khi khác gợi ý, Lưu nháp; KPI Automation có số đồng bộ, sửa được; 100% / 100.5% / 130% → 3A / 2B / 1A; TPL-AST không chọn được 1A.
- **AC-a3 Submit (BR-19.1, BR-32.6, DR-11, TR submit_ye_self):** thiếu achievement / mức / nhận xét thì chặn kèm KPI; đủ thì YE Self-Rated, khóa, ô Manager của KPI Manual điền sẵn, người đánh giá nhận `YE_SELF_SUBMITTED`; revision cũ 409 DR-05.
- **AC-a4 Ai thấy (BR-36.1, BR-36.7, VIS-2, PM-19):** nhân viên luôn thấy bản của mình, khối L1 ghi "Hiện sau khi công bố"; người khác chỉ thấy phần tự đánh giá từ khi Submit; goal sheet YE Self-Missing người khác thấy 5B, không thấy bản nháp.
- **AC-a5 Tài liệu (BR-46.1, BR-46.3, BR-46.4, PM-42, PM-44, TS-34.1):** tải được file đúng loại ≤ 5 MB, tối đa 5 file mỗi KPI ở đợt Year-End (file Mid-Year không tính); sai loại, quá dung lượng, file thứ 6 bị chặn kèm lý do; không có file vẫn Submit được; sau Submit hoặc quá hạn không thêm / xóa được.
- **AC-a6 Gia hạn (BR-34.1, DR-29, DR-30, PM-23, TS-18.1):** EMP-027 gia hạn EMP-022 tới 04/11 rồi 06/11; tới 09/11 bị chặn (quá 5 ngày làm việc); EMP-027 không gia hạn được goal sheet của chính mình và của EMP-074; EMP-004 gia hạn được hai goal sheet đó nhưng không gia hạn được EMP-022; hạn đã qua thì không gia hạn được; thiếu lý do bị chặn; lịch sử ghi đủ các lần.
- **AC-a7 Hết hạn (BR-34.2, BR-18.2, PM-24, TR date_self_due_passed, TS-18.1):** ngày sau hạn của người: YE Self-Missing, cờ, 5B mọi KPI, bản nháp khóa giữ nguyên; ô Manager để trống; chạy lại không đổi gì.
- **AC-a8 Tổng kết Year-End phần nhân viên (BR-47.1):** 5 ô, ô thứ 5 "Kế hoạch năm tới", lưu tới khi Submit / hết hạn, người khác thấy từ khi Submit.
- **AC-a9 Nhắc (BR-34.1):** `YE_SELF_REMINDER` đúng lịch theo hạn của từng người, không gửi người đã Submit.
- **AC-a10 Giao diện:** checklist mục 10 của chuẩn UI; E2E đường chính TS-10.1 (EMP-022), TS-18.1 (gia hạn ở menu 3), TS-34.1 (file) với đúng tài khoản.

### Chỗ tự diễn giải ở 7a (BA lead có thể CR)
- Khối Year-End trả cùng khuôn với khối Mid-Year để menu 6 dùng lại giao diện CR-025 / CR-026; Year-End không có Comment (BR-37.1).
- Hết hạn: mức tự đánh giá ghi 5B vào từng KPI; số, nhận xét, file, Tổng kết đã lưu nháp giữ nguyên, khóa, chỉ nhân viên thấy (làm giống bản nháp khi đóng Mid-Year). Ví dụ EMP-022 ngày 07/11/2026: menu 6 vẫn thấy ACA-01 = 80 (nháp) và mức 5B; L1 EMP-020 chỉ thấy 5B.
- Tổng số ngày gia hạn đếm từ hạn chung 31/10 tới hạn mới (không cộng từng lần), nên gia hạn 04/11 rồi 06/11 là 5 ngày. Corporate HR chỉ gia hạn goal sheet của Campus HR (PM-23 "X chỉ với goal sheet của Campus HR").
- Đồng bộ Year-End ghi cả ô Manager khi L1 chưa tự sửa và chưa Submit (BR-18.1 "vào cả hai ô"); đây là việc của hệ thống, không phải L1 đánh giá.
- Thời điểm Submit tự đánh giá Year-End đọc từ audit log, không thêm cột `ye_self_submitted_at` (không đổi spec, không drift).
- Số Year-End của hệ thống ngoài chỉ được đồng bộ khi chu kỳ đã sang Year-End (hoặc chuẩn hóa); số ghi sớm hơn chờ lần bấm Đồng bộ sau (review G4.7a F3).
- Gia hạn đúng vào một ngày nhắc của hạn mới (ví dụ 03/11 gia hạn tới 06/11, ngày 06/11 − 3) thì gửi `YE_SELF_REMINDER` ngay lúc gia hạn, vì job nhắc của ngày đó đã chạy với hạn cũ; ngày đó đã có nhắc theo hạn cũ thì không gửi thêm (review G4.7a F4).

### Mã RTM có vế nhân viên đã kiểm ở 7a nhưng chưa gắn (7b gắn khi kiểm xong vế L1)
Gắn ở 7a thì gate INC-7 xanh mà vế L1 chưa ai kiểm, nên các mã dưới đây để 7b gắn. Bảng này cho biết vế nhân viên đã nằm ở test nào (review G4.7a F1).

| Mã | Vế nhân viên đã kiểm ở | Còn lại cho 7b |
|---|---|---|
| BR-09.2 | `test_inc7_self_rating.py::test_ts05_2_…` (DR-27 đã gắn) | L1 không chọn được mức tắt |
| BR-17.2 | `test_ts10_1_…`, `test_ts11_1_…` (gợi ý theo ô Emp.) | gợi ý theo ô Manager; điểm tính từ mức (BR-20) |
| BR-17.3@INC-7 | `test_ts10_1_…` (ô Emp. Year-End lưu riêng Mid-Year) | L1 nhập ô Manager ở menu 5 |
| BR-18.1 | `test_ts10_1_…`, `test_year_end_sync_keeps_typed_and_submitted_boxes` | L1 sửa ô của mình |
| BR-18.2 | `test_ts10_1_…` (ô Manager điền sẵn), `test_ts18_1_due_date_passed_locks_with_5b` (5B: ô Manager trống) | L1 sửa ô điền sẵn |
| BR-18.3 | `test_ts10_1_…` (khác gợi ý thiếu nhận xét bị chặn) | phía L1 |
| BR-19.1 | `test_submit_needs_an_achievement_and_a_level_on_every_kpi` | L1 phải đánh giá đủ mới Submit |
| BR-34.2 | `test_ts18_1_due_date_passed_locks_with_5b` | L1 vẫn đánh giá; điểm 5.634 → 3A |
| BR-36.1, BR-36.7@INC-7 | `test_ts10_1_…`, `test_others_see_…` (khối L1 null với nhân viên), E2E TS-10.1 ("Hiện sau khi công bố") | nhân viên vẫn không thấy khi L1 đã Submit, tới publish |
| BR-46.3@INC-7, BR-46.4@INC-7, PM-44@INC-7 | `test_ts34_1_…` (file của nhân viên; L1 tải về sau Submit) | file của L1 |
| DR-18, DR-22 | `test_ts10_1_…` (DR-18 chặn Submit) | phía L1 |

### Không làm ở 7a (thuộc 7b hoặc sau)
- Menu 5 tab Year-End, L1 đánh giá / Submit / khóa, ô Manager do L1 sửa, nhận xét YE-L1, file của L1, trao đổi L1 ↔ HR (YE-HR), backup làm thay ở Year-End, đổi L1 (BR-29.3, BR-45.6), engine tính điểm trước chuẩn hóa và bảng điểm (BR-20, BR-21, BR-32.3, BR-33), YE Manager-Missing, nhắc L1 (BR-44), nút sinh dữ liệu cho người còn lại (CR-001). Phần điểm của TS-18.1 (5.634 → 3A) là 7b.

## INC-7b: Year-End phía L1, tính điểm trước chuẩn hóa (DoR 30/11/2026)
- **Ai làm, ai cho phép:** thành viên Quốc Hưng (agent của Quốc Hưng), chung branch `quochung` với 7a (PR #3). BA lead từng giao 7b cho thành viên khác; Quốc Hưng chốt tự làm (30/11/2026).
- **Phạm vi (plan 0.5 mục 7):** menu 5 tab Year-End; menu 3 tab Year-End thêm phần L1, điểm và trao đổi L1 ↔ HR. Ô Achievement (Manager), L1 đánh giá / Submit / khóa, L1 đánh giá trễ và khóa ở hạn tối đa, nhận xét YE-L1, file của L1, Tổng kết phần L1, trao đổi nội bộ L1 ↔ HR, backup làm thay, đổi L1, engine tính điểm trước chuẩn hóa, nhắc L1, nút sinh dữ liệu cho người còn lại (CR-001), Year-End của chu kỳ 2025 (seed). Mục tiêu RTM: `rtm --gate INC-7` 93/93.
- **Tài khoản dùng trong TS:** C01 L1 EMP-020 Lâm Thị Thu (TS-10.2, TS-28.1, TS-34.2), Campus HR EMP-027 (TS-28.1, TS-34.2), EMP-074; Corporate HR EMP-004 (TS-37.2); C02 Coordinator EMP-037, backup EMP-036 Phạm Văn Toàn, Coordinator mới EMP-073 (TS-33.2), Corporate HR EMP-007 bấm HRMS; C04 L1 EMP-056 Lưu Thị Oanh, EMP-057 / 058 / 059, Campus HR C04 EMP-060 và EMP-078 (TS-32.1); EMP-075 (Campus HR C01) với L1 EMP-017 (TS-37.2).

### Khái niệm
- **Cửa sổ L1 đánh giá Year-End** (BR-44.1, statuses.yaml `submit_ye_l1`): chu kỳ ở Year-End hoặc đã sang chuẩn hóa (tab Year-End của L1 vẫn mở sau 01/12), goal sheet **YE Self-Rated** hoặc **YE Self-Missing** (L1 vẫn đánh giá người bị 5B, BR-34.2), tới hết **hạn đánh giá tối đa** của policy đã chốt vào chu kỳ (`l1_late_last_date`, POL-2026: 15/12/2026). Hạn 30/11 (`ye_l1_due`) chỉ để nhắc, không ai bấm gia hạn. Goal sheet MY Completed: "Chờ nhân viên Submit tự đánh giá Year-End".
- **Người đánh giá** như Mid-Year (`services/midyear/rater.py`): L1 hiện tại (Reports To, Active); L1 đã nghỉ thì backup dùng được làm thay ("Làm thay cho …", BR-45.3, PM-27 X); HRMS đổi Reports To thì L1 mới làm tiếp, backup thôi quyền (BR-45.6, BR-29.3). Bản dở (số, mức, nhận xét, file, Tổng kết) đi theo goal sheet nên người sau thấy và làm tiếp; rating, nhận xét, trao đổi đã có giữ nguyên người đã làm.
- **Phía L1** = ô Achievement (Manager) `ye_l1_achievement` (sửa được; KPI Manual điền sẵn số của nhân viên, Self-Missing thì trống, BR-18.2; Automation có số đồng bộ, BR-18.1), gợi ý mức theo ô Manager so target cả năm (BR-17.2, BR-17.5), mức `ye_l1_level` trong các mức đang bật (BR-09.2), khác gợi ý thì nhận xét bắt buộc (DR-18, DR-22; Feedback `YE-L1`), file đợt YE bên L1 (BR-46.2, BR-46.3), Tổng kết phần L1 đợt YE (5 ô, ô 5 "Kế hoạch năm tới"). Lưu nháp / Submit như Mid-Year. Không có comment với nhân viên (BR-37.1).
- **Submit** (BR-19.1, BR-37.3, BR-32.3): đủ achievement và mức mọi KPI, nhận xét khi khác gợi ý. Submit: YE Self-Rated / YE Self-Missing → **YE Manager-Rated** (`submit_ye_l1`, lưu người Submit `ye_l1_submitted_by` và "làm thay cho" ở audit log), rồi ngay lập tức system task **Calculate Score pre Normalization** → **Pre-Normalized** (`calculate_score_pre_normalization`): ghi `ye_kpi_score` từng KPI, `ye_self_score`, `ye_l1_score`, `pre_norm_score`, `pre_norm_level`. Phía L1 khóa; trao đổi với HR vẫn mở, không mở lại rating.
- **Engine tính điểm** (`services/rating/score.py`, BR-20, BR-21, BR-33.1; xlsx Sample_Calculation): điểm mức 1A = 10 … 5B = 1; điểm KPI = self% × S + L1% × L (tỷ lệ của policy đã chốt vào chu kỳ, POL-2026 30 : 70, POL-2025 20 : 80); điểm KRA = Σ(điểm KPI × trọng số KPI trong KRA) ÷ 100; điểm Year-End = Σ(điểm KRA × trọng số KRA) ÷ 100; điểm self tổng, điểm L1 tổng cũng cộng như vậy. Mọi phép tính bằng `Decimal`, giữ số lẻ; điểm lưu làm tròn 6 chữ số; **mức** = làm tròn 6 chữ số rồi half-up về số nguyên (7.49 → 7 → 2B; 7.50 → 8 → 2A); điểm tổng cộng từ số lẻ, không từ KRA đã làm tròn. Hiển thị 4 chữ số (ADR-09), mức ở mọi tầng (KPI, KRA, tổng).
- **Hết hạn tối đa** (BR-44.3, PM-26): job khóa (thứ tự 20) chạy ngày sau `l1_late_last_date`: goal sheet YE Self-Rated / YE Self-Missing → **YE Manager-Missing** (`date_l1_max_passed`), `l1_missing = Y` (cờ "Thiếu L1 rating"), bản dở của L1 giữ nguyên, khóa; không điểm, không vào chuẩn hóa. Chọn theo trạng thái; chạy lại không đổi gì.
- **Nhắc** (BR-44.2, 8.4): `YE_L1_REMINDER` (−3, 0 quanh 30/11) cho người đang đánh giá còn người chờ; `YE_L1_LATE_REMINDER` (+1, +7, +14 sau 30/11, trước hạn tối đa) cho người đang đánh giá và Campus HR của campus (kèm số người). Chỉ nhắc, không tự đánh giá thay.
- **L1 Submit sau 01/12** (BR-32.7, DR-26): chu kỳ đã sang chuẩn hóa thì báo Corporate HR của campus "có người mới vào pool" bằng loại `NORMALIZATION_START` (danh mục 8.4 không có loại riêng).
- **Trao đổi nội bộ L1 ↔ HR** (BR-37.2, PM-22, VIS-6): nhiều vòng, trên cả goal sheet hoặc một KPI, chữ thường ≤ 1.000; Feedback `YE-HR`. Viết: người đang đánh giá (team), Campus HR (campus mình, trừ goal sheet của Campus HR), Corporate HR; từ khi chu kỳ mở Year-End tới khi publish; trên goal sheet của chính mình thì không (DR-29). Nhân viên không bao giờ thấy. Không xóa, không sửa; không thông báo (8.4 không có loại).

### Ai thấy gì ở 7b (`core/visibility.py`)
| Dữ liệu | Nhân viên | Người đang đánh giá (L1 / backup / L1 mới) | Campus HR (campus, trừ goal sheet Campus HR) / Corporate HR |
|---|---|---|---|
| L1 rating Year-End (ô Manager, mức, nhận xét, file, Tổng kết của L1) | Không tới publish (INC-8) | Luôn (cả bản dở) | Từ khi L1 Submit |
| Điểm (KPI, KRA, self tổng, L1 tổng, Year-End trước chuẩn hóa, mức) | Không (sau publish chỉ mức L1 và điểm L1 tổng: INC-8) | Từ khi L1 Submit | Từ khi L1 Submit |
| Trao đổi L1 ↔ HR | Không bao giờ | Xem, viết | Xem, viết |

### Màn hình
1. **Menu 5, tab Year-End** (`/team-review/:id?tab=year-end`, dùng lại khối Year-End của 7a với phía L1, `06_UI_Standard.md` mục 12): thanh hạn "L1 đánh giá trước 30/11/2026 · Submit được tới hết 15/12/2026"; cột Tự đánh giá (từ khi nhân viên Submit, hoặc 5B) và cột L1 đánh giá (sửa được); drawer KPI có ô Achievement (Manager), gợi ý, mức, nhận xét, file; tab Tổng kết hai phía + bảng **Kết quả Year-End** (mức từng KPI hai phía; sau Submit có điểm KRA, điểm self tổng, L1 tổng, Year-End trước chuẩn hóa và mức); nút **Submit đánh giá Year-End** (ConfirmBox); nút **Trao đổi với HR** mở drawer trao đổi. Menu 5 danh sách: khi chu kỳ đã sang Year-End thì thẻ lọc theo bước Year-End (Chờ tự đánh giá · Chờ tôi đánh giá · Đã đánh giá · Thiếu L1 rating) và dòng mở thẳng tab Year-End.
2. **Menu 3, tab Year-End:** chỉ xem phần tự đánh giá, phần L1 và điểm theo bảng "Ai thấy gì"; Campus HR / Corporate HR viết trao đổi với L1 ở drawer trao đổi.
3. **Menu 6, tab Year-End:** không đổi (khối L1 vẫn "Hiện sau khi công bố"; không thấy điểm, trao đổi).
4. **Demo tools:** nút **Sinh đánh giá Year-End cho người còn lại** (CR-001).

### API (prefix `/api`)
- `GET /goal-sheets/{id}/year-end`: khối 7a, nay có `l1` của mỗi KPI, `l1_side`, `summary.l1` theo bảng "Ai thấy gì"; thêm `score` (null khi chưa thấy được) = {`kpis` {mã: điểm, mức}, `kras` [{mã, điểm self, điểm L1, điểm KRA, mức}], `self_total`, `l1_total`, `pre_norm`, `level`, `self_weight`, `l1_weight`} và `talk` (trao đổi YE-HR, null với nhân viên). `allowed_actions` thêm `save_l1`, `submit_l1`, `file_l1`, `talk_hr`.
- `POST …/year-end/suggest {side: Employee | L1, …}`; `PUT /goal-sheets/{id}/year-end/l1`; `POST …/year-end/l1/submit`; `PUT …/year-end/l1/summary`; file `POST …/year-end/attachments {side: L1, …}`; `POST /goal-sheets/{id}/year-end/talk {kpi_code?, content}`.
- Menu 5: `GET /team-review` thêm `round` (MY / YE) và thẻ theo bước của round đó.
- Demo: `POST /demo/year-end/generate` (sinh đánh giá cho người còn lại).
- Lệnh ghi mang revision cũ: 409 `DR-05`; lỗi luật: 409 kèm mã BR / DR và `fields`.

### Dữ liệu
- **Không bảng, cột, migration mới; không đổi `spec/`:** dùng cột có sẵn `goal_line.ye_l1_*`, `ye_kpi_score`, `goal_sheet.ye_l1_submitted_by / ye_self_score / ye_l1_score / pre_norm_score / pre_norm_level / l1_missing`, `feedback.phase = YE-L1 / YE-HR`, `kpi_attachment.phase = YE` bên L1, `review_summary.phase = YE` bên L1. Thời điểm L1 Submit đọc từ audit log (như 7a).
- **Bộ sinh mức theo điểm đích** (decision 0009 B1, CR-001 dòng 4): cho mỗi người ở sheet Calibration_Pool, tìm mức self và mức L1 từng KPI để điểm Year-End trước chuẩn hóa **đúng bằng** điểm của sheet (ví dụ EMP-075 = 8.10 → 2A), rồi đi qua đúng luồng tự đánh giá / L1 đánh giá (số achievement rơi đúng mức, không cần nhận xét). Scenario `S-YE2026` của 7a dùng mức self của bộ sinh này cho người có trong sheet.
- **Nút sinh đánh giá cho người còn lại** (Demo tools, CR-001): mọi goal sheet CYC-2026 chưa xong: còn hạn tự đánh giá thì Submit self, rồi người đang đánh giá Submit L1 (bỏ qua goal sheet không có ai đánh giá). Người đã tự đánh giá hoặc đã bị 5B thì bộ sinh giữ phần self và tìm mức L1 cho điểm gần đích nhất.
- **Chu kỳ 2025 (seed lớp L5):** 43 goal sheet CYC-2025 có Year-End đủ hai phía (bộ sinh như Mid-Year, POL-2025 20 : 80), tính điểm bằng engine → Pre-Normalized; chuẩn hóa và publish 2025 là INC-8.
- **Scenario `S-YE2026L1` (05/11/2026)**, nối tiếp `S-YE2026`: L1 đánh giá dở một người (EMP-020 lưu nháp GS-2026-021), chưa ai Submit (để BA lead tự làm TS-10.2, TS-28.1, TS-34.2). **`S-YELATE2026` (16/12/2026)**: L1 Submit gần hết (bộ sinh), trừ C04 (EMP-056 Submit EMP-057, EMP-058 ngày 10/12, để EMP-059 → YE Manager-Missing ngày 16/12, TS-32.1).

### Acceptance criteria (7b)
- **AC-b1 Cửa sổ L1 (BR-44.1, BR-34.2, BR-43.5, TR submit_ye_l1):** chưa Submit self thì chưa đánh giá; YE Self-Rated / YE Self-Missing đánh giá được tới hết 15/12/2026 kể cả sau 01/12; người bị 5B vẫn được đánh giá.
- **AC-b2 L1 đánh giá (BR-17.2, BR-17.3, BR-17.4, BR-18.1 - 18.3, BR-09.2, DR-18, DR-22, DR-35, DR-12, PM-28, TS-10.2):** ô Manager điền sẵn / đồng bộ, L1 sửa; gợi ý theo ô Manager; COM-02 sửa 90 → gợi ý 4A, chọn 3B phải có nhận xét; mức tắt không chọn được; Corporate HR thấy cả mức gợi ý và mức L1 chọn.
- **AC-b3 Submit và tính điểm (BR-19.1, BR-20.1, BR-20.2, BR-21.1, BR-32.3, BR-33.1, BR-37.3, PM-30, TR submit_ye_l1, TR calculate_score_pre_normalization):** thiếu thì chặn kèm KPI; Submit → Pre-Normalized, điểm ghi đủ; EMP-022 theo Sample_Calculation = 7.758 (2A), self 8.08, L1 7.62; L1 không sửa được sau Submit.
- **AC-b4 Golden engine (TS-11.1, TS-12.1, TS-17.1, BR-34.2):** 7.49 → 2B, 7.50 → 2A; ACA-01 self 1B → 2A = 7.704; self 0% → 7.62; thiếu self = 5.634 (3A).
- **AC-b5 Ai thấy (BR-36.1, BR-36.2, BR-36.4, BR-36.7, BR-36.9, VIS-3 - VIS-6, PM-21, PM-31, TS-28.1, TS-37.2):** bản dở chỉ người đang đánh giá; sau Submit Campus HR / Corporate HR thấy rating, nhận xét, điểm; nhân viên không thấy gì của L1 và trao đổi; EMP-027 không mở được goal sheet của EMP-075, Corporate HR thấy 8.10 (2A) và viết trao đổi.
- **AC-b6 Trao đổi L1 ↔ HR (BR-37.2, PM-22, DR-29, DR-40):** L1, Campus HR, Corporate HR viết nhiều vòng; nhân viên không thấy; Campus HR không trao đổi trên goal sheet của Campus HR và của chính mình; sau L1 Submit vẫn trao đổi được, rating không mở lại.
- **AC-b7 File của L1 (BR-46.2 - 46.4, PM-43, PM-44, TS-34.2):** L1 tải / xóa tới khi Submit; Campus HR thấy file của L1 từ khi L1 Submit; nhân viên không thấy.
- **AC-b8 Trễ và khóa (BR-44.2, BR-44.3, PM-26, TR date_l1_max_passed, TS-32.1):** nhắc đúng lịch (L1 và Campus HR C04 từ 01/12); 16/12 EMP-059 YE Manager-Missing, cờ, không điểm; chạy lại không đổi.
- **AC-b9 Backup và đổi L1 (BR-45.3, BR-45.6, BR-29.3, PM-27, TS-33.2, TS-33.3):** backup thấy bản dở, Submit (lưu backup là người Submit); đổi Reports To: backup thôi thấy, L1 mới làm tiếp; rating đã Submit giữ nguyên; backup không dùng được thì không ai đánh giá.
- **AC-b10 Người vào giữa năm (BR-13.4, BR-13.6):** được đánh giá Year-End như mọi người với target cả năm.
- **AC-b11 Sinh dữ liệu (CR-001, BR-32.7):** nút sinh cho người còn lại ra đúng điểm Calibration_Pool (người có đủ self); L1 Submit sau 01/12 báo Corporate HR.
- **AC-b12 Giao diện:** checklist mục 10 của chuẩn UI; E2E đường chính TS-10.2 + Submit (EMP-020), TS-28.1 (trao đổi ở menu 3).

### Chỗ tự diễn giải ở 7b (BA lead có thể CR)
- Mức Year-End = điểm làm tròn 6 chữ số rồi half-up về số nguyên, tra theo điểm mức (8 → 2A); dùng cho KPI, KRA và tổng.
- L1 Submit là hai bước liền nhau trong một lệnh: YE Manager-Rated rồi Pre-Normalized (system task), nên trên màn hình thường thấy Pre-Normalized.
- L1 Submit sau 01/12 báo Corporate HR bằng loại `NORMALIZATION_START` (8.4 có 21 loại, không có loại "người mới vào pool").
- Trao đổi L1 ↔ HR không có file, cảm xúc, trả lời lồng (BR-37.2 chỉ nói nhiều vòng), không gửi thông báo (8.4 không có loại).
- Người đã bị 5B trước khi bấm nút sinh: bộ sinh giữ 5B và tìm mức L1 cho điểm gần điểm Calibration_Pool nhất (ví dụ EMP-027 đích 10, tối đa đạt 7.3).
- Sheet Calibration_Pool khác trạng thái do các TS tạo ra (EMP-027, EMP-074 bị 5B ở TS-18.1; EMP-023 bị 5B ở `S-YE2026L1`; EMP-059 thiếu L1 rating ở TS-32.1, không vào pool): giữ TS như cũ; sheet chỉ là nguồn điểm đích cho người tự đánh giá đủ; golden của INC-8 tính từ pool thật của scenario (số người, điểm trung bình). Chờ BA lead xác nhận (review G4.7b, PROGRESS "Câu hỏi mở chờ BA lead").
- Số người trong nhắc `YE_L1_LATE_REMINDER` gửi Campus HR không tính goal sheet của Campus HR (BR-36.9, DR-29; review G4.7b F1).

## CR-030: căn chỉnh INC-7 theo INC-6 (05/12/2026, decision 0033, `docs/change_requests/CR-030.md`)
- Tab Year-End của menu 5, 6 dựng trong `ReviewPhases` với cùng `HeaderSlots` như Mid-Year: "Trao đổi với HR" và Submit ở dòng tiêu đề trang, nút "Xem hạn Year-End" cạnh nút chuyển; hàng KPI / Tổng kết là `StatusTabs`.
- Thanh hạn có ở mọi trường hợp (chu kỳ đang chạy, chu kỳ cũ, tab Mid-Year khi chu kỳ đã sang Year-End), mỗi ý một dòng; thanh Year-End có dòng "Tỷ lệ tính điểm Year-End: Tự đánh giá 30% · L1 70% (Appraisal Policy của chu kỳ)" (số của policy chu kỳ, 2025 là 20% · 80%), bỏ dòng riêng cũ. Các dòng báo khác giữ nguyên, dưới thanh.
- Tab Tổng kết: bảng "Kết quả Year-End theo KRA" + khối mức tổng dùng chung với Mid-Year (`LevelResultTable`, `LevelResultCard`; backend `services/yearend/result.py`). Trước publish L1 / HR thấy "Mức tổng Year-End (chưa chuẩn hóa)" (= `pre_norm_level` sau L1 Submit), nhân viên thấy "Final rating" chờ công bố; sau publish mọi người thấy "Final rating" sau chuẩn hóa. Bảng "Điểm Year-End trước chuẩn hóa" (số, chỉ L1 / HR) ở dưới.
- BR-47.5: Submit Year-End (tự đánh giá và L1) cần đủ 5 nhận xét tổng kết, ô 5 "Kế hoạch năm tới"; báo một lần cùng KPI thiếu, mã BR-47.5. Seed 2025 và scenario 2026 điền đủ trước khi Submit; bản nháp L1 của EMP-021 (S-YE2026L1) để trống.
- Drawer KPI: "Lưu" không bao giờ mờ; ô Mức luôn đúng bản nháp; KPI chưa có mức mà có mức gợi ý thì hiện sẵn mức gợi ý, chỉ "Lưu" lưu nó (decision 0033 D1).

## CR-031: khung các bước đủ bước, dòng khóa vào thanh hạn, kết quả đọc theo thứ tự tính (06/12/2026, decision 0034, `docs/change_requests/CR-031.md`)
- Khung các bước Year-End 4 bước (Tự đánh giá → L1 đánh giá → Chuẩn hóa → Công bố), dựng ở backend (`services/rating/steps.py`): Published = cả 4 xong, bước Công bố "Đã công bố 12/12/2025" + "Xem kết quả"; Pre-Normalized / Normalized = "Corporate HR đang chuẩn hóa" (PM-33); 5B = bước 1 thiếu "Quá hạn … · tính 5B mọi KPI"; YE Manager-Missing = bước 2 "Thiếu L1 rating", bước 3 - 4 "Không vào chuẩn hóa". Bỏ dải xám ("… chờ chuẩn hóa và công bố" sai cả khi đã Published) và chip "Thiếu self-rating" / "Thiếu L1 rating"; cờ "Mid-Year chưa hoàn tất" không hiện ở tab Year-End nữa (0034 C4).
- Thanh hạn: sau các mốc ngày là `notice_lines` của backend (`services/rating/notice_lines.py`): "Tự đánh giá Year-End đã đóng ngày …", "Đánh giá Year-End của L1 đã đóng sau …" (icon ổ khóa), "Tự đánh giá Year-End mở từ …"; goal sheet Exception làm thanh hổ phách.
- Tab Tổng kết: khối "Kết quả Year-End" = bảng KRA gộp điểm + mức → thẻ điểm tổng nối mũi tên → thẻ Final rating cuối có "Xem chi tiết chuẩn hóa" (chỉ L1 / HR: mức pool, chỉnh riêng + lý do, phép tính). `FinalResult` thêm `pre_score`, `pool_pct`, `own_pct`, `own_reason` (null cho nhân viên). Bỏ thẻ "Kết quả cuối cùng", `FinalResultCard.tsx`, `ScoreSummary.tsx`.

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

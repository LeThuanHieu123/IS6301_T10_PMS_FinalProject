# INC-06 Mid-Year (menu 5 và 6 tab Mid-Year; menu 3 để HR comment)

- **Nguồn:** docx 1.5, 4.7 (SP5), 4.8 (SP6), 5.1, 5.1.1 (Bảng 3), mục 8 dòng 18, 28, 36; Menu_Structure dòng 5, 6; BR-16, BR-17 (vế Mid-Year), BR-29.4, BR-32.5, BR-33.2, BR-36.7, BR-43, BR-45 (vế Mid-Year), BR-46; DR-18, DR-21, DR-22, DR-27, DR-35; decision 0001, 0002, 0004, 0009 (C3, E6, F1 - F3, G1 - G2, H1, L1, M, N1), 0026.
- **Phụ thuộc:** INC-5 (goal sheet, Submit mục tiêu, L1 theo Reports To); INC-2 (mốc Mid-Year của chu kỳ, job đổi giai đoạn, 5 loại thông báo Mid-Year ở 8.4); INC-1 (backup resource, HRMS giả lập).
- **Trạng thái brief:** sẵn sàng (DoR) ngày 28/11/2026. Giao diện theo `docs/design/06_UI_Standard.md` (khuôn L, khuôn T, form mục 9, bảng CR-016, người / thời gian tạo - cập nhật CR-015, "—" cho ô trống, badge đếm và màu nút CR-019, bộ chọn chu kỳ và thẻ lọc CR-022).
- **Quyết định riêng của INC-6:** decision 0026 (B2 ai nhận thông báo comment, B3 comment và nhận xét là chữ thường).
- **Tài khoản dùng trong TS:** C01 Employee EMP-022 Cao Minh Quân `quan.cm.022` (TS-36.1), L1 EMP-020 Lâm Thị Thu `thu.lt.020` (TS-36.2); C02 L1 EMP-037 Hoàng Gia Huy `huy.hg.037`, Employee EMP-039 Phan Trọng Nghĩa `nghia.pt.039`, Campus HR EMP-041 Võ Phương Thảo `thao.vp.041` (TS-09.1), EMP-038 Huỳnh Minh Châu, EMP-040 Vũ Thùy Dung (TS-31.1); C03 EMP-048 Lý Nhật Minh (TS-31.1), giáo viên A EMP-080 (TS-35.2, HRMS giả lập của INC-5), L1 EMP-046 Ngô Tuấn Kiệt; backup: EMP-036 Phạm Văn Toàn làm thay EMP-037 (scenario `S-TS33-VACANT`); Corporate HR EMP-004 Phạm Đức Long (phụ trách C01), EMP-007 (C02).

## Khái niệm dùng trong increment
- **Đợt Mid-Year của một goal sheet** (mốc của chu kỳ, menu 8.2; CYC-2026: mở 01/06, hạn tự đánh giá 20/06, hạn L1 chấm 15/07, đóng 31/07, mở Year-End 01/10):
  - **Tự đánh giá** mở khi chu kỳ ở giai đoạn Mid-Year (từ 01/06) và goal sheet đã nộp mục tiêu (Goal Submitted), tới hết ngày đóng Mid-Year. 20/06 chỉ là hạn để nhắc (BR-43.1).
  - **L1 chấm** sau khi nhân viên Submit tự đánh giá (MY Self-Rated, BR-43.2), tới hết ngày đóng. 15/07 chỉ là hạn để nhắc.
  - **Comment** mở khi chu kỳ ở giai đoạn Mid-Year (01/06 - 30/09), trên mọi goal sheet đã có mục tiêu (không Exception), không phụ thuộc đã tự đánh giá hay chưa; từ khi mở Year-End (01/10) chỉ xem (BR-16.4).
  - Không có nút gia hạn ở Mid-Year (decision 0009, Q-01 / DR-21: hệ thống chỉ chặn ở ngày đóng 31/07 và ngày mở Year-End).
- **Người chấm** (rater) của goal sheet: L1 hiện tại (Reports To, BR-29.2) khi còn Active. L1 đã nghỉ mà chưa có người thay: backup resource của L1, nếu dùng được (Active, có tài khoản Active, decision 0004) và không phải chính nhân viên (BR-45.4); nhãn "Làm thay cho <L1 cũ>" (BR-45.2). Không có backup dùng được: không ai chấm.
- **Hai ô achievement mỗi KPI** (BR-17.3): Achievement (Emp.) = `my_self_achievement`, Achievement (Manager) = `my_l1_achievement`; Mid-Year lưu riêng Year-End.
  - **KPI Automation** (Auto Rating On: COM-01, COM-03, LDR-01, LDR-02, LDR-03, ADM-01, ADM-02, FIN-01, FIN-02, OPS-01, VB-04): số đến từ hệ thống ngoài (giả lập ở Demo tools) qua nút **Đồng bộ**, ghi vào ô nào bên đó chưa tự sửa và chưa Submit; mỗi bên sửa được ô của mình (BR-18.1, cờ `my_*_ach_edited`).
  - **KPI Manual:** nhân viên nhập ô của mình; lúc nhân viên Submit, ô của L1 được điền sẵn số của nhân viên (nếu L1 chưa tự sửa), L1 sửa được (BR-18.2).
- **Progress và mức gợi ý** (tính khi hiển thị, không lưu; `physical_overrides` computed_fields) cho từng ô:
  - Percentage: achievement ÷ mốc × 100 (Lower: mốc ÷ achievement × 100; achievement = 0 thì gợi ý mức cao nhất đang bật, DR-35); Number: progress = achievement (BR-17.1).
  - Mốc = target cả năm; KPI cộng dồn ở Mid-Year: mốc giữa năm = 50% target (BR-17.5). Số giữ Decimal, làm tròn 6 chữ số half-up.
  - Gợi ý: so progress với range của rubric trên goal line (BR-17.2): from tính vào, to không tính; mức "đúng" (from = to, ví dụ 3A = 100%) thắng; mức bị tắt thì range dồn xuống mức bật kế dưới (BR-09.1). Ví dụ Sample_Calculation COM-02: 90 ÷ 95 = 94.736842% → 4A.
  - KPI cộng dồn hiện "Tiến độ giữa năm 100% · Đạt mốc giữa năm · Cả năm: 15 / 30 giờ (50%)" (BR-17.6); KPI khác hiện "Progress 100%".
  - **Thanh progress** của mỗi KPI tính theo ô của L1 khi người xem thấy được số đó, còn không thì theo ô của nhân viên (BR-17.4).
- **Mức chọn và nhận xét** (DR-18, DR-22 làm giống Year-End): mỗi bên chọn một mức trong các mức đang bật của rubric (DR-27); chọn khác mức gợi ý của mình thì bắt buộc nhận xét (chữ thường, tối đa 1.000 chữ, decision 0026 B3). Nhận xét lưu ở Feedback loại `MY-SELF` / `MY-L1`, một dòng mỗi KPI mỗi bên.
- **Submit:** mỗi bên phải có achievement và mức ở mọi KPI (mọi goal line đều có trọng số > 0, BR-19.1 làm giống Year-End); Submit xong thì khóa phần của bên đó (BR-37 làm giống Year-End). Mid-Year không tính điểm, không có điểm tổng (BR-33.2).
- **Cờ "Mid-Year chưa hoàn tất"** (`my_incomplete`): đặt lúc đóng Mid-Year khi thiếu self rating hoặc L1 rating (BR-43.4); không chặn Year-End (BR-43.5).

## Ai thấy gì ở Mid-Year (`core/visibility.py`, docx Bảng 3, BR-36, BR-46.4)
| Dữ liệu | Nhân viên | Người chấm (L1 / backup / L1 mới) | Campus HR (campus mình, trừ goal sheet của Campus HR) | Corporate HR |
|---|---|---|---|---|
| Tự đánh giá Mid-Year (Achievement (Emp.), progress, gợi ý, mức, nhận xét, file của nhân viên) | Luôn (cả bản nháp) | Từ khi nhân viên Submit (PM-19) | Từ khi nhân viên Submit | Từ khi nhân viên Submit |
| L1 chấm Mid-Year (Achievement (Manager), progress, gợi ý, mức, nhận xét, file của L1) | Từ khi L1 Submit (BR-36.7); trước đó ô ghi "Hiện sau khi công bố" | Luôn (cả bản đang chấm dở) | Từ khi L1 Submit (BR-36.2 làm giống Year-End) | Từ khi L1 Submit |
| Comment Mid-Year (VIS-1) | Xem, viết tới khi mở Year-End | Xem, viết | Xem, viết | Xem, viết |
- L1 cũ đã nghỉ (Inactive) không còn thấy goal sheet của team cũ (decision 0004). Người chấm mới (backup, L1 mới) thấy cả bản chấm dở của người trước và làm tiếp (BR-45.2, BR-29.4).
- `visibility.py` nhận người xem, quan hệ (self / rater / campus / all) và goal sheet, trả về từng khối được thấy. INC-7 - INC-9 thêm khối Year-End, chuẩn hóa vào cùng file.

## Màn hình
1. **Menu 6 My Appraisal Rating & Review** `/my-review` (khuôn T; chỉ role Employee)
   - Đầu trang: tiêu đề, bộ chọn **chu kỳ** góc phải (`CycleSelect`, các chu kỳ có goal sheet của mình, mặc định mới nhất; giữ trên URL `?cycle=`); meta "GS-2026-022 | CYC-2026 (C01) | L1: Lâm Thị Thu"; badge status goal sheet. Không có goal sheet: `EmptyState` "Bạn chưa có goal sheet trong chu kỳ này".
   - Tab **Mid-Year** (mặc định tới khi INC-7 thêm Year-End) | **Year-End** (INC-7; ở INC-6 là `EmptyState` "Tự đánh giá Year-End mở từ 01/10/2026").
2. **Menu 5 Team Appraisal Review** `/team-review` (khuôn L; chỉ role L1)
   - Đầu trang: tiêu đề, số người, `CycleSelect` góc phải. Thẻ lọc (`FilterCards`): **Tất cả / Chờ tự đánh giá / Chờ tôi chấm / Đã chấm** (Mid-Year).
   - `DataTable`: `#` | Nhân viên (`PersonCell`; chip "Làm thay cho Hoàng Gia Huy" khi làm thay) | Goal sheet | Chức danh | Tự đánh giá MY (ngày Submit hoặc "—") | L1 chấm MY (ngày Submit hoặc "—") | Comment (số) | Tạo | Cập nhật | Status | Thao tác (⋮ Xem chi tiết). Cờ "Mid-Year chưa hoàn tất" là chip đỏ nhạt sau badge status.
   - Bấm dòng → `/team-review/GS-…` (khuôn T): ←, "Đánh giá: Phan Trọng Nghĩa", badge, meta "GS | chu kỳ | Chức danh | Làm thay cho …"; tab **Mid-Year** | **Year-End** (INC-7, như menu 6).
3. **Menu 3 chi tiết goal sheet** thêm tab **Mid-Year** sau tab Mục tiêu (Campus HR, Corporate HR comment ở đây; L1, nhân viên cũng mở được). Tab này chỉ xem phần chấm (theo bảng "Ai thấy gì"), viết comment theo PM-20; dòng gợi ý "Tự đánh giá ở menu 6" / "Chấm ở menu 5" cho chính nhân viên / người chấm. Mở bằng `?tab=mid-year` (đường dẫn trong thông báo cho HR).
4. **Khối Mid-Year dùng chung** (menu 6, menu 5, menu 3; `components/midyear/`):
   - Dải báo một dòng theo giai đoạn: "Mid-Year mở từ 01/06/2026" / "Nộp mục tiêu ở menu 3 trước khi tự đánh giá" / "Hạn tự đánh giá 20/06/2026 (hạn để nhắc); Submit được tới hết 31/07/2026" / "Chờ nhân viên Submit tự đánh giá (BR-43.2)" / "Mid-Year đã đóng 31/07/2026 · Comment mở tới hết 30/09/2026" / "Mid-Year chưa hoàn tất" (chip đỏ) / "Comment đã khóa từ 01/10/2026".
   - 4 thẻ số: KPI đã tự chấm a / b; L1 đã chấm a / b (hoặc "—" khi chưa thấy); Comment; Hạn (tự đánh giá · L1 · đóng).
   - Nút (theo `allowed_actions`, phải trên khối): **Lưu nháp** (viền) và **Submit tự đánh giá** (Rose, nhân viên); **Lưu nháp** và **Submit rating Mid-Year** (Rose, người chấm). Chưa tới lượt hoặc đã qua ngày đóng: nút tắt kèm lý do backend gửi (ví dụ "Chờ nhân viên Submit tự đánh giá Mid-Year (BR-43.2)", "Mid-Year đã đóng ngày 31/07/2026: rating Mid-Year đã khóa"); bên đó đã Submit thì không còn nút. Thiếu achievement / mức / nhận xét lúc Submit thì backend báo dưới đúng KPI (BR-19.1, DR-18). Hộp xác nhận trước Submit.
   - KRA (tên, trọng số) rồi thẻ KPI: mã, tên, trọng số hiệu lực, target + đơn vị, chip Cộng dồn / Automation; thanh progress (BR-17.4); hai cột **Nhân viên tự đánh giá** | **L1 chấm**, mỗi cột: ô Achievement (ô nhập khi bên đó đang sửa; số khi chỉ xem; "Hiện sau khi công bố" ở cột L1 của nhân viên), dòng progress / mốc giữa năm, "Gợi ý: 3A", **Mức** (`Select` các mức đang bật; khi xem: badge mức), **Nhận xét** (`CountedTextarea` 0 / 1000, bắt buộc và viền đỏ khi khác mức gợi ý), **Tài liệu** (chip tên file, bấm để tải; nút "+ Tải file" khi sửa được; × xóa). Gõ achievement thì backend tính lại progress / gợi ý (`/suggest`), frontend không tính.
   - Mỗi thẻ KPI có mục **Comment** (badge số; mở / thu được) dạng hội thoại: tên, role ("L1 Manager", "Campus HR"…; "L1 Manager · Làm thay cho …"), giờ, nội dung; ô nhập chữ thường 0 / 1000 + nút **Gửi**. Cuối khối là **Comment chung** cùng kiểu.
5. **Demo tools → Achievement giả lập** (`/demo/achievements`, cùng khuôn với HRMS giả lập của Demo tools): thẻ "Ghi số giả lập" (Nhân viên \* Combobox → KPI Automation \* Select → Số \*, nút **Ghi số giả lập**, đợt Mid-Year); nút **Đồng bộ Mid-Year** (Rose) ở đầu trang chạy đồng bộ rồi báo số ô đã ghi; bảng các số đã nhận (`#` | Nhân viên | Goal sheet | KPI | Đợt | Số | Nguồn | Ngày ghi | Đã đồng bộ). Year-End thêm ở INC-7.

## API (prefix `/api`)
- `GET /my-appraisal?cycle=` → `{cycles, cycle, goal_sheet_id}` (goal sheet của chính mình trong chu kỳ; PM-18 / PM-17).
- `GET /team-review?cycle=` → `{cycles, cycle, rows}`; mỗi dòng: goal sheet, nhân viên, `acting_for`, ngày Submit hai bên, số comment, cờ, `card` (waiting_self / waiting_me / done / incomplete / other: frontend đếm thành thẻ lọc), stamps (role L1, scope team; PM-19). Thao tác của dòng chỉ là Xem chi tiết.
- `GET /goal-sheets/{id}/mid-year` → khối Mid-Year: `window` (mốc, dải báo), `rater`, `self` / `l1` (`visible`, `editable`, `submitted_at`, `submitted_by`), `kras[].kpis[]` (thuộc tính, rubric các mức đang bật, `self` / `l1` = {achievement, progress, suggested, milestone, level, note, files} hoặc `null` khi không được thấy, `bar`, `comments`), `comments` (chung), `counts`, `allowed_actions`, `blocked`, `revision`. Cùng quyền đọc với `GET /goal-sheets/{id}` (PM-17) rồi lọc qua `visibility.py`.
- `POST /goal-sheets/{id}/mid-year/suggest {side, kpi_code, achievement}` → `{progress, suggested, milestone, bar}` (không lưu; chỉ bên đang sửa gọi được).
- `PUT /goal-sheets/{id}/mid-year/self {revision, lines:[{kpi_code, achievement, level, note}]}` (Lưu nháp, PM-18); `POST …/mid-year/self/submit` (cùng thân; lưu rồi Submit).
- `PUT /goal-sheets/{id}/mid-year/l1`, `POST …/mid-year/l1/submit` (PM-28; backup thêm PM-27).
- `POST /goal-sheets/{id}/comments {kpi_code?, content}` (PM-20, loại MY).
- `POST /goal-sheets/{id}/attachments {kpi_code, side, file_name, content_base64}` (PM-42 nhân viên / PM-43 người chấm); `GET /attachments/{aid}` tải về (PM-44, theo bảng "Ai thấy gì"); `DELETE /attachments/{aid}`.
- Demo: `GET /demo/achievements`, `POST /demo/achievements {goal_sheet_id, kpi_code, phase, value}`, `POST /demo/achievements/sync {phase}`.
- Lệnh ghi mang `revision` cũ bị chặn 409 `DR-05`. Lỗi luật trả 409 kèm mã BR / DR và `fields` theo KPI để báo dưới đúng ô.

## Dữ liệu
- **Bảng mới** (migration riêng): `feedback` (Data_Dictionary + `on_behalf_of`; loại MY, MY-SELF, MY-L1 ở INC-6), `kpi_attachment` (Data_Dictionary + `content` bytea: file lưu trong DB của prototype), `achievement_feed` (bảng hệ thống, design 02). Cột kỹ thuật mới của `goal_sheet`: `my_self_submitted_at`, `my_l1_submitted_at`. Ghi vào `spec/physical_overrides.yaml` (chờ reviewer rồi stamp).
- **Chu kỳ 2025 (seed lớp L4, decision 0009 F3):** 43 goal sheet CYC-2025 sang **MY Completed**, đủ tự đánh giá và L1 chấm Mid-Year: mức sinh bằng bộ sinh có seed cố định (mỗi lần reset ra cùng kết quả), achievement chọn sao cho gợi ý = mức chọn (không cần nhận xét), KPI Automation có số đồng bộ; nhân viên Submit 02/06 - 19/06/2025, L1 Submit 22/06 - 14/07/2025 (người Submit là L1 lúc nạp); History ghi ngày 2025. Không có comment 2025.
- **Scenario `S-MY2026` (01/07/2026)**, sau `S-REQ2026`:
  - 02/06: EMP-022 Submit mục tiêu trễ (để tự đánh giá được); EMP-031, EMP-032 vẫn Assigned (hệ thống nộp thay lúc đóng).
  - 05/06: LMS (Demo tools) ghi số Mid-Year cho mọi KPI Automation của 2026, rồi Đồng bộ.
  - 02/06 - 19/06: người còn lại tự đánh giá và Submit (bộ sinh như 2025), **trừ** EMP-022 (để BA lead tự làm TS-36.1 khi demo), EMP-038 (TS-31.1: không tự đánh giá), EMP-040 (TS-31.1: tự đánh giá 25/07).
  - 22/06 - 30/06: L1 chấm và Submit khoảng một nửa số goal sheet đã tự đánh giá (người chấm thật của từng goal sheet), vài KPI L1 chọn khác mức gợi ý kèm nhận xét.
  - TS-09.1 ở C02: 10/06 L1 EMP-037 comment ở ACA-01 và comment chung cho EMP-039; 11/06 EMP-039 trả lời ở ACA-01; 12/06 Campus HR EMP-041 comment chung; L1 EMP-037 Submit rating của EMP-039 ngày 25/06; 26/06 EMP-039 comment tiếp.
- **Scenario `S-MYCLOSE2026` (01/08/2026)**, nối tiếp `S-MY2026`: 06/07 EMP-022 tự đánh giá theo TS-36.1 (COM-03 = 15 giờ đồng bộ, ACA-01 = 80) và Submit; 10/07 L1 EMP-020 chấm EMP-022 (COM-03 ô L1 = 12 giờ, TS-36.2); các L1 chấm nốt tới 14/07; 25/07 EMP-040 tự đánh giá, 30/07 L1 EMP-037 chấm EMP-040; 01/08 hệ thống đóng Mid-Year: EMP-038 MY Completed có cờ (thiếu self), EMP-031 / EMP-032 được nộp mục tiêu thay rồi MY Completed có cờ.
- **Scenario `S-TS31` (01/08/2026, nhánh riêng như `S-REAPPLY2026`):** như chuỗi trên nhưng EMP-048 không nộp mục tiêu từ tháng 2 (TS-31.1: "C03: EMP-048 còn Assigned"), để kiểm hệ thống nộp thay EMP-048.

## Job và thông báo
- **Đóng Mid-Year** (job thứ tự 20, chạy ngày sau ngày đóng, ví dụ 01/08/2026): goal sheet Assigned (hệ thống nộp mục tiêu thay: người nộp "Hệ thống nộp thay", BR-43.6), Goal Submitted, MY Self-Rated, MY Manager-Rated → MY Completed; cờ khi thiếu self hoặc L1 rating; Exception giữ nguyên; bản nháp chưa Submit giữ nguyên, khóa (chỉ người viết thấy). Chọn theo trạng thái nên nhảy đồng hồ xa không sót, chạy lại không làm hai lần.
- **Khóa comment** từ ngày mở Year-End: theo giai đoạn chu kỳ (job đổi giai đoạn của INC-2), không cần job riêng.
- **Thông báo** (loại có sẵn ở 8.4): `MY_SELF_SUBMITTED` → người chấm; `MY_L1_SUBMITTED` → nhân viên; `MY_COMMENT_NEW` → người trong cuộc (decision 0026 B2); `MY_SELF_REMINDER` (job thứ tự 40, lịch 8.4 quanh hạn tự đánh giá: 17/06, 20/06, 27/06, 04/07) → nhân viên chưa Submit tự đánh giá (Assigned, Goal Submitted), tới hết ngày đóng; `MY_L1_REMINDER` (quanh hạn L1: 12/07, 15/07, 22/07) → mỗi người chấm còn người chờ chấm (MY Self-Rated), kèm số người.

## Acceptance criteria
- **AC-1 Dữ liệu mẫu:** reset-demo: 43 goal sheet CYC-2025 MY Completed, không cờ, mỗi goal line có đủ 2 ô, 2 mức của Mid-Year; `S-MY2026`, `S-MYCLOSE2026`, `S-TS31` dựng đúng như mục Dữ liệu, mọi bước qua lớp nghiệp vụ (trừ số của hệ thống ngoài ở `achievement_feed`).
- **AC-2 Tự đánh giá (BR-17.3, BR-17.5, BR-17.6, BR-18.1, BR-18.2, DR-18, DR-27, DR-35, PM-18, PM-29, TS-36.1):** nhân viên nhập / sửa ô của mình, chọn mức đang bật, nhận xét bắt buộc khi khác gợi ý, Lưu nháp, Submit khi đủ mọi KPI → MY Self-Rated; ô L1 điền sẵn (Manual); KPI cộng dồn so với 50% target kèm nhãn; Submit xong khóa; trước 01/06 hoặc goal sheet chưa nộp mục tiêu thì không tự đánh giá được.
- **AC-3 L1 chấm (BR-43.2, BR-17.4, BR-36.7, PM-28, TS-36.2):** chỉ khi MY Self-Rated, tới hết ngày đóng; L1 sửa ô Achievement (Manager), chọn mức, nhận xét khi khác gợi ý, Submit → MY Manager-Rated, lưu người Submit; nhân viên thấy ô / mức / nhận xét / file của L1 từ lúc L1 Submit, trước đó "Hiện sau khi công bố".
- **AC-4 Comment (BR-16.1 - BR-16.4, BR-32.5, VIS-1, PM-20, TS-09.1):** comment chung và theo KPI, ghi người viết, role, thời điểm, không giới hạn lượt, không đổi status, không có nút Yes / No; nhân viên, người chấm, Campus HR, Corporate HR theo phạm vi; người trong cuộc nhận thông báo (decision 0026 B2); từ 01/10 chỉ xem.
- **AC-5 Tài liệu (BR-46.1 - BR-46.4, PM-42 - PM-44):** mỗi bên tải / xóa file trên từng KPI khi phần của mình còn sửa được; tối đa 5 file mỗi KPI mỗi đợt mỗi bên, 5 MB mỗi file, chỉ PDF / Word / Excel / PowerPoint / JPG / PNG, sai thì chặn kèm lý do; ai thấy rating bên nào thì tải được file bên đó.
- **AC-6 Đóng Mid-Year (BR-43.1, BR-43.3, BR-43.4, BR-43.6, BR-33.2, PM-25, TS-31.1):** Submit trễ được tới hết 31/07; ngày 01/08 mọi goal sheet (trừ Exception) sang MY Completed, cờ đúng người, goal sheet Assigned được nộp thay; sau đó không sửa được rating Mid-Year; comment viết được tới 30/09; Mid-Year không có điểm.
- **AC-7 Backup và đổi L1 (BR-45.2, BR-45.4, BR-45.7, BR-29.4, PM-27):** L1 nghỉ chưa có người thay: backup chấm và comment với nhãn "Làm thay cho …", lưu người thực sự làm; backup không chấm goal sheet của chính mình; không có backup dùng được thì không ai chấm; HRMS đổi Reports To: L1 mới làm tiếp, phần đã Submit giữ nguyên người làm.
- **AC-8 Phạm vi (BR-36.9, PM-19, PM-20, PM-44):** Campus HR không mở / không comment goal sheet của Campus HR khác; goal sheet của chính mình chỉ quyền Employee; người ngoài phạm vi 403.
- **AC-9 Người vào giữa chu kỳ (BR-13.6, TS-35.2):** giáo viên A vào 15/06, nộp mục tiêu 20/06, tự đánh giá và được chấm Mid-Year như mọi người, target cả năm.
- **AC-10 Nhắc (BR-43.1, BR-32.5):** `MY_SELF_REMINDER`, `MY_L1_REMINDER` theo lịch 8.4, không gửi sau ngày đóng.
- **AC-11 Giao diện:** checklist mục 10 của chuẩn UI; E2E Playwright đường chính cho TS-09.1, TS-31.1, TS-35.2, TS-36.1 / TS-36.2 với đúng tài khoản.

### Chỗ tự diễn giải ở INC-6 (BA lead có thể CR)
- Tự đánh giá Mid-Year cần goal sheet đã nộp mục tiêu (Goal Submitted, statuses.yaml `submit_my_self`); người chưa nộp thì nộp mục tiêu ở menu 3 trước (vẫn được tới 31/07). Ví dụ EMP-022 ngày 05/06/2026: dải báo "Nộp mục tiêu ở menu 3 trước khi tự đánh giá".
- Submit cần đủ achievement và mức ở mọi KPI (BR-19.1 làm giống Year-End); Lưu nháp thì không bắt đủ.
- Nhận xét khi chọn khác mức gợi ý: nhân viên thì L1, Campus HR, Corporate HR thấy khi nhân viên Submit; của L1 thì nhân viên, Campus HR, Corporate HR thấy khi L1 Submit (DR-22 làm giống Year-End, Mid-Year nhân viên thấy L1 khi L1 Submit theo BR-36.7).
- Campus HR, Corporate HR thấy L1 rating Mid-Year từ lúc L1 Submit; bản đang chấm dở chỉ người chấm thấy (BR-36.2 làm giống Year-End).
- KPI Automation: chỉ nút Đồng bộ ở Demo tools ghi số Mid-Year (design 04 §6); không có số thì ô để trống cho mỗi bên tự nhập. LDR-01 (nguồn "Chính hệ thống PMS") cũng lấy số giả lập như KPI Automation khác.
- Comment không sửa, không xóa (giữ đúng lịch sử trao đổi). Comment được trên goal sheet Assigned trong giai đoạn Mid-Year (BR-16.4 chỉ nói theo ngày).
- File lưu trong DB của prototype (cột `content`), tải lên dạng base64 trong JSON để không thêm thư viện; giới hạn 5 MB tính trên file gốc.
- Lúc đóng Mid-Year, bản nháp chưa Submit giữ nguyên và khóa, chỉ người viết thấy; cờ tính theo bên chưa Submit.
- Menu 5 và menu 6 dùng chung một khối Mid-Year với tab Mid-Year của menu 3; ở menu 3 phần chấm chỉ xem (chỗ chấm là menu 5, 6).

## Không làm
- Year-End (INC-7): tự đánh giá Year-End, gia hạn, 5B, L1 chấm Year-End, trao đổi L1 ↔ HR, tính điểm. Nút "sinh dữ liệu cho người còn lại" (CR-001) ở INC-7b. Dashboard, D1 - D10 (INC-9).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-6 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 45 mục. Gate G4 của INC-6 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-6`).

**Vế BR**

- `BR-13.6@INC-6` Target của KPI không chia theo số tháng làm việc: người vào giữa năm dùng target cả năm như mọi người; L1 cân nhắc thời gian làm việc khi chọn mức (chọn khác mức gợi ý thì ghi nhận xét, BR-18). _(BA lead chốt 18/11/2026 (decision 0009 L2).)_
- `BR-16.1` Mid-Year: comment chung cho goal sheet và comment trên từng KPI; Employee, L1, Campus HR, Corporate HR (theo phạm vi dữ liệu) xem và viết được, không giới hạn số lượt.
- `BR-16.2` Không có nút Yes / No hay nút chốt; comment không làm đổi status.
- `BR-16.3` Có comment mới thì hệ thống báo những người còn lại.
- `BR-16.4` Comment mở từ khi chu kỳ vào Mid-Year (01/06) tới khi mở Year-End (01/10); từ 01/10 chỉ xem.
- `BR-17.3` Mỗi KPI có hai ô achievement: Achievement (Emp.) do nhân viên nhập khi tự đánh giá (menu 6), Achievement (Manager) do L1 nhập khi chấm (menu 5); Mid-Year và Year-End lưu riêng. _(BA lead chốt 16/11/2026 (decision 0009 C4, E6, G1).)_
- `BR-17.5` Mỗi KPI có một target cho cả năm, dùng chung cho Mid-Year và Year-End. Ở Mid-Year, KPI có cumulative = Y (cộng dồn trong năm) so với mốc giữa năm = 50% target: progress = achievement ÷ (target × 50%) × 100 (KPI càng thấp càng tốt: (target × 50%) ÷ achievement × 100), áp cho cả hai ô; KPI không cộng dồn và mọi KPI ở Year-End so với target cả năm. _(BA lead chốt 18/11/2026 (decision 0009 L2, N1).)_
- `BR-17.6` Mid-Year, KPI cộng dồn: màn hình ghi 'Tiến độ giữa năm', kèm số so với cả năm và nhãn 'Đạt mốc giữa năm' (progress từ 100% trở lên) hoặc 'Chưa đạt mốc giữa năm'. COM-03 của Cao Minh Quân: 15 giờ ÷ (30 × 50%) = 100%, gợi ý 3A, 'Đạt mốc giữa năm'. _(BA lead chốt 18/11/2026 (decision 0009 M3, N1).)_
- `BR-29.4` Mid-Year: HRMS đổi Reports To thì người mới làm các bước còn lại; rating và comment đã Submit giữ nguyên, lưu người đã làm.
- `BR-32.5` SP5: Notify to Manager (2 task: nhân viên Submit tự đánh giá Mid-Year; nhân viên phản hồi), Notify to Employee (L1 comment). SP6: Notify to Employee (2 task: L1 Submit rating Mid-Year; L1 phản hồi), Notify Respond to Manager (nhân viên comment). _(Diễn giải: Mid-Year không có nút Respond (decision 0001), nên các thông báo phản hồi là thông báo comment mới của BR-16.3.)_
- `BR-33.2` Mid-Year (my_self_level, my_l1_level) chỉ để định hướng: không cộng, không lấy trung bình vào điểm.
- `BR-36.7` Ô Achievement (Manager) đi theo L1 rating: màn hình của nhân viên luôn có cả hai ô achievement; ô của L1 chỉ hiện số khi nhân viên được thấy rating của L1 (Year-End: sau publish; Mid-Year: khi L1 Submit), trước đó ô ghi 'Hiện sau khi công bố'.
- `BR-36.9@INC-6` Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì Campus HR không xem (mục tiêu, tự đánh giá, rating, điểm, nhận xét, tài liệu), không comment, không trao đổi với L1. Mọi việc HR trên goal sheet của Campus HR do Corporate HR làm. Apply, giao tự động, áp lại trong cửa sổ điều chỉnh cho cả campus vẫn gồm các goal sheet này. Số liệu Dashboard của Campus HR không tính goal sheet của Campus HR. _(Decision 0009 O1 (CR004_2 Q1, BA lead 18/11/2026). Ví dụ EMP-027 không thấy điểm trước chuẩn hóa 8.10 (2A) của EMP-075; Corporate HR thấy. TS-37.)_
- `BR-43.1` Hạn tự đánh giá Mid-Year 20/06 và hạn L1 chấm 15/07 là hạn để nhắc (lịch ở 8.4); nhân viên và L1 vẫn Submit trễ được tới hết 31/07.
- `BR-43.2` L1 chấm Mid-Year sau khi nhân viên đã Submit tự đánh giá Mid-Year.
- `BR-43.3` Hết 31/07 hệ thống tự đóng Mid-Year: rating khóa; goal sheet ở Assigned, Goal Submitted, MY Self-Rated, MY Manager-Rated sang MY Completed; Exception giữ nguyên, vẫn ở danh sách ngoại lệ của menu 3.
- `BR-43.4` Thiếu self rating hoặc L1 rating Mid-Year thì gắn cờ 'Mid-Year chưa hoàn tất'.
- `BR-43.6` Hết 31/07, goal sheet còn Assigned (chưa nộp mục tiêu) thì hệ thống nộp mục tiêu thay nhân viên, dùng đúng mục tiêu đang được giao, ghi người nộp 'Hệ thống nộp thay', rồi sang MY Completed (BR-43.3); áp cho mọi người, kể cả người vào giữa chu kỳ (BR-13.2); hạn nộp mục tiêu 28/02 chỉ để nhắc, không tự nộp. _(BA lead chốt 18/11/2026 (decision 0009 L1).)_
- `BR-45.2` L1 Inactive mà chưa có người thay: backup resource của L1 làm thay mọi việc Mid-Year của L1 với các direct report đó (xem tự đánh giá, comment, chấm, Submit); nhãn 'Làm thay cho <L1 cũ>'; lưu người thực sự làm. _(Hệ quả: L1 đã Inactive không còn quyền L1 với các direct report đó. Tài khoản tự khóa khi HRMS chuyển Inactive (Q-12 chốt 10/11/2026, BR-30.3).)_
- `BR-45.4` Backup phải có tài khoản PMS và không chấm goal sheet của chính mình; không có backup dùng được thì không ai làm thay.
- `BR-45.7` Mid-Year: HRMS đổi Reports To sang L1 mới thì backup thôi quyền, L1 mới làm tiếp.
- `BR-46.1` Nhân viên (khi tự đánh giá ở menu 6) tải được file lên từng KPI, không bắt buộc, không ảnh hưởng điểm; Mid-Year và Year-End mỗi đợt một bộ file riêng; thêm / xóa được khi bản tự đánh giá còn nháp và còn hạn, Submit hoặc quá hạn thì khóa. _(BA lead chốt 16/11/2026 (decision 0009 E5, G2).)_
- `BR-46.2` L1 hoặc người làm thay (khi chấm ở menu 5) tải được file lên từng KPI, không bắt buộc; thêm / xóa được tới khi Submit rating, Submit thì khóa (BR-37). _(BA lead chốt 17/11/2026 (decision 0009 G2, I1).)_
- `BR-46.3` Mỗi bên tối đa 5 file mỗi KPI mỗi đợt, mỗi file tối đa 5 MB; loại file: PDF, Word, Excel, PowerPoint, ảnh JPG / PNG; file sai loại, quá dung lượng hoặc quá số lượng bị chặn kèm lý do.
- `BR-46.4` Ai thấy rating của bên nào thì thấy và tải về được file của bên đó: file của nhân viên theo self rating (L1 hoặc người làm thay, Campus HR của campus, Corporate HR thấy từ lúc nhân viên Submit); file của L1 theo L1 rating (BR-36: Campus HR, Corporate HR thấy khi L1 Submit; nhân viên thấy ở Year-End sau publish, ở Mid-Year khi L1 Submit).

**Rule chỉ có trong docx**

- `DR-21@INC-6` Mốc 'từ ngày' trong bảng mốc chỉ là mốc kế hoạch; hệ thống chỉ chặn / chuyển giai đoạn ở ngày có trong BR / Data_Dictionary (01/06, 31/07, 01/10, hạn tự đánh giá, 15/12, ngày khóa, 01/12).

**Bước TS**

- `TS-09.1` C02: L1 EMP-037 comment ở ACA-01 và một comment chung cho EMP-039; nhân viên trả lời ở ACA-01; Campus HR EMP-041 comment chung; sau khi L1 Submit Mid-Year nhân viên comment tiếp; ngày 01/10/2026 thử comment. → Comment lưu theo KPI hoặc chung, có người viết, role, thời điểm; không có nút Yes / No; status không đổi khi comment; người còn lại nhận thông báo; từ 01/10 chỉ xem.
- `TS-31.1` C02: EMP-038 không tự đánh giá Mid-Year; EMP-040 tự đánh giá 25/07, L1 EMP-037 chấm 30/07; C03: EMP-048 còn Assigned; qua hết 31/07; tới 30/09 vẫn comment. → Nhắc theo lịch 8.4; EMP-040 và L1 Submit được trước 31/07; 01/08: EMP-038 MY Completed có cờ, EMP-040 không cờ, EMP-048: hệ thống nộp mục tiêu thay (người nộp 'Hệ thống nộp thay', đúng mục tiêu đang được giao) rồi MY Completed có cờ; không sửa được rating Mid-Year; comment viết được tới 30/09.
- `TS-35.2` A tự đánh giá Mid-Year, L1 chấm (trước khi hết 31/07). → Mid-Year của A làm như mọi người.
- `TS-36.1` Mid-Year: LMS đồng bộ 15 giờ cho COM-03 (cộng dồn, target 30) của EMP-022; EMP-022 nhập 80 cho ACA-01 (không cộng dồn, target 80) rồi Submit tự đánh giá. → COM-03: 'Tiến độ giữa năm 100% · Đạt mốc giữa năm · Cả năm: 15 / 30 giờ (50%)', gợi ý 3A; ACA-01 so với target cả năm: 100%, gợi ý 3A, không có nhãn mốc giữa năm.
- `TS-36.2` L1 EMP-020 mở menu 5, sửa ô Achievement (Manager) của COM-03 thành 12 giờ. → 80%, nhãn 'Chưa đạt mốc giữa năm', gợi ý 4B.

**Chuyển status**

- `TR-goal_sheet.submit_my_self>my_self_rated` Goal Sheet: Goal Submitted → MY Self-Rated (submit_my_self, EMP)
- `TR-goal_sheet.submit_my_l1>my_manager_rated` Goal Sheet: MY Self-Rated → MY Manager-Rated (submit_my_l1, L1)
- `TR-goal_sheet.date_my_close>my_completed` Goal Sheet: Assigned/Goal Submitted/MY Self-Rated/MY Manager-Rated → MY Completed (date_my_close, SYS) _(Hết 31/07; goal sheet còn Assigned thì hệ thống nộp mục tiêu thay (người nộp 'Hệ thống nộp thay') rồi sang MY Completed; thiếu self hoặc L1 rating thì gắn cờ; Exception giữ nguyên.)_

**Quyền (Role_Permission)**

- `PM-18` Tự đánh giá (Mid-Year, Year-End): nhập Achievement (Emp.), chọn mức, ghi nhận xét | SP5, SP7 | EMP: CU/self (tới khi Submit hoặc hết hạn)
- `PM-19` Xem tự đánh giá của nhân viên | SP5, SP7 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team _(CR004_2 Q1, decision 0009 O1.)_
- `PM-20` Comment Mid-Year (chung và trên từng KPI) | SP5, SP6 | CHR: CR/all, CAHR: CR/campus (trừ goal sheet của Campus HR), L1: CR/team, EMP: CR/self, SYS: X _(CR004_2 Q1, decision 0009 O1.)_
- `PM-25` Tự đóng Mid-Year hết 31/07, gắn cờ "Mid-Year chưa hoàn tất" | SP5, SP6 | SYS: X
- `PM-27` Làm thay L1 đã nghỉ việc (backup resource) | SP5 - SP7 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: X/team (khi là backup của L1 đã nghỉ việc), SYS: X
- `PM-28` Nhập / sửa Achievement (Manager), chọn mức điểm KPI | SP6, SP7 | L1: CU/team (tới khi Submit), EMP: R/self (khi được thấy rating của L1, BR-36) _(Mid-Year và Year-End đều có ô Achievement (Manager) (BR-17.3, BR-36.7).)_
- `PM-29@INC-6` Đồng bộ achievement vào hai ô, gợi ý mức (Auto Rating = On) | SP5 - SP7 | L1: R/team, EMP: R/self, SYS: X
- `PM-42` Tải / xóa tài liệu trên KPI khi tự đánh giá (BR-46) | SP5, SP7 | EMP: CU/self (tới khi Submit hoặc hết hạn)
- `PM-43` Tải / xóa tài liệu trên KPI khi chấm (BR-46) | SP6, SP7 | L1: CU/team (tới khi Submit)
- `PM-44` Xem, tải về tài liệu trên KPI (BR-46) | SP5 - SP8 | CHR: R/all (file của bên nào thì từ lúc bên đó Submit), CAHR: R/campus (trừ goal sheet của Campus HR; file của bên nào thì từ lúc bên đó Submit), L1: R/team (file của mình; file của nhân viên từ lúc nhân viên Submit), EMP: R/self (file của mình; file của L1 khi được thấy rating của L1)

**Ai thấy gì (docx Bảng 3)**

- `VIS-1` Comment Mid-Year (chung và trên từng KPI) | CHR: Xem, viết tới khi mở Year-End, CAHR: Xem, viết tới khi mở Year-End, L1: Xem, viết tới khi mở Year-End, EMP: Xem, viết tới khi mở Year-End

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

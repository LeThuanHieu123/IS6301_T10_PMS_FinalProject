# INC-08 Normalization (menu 4) và kết quả sau publish (menu 5, 6)

- **Nguồn:** docx 4.10 (SP8), 6.6 - 6.7 (bell curve, chuẩn hóa); xlsx Normalization, Calibration_Pool; BR-19 (vế vào chuẩn hóa), BR-22 - BR-28, BR-32 (Re-Calculate), BR-36 (vế chuẩn hóa, publish), BR-37 (vế publish), BR-44 (vế pool, publish).
- **Phụ thuộc:** INC-7 (Pre-Normalized, điểm trước chuẩn hóa); INC-2 (chu kỳ sang Normalization ngày 01/12).
- **Trạng thái brief:** chi tiết (DoR 01/12/2026), pha 1 review G4.8 trước code PASS; pha 2 code xong 02/12/2026 (mục "INC-8" bên dưới; test `backend/tests/test_inc8_*.py`, E2E `e2e/test_inc8_norm.py`).
- **Cập nhật sau góp ý INC-8 (06/12/2026, docx / xlsx bản 27):** phần dưới là thiết kế lúc code INC-8; chỗ khác đã đổi theo decision 0035 (CR-033) và 0036 (CR-034): menu 4 có 3 tab **Bảng chuẩn hóa** (tên cũ Calibration Board) · **Cài đặt chuẩn hóa** (thay nút Settings) · **Lịch sử chuẩn hóa**; bộ chọn Campus → Chu kỳ, giao diện dùng chữ "campus" thay "pool", "nhân viên" thay "người"; tên đường / thẻ **Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm)**; "dung sai" thành **mức lệch cho phép**; cảnh báo lệch và "Lệch" của thẻ tính trên **Final** (BR-27.1); Publish qua hộp xác nhận, nhân viên chưa áp mức nhận No Change 0% kèm lý do (BR-44.4); khi publish lưu bản cài đặt, chu kỳ đã publish chỉ xem cài đặt (BR-27.3).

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

## INC-8: Normalization, Calibration Board, publish theo pool (DoR 01/12/2026, pha 1 trước code)
- **Ai làm, ai cho phép:** thành viên Quốc Hưng (agent của Quốc Hưng), chung branch `quochung` với INC-7 (PR #3). Quốc Hưng cho chạy cả quy trình INC-8 (01/12/2026). Pha 1 = brief + test oracle (lượt reviewer trước code, plan 0.5 mục 9); pha 2 (code) chỉ bắt đầu sau lượt reviewer đó.
- **Phạm vi (plan 0.5 mục 7):** menu 4 (Calibration Board, Settings, publish theo pool, lịch sử chuẩn hóa); menu 6, 5, 3 tab Year-End phần sau publish; menu 8.2 nút **Đóng chu kỳ** (PM-41); chuẩn hóa và publish chu kỳ 2025 ở seed. Mục tiêu RTM: `rtm --gate INC-8` 62/62.
- **Tài khoản dùng trong TS:** Corporate HR EMP-004 Phạm Đức Long (chuẩn hóa, publish mọi pool; EMP-003 Director HR cũng là Corporate HR mọi campus); C01: Employee EMP-022 Cao Minh Quân, L1 EMP-020 Lâm Thị Thu, Campus HR EMP-027 (TS-22.1, TS-28.2, TS-34.3); C04: L1 EMP-056 Lưu Thị Oanh, EMP-057 / 058 / 059 (TS-32.2); C03: EMP-048 Lý Nhật Minh nghỉ việc 10/12 (TS-35.3).

### Khái niệm
- **Pool** (BR-25.1, BR-19.2, BR-13.4, BR-13.5, BR-44.4): một pool = một campus = một chu kỳ của campus đó (`goal_sheet.calibration_pool`, statuses.yaml ghi chú `publish_pool`). Người **trong pool** = goal sheet của chu kỳ đó đang **Pre-Normalized** hoặc **Normalized** (tức L1 đã Submit, self đã Submit hoặc bị 5B) và nhân viên còn **Active**. Không trong pool: YE Self-Rated / YE Self-Missing (còn chờ L1, gọi là "đang chờ L1"), YE Manager-Missing, người Inactive. Academic và Non-Academic chung pool; category chỉ để lọc bảng người, không đổi số người, điểm TB, mức gợi ý, bell curve, cảnh báo.
- **Board mở khi** chu kỳ của campus ở **Normalization** (job 01/12, INC-2) hoặc **Published** (chỉ xem). Trước 01/12: menu 4 ghi lý do, không có board.
- **Guideline distribution** (BR-27.1, PM-36; xlsx Normalization dòng 16 - 25): 10 mức, mỗi mức có **tỷ lệ chuẩn** và **dung sai** (mặc định: 1A 2% · 1B 5% · 2A 8% · 2B 12% · 3A 23% · 3B 23% · 4A 12% · 4B 8% · 5A 5% · 5B 2%, dung sai mọi mức 5 điểm %). Tổng tỷ lệ chuẩn = 100%. Lưu dạng phân số (0.23, 0.05), màn hình nhập và hiện dạng % (23, 5); hợp lệ khi 0 ≤ tỷ lệ chuẩn ≤ 1 và dung sai ≥ 0 (review G4.8 lượt 0 F9). **Điểm TB bell curve chuẩn** = Σ(tỷ lệ chuẩn × điểm của mức) = **5.50** với mặc định.
- **Danh mục mức chuẩn hóa** (BR-23.1, xlsx Normalization dòng 5 - 11): NL-M15 Scale Down 15% (−15%) · NL-M10 · NL-M05 · **NL-000 No Change** (0%) · NL-P05 · NL-P10 · NL-P15 Scale Up 15% (+15%). Giá trị cố định theo BR-23.1, Settings chỉ hiện danh mục (không sửa).
- **Số người tối thiểu của pool** (BR-25.2): Settings, mặc định 5. Pool ít người hơn thì **không có mức gợi ý**; Corporate HR vẫn tự chọn mức và publish được.
- **Mức gợi ý của pool** (BR-26.1, BR-26.2, DR-28; `services/normalization/calc.py`, hàm thuần, `Decimal`):
  - điểm TB pool = trung bình `pre_norm_score` của người trong pool (kể cả người bị 5B phần self: TS-18.2), giữ đủ số lẻ khi tính, **hiển thị 6 chữ số**;
  - chênh = điểm TB bell curve chuẩn ÷ điểm TB pool (số lẻ đầy đủ) − 1, làm tròn 6 chữ số (C01 sheet: 5.5 ÷ 6.760947… − 1 = −0.186505);
  - mức gợi ý = làm tròn chênh tới bước 5%, **rơi đúng giữa hai bước thì ra xa 0** (−7.5% → −10%, +7.5% → +10%), rồi giới hạn ±15% (C04: +27.9% → +15%).
  - Gợi ý tính lại mỗi lần đọc board (người mới vào pool, người nghỉ việc, đổi guideline / số người tối thiểu); không tự áp.
- **Chuẩn hóa = chọn mức** (BR-23.1, BR-23.2, BR-24.1, BR-24.2, BR-32.4; statuses.yaml Normalization Record): Corporate HR chọn một mức trong danh mục cho **cả pool** hoặc cho **một người**, **lý do bắt buộc** (chữ thường ≤ 500, Data_Dictionary `reason`). Một lệnh = `choose_level` (bản ghi → Draft; lần sau: `redo` Applied → Draft, `round_no` + 1) rồi ngay lập tức system task **Re-Calculate Rating Score** (`recalculate_rating_score`: bản ghi → Applied; goal sheet Pre-Normalized / Normalized → **Normalized**). Màn hình thường chỉ thấy Applied.
  - Mức áp cho một người = mức riêng của người đó nếu có, không thì mức của pool (BR-23.2). Đổi mức pool không xóa mức riêng.
  - **Điểm sau chuẩn hóa (Post Norm)** = MIN(10, MAX(1, `pre_norm_score` × (1 + mức))), giữ 6 chữ số; **final rating** = mức của điểm này (6 chữ số rồi half-up về số nguyên, như `score.level_of`). 7.758 × 0.85 = 6.5943 → 2B (BR-22.1). Luôn tính từ điểm trước chuẩn hóa, không cộng dồn (TS-14.1: −5% rồi −10% → 7.758 × 0.90 = 6.9822). Ghi vào goal sheet: `norm_pct`, `final_score`, `final_level`. Mức self / L1 từng KPI, điểm self / L1 tổng không đổi.
  - **No Change** (TS-15.1): áp 0% vẫn ghi bản ghi và đưa goal sheet sang Normalized (điểm sau = điểm trước).
  - **Xem trước** (BR-28.1): trước khi lưu, drawer hiện Post Norm của pool / người theo mức đang chọn (phân bố sau, số người đổi rating, điểm sau của từng người); xem trước không ghi gì.
- **Người vào pool muộn** (BR-44.4, DR-25, DR-26): L1 Submit khi pool đã có mức → người đó Pre-Normalized, **không tự nhận mức của pool**, board gắn cờ "Mới vào pool"; `pct`, `post_score`, `post_level` của người này = null dù pool đã có mức (goal sheet còn Pre-Normalized thì luôn null, bất kể `calc.resolve` trả mức pool; review G4.8 lượt 0 F10); mức gợi ý tính lại; Corporate HR áp mức (áp lại mức pool hoặc mức riêng, có lý do) rồi mới publish được. Báo Corporate HR như INC-7b (`NORMALIZATION_START`).
- **Người nghỉ việc trước publish** (BR-13.5, TS-35.3): HRMS chuyển Inactive → ra khỏi pool ngay (mức gợi ý tính lại), goal sheet giữ status lúc nghỉ, publish bỏ qua, không có final rating. Nghỉ sau publish: giữ kết quả đã công bố.
- **Cảnh báo lệch guideline** (BR-27.1): trên pool đang xem, với mỗi mức: tỷ lệ thật = số người ở mức ÷ số người pool; **lệch khi |tỷ lệ thật − tỷ lệ chuẩn| > dung sai** (so bằng tỷ lệ chính xác; đúng bằng dung sai thì không lệch). Cảnh báo hiện cả trước (theo Year-End Rating) và sau (theo Normalized Rating / xem trước), ghi kèm số người: "3B: 2 người (33.3%), chuẩn 23% ± 5% (1.4 người)". Chỉ cảnh báo, không chặn publish. Pool 6 người: một người = 16.7% nên luôn còn mức lệch (TS-13.1).
- **Publish pool** (BR-24.1, BR-44.5, DR-23, DR-25, BR-37.4, PM-34): Corporate HR bấm **Publish** khi: chu kỳ của campus ở Normalization; **không còn ai đang chờ L1** (YE Self-Rated / YE Self-Missing của người Active: L1 còn hạn tới `l1_late_last_date`); **không còn ai Pre-Normalized** (chưa có mức). Pool 0 người (mọi người YE Manager-Missing hoặc Inactive) vẫn publish được: chỉ chuyển status chu kỳ và báo người YE Manager-Missing, để chu kỳ không kẹt ở Normalization (review G4.8 lượt 0 F8). Chặn thì nút tắt kèm lý do và danh sách người (TS-32.2: C04 ngày 12/12 còn EMP-059 chờ L1 → chặn; 16/12 EMP-059 đã YE Manager-Missing → được). Không chặn theo ngày `publish_start` (Q-01). Publish (một lệnh): goal sheet Normalized → **Published** (`published_date` = ngày hệ thống); chốt L1 của goal sheet (`l1_emp_code` giữ người lúc publish; HRMS đổi Reports To sau đó không đổi L1 của goal sheet Published, L1 mới vẫn xem lịch sử: BR-29.2, DR-31); Normalization Record Applied → **Confirmed**; chu kỳ của campus Normalization → **Published**; đóng trao đổi L1 ↔ HR; gửi `RESULT_PUBLISHED` cho nhân viên có goal sheet Published hoặc YE Manager-Missing của pool. Sau publish board chỉ xem, không chuẩn hóa lại.
- **Đóng chu kỳ** (PM-41, BR-39.9, TR close_cycle): menu 8.2, nút **Đóng chu kỳ** trên chu kỳ Published (một chu kỳ = một pool nên "mọi pool đã publish" = chu kỳ đã Published); ConfirmBox; Published → **Closed**. Campus HR chỉ xem. Tới khi Closed, chặn của BR-39.6 vẫn giữ (Campus HR không Apply, không gửi duyệt; BR-39.9); Closed rồi mới hết.

### Ai thấy gì ở INC-8 (`core/visibility.py`; BR-28.1, BR-28.2, BR-36.3, BR-36.5, BR-36.8, BR-36.9, BR-37.4, BR-44.6, BR-46.4; VIS-7, VIS-8; PM-21, PM-31 - PM-35)
| Dữ liệu | Nhân viên | L1 (team) | Campus HR (campus, trừ goal sheet Campus HR) | Corporate HR |
|---|---|---|---|---|
| Menu 4 (board, mức gợi ý, mức pool / người, Post Norm, phân bố, Settings) | Không | Không | Không | Xem, sửa |
| Điểm Year-End trước chuẩn hóa (số lẻ, mức) | Không bao giờ | Từ khi L1 Submit (như 7b) | Từ khi L1 Submit | Luôn |
| Trước publish: mức chuẩn hóa, Post Norm, final rating | Không | Không (vẫn thấy 7.758 · 2A) | Không | Có |
| Sau publish: final rating | Có | Có | Có | Có |
| Sau publish: mức chuẩn hóa đã áp, điểm sau chuẩn hóa | Không | Có | Có | Có |
| Sau publish: điểm self tổng, điểm L1 tổng, mức self / L1 từng KPI, số ô Achievement (Manager), nhận xét và Tổng kết của L1, file của L1 | Có | Có | Có | Có |
| Ghi chú "đã điều chỉnh khi chuẩn hóa" (final rating ≠ mức tính từ điểm self tổng và L1 tổng theo tỷ lệ policy = `pre_norm_level`) | Có | Không cần | Không cần | Không cần |
| Trao đổi L1 ↔ HR | Không bao giờ | Xem (đóng, không viết) | Xem (đóng) | Xem (đóng) |
| YE Manager-Missing sau publish | "Chưa có kết quả: thiếu L1 rating" | Cờ "Thiếu L1 rating" | Như L1 | Như L1 |

### Màn hình (sample UI của BA lead chỉ tham khảo bố cục; `06_UI_Standard.md` mục 6 khuôn B, mục 7)
1. **Menu 4 Normalization** (`/normalization`, chỉ Corporate HR):
   - `PageHeader` "Normalization": bên phải `HeaderSelect` chu kỳ (năm) và **pool** (campus), `StatusBadge` status chu kỳ của campus (Normalization / Published / Closed), nút **Settings** (icon bánh răng, mở drawer) và nút chính **Publish** (Rose, theo `allowed_actions`; bị chặn thì nút tắt + tooltip lý do).
   - Tabs: **Calibration Board** · **Lịch sử chuẩn hóa**.
   - Hàng `StatCard`: Số người trong pool (+ "đang chờ L1: n", "thiếu L1 rating: n" khi có) · Mức gợi ý (−15%, dòng phụ "Điểm TB pool 6.7609 · bell curve chuẩn 5.50"; pool dưới số tối thiểu: "—" kèm lý do) · Mức đang áp cho pool (hoặc "—") · Recommended x / n (người có mức gợi ý ≠ 0) · Normalized for x / n (người có mức áp ≠ 0).
   - Khung **Bell curve** (recharts, `--chart-1..3`): trục ngang 5B → 1A, trục dọc %; 3 đường **Ideal** (tỷ lệ chuẩn), **Actual** (Year-End Rating), **Post Norm** (Normalized Rating, hoặc bản xem trước khi drawer đang mở). Bảng số liệu đi kèm là hàng thẻ mức bên dưới (chuẩn UI: biểu đồ có bảng số).
   - Hàng **10 thẻ mức** (`FilterCards`, 5B → 1A): mỗi thẻ Standard % · Actual n (%) · Post Norm n (%) · **% lệch** (Actual − Standard, điểm %, có dấu; docx Bảng 41); thẻ lệch guideline có viền + icon hổ phách và chữ "Lệch"; bấm thẻ thì lọc bảng người theo mức đó (bấm lại bỏ lọc).
   - `NoticeBanner` hổ phách khi có mức lệch: liệt kê từng mức lệch kèm số người (không chặn).
   - **Bảng người** (`ListPanel` + `DataTable`): ô tìm (tên, mã) + Bộ lọc (Category, Year-End Rating, Normalized Rating, cờ); cột `#` · Nhân viên (`PersonCell`: tên, mã, chức danh) · Category · Điểm Year-End (4 chữ số, tooltip 6 chữ số) · Year-End Rating · **Final Rating** có nút **↑ ↓** (docx Bảng 41: chuyển qua 7 mức −15% … +15%; mỗi lần bấm đổi mức riêng của người đó một bước, mở drawer Chỉnh mức riêng điền sẵn mức mới, **lý do bắt buộc** (BR-24.2), lưu bằng nút Áp mức; hết bước thì nút tắt) · Mức áp (−15%, chip "Theo pool" / "Riêng") · Điểm sau (4 chữ số) · Normalized Rating · Đổi rating (Có / —) · Cờ (Thiếu self-rating, Mới vào pool) · Status · Thao tác (⋮: **Chỉnh mức riêng**, Xem goal sheet). Double-click dòng mở goal sheet ở menu 3 tab Year-End.
   - Nút **Áp mức cho pool** (cạnh tiêu đề bảng): drawer phải: Mức \* (`Select` 7 mức, mức gợi ý ghi "(gợi ý)") · Lý do \* (`CountedTextarea` ≤ 500) · khung **Xem trước** (phân bố sau, số người đổi rating, cảnh báo sau) · nút **Áp mức**. Drawer **Chỉnh mức riêng**: điểm trước, mức pool đang áp, Mức \*, Lý do \*, xem trước điểm sau và rating của người đó.
   - Publish: `ConfirmBox` "Publish pool C01? Nhân viên sẽ thấy final rating; sau publish không chuẩn hóa lại được." Xong: toast "Đã publish pool C01 (19 người)".
   - **Lịch sử chuẩn hóa:** bảng Normalization Record của pool: vòng · phạm vi (Pool / tên người) · mức · mức gợi ý lúc đó · lý do · người áp · lúc áp · status (Draft / Applied / Confirmed); các vòng cũ đọc từ audit log.
   - **Settings** (`FormDrawer`): bảng 10 dòng (Mức, Điểm, Tỷ lệ chuẩn % \*, Dung sai % \*), dòng tổng (phải = 100%) và "Điểm TB bell curve chuẩn" tự tính; Số người tối thiểu của pool \* (số nguyên ≥ 1); danh mục mức (chỉ xem); dòng Cập nhật lần cuối (từ audit log); nút **Lưu cài đặt**.
2. **Menu 6, tab Year-End sau publish:** khối L1 hiện đủ (ô Achievement (Manager), mức L1, nhận xét, Tổng kết, file của L1); khối **Kết quả cuối cùng**: final rating (badge), điểm self tổng, điểm L1 tổng, ghi chú "đã điều chỉnh khi chuẩn hóa" khi có; không có điểm trước chuẩn hóa, mức %, điểm KRA, trao đổi L1 ↔ HR. YE Manager-Missing: dải "Chưa có kết quả: thiếu L1 rating".
3. **Menu 5 và menu 3, tab Year-End sau publish:** bảng "Kết quả Year-End" thêm dòng final rating, mức chuẩn hóa đã áp, điểm sau; drawer trao đổi chỉ xem ("Đã đóng khi publish").
4. **Menu 8.2:** ⋮ và đầu trang chi tiết chu kỳ thêm **Đóng chu kỳ** (Corporate HR, chu kỳ Published).
- **Không làm từ sample UI (docx Bảng 41 và Bảng 10 ghi "Ngoài phạm vi"):** Cost Summary (Differential Impact, VP Payout, Budgeted / Cost Impact, New / Annual Salary: lương thưởng), cột Additional Increment (%), Increment Matrix, L1 / L2 Promotion Recommendation (không có L2). Không có trong docx: nút Save As Draft (mức áp ngay qua system task, bản ghi Draft chỉ tồn tại trong lệnh), ảnh chân dung (dùng chữ viết tắt như mọi màn hình). Nút ↑ ↓ giữ theo docx Bảng 41 (xem Bảng người). Không chép tên, số, thương hiệu trong ảnh.

### API (prefix `/api`; mọi lệnh ghi chỉ Corporate HR, PM-32 - PM-36)
- `GET /pools?year=2026` → danh sách pool của năm: {`cycle_id`, `cycle_code`, `org_code`, `org_name`, `cycle_status`, `people`, `waiting`, `missing`, `suggested_pct`, `pool_pct`, `published`}.
- `GET /pools/{cycle_id}/board` → {`cycle_id`, `org_code`, `cycle_status`, `people`, `ideal_mean`, `pool_mean`, `gap`, `suggested_pct`, `suggested_code`, `min_pool_size`, `pool_level` {`level_code`, `pct`, `reason`, `round_no`, `status`} | null, `recommended`, `normalized_for`, `distribution` [{`level_code`, `points`, `standard_share`, `tolerance`, `expected`, `count`, `share`, `deviation` (share − standard_share), `warn`, `post_count`, `post_deviation`, `post_share`, `post_warn`}], `members` [{`goal_sheet_id`, `emp_code`, `full_name`, `designation`, `category`, `status`, `self_missing`, `late_entry`, `pre_norm_score`, `pre_norm_level`, `own_pct`, `pct`, `post_score`, `post_level`, `changed`}], `waiting` [{`goal_sheet_id`, `emp_code`, `full_name`, `status`}], `missing` [...], `allowed_actions` (`apply_pool`, `apply_person`, `publish`), `publish_block` {`code`, `message`, `emp_codes`} | null}. Số là chuỗi Decimal 6 chữ số (`pct` 4 chữ số); mức chưa có = null; người Pre-Normalized: `pct`, `post_score`, `post_level` = null (F10).
- `POST /pools/{cycle_id}/preview {level_code?, people?: {emp_code: level_code}}` → `distribution`, `members`, `changed_count` theo mức thử; không ghi gì.
- `POST /pools/{cycle_id}/level {level_code, reason}` → board (choose_level / redo + recalculate cho người không có mức riêng).
- `POST /goal-sheets/{gs_id}/norm-level {level_code, reason}` → board (mức riêng).
- `POST /pools/{cycle_id}/publish` → board. `GET /pools/{cycle_id}/records` → lịch sử.
- `GET /normalization/settings` / `PUT /normalization/settings {guideline: [{level_code, standard_share, tolerance}], min_pool_size}` (PM-36).
- `POST /cycles/{id}/close` (PM-41). Khối `GET /goal-sheets/{id}/year-end` thêm `final` {`level`, `self_total`, `l1_total`, `adjusted`} cho nhân viên sau publish; {`level`, `pct`, `score`} cho L1 / HR sau publish; `talk_open` = false sau publish.
- Lỗi luật: 409 kèm mã (`BR-24.2` thiếu lý do, `BR-44.5` còn người chờ L1, `DR-25` còn người chưa có mức, `BR-23.1` mức không có trong danh mục, `BR-27.1` guideline tổng ≠ 100%); không phải Corporate HR: 403.

### Dữ liệu
- **Migration mới** `k0800a1b2c3d_inc8_normalization` (nối sau head `j0260a1b2c3d`), các bảng đã có trong spec (Data_Dictionary + `physical_overrides.yaml` extra_tables, extra_columns `normalization_record.cycle_id`), **không đổi `spec/`, không drift chờ stamp**:
  - `normalization_level` (level_code PK, name, pct Numeric(6,4), sort): 7 dòng xlsx Normalization;
  - `guideline_distribution` (level_code PK → mức rating, standard_share, tolerance): 10 dòng xlsx;
  - `normalization_setting` (một dòng: min_pool_size = 5);
  - `normalization_record` (norm_id PK, cycle_id, cycle_code, scope_type Pool / Employee, pool_or_emp, level_code, suggested_level, reason, round_no, applied_by, status), UNIQUE (cycle_id, scope_type, pool_or_emp); mỗi vòng ghi một dòng audit log (`choose_level`, `redo`, `recalculate_rating_score`, `publish_pool`) để có lịch sử đủ các vòng.
  - Goal sheet dùng cột có sẵn `norm_pct`, `final_score`, `final_level`, `published_date`. Người / thời gian cập nhật Settings đọc từ audit log.
- **Seed lớp L6 (chu kỳ 2025):** 43 goal sheet CYC-2025 Pre-Normalized (INC-7b) được Corporate HR áp **mức gợi ý** của từng pool (lý do "Theo mức gợi ý của pool") rồi publish → Published, bản ghi Confirmed (chu kỳ 2025 đã Closed ở seed nên giữ Closed). Để menu 6 / Dashboard có kết quả năm trước.
- **Scenario `S-NORM2026` (17/12/2026)**, nối tiếp `S-YELATE2026`: Corporate HR EMP-004 áp −15% cho pool C01 (lý do "Pool đánh giá cao hơn bell curve chuẩn"), chưa publish (TS-22.1 phần trước publish, TS-14.1 làm tiếp). **`S-PUB2026` (21/12/2026)**: mọi pool áp mức gợi ý (pool dưới số tối thiểu: No Change) và publish (TS-22.1 sau publish, TS-28.2, TS-34.3, TS-32.2 phần EMP-059). Ngày 12/12 của TS-32.2 dùng `S-YELATE2026` lùi một bước: scenario `S-NORM1212` (12/12/2026) = các bước của `S-YELATE2026` dừng ở 12/12.
- **Golden chuẩn hóa từ pool thật của `S-YELATE2026`** (đề xuất reviewer G4.7b; sheet Calibration_Pool chỉ là điểm đích, các TS làm vài người khác sheet): bảng dưới, test `test_inc8_board_oracle.py`.

| Pool | Người trong pool (`S-YELATE2026`, 16/12/2026) | Tổng điểm | Điểm TB pool | Chênh | Mức gợi ý | Sheet Calibration_Pool |
|---|---|---|---|---|---|---|
| C01 | 19: EMP-019 … EMP-035, EMP-074, EMP-075 | 125.042 | 6.581158 | −16.4281% | **−15%** | 19 người, 6.760947, −18.6505% → −15%. Khác vì EMP-027 bị 5B (sheet 10 → thật 7.3) và EMP-074 bị 5B (7.4 → 6.684) ở TS-18.1 |
| C02 | 6: EMP-037 … 041, EMP-076 | 33.6 | 5.600000 | −1.7857% | **0%** | như sheet |
| C03 | 6: EMP-046 … 050, EMP-077 | 34.0 | 5.666667 | −2.9412% | **−5%** | như sheet (EMP-048 nghỉ việc ở TS-35.3 thì còn 5 người, tính lại) |
| C04 | 5: EMP-056, 057, 058, 060, 078 | 18.5 | 3.700000 | +48.6486% | **+15%** | 6 người, 4.3, +27.907%. EMP-059 YE Manager-Missing (TS-32.1) không vào pool; 5 người = đúng số tối thiểu nên vẫn có gợi ý |
| C05 | 6: EMP-065 … 069, EMP-079 | 30.7 | 5.116667 | +7.4919% | **+5%** | như sheet |

- Người tiêu biểu: EMP-022 7.758 (2A) → C01 −15% = 6.5943 (2B); vòng −5% = 7.3701 (2B), vòng −10% = 6.9822 (2B); mức riêng 0% = 7.758 (2A). EMP-026 10 (1A) → 8.5 (1B). EMP-027 (5B phần self) 7.3 (2B) → 6.205 (3A), vẫn tính vào điểm TB C01 (BR-26.2).
- Mức gợi ý 5 pool vẫn đúng như sheet (−15 / 0 / −5 / +15 / +5); chỉ số người, tổng điểm, điểm TB, chênh của C01 và C04 khác.

### Acceptance criteria (INC-8)
- **AC-n1 Công thức (BR-22.1, BR-23.1, BR-26.1, BR-26.2, BR-27.1, DR-28; test `test_inc8_norm_oracle.py`):** khớp sheet Normalization (70 ô tác động) và Calibration_Pool (43 người, bảng pool, phân bố 43 người); −7.5% → −10%; 5B phần self vẫn tính vào điểm TB (TS-18.2).
- **AC-n2 Pool và mức gợi ý trên dữ liệu thật (BR-25.1, BR-25.2, BR-19.2, BR-13.4, PM-30, PM-32, TS-13.1; `test_inc8_board_oracle.py`):** 5 pool của `S-YELATE2026` đúng số người, điểm TB, mức gợi ý ở bảng golden; người vào giữa chu kỳ (tới hết 31/07) có goal sheet Pre-Normalized thì có trong pool như mọi người (BR-13.4); người chờ L1, YE Manager-Missing, Inactive không vào pool; lọc category không đổi gì của pool; pool dưới số tối thiểu không có gợi ý.
- **AC-n3 Áp mức, áp lại, mức riêng (BR-23.1, BR-23.2, BR-24.1, BR-24.2, BR-32.4, PM-33, TR choose_level / recalculate_rating_score / redo, TS-14.1, TS-15.1):** C01 −15% → EMP-022 6.5943 (2B); vòng 2 −5% rồi −10% → 6.9822 (2B), không cộng dồn; EMP-022 riêng 0% → 7.758 (2A) và áp lại mức pool không ghi đè; thiếu lý do 409 BR-24.2; C02 No Change → Normalized, bản ghi 0%; người không phải Corporate HR 403.
- **AC-n4 Xem trước và cảnh báo (BR-27.1, BR-28.1, TS-13.1):** xem trước không ghi gì; cảnh báo ghi số người, tính trên pool đang xem, trước và sau đều có ở pool 6 người; không chặn publish.
- **AC-n5 Người muộn, người nghỉ (BR-44.4, DR-25, DR-26, BR-13.5, TS-32.2, TS-35.3):** L1 Submit sau khi pool có mức → Pre-Normalized, cờ "Mới vào pool", không tự nhận mức (`pct` / `post_*` = null), publish bị chặn tới khi áp mức; báo đúng Corporate HR có campus đó trong campus phụ trách, không ai phụ trách thì mọi Corporate HR (DR-43: C01 gửi EMP-003, 004, 005, 006, không gửi EMP-011); EMP-048 Inactive 10/12 ra khỏi pool C03, gợi ý tính lại, không final rating.
- **AC-n6 Publish (BR-24.1, BR-44.5, BR-37.4, DR-23, PM-34, TR publish_pool ×3, TS-32.2):** C04 ngày 12/12 chặn (EMP-059 chờ L1), 16/12 được; publish → goal sheet Published, bản ghi Confirmed, chu kỳ campus Published, trao đổi L1 ↔ HR đóng, `RESULT_PUBLISHED` gửi đúng người; sau publish không áp mức được; publish chốt `l1_emp_code`: đổi Reports To của EMP-022 sau publish thì goal sheet 2026 vẫn ghi EMP-020, L1 mới chỉ xem lịch sử (BR-29.2, DR-31); pool 0 người publish được (F8).
- **AC-n7 Ai thấy (BR-28.2, BR-36.3, BR-36.5, BR-36.8, BR-36.9, BR-44.6, BR-46.4, VIS-7, VIS-8, PM-21, PM-31, PM-35, PM-44, TS-22.1, TS-28.2, TS-34.3):** trước publish EMP-027 / EMP-020 thấy 7.758 (2A), không thấy 2B hay −15%, EMP-022 chưa thấy gì của L1; sau publish cả ba thấy 2B, EMP-022 thấy ghi chú "đã điều chỉnh khi chuẩn hóa", số ô Achievement (Manager), nhận xét và file của L1, không thấy 7.758, −15%, trao đổi; EMP-059 thấy "Chưa có kết quả: thiếu L1 rating"; Campus HR không mở goal sheet của Campus HR khác.
- **AC-n8 Settings (BR-25.2, BR-27.1, PM-36):** sửa tỷ lệ / dung sai (tổng ≠ 100%, tỷ lệ ngoài 0 … 100%, dung sai âm bị chặn), số người tối thiểu; điểm TB bell curve chuẩn và mức gợi ý đổi theo; mức đã áp không đổi.
- **AC-n9 Đóng chu kỳ (PM-41, BR-39.9, TR close_cycle):** chỉ chu kỳ Published; Closed; Campus HR không có nút; chu kỳ Published chưa Closed thì Campus HR vẫn bị chặn Apply / gửi duyệt (BR-39.6), Closed rồi mới hết chặn (BR-39.9).
- **AC-n10 Seed 2025 và giao diện:** 43 goal sheet 2025 Published; checklist mục 10 chuẩn UI; E2E đường chính TS-13.1 + TS-14.1 (EMP-004 ở menu 4), publish C01, TS-28.2 (EMP-022 ở menu 6).

- **Phủ RTM (review G4.8 lượt 0 F3, F4):** file oracle còn xfail thì `tools/rtm.py` không tính marker, nên INC-8 hiện 0 / 62. Trước khi tính là phủ, pha 2 phải thêm test API cho đúng các vế mà marker oracle mới nhận: BR-25.1 và TS-13.1 (lọc category không đổi số liệu của pool), BR-27.1 (cảnh báo theo pool đang xem, ghi số người, không chặn publish), BR-24.1 (chỉ Corporate HR publish), BR-28.1 (board hiện rating làm tròn, số lẻ ở tooltip, xem trước).
### Chỗ tự diễn giải ở INC-8 (BA lead có thể CR)
- Golden INC-8 tính từ pool thật của `S-YELATE2026`, không từ sheet Calibration_Pool (sheet giữ làm golden công thức ở `test_inc8_norm_oracle.py`). Ví dụ pool C01 thật vẫn 19 người nhưng điểm TB 6.581158 (sheet 6.760947) vì EMP-027 và EMP-074 bị 5B ở TS-18.1; C04 thật 5 người, điểm TB 3.7 (sheet 6 người, 4.3) vì EMP-059 thiếu L1 rating. EMP-023 thật đã tự đánh giá ngày 20/10 nên vẫn 5.0 như sheet (review G4.7b ghi EMP-023 bị 5B là chưa đúng). Mức gợi ý cả 5 pool không đổi. Reviewer G4.8 lượt 0 tính lại độc lập và khớp (Q1, đề xuất đồng ý); chờ BA lead xác nhận khi xem demo.
- Điểm TB pool giữ đủ số lẻ khi chia (chỉ làm tròn 6 chữ số để hiện), vì làm tròn trước thì chênh của C01 thành −0.186504, khác sheet −0.186505.
- "Ghi kèm số người lệch" (BR-27.1) hiểu là: mỗi mức lệch ghi số người thật ở mức đó, tỷ lệ thật và số người theo chuẩn (tỷ lệ chuẩn × số người pool, 1 chữ số lẻ). Lệch khi chênh **lớn hơn** dung sai; đúng bằng thì không lệch (ví dụ 1B 0% so 5% ± 5%).
- Bell curve, thẻ mức, cảnh báo luôn tính trên cả pool; lọc category (và bấm thẻ mức) chỉ lọc bảng người (BR-25.1 "category chỉ để lọc").
- Normalization Record: một dòng cho mỗi (chu kỳ, phạm vi, pool hoặc người), áp lại thì `redo` → `round_no` + 1, lý do và mức mới ghi đè; các vòng cũ đọc từ audit log. Draft chỉ tồn tại trong lệnh (choose_level rồi Re-Calculate ngay), nên không có nút Save As Draft.
- Mức riêng không có thao tác "bỏ": muốn người đó theo pool thì chỉnh riêng về đúng mức của pool (kèm lý do).
- Danh mục mức chuẩn hóa ở Settings chỉ xem: BR-23.1 cố định −15% … +15% bước 5%; PM-36 "CRU" áp cho guideline và số người tối thiểu.
- Publish chặn khi còn người Pre-Normalized (DR-25 nói cho người vào muộn; áp chung cho mọi người chưa có mức, vì Pre-Normalized chỉ đi tiếp sang Normalized, statuses.yaml).
- `RESULT_PUBLISHED` gửi cả người YE Manager-Missing của pool (để họ biết mở menu 6 xem "Chưa có kết quả").
- Sau publish, L1 và Campus HR thấy cả điểm sau chuẩn hóa (số lẻ) cạnh final rating và mức đã áp (VIS-8 cho xem mức đã áp; điểm sau suy ra được từ điểm trước họ đã thấy). Review G4.8 lượt 0 Q3 đề xuất giữ; chờ BA lead xác nhận. Nhân viên chỉ thấy final rating dạng mức (BR-28.2), không thấy điểm KRA.
- Tổng kết phần L1 tính là "nhận xét của L1" nên nhân viên thấy sau publish.
- Đóng chu kỳ: một chu kỳ có đúng một pool nên điều kiện "mọi pool đã publish" = chu kỳ đang Published.
- 2025: seed áp mức gợi ý cho từng pool và publish, giữ chu kỳ Closed như seed cũ.
- Nút ↑ ↓ trên Final Rating giữ theo docx Bảng 41 (review G4.8 lượt 0 F5, Q2); mỗi lần bấm mở drawer Chỉnh mức riêng một bước, lý do bắt buộc. Chờ BA lead xác nhận khi xem demo (BA lead thấy chỉ drawer gọn hơn thì ghi chốt).
- Tab "Lịch sử chuẩn hóa" nằm trong menu 4 (Menu_Structure ghi menu 4 "một màn hình"): là cách hiện Normalization Record (`round_no`, lý do) ngay trong menu 4, không thêm menu (review G4.8 lượt 0 Q4, đề xuất giữ; chờ BA lead xác nhận).
- Pool 0 người vẫn publish được (chỉ đổi status chu kỳ, báo người YE Manager-Missing) để chu kỳ đóng được (review G4.8 lượt 0 F8).
- Guideline lưu phân số, nhập %; tỷ lệ chuẩn 0 … 100%, dung sai ≥ 0 (review G4.8 lượt 0 F9).
- **Pha 2 (code, 02/12/2026):**
  - Nút ↑ ↓ trên Final Rating mở drawer "Chỉnh mức riêng" đã điền sẵn mức kế bên (một bước); chỉ lưu khi bấm Áp mức kèm lý do. Hết bước (−15% hoặc +15%) thì nút tắt.
  - Lọc Category và bấm thẻ mức chỉ lọc bảng người trên màn hình; API board không nhận tham số lọc (tham số lạ bị bỏ qua), nên số liệu pool không đổi.
  - Sau publish, board liệt kê người Published (kể cả người nghỉ việc sau publish); người nghỉ trước publish không có trong board.
  - Lịch sử chuẩn hóa: dòng Áp mức / Áp lại ghi status Applied (bản ghi Draft chỉ có trong lệnh), dòng Publish ghi Confirmed; lý do của từng vòng đọc từ audit log.
  - Seed 2025: chu kỳ 2025 đã Closed nên seed ghi thẳng kết quả (mức gợi ý của từng pool, ngày áp 10/12/2025, publish 12/12/2025) kèm dòng History, cùng công thức với board; không chạy lệnh của màn hình.
  - Nút Đóng chu kỳ nằm ở ⋮ đầu trang chi tiết chu kỳ (8.2); danh sách 8.2 chưa có nút này.
  - Người vào pool muộn: thông báo dùng loại `NORMALIZATION_START` như INC-7b (8.4 không có loại riêng).
- **Sau review G4.8 lượt 1 (02/12/2026):**
  - Board có `revision` = tổng số vòng của các Normalization Record của pool; Áp mức / Chỉnh mức riêng / Publish gửi kèm, lệch thì 409 DR-05 "tải lại board" (hai Corporate HR cùng phụ trách một campus). Lệnh không kèm `revision` (scenario, service nội bộ) thì không kiểm; màn hình luôn gửi.
  - `RESULT_PUBLISHED` chỉ gửi người YE Manager-Missing còn Active (người đã nghỉ, tài khoản Locked, không nhận).
  - Guideline: tỷ lệ chuẩn và dung sai tối đa 2 chữ số lẻ ở % (cột lưu 4 chữ số lẻ ở phân số), quá thì báo lỗi ở ô đó.

### Không làm ở INC-8
- Dashboard D7, D10 (INC-9; TS-22.1 ở INC-8 kiểm bằng API và màn hình menu 4, 5, 6).
- Phần trong sample UI không có gốc BR / docx (xem mục Màn hình).
- Kéo thả thẻ người giữa các mức (khuôn B của chuẩn UI cho phép nhưng BR-23 chuẩn hóa theo %, không theo mức đích).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-8 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 63 mục. Gate G4 của INC-8 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-8`).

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
- `BR-27.1` Guideline distribution (Corporate HR cấu hình ở tab Cài đặt chuẩn hóa của menu 4) chỉ để tham chiếu: cảnh báo khi tỷ lệ nhân viên ở một mức lệch khỏi tỷ lệ chuẩn quá mức lệch cho phép của mức (tolerance, mặc định 0.05 = 5 điểm phần trăm; vd 3A chuẩn 23% ± 5%: từ 18% đến 28% là đạt), không chặn công bố. Trên Bảng chuẩn hóa, cảnh báo tính trên campus đang xem, trên phân bố Final (Post Norm) (chưa áp mức thì Final = Actual), ghi kèm số nhân viên lệch; chu kỳ đã publish không hiện cảnh báo. _(v27 (decision 0036 B1, B3, B9): cảnh báo theo Final; dung sai đổi tên thành mức lệch cho phép.)_
- `BR-27.3` Khi publish, hệ thống lưu lại cài đặt chuẩn hóa đang dùng cho campus đó (tỷ lệ chuẩn và mức lệch cho phép từng mức, số nhân viên tối thiểu); chu kỳ đã publish luôn hiện theo bản lưu này và chỉ xem được cài đặt, không sửa; sửa cài đặt chỉ ảnh hưởng các campus chưa publish. _(v27 (decision 0036 B4, CR-034).)_
- `BR-28.1` Calibration Board hiện rating đã làm tròn; Corporate HR xem được điểm số lẻ (tooltip / cột phụ) và xem trước Post Norm trước khi lưu.
- `BR-28.2` Nhân viên chỉ thấy rating cuối cùng.
- `BR-32.4` Re-Calculate Rating Score là system task, chạy khi Corporate HR chọn mức chuẩn hóa.
- `BR-36.3` Dữ liệu chuẩn hóa (mức % pool / người, mức gợi ý, Post Norm, phân bố sau chuẩn hóa) chỉ Corporate HR thấy trước publish.
- `BR-36.5` Sau publish, Employee thấy final rating, điểm self tổng, điểm L1 tổng, mức self / L1 từng KPI, nhận xét của L1 và số ở ô Achievement (Manager); không thấy điểm Year-End số lẻ trước chuẩn hóa và mức % chuẩn hóa. _(Q-04 chốt 10/11/2026: thêm mức self / L1 từng KPI; không thấy điểm Year-End trước chuẩn hóa và mức % chuẩn hóa (VIS-4, VIS-8).)_
- `BR-36.8` Sau publish, khi final rating khác mức tính từ điểm self tổng và điểm L1 tổng theo tỷ lệ của policy thì màn hình của nhân viên ghi chú 'đã điều chỉnh khi chuẩn hóa'.
- `BR-36.9@INC-8` Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì Campus HR không xem (mục tiêu, tự đánh giá, rating, điểm, nhận xét, tài liệu), không comment, không trao đổi với L1. Mọi việc HR trên goal sheet của Campus HR do Corporate HR làm. Apply, giao tự động, áp lại trong cửa sổ điều chỉnh cho cả campus vẫn gồm các goal sheet này. Số liệu Dashboard của Campus HR không tính goal sheet của Campus HR. _(Decision 0009 O1 (CR004_2 Q1, BA lead 18/11/2026). Ví dụ EMP-027 không thấy điểm trước chuẩn hóa 8.10 (2A) của EMP-075; Corporate HR thấy. TS-37.)_
- `BR-37.4` Publish thì đóng trao đổi L1 ↔ HR; Employee thấy nhận xét của L1, không thấy đoạn trao đổi.
- `BR-39.9` Chặn của BR-39.6 kéo dài tới khi chu kỳ Closed. _(Q-06 chốt 10/11/2026: Corporate HR đóng ở menu 8.2 khi mọi pool đã publish (PM-41).)_
- `BR-44.4` Người được L1 đánh giá trễ vào pool khi L1 Submit; mức gợi ý của pool tính lại; pool đã có mức chuẩn hóa thì người mới vào ở Pre-Normalized, không tự nhận mức của pool, Corporate HR áp mức (có lý do) rồi mới publish được (DR-25). Bấm Publish mở hộp xác nhận ghi số nhân viên của campus, số đã áp mức và số chưa áp mức (không liệt kê từng người); nhân viên chưa áp mức (kể cả người vào sau) nhận No Change 0% với lý do bắt buộc Corporate HR nhập ngay trong hộp, rồi mới publish. _(Q-08 chốt 10/11/2026 (DR-25): không tự nhận mức; Corporate HR áp mức rồi mới publish. v27 (decision 0035 B5, CR-033): áp No Change 0% có lý do ngay trong hộp xác nhận Publish.)_
- `BR-44.5` Corporate HR publish một pool khi mọi người trong pool đã có L1 rating hoặc đã qua hạn đánh giá tối đa.
- `BR-44.6` Sau publish, nhân viên YE Manager-Missing thấy 'Chưa có kết quả: thiếu L1 rating' ở menu 6.
- `BR-46.4@INC-8` Ai thấy rating của bên nào thì thấy và tải về được file của bên đó: file của nhân viên theo self rating (L1 hoặc người làm thay, Campus HR của campus, Corporate HR thấy từ lúc nhân viên Submit); file của L1 theo L1 rating (BR-36: Campus HR, Corporate HR thấy khi L1 Submit; nhân viên thấy ở Year-End sau publish, ở Mid-Year khi L1 Submit).

**Rule chỉ có trong docx**

- `DR-13` Người bị tính 5B phần self có cờ 'Thiếu self-rating' trên Calibration Board.
- `DR-23` Normalization Record sang Confirmed khi Corporate HR publish pool; không có nút riêng.
- `DR-25` L1 đánh giá trễ khi pool đã có mức: người mới ở Pre-Normalized, không tự nhận mức; Corporate HR áp mức (có lý do) rồi mới publish được, làm được ngay trong hộp xác nhận Publish: nhân viên chưa áp mức nhận No Change 0% với lý do Corporate HR nhập (bản 27).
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

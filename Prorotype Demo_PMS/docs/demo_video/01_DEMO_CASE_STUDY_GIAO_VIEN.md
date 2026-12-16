# Demo video script 1 — Case study "Giáo viên" (cycle 2027)

For: the Claude session that records the demo video (Quốc Hưng's machine). Read this whole file once before recording.
Business background of the case study: `docs/case_study/CASE_STUDY_GIAO_VIEN.md` (numbers, sources, rubrics). This file only
says what to click, what to point at, and the on-screen caption for each shot.

## 0. Rules for the recorder
- Never show or type the demo password on screen, and never write it in a subtitle or a file. It is in `backend/.env`;
  log in once before recording starts, then switch accounts with Demo tools → **Đổi tài khoản** (no password needed).
- Wait for each screen to finish loading and for animations to end before pointing at something (≈1 s).
- **Resolution: 1920×1080 (Full HD).** Browser window maximised on a 1920×1080 screen (or a 1920×1080 window), zoom 100%,
  one tab, light theme, bookmarks bar and OS notifications hidden.
- **No voice-over.** The video has no narration and no recorded voice. Every `> Phụ đề:` line is on-screen text burned into
  the video so viewers can follow without sound:
  - bottom centre, white text on a semi-transparent dark band, about 36–42 px at 1080p, one line per caption;
  - it appears when the matching action starts and stays at least 3 s (≈1 s per 5 words); consecutive captions follow
    one another, never overlap;
  - if the caption would cover what is being pointed at (e.g. a bar at the bottom of a drawer), move it to the top for that shot.
- **Title card per section.** Each `> Thẻ tiêu đề:` line is a 2 s full-width title card (or a top banner) shown before that
  section starts, so viewers always know where they are in the story.
- Highlight the element being explained (cursor hover, or a soft zoom/box added in editing) while its caption is on screen.
- If a screen does not match what this script says (data missing, wrong numbers), stop and report; do not improvise data.
- UI words: say "campus", "nhân viên"; never say "pool" or "người" for staff.

## 1. Start the app
1. Make sure PostgreSQL is running, then double-click `Chạy Demo PMS.bat` in `Prorotype Demo_PMS` (it starts backend and
   frontend and opens the browser). Or run backend and frontend as in the repo README.
2. Log in once with account `EMP-004` (Phạm Đức Long, Corporate HR) and the demo password from `backend/.env` — do this
   BEFORE recording.
3. Open **Demo tools** (button in the top bar, page `/demo`). Find the card **"Case study: Giáo viên (dùng khi quay video demo)"**
   with 5 rows `CS-GV-1` … `CS-GV-5`. Each **Chạy** rebuilds clean data up to that step (8–20 s), so steps can be recorded
   in any order and re-recorded.

## 2. Opening (10–15 s)
> Thẻ tiêu đề: Case study: một giáo viên tiểu học, trọn chu kỳ đánh giá 2027
Shot: the Demo tools page with the Case study card visible.
> Phụ đề: Video theo sát một giáo viên tiểu học tại hệ thống trường K-12 nhiều campus.
> Phụ đề: Ta đi qua trọn một năm đánh giá hiệu suất thực tế.
> Phụ đề: Danh mục KPI giáo viên được xây dựng từ các chuẩn nghề nghiệp tại Việt Nam.
> Phụ đề: Sau đó, hệ thống vận hành toàn bộ chu kỳ 2027 qua từng bước.

## 3. Step B1 — HR sets up the teacher catalogue (scenario `CS-GV-1`, clock 20/12/2026)
> Thẻ tiêu đề: Bước 1 · Corporate HR thiết lập danh mục Giáo viên 2027
1. In Demo tools press **Chạy** on `CS-GV-1`; wait for the toast "Đã dựng CS-GV-1". Stay on account `EMP-004`.
   > Phụ đề: Bước 1: Corporate HR chuẩn bị danh mục cho vị trí Giáo viên trước chu kỳ 2027.
2. Open menu **2. Appraisal Parameter Library → KRA - KPI Library** (`/library/kpi`). Point at the new KRA `KRA-10`
   "Student Support & Fair Assessment" and the KPIs `ACA-07`, `ACA-08`, `KPI-01`, `KPI-02`, `COM-05`, `COM-06` (status Active).
   > Phụ đề: HR thêm một KRA mới và sáu KPI mới; mỗi chỉ tiêu đo việc giáo viên kiểm soát được.
   > Phụ đề: Các ngưỡng định lượng bám theo chuẩn công khai của ngành giáo dục.
   > Phụ đề: Ví dụ 120 tiết bồi dưỡng thường xuyên mỗi năm và phiếu dự giờ thang 100 điểm.
3. Open one KPI card (click or double-click `ACA-07` "Classroom Observation Score") to open its detail page (`/library/kpi/ACA-07`): `Đơn vị` "điểm / 100", `Target (cả năm)` 80, `Cách đo` Number. Go back to the list.
   > Phụ đề: Dự giờ lớp học: điểm trung bình các phiếu dự giờ, mục tiêu 80 trên 100.
4. Open **Designation Based Template Library** (`/library/templates`) → template `TPL-TCH`. Show **Version 2** / **Published**,
   open the **Thông tin** tab for the version note (`Mô tả`: "bỏ KPI kết quả điểm số học sinh (góp ý G3)…"), and the **KRA & KPI** tab for the two-level weights (KRA weights add up to 100%, KPI weights inside each KRA add up to 100%).
   > Phụ đề: Template Giáo viên 2027 bỏ KPI điểm số học sinh để tránh áp lực nới điểm.
   > Phụ đề: Gồm năm KRA và mười một KPI; hệ thống kiểm tra trọng số hai tầng đủ 100%.
5. Open the **Rubric** tab of the template; open the rubric of `ACA-08`. Point at levels 1B and 2B shown as Off.
   > Phụ đề: Mỗi KPI có rubric 10 mức gắn số liệu thực tế.
   > Phụ đề: Với khoảng 40 hồ sơ mỗi năm, trễ 1 bộ đã còn 97,5%, nên hai mức thừa được tắt.
6. Open **8. Configuration → Appraisal Policy** (`/config/policy`). Point at `POL-2027`, status Active, weights Self 30% : L1 70%.
   > Phụ đề: Chính sách 2027 quy định tỷ trọng Self 30% và L1 70%.
   > Phụ đề: PMS là khung dùng chung: mỗi trường tự thiết kế KRA, KPI và rubric phù hợp.

## 4. Step B2 — Open the 2027 cycle, goals submitted (`CS-GV-2`, clock 01/03/2027)
> Thẻ tiêu đề: Bước 2 · Mở chu kỳ 2027 và nộp mục tiêu
1. Demo tools → **Chạy** `CS-GV-2`. Switch account to `EMP-027` (Quách Thị Phương, Campus HR C01) with **Đổi tài khoản**.
   > Phụ đề: Bước 2: campus Hà Nội mở chu kỳ 2027; mỗi nhân viên nhận một goal sheet từ template.
2. Open **8. Configuration → Appraisal Cycle** (`/config/cycle`). Point at `CYC-2027`, campus C01, status Active, policy `POL-2027`.
   > Phụ đề: Chu kỳ của campus đã kích hoạt và khóa theo chính sách năm 2027.
3. Open **3. Employee Goal Setting** (`/goal-setting`). Show the list: every C01 goal sheet she can see is "Goal Submitted" (17 rows: Campus HR does not see the goal sheets of the other two Campus HR staff of C01, BR-36.9; the campus has 19 staff in total).
   Open `GS-2027-022` (Cao Minh Quân).
   > Phụ đề: Toàn bộ nhân viên của campus đã nộp mục tiêu đúng hạn.
4. Switch account to `EMP-022` (Cao Minh Quân). Open the same goal sheet from **3. Employee Goal Setting**: 11 KPIs with
   their weights; open the rubric of one KPI (e.g. `COM-06`).
   > Phụ đề: Thầy Cao Minh Quân xem đủ 11 KPI, trọng số và toàn bộ rubric từ đầu năm.
   > Phụ đề: Tiêu chí rõ ràng ngay từ đầu, không có bất ngờ vào cuối năm.

## 5. Step B3 — Mid-Year 2027 closed (`CS-GV-3`, clock 01/08/2027)
> Thẻ tiêu đề: Bước 3 · Mid-Year 2027: cảnh báo sớm
1. Demo tools → **Chạy** `CS-GV-3`. Account `EMP-022`.
   > Phụ đề: Bước 3: đánh giá Mid-Year. Giáo viên và L1 đã hoàn tất đánh giá và đóng đợt giữa năm.
2. Open **6. My Appraisal Rating & Review** (`/my-review`), cycle 2027, tab **Mid-Year**. Show that only levels are shown (no scores).
   > Phụ đề: Đợt Mid-Year chỉ hiển thị mức, không hiện điểm số — để định hướng chứ không phán xét.
3. Open KPI `COM-06` (Continuing Professional Development). Point at 48 of 60 periods (80%, level 4A) and the warning
   "Chưa đạt mốc giữa năm". Hover the round target marker on the progress bar to show "Mốc giữa năm · 60 tiết".
   > Phụ đề: Cảnh báo sớm: bồi dưỡng thường xuyên mới đạt 48 trên 60 tiết mốc giữa năm.
   > Phụ đề: Giáo viên và L1 nhìn thấy khoảng trống từ tháng 8, còn trọn học kỳ hai để bù.
4. Open the **Tổng kết** tab: mid-year result 3A (reference only).
   > Phụ đề: Kết quả Mid-Year tổng: 3A, Đạt kỳ vọng — chỉ tham khảo, không tính vào kết quả cuối năm.

## 6. Step B4 — Year-End 2027 with evidence (`CS-GV-4`, clock 01/12/2027)
> Thẻ tiêu đề: Bước 4 · Year-End 2027: đánh giá có minh chứng
1. Demo tools → **Chạy** `CS-GV-4`. Switch to `EMP-020` (Lâm Thị Thu, the teacher's line manager, L1).
   > Phụ đề: Bước 4: đánh giá Year-End. Giáo viên đã tự đánh giá kèm minh chứng; nay L1 xem xét từng KPI.
2. Open **5. Team Appraisal Review** (`/team-review`), cycle 2027 → goal sheet `GS-2027-022`, tab **Year-End**.
3. Open KPI `ACA-07` (Classroom Observation Score). Wait for the progress animation. Point at:
   - the bar passing the round target marker, the marker turning green with a tick, the green part beyond it and the badge "Vượt mục tiêu";
   - hover the marker → flag "Mục tiêu · 80 điểm / 100"; axis labels 0 · 100% · 150%+;
   - the figure 86,5 điểm / 100 (and row `So với target`: 86,5 / 80 điểm / 100; the bar passes 100% into the green zone, representing ~108% of target) and the two attached observation-form images.
   > Phụ đề: Dự giờ lớp học: trung bình 4 tiết đạt 86,5 so với mục tiêu 80 — tức 108% mục tiêu.
   > Phụ đề: Thanh tiến độ có thể vượt 100%. Phần vượt mục tiêu là cơ sở cho các mức "Vượt kỳ vọng".
   > Phụ đề: Rubric quy đổi 86,5 thành mức 2A, kèm ảnh chụp các phiếu dự giờ làm minh chứng.
4. Open KPI `KPI-01` (Learning Support Delivery). Point at Self 96% (2A) vs L1 92% (2B) and the L1 comment
   (46 of 50 sessions recorded; 2 self-declared sessions lack the coordinator's signature), with files on both sides.
   > Phụ đề: Khi hai bên đánh giá khác nhau, L1 bắt buộc ghi rõ lý do.
   > Phụ đề: Ở đây chỉ 46 trên 50 buổi phụ đạo có chữ ký xác nhận, không phải 48.
   > Phụ đề: Vì vậy L1 đánh giá mức 2B thay vì 2A của giáo viên, lý do được lưu lại.
5. Open `VB-02` (Self 2A vs L1 3A with a behavioural comment) and `COM-06` (132 / 120 periods, 2B).
   > Phụ đề: Bồi dưỡng thường xuyên đã bứt phá: đạt 132 tiết cuối năm, bằng 110% mục tiêu.
6. Open the **Tổng kết** tab. Point at Self total 7,68 (2A), L1 total 7,49 (2B), total before normalization 7,547 → 2A.
   > Phụ đề: Theo tỷ trọng 30 : 70, điểm Year-End trước chuẩn hóa là 7,547 — mức 2A, Vượt kỳ vọng.

## 7. Step B5 — Normalization and publication (`CS-GV-5`, clock 21/12/2027)
> Thẻ tiêu đề: Bước 5 · Chuẩn hóa và công bố kết quả
1. Demo tools → **Chạy** `CS-GV-5`. Switch to `EMP-004` (Corporate HR).
   > Phụ đề: Bước 5: Corporate HR đối chiếu từng campus với phân bố chuẩn trước khi công bố kết quả.
2. Open **4. Normalization** (`/normalization`), campus C01, cycle 2027. Show the bell curve (Ideal / Actual / Final),
   the applied level `NL-M15` (−15%) and status Published.
   > Phụ đề: Campus này đánh giá cao hơn đường cong chuẩn nên áp mức gợi ý −15%.
   > Phụ đề: Sau khi chuẩn hóa, kết quả Year-End của toàn campus được công bố.
3. Open **1. Dashboard → Overview** (`/dashboard`), select cycle 2027, and open **D7 · Phân bố rating** from "Tất cả báo cáo" (`/dashboard/reports/D7?year=2027`). Point at the warning block
   (levels outside the allowed deviation, whole numbers of staff).
   > Phụ đề: Dashboard chỉ rõ các mức còn lệch guideline — chỉ cảnh báo cho HR, không ép chỉ tiêu cứng.
4. Switch to `EMP-022`. Open **6. My Appraisal Rating & Review**, tab **Tổng kết**: final rating 3A published 21/12/2027.
   > Phụ đề: Giáo viên thấy kết quả cuối cùng đã công bố: mức 3A, Đạt kỳ vọng.
   > Phụ đề: Chi tiết chuẩn hóa nội bộ chỉ hiển thị cho HR và L1.
5. Switch to `EMP-020` (or `EMP-004`), open the same result and press **Xem chi tiết chuẩn hóa**: 7,547 × (1 − 15%) = 6,4150 → 3A.
   > Phụ đề: L1 và HR xem được phép tính: 7,547 giảm 15% còn 6,415, tương ứng mức 3A.

## 8. Closing (10 s)
> Thẻ tiêu đề: Tổng kết case study
Shot: Dashboard Overview of `EMP-004` for cycle 2027.
> Phụ đề: Một giáo viên, trọn một năm: mục tiêu theo chuẩn thực tế, đánh giá dựa trên minh chứng.
> Phụ đề: Kết quả được đối chiếu công bằng giữa các campus trước khi công bố.
> Phụ đề: Cùng khung PMS áp dụng cho mọi vị trí — mỗi trường tự thiết lập KPI và rubric riêng.

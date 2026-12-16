# Demo video script 2 — Standard flow, all roles (cycle 2026 sample data)

For: the Claude session that records the demo video (Quốc Hưng's machine). This video shows the system as a whole, menu by
menu and role by role, on the simulated 2026 data (5 campuses, 43 goal sheets). It does not follow the teacher case study
(that is script 1). Read the whole file once before recording.

## 0. Rules for the recorder
- Never show or type the demo password on screen, in a subtitle or in a file (it is in `backend/.env`). Log in once before
  recording; afterwards switch accounts with Demo tools → **Đổi tài khoản**.
- Each scenario below is built with Demo tools → card **Scenario** → **Chạy** on that row. A scenario always starts from a
  reset and replays real actions up to its date, so it can be re-run any time.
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
- If the screen does not match this script, stop and report; do not invent data. Say "campus" and "nhân viên", never "pool".

Accounts used (code · name · role):
- `EMP-004` Phạm Đức Long · Corporate HR (HQ)
- `EMP-027` Quách Thị Phương · Campus HR, campus C01 (Hà Nội)
- `EMP-020` Lâm Thị Thu · L1 manager at C01
- `EMP-021` Tô Thị Nhung · Senior Teacher (employee of `EMP-020`)
- `EMP-022` Cao Minh Quân · Teacher (employee of `EMP-020`; left open for live self-rating in `S-MY2026` and `S-YE2026`)
- `EMP-037` Hoàng Gia Huy · L1 manager at C02
- `EMP-039` Phan Trọng Nghĩa · employee of `EMP-037` (seeded Mid-Year comment threads)

## 1. Start
> Thẻ tiêu đề: PMS · Hệ thống quản lý hiệu suất cho tập đoàn giáo dục 5 campus
1. PostgreSQL running → double-click `Chạy Demo PMS.bat` in `Prorotype Demo_PMS`. Log in as `EMP-004` (before recording).
2. Opening shot: the login page, then the Overview of `EMP-004`.
   > Phụ đề: PMS là hệ thống quản lý hiệu suất cho tập đoàn giáo dục gồm năm campus.
   > Phụ đề: Một chu kỳ năm gồm: giao mục tiêu, Mid-Year, Year-End, chuẩn hóa theo campus và công bố.

## 2. Organization and configuration (scenario: none needed — fresh data; or `S-CYC2026`)
> Thẻ tiêu đề: 1 · Tổ chức và cấu hình chu kỳ
1. Demo tools → **Chạy** `S-CYC2026` ("TS-21.1: 5 campus clone CYC-2025 thành CYC-2026 và kích hoạt (chốt POL-2026)"). Account `EMP-004`.
2. **7. Organization → Org Structure** (`/org/structure`): expand the group → campuses → departments; switch to **Theo quan hệ báo cáo** to open the reporting chart.
   > Phụ đề: Cơ cấu gồm trụ sở và năm campus, rõ phòng ban và L1 của từng nhân viên.
3. **7. Organization → Employee Directory** (`/org/directory`): filter by campus C01.
   > Phụ đề: Hồ sơ nhân viên lấy từ hệ thống nhân sự; PMS chỉ đọc, không chỉnh sửa thủ công.
4. **8. Configuration → Appraisal Policy** (`/config/policy`): open `POL-2026` (weights, deadlines, grace period for L1).
   > Phụ đề: Chính sách năm cố định tỷ trọng Self và L1, các mốc hạn và quy tắc gia hạn.
5. **8. Configuration → Appraisal Cycle** (`/config/cycle`): the five campus cycles `CYC-2026`, status Active.
   > Phụ đề: Mỗi campus vận hành chu kỳ riêng, tất cả đều khóa theo cùng một chính sách.
6. **8. Configuration → Access Management** (`/config/access`) and **Notification** (`/config/notification`): one quick look each.
   > Phụ đề: Vai trò quyết định phạm vi xem và thao tác; lịch nhắc hạn do HR cấu hình.

## 3. KPI library and templates (`S-TPL2026`, then `S-CAMPUS2026`)
> Thẻ tiêu đề: 2 · Thư viện KPI và template
1. **Chạy** `S-TPL2026`. Account `EMP-004`. **2. Appraisal Parameter Library → KRA - KPI Library**: show KRAs and their KPI cards,
   open one KPI detail page (click or double-click a card: `Đơn vị`, `Target (cả năm)`, `Chiều tốt` "Higher/Lower", `Auto Rating` "Manual/Automation"; or `⋮ → Sửa` for the edit drawer).
   > Phụ đề: Corporate HR quản lý một thư viện KRA và KPI dùng chung cho toàn tập đoàn.
2. **Designation Based Template Library**: open `TPL-TCH` (Teacher): weights at two levels, Rubric tab with the 10 levels 1A … 5B.
   > Phụ đề: Mỗi chức danh có một template quy định danh sách KPI, trọng số và rubric 10 mức.
3. **Chạy** `S-CAMPUS2026`. Switch to `EMP-027` (Campus HR C01). Same menu: the templates of C01 are now Applied.
   Then switch back to `EMP-004` and open the tab **Yêu cầu sửa đổi**: `REQ-001` (campus C02) approved, `REQ-002` (C04)
   rejected, `REQ-003` (C04) approved. (C01 itself sent no request, so Campus HR C01 sees an empty tab.)
   > Phụ đề: Mỗi campus áp dụng template chung và có thể đề xuất điều chỉnh cục bộ.
   > Phụ đề: Mọi thay đổi đều phải gửi Corporate HR phê duyệt trước khi áp dụng.

## 4. Goal setting (`S-GOAL2026`)
> Thẻ tiêu đề: 3 · Giao và nộp mục tiêu
1. **Chạy** `S-GOAL2026`. Account `EMP-004` (Corporate HR sees all 5 campuses). **3. Employee Goal Setting**: list of 43 goal sheets with filter cards (`Assigned`, `Đã nộp mục tiêu`, …) and category tabs (`Academic` / `Non-Academic`); point at
   the three not yet submitted (`EMP-022`, `EMP-031`, `EMP-032`).
   > Phụ đề: Áp dụng template sẽ tự động tạo goal sheet cho từng nhân viên.
   > Phụ đề: HR nhìn ngay được những nhân viên nào chưa nộp mục tiêu.
2. Switch to `EMP-022`. Open his goal sheet: KRAs, KPIs, weights, rubric; press **Submit mục tiêu** if enabled (enabled once every KPI rubric is opened; confirm **Submit**).
   > Phụ đề: Nhân viên xem kỹ mục tiêu và toàn bộ rubric rồi nộp goal sheet.

## 5. Mid-Year (`S-MY2026`, then `S-MYCLOSE2026`)
> Thẻ tiêu đề: 4 · Đánh giá Mid-Year
1. **Chạy** `S-MY2026` (clock 01/07/2026). Switch to `EMP-022` (he has not self-rated yet). **6. My Appraisal Rating & Review**, tab Mid-Year:
   enter an achievement for one KPI, watch the suggested level appear, add a note in **Tự nhận xét**, press **Lưu** (toast "Đã lưu nháp …").
   > Phụ đề: Đến Mid-Year, nhân viên nhập kết quả từng KPI; hệ thống tự gợi ý mức theo rubric.
2. Switch to `EMP-037` (L1 at C02). **5. Team Appraisal Review**: list of direct reports with their status; open `EMP-039`,
   show the two-sided view (employee vs L1) and the seeded comment thread on a KPI (with its attachments).
   > Phụ đề: L1 đánh giá trên cùng các KPI, đối chiếu trực tiếp với phần tự đánh giá.
   > Phụ đề: Hai bên có thể trao đổi ngay trong luồng bình luận của từng KPI.
3. **Chạy** `S-MYCLOSE2026` (01/08/2026). Account `EMP-004`. **3. Employee Goal Setting**: `EMP-031` and `EMP-032` (C01) are now
   submitted — the system submitted their goals on 31/07. Then **1. Dashboard → D1 Tiến độ chu kỳ** (cycle 2026): block
   **Ngoại lệ đánh giá** shows the count "Mid-Year chưa hoàn tất", and the per-employee table shows `EMP-038` (C02) with
   "Mid-Year chưa hoàn tất" = Có.
   > Phụ đề: Khi Mid-Year đóng, hệ thống gắn cờ các hồ sơ chưa hoàn tất mà không chặn chu kỳ.

## 6. Year-End (`S-YE2026`, `S-YE2026L1`, `S-YELATE2026`)
> Thẻ tiêu đề: 5 · Đánh giá Year-End
1. **Chạy** `S-YE2026` (15/10/2026). Switch to `EMP-022` (still open for self-rating). **6. My Appraisal Rating & Review**, tab Year-End: achievement,
   level, comment, attach one evidence file to a KPI, fill the five **Tổng kết** boxes; show the progress bar of a KPI
   (round target marker; hover shows the target).
   > Phụ đề: Đến Year-End, nhân viên tự đánh giá từng KPI, đính kèm minh chứng và viết tổng kết.
2. **Chạy** `S-YE2026L1` (05/11/2026). Switch to `EMP-020`. **5. Team Appraisal Review** → `EMP-021`: rate a KPI with a
   level different from the suggestion — the comment becomes required.
   > Phụ đề: Nếu L1 chọn mức khác với mức gợi ý, hệ thống bắt buộc nhập lý do.
3. **Chạy** `S-YELATE2026` (16/12/2026). Account `EMP-027`, then `EMP-004`: show a goal sheet in "Year-End Manager Missing"
   (status code `YE Manager-Missing`; `EMP-059`, campus C04) with the chip "Thiếu L1 rating" on its **Year-End** tab.
   > Phụ đề: L1 bỏ lỡ hạn tối đa sẽ bị gắn cờ thiếu đánh giá.
   > Phụ đề: Nhân viên đó không vào chuẩn hóa; hệ thống không tự gán điểm thay.

## 7. Normalization and publication (`S-NORM2026`, then `S-PUB2026`)
> Thẻ tiêu đề: 6 · Chuẩn hóa và công bố
1. **Chạy** `S-NORM2026` (17/12/2026). Account `EMP-004`. **4. Normalization**, campus C01: bell curve with three lines
   (Ideal / Actual / Final), the level cards, the suggested level, the member table; open the warning bar.
   > Phụ đề: Corporate HR so sánh từng campus với bell curve chuẩn; campus C01 đang đánh giá khá cao.
   > Phụ đề: HR áp mức −15% cho toàn campus; lý do và kết quả được lưu ở tab lịch sử.
2. Open tab **Cài đặt chuẩn hóa** (guideline per level ± allowed deviation, minimum staff) and tab **Lịch sử chuẩn hóa**.
   > Phụ đề: Guideline chỉ là mức tham chiếu kèm biên độ lệch cho phép, không phải chỉ tiêu cứng.
3. **Chạy** `S-PUB2026` (21/12/2026). Still `EMP-004`: every campus Published. Switch to `EMP-022`: **6. My Appraisal
   Rating & Review** → final rating shown; the employee does not see the normalization percentage.
   > Phụ đề: Sau công bố, nhân viên thấy mức cuối cùng; chi tiết chuẩn hóa chỉ hiện với HR và L1.

## 8. Dashboard (stay on `S-PUB2026`)
> Thẻ tiêu đề: 7 · Dashboard và báo cáo
1. `EMP-004`, **1. Dashboard → Overview**, cycle 2026: progress by step, to-do list, groups with late staff, distribution.
   > Phụ đề: Dashboard cập nhật theo thời gian thực: nhân viên trễ hạn, tiến độ từng campus và phân bố mức.
2. Open reports in this order, one shot each: **D1** Tiến độ chu kỳ · **D5** Chênh lệch Self và L1 · **D6** Xu hướng đánh giá của L1 ·
   **D7** Phân bố rating (choose "So sánh 2025") · **D10** Tác động chuẩn hóa. Press **Xuất Excel** once on D7.
   > Phụ đề: D5 và D6 chỉ ra nơi nhân viên và L1 chênh lệch đánh giá nhiều nhất.
   > Phụ đề: Báo cáo cũng phát hiện L1 nào đánh giá cao hơn mặt bằng campus.
   > Phụ đề: D7 so sánh phân bố với guideline và năm trước.
   > Phụ đề: D10 thống kê những nhân viên tăng hoặc giảm mức sau chuẩn hóa.
   > Phụ đề: Mọi báo cáo đều lọc được và xuất Excel đúng theo bộ lọc đang xem.
3. Switch to `EMP-027` and `EMP-020`: their Overview shows only their own scope.
   > Phụ đề: Campus HR và L1 dùng cùng Dashboard, nhưng chỉ thấy các nhân viên trong phạm vi phụ trách.

## 9. Closing
> Thẻ tiêu đề: Tổng kết
> Phụ đề: Từ giao mục tiêu đến công bố, mọi bước đều tuân thủ quy tắc nghiệp vụ rõ ràng.
> Phụ đề: Toàn bộ quy tắc đều đã được kiểm chứng bằng kiểm thử tự động.

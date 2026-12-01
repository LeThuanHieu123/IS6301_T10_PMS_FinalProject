# PROGRESS (cập nhật cuối mỗi task)

| Mục | Giá trị |
|---|---|
| Phase / increment hiện tại | **INC-1 qua G4.1** (10/11/2026). BA lead đã xem demo INC-1 ngày 16/11/2026: 3 góp ý (CR-001, CR-002, CR-003). Audit Fable ngày 16/11 (decision 0009). Plan 0.5 đã viết (16/11). F1 - F3 bro đã chốt (decision 0009 mục G). Ngày 17/11: mở session, kiểm lại môi trường và test (90 test xanh). H1, H2 và mục J bro đã trả lời ngày 17/11 (decision 0009 mục I, K). **Tài liệu v9.5 đã build ngày 17/11/2026 (CR-004), spec đã sửa, 91 test backend xanh. Reviewer CR004_1: PASS sau khi sửa (2 Major ở spec phải sửa trước khi stamp 84 ref).** Ngày 18/11 (Opus 5.5 nhận việc): bro chốt J3, J5, Q1, luật gia hạn (0009 mục L), M1 - M3, mỗi campus 2 - 3 Campus HR (CR-006), tên bản v10 (0009 mục N). **Tài liệu v10 đã build ngày 18/11/2026 (CR-004 phần còn lại + CR-006), spec đã sửa (gồm 2 Major của CR004_1), 92 test backend xanh; reviewer CR004_2 PASS sau khi sửa, finding Major đã sửa, đã stamp 125 ref, snapshot `after-CR-006`. CR-004, CR-006 đóng.** Kế tiếp: CR-004 (tài liệu v9.5) → CR-002, CR-003, CR-005 trên INC-1 → INC-2. **Ngày 18/11 (tối): INC-2 code xong (menu 8.1, 8.2, 8.4), reviewer G4.2 PASS có điều kiện, đã sửa cả 10 finding; recheck `docs/reviews/G4_2_recheck.md` PASS (không còn Blocker / Major); Q1 bro đã chốt (DR-41, decision 0010); CR-009 (mã tự sinh, Corporate HR tạo chu kỳ) xong, docx / xlsx bản 13. Ngày 19/11: CR-010 (Campus HR quản lý tài khoản campus mình ở 8.3, trừ Corporate HR và nhân sự cấp cao: DR-46; form tạo / sửa thống nhất, chuẩn giao diện mục 9) xong, docx / xlsx bản 14, 149 test backend, 16 E2E; chờ bro xem demo.** **19/11 (sáng): bro bảo làm tiếp INC-3 (đóng G4.2); INC-3 code xong (menu 2.1, 2.2), 189 test backend, 24 E2E, RTM INC-3 53 / 53, snapshot `after-INC-3`; chờ reviewer G4.3 (thẻ session `inc3-review`). Reviewer G4.3: PASS có điều kiện (1 Major, 3 Minor, 3 Nit); đã sửa F1, F2, F4, F5, F6, stamp `physical_overrides.yaml`, snapshot `after-G4.3-fixes`, 190 test backend, 24 E2E; recheck PASS (`G4_3_recheck.md`), snapshot `G4.3-review-closed`; bro chốt Q1 thành **CR-011** (rubric chung của template, docx / xlsx bản 15, 195 test backend); chờ bro chốt Q2, duyệt stamp drift bản 15 và xem demo.** **19/11 (tối): CR-012 (bản 16) xong; bro chê giao diện INC-3 → CR-013 (decision 0013): khuôn danh sách theo UI mẫu, nút ⋮, status badge, mọi form là drawer, từ ngữ thao tác, KPI Inactive kích hoạt lại (BR-42.5, bản 17), cửa sổ demo hiện log. 197 test backend, E2E xanh, RTM INC-3 62 / 62; chờ bro cho stamp 21 mục drift (bản 16 + 17) và xem lại.** **19/11 (khuya): bro chê ý #8 → CR-014 (decision 0014): hủy bản 17 (docx / xlsx về bản 16, bỏ BR-42.5), KRA - KPI bật / tắt như thường, target luôn có giá trị (dữ liệu mẫu ACA-06 = 80, COM-04 = 4), form template theo UI mẫu + Mô tả, nhãn khác giá trị; 4 mục bỏ khỏi bảng chỉ nhắc lại chỗ ở. 201 test backend, E2E xanh; chờ bro xem lại và cho stamp drift.** **20/11: CR-015 (decision 0015): xlsx bản 16.1 (target ACA-06 = 80, COM-04 = 4), nút Tạo KPI ở 2.1, người / thời gian tạo và cập nhật (bảng, bộ lọc, form, chi tiết), Mô tả / Ghi chú có định dạng (Tiptap), nút ← và trang KRA, tab KRA & KPI có thẻ số và popup Thêm KRA & KPI. Chờ bro xem lại và cho stamp drift.** **20/11: CR-016 (decision 0016): cột "Thao tác" thay cột "Bật", thứ tự cột cuối Tạo → Cập nhật → Status → Thao tác, giá trị ngắn không xuống dòng, bảng nhiều cột cuộn ngang trong khung (khóa `#`, cột tên, cột Thao tác). Reviewer session mới: PASS có điều kiện (1 Major F1, đã sửa, recheck đóng); đã stamp 19 ref drift, DRIFT OK.** **20 - 24/11: INC-4 xong (G4.4, CR-018, CR-019). 24/11: bro cho đóng G4.4 và mở INC-5 (decision 0020); INC-5 code xong (menu 3), 268 test backend, 44 E2E, RTM INC-5 52 / 52; chờ reviewer G4.5 (session mới) và bro cho stamp 14 mục drift.** **28/11: CR-020 tới CR-024 xong (docs bản 21), stamp 90 ref drift, `check_all --gate INC-5` OK: INC-5 đóng (G4.5); chờ bro cho mở INC-6.** **28/11 (tối): bro cho mở INC-6 (decision 0026); INC-6 code xong (menu 5, 6 tab Mid-Year, tab Mid-Year của menu 3), RTM INC-6 45 / 45; reviewer G4.6 PASS sau recheck; chờ bro cho stamp drift `physical_overrides.yaml` và xem demo.** |
| Gate gần nhất đã qua | **G4.5 (28/11/2026)**: INC-5 đóng theo lệnh bro (decision 0025 A2); `check_all --gate INC-5` OK, drift OK (351 ref), snapshot `G4.5`. Trước đó **G4.1 (10/11/2026)**: reviewer G4_1_recheck PASS; drift đã stamp (12 ref lúc 14:58, thêm 19 ref v9.4b lúc 18:30, `spec/stamp_log.md`), snapshot `G4.1`. Chưa có E2E Playwright cho INC-1 (plan mục 8, điểm 5): bro chốt giữ luật gốc (0009 C5), viết bù cùng CR-002 |
| Nguồn nghiệp vụ đang bám | docx, xlsx **bản 23** (30/11/2026, CR-026, decision 0028: comment trả lời tới 3 tầng và kèm file, "L1 chưa đánh giá" ở Mid-Year); trước đó **bản 22** (29/11/2026, CR-025, decision 0027: tab Tổng kết, trả lời và cảm xúc của comment, "đánh giá" thay "chấm"); trước đó **bản 21** (28/11/2026, CR-024, decision 0025: menu 8.4 mọi role xem, chỉ Corporate HR sửa); trước đó bản 20 (28/11/2026, CR-023, decision 0024: 40 chức danh, cấp lãnh đạo PMS eligible = N); bản 19 (27/11/2026, CR-020 / CR-021, decision 0022: một nút Apply ở 2.2 giao luôn mục tiêu, template ở campus theo chu kỳ, 21 loại thông báo); trước đó bản 18 (23/11/2026, CR-018: Cơ sở áp dụng, tab Yêu cầu sửa đổi, Withdrawn của yêu cầu, mã REQ mẫu theo DR-44); trước đó docx bản 16, xlsx bản 16.1 (20/11/2026: chỉ điền target mẫu ACA-06, COM-04, CR-015 mục 1; bản 17 đã hủy bởi CR-014; trước đó v9.4b, v9.5, v10, v11, 12, 13, 14, 15) (`spec/SOURCE.lock`; thư mục `2. Đồ án cuối kỳ/Buiness Docs/`, xlsx ở `Buiness Docs/Master Data_đồ án/`); decision 0007, 0008 |
| Thư mục dự án | `C:\Users\Admin\Downloads\Advanced BA course\2. Đồ án cuối kỳ\Prorotype Demo_PMS` (chuyển từ `pms-prototype` ngày 10/11) |
| Snapshot gần nhất | Ở `D:\DevTools\snapshots`: `CR-008-closed`, `after-CR-008-review-fixes`, `before-CR-008-review-fixes`, `after-CR-008-r6`, `before-CR-008-r6`, `after-CR-008-r5`, `before-CR-008-r5`, `after-CR-008-r3`, `before-CR-008-r3`, `after-CR-008-r2`, `before-CR-008` (18/11/2026, điểm quay về của CR-008) và `G4.1-CR-closed` (18/11/2026, INC-1 đã đóng). 24 bản cũ hơn (từ `G0` ngày 08/11 tới `before-CR-008-r2`) bro bảo dời vào `D:\DevTools\snapshots\_archive` ngày 18/11/2026 để bro xóa sau. Không sao lưu ra ngoài máy (decision 0009 A11) |
| Hạn nộp và demo | **Nộp báo cáo đồ án trước 07/12/2026** (BA lead, 29/11/2026). Trước đó: Chủ nhật 22/11/2026 (decision 0009 C1), lịch ở plan 0.5 mục 6.1 |
| Repo nhóm | https://github.com/LeThuanHieu123/IS6301_T10_PMS_FinalProject (public, từ 29/11/2026; gốc repo = `2. Đồ án cuối kỳ`). Lịch sử và mốc từ đây là git commit + tag (tag đầu `G4.6-review-closed`) |
| Vai trò của prototype | Sản phẩm demo chính của nhóm (chưa có app nào khác), không còn là bản dự phòng (decision 0009 A2) |

## Đã làm ngày 10/11/2026
- Chuyển dự án sang thư mục mới, reviewer sang `reviewer/pms-reviewer.md`; venv dựng lại; `.claude/launch.json` (ở thư mục môn học) trỏ đường dẫn mới.
- Dọn code theo luật tổ chức (không đổi hành vi): backend `app/api`, `app/data`, `app/core`; frontend `src/pages`, `src/components`, `src/data`, `src/lib`; README ở mỗi phía; `check_all` kiểm luật 300 dòng.
- docx / xlsx v9.3 (Q-01 - Q-23, EMP-022); spec, brief, test, model cập nhật theo: bỏ `designation.template_code` (migration `b93a0c1d2e4f`); PM-40, PM-41; BR-30.3; DR-19 - DR-36; User Account có `unlock_account`; Normalization Record Confirmed do hệ thống đặt.
- 46 test xanh; `check_drift` chỉ còn các ref **chờ reviewer duyệt** rồi stamp (stamp sau khi reviewer PASS: `python tools/check_drift.py --stamp <tiền tố ref> --reason "<báo cáo>"`; `--stamp-all` chỉ dùng lần đầu).

- Reviewer: G3_2 (PASS có điều kiện, 3 Major) → sửa ở v9.3c → G3_3_final PASS; 3 Nit đã sửa (E03 = SP3 ở v9.3d; note PM-01 / PM-02; lệnh stamp). Q-24 (7.2 và người đã nghỉ, DR-37) áp theo đề xuất của reviewer, BA lead có thể CR.

## INC-1 Organization + Access (build 10/11/2026)
- Menu 7.1 (tổng quan, Show details → org chart, panel, tab Designation + PMS eligible), 7.2 (Employee Directory), 8.3 (tài khoản, role, campus phụ trách, khóa / mở khóa, phạm vi role), Demo tools → HRMS giả lập (3 bộ thay đổi TS-33 + form + nhật ký).
- 78 test xanh (32 test mới `backend/tests/test_inc1_*`); RTM INC-1 20/20; `check_all --gate INC-1` OK; tự kiểm trên trình duyệt với CHR, CAHR C02, L1, Employee, tài khoản không role, kịch bản EMP-037 nghỉ việc → Coordinator mới.
- AC-1 - AC-12: đạt hết theo test + trình duyệt. AC-3 chạy lại bằng test menu P3 (dữ liệu thật) + test DR-32 của INC-1.
- Scenario: `S-TS33-VACANT`, `S-TS33-REPLACED`. Demo: `docs/demo/INC-1/demo_script.md` + 4 ảnh.
- Chạy song song với session khác: `vite --mode alt-api` + launch `pms-backend-alt` (:8001), `pms-frontend-alt` (:5174). Hai bản dùng chung DB `pms_proto`.

### Chỗ tự diễn giải ở INC-1 (BA lead có thể CR)
- (0009 O1, áp từ INC-5) Luật "Campus HR không xem goal sheet của Campus HR" áp cho cả số liệu: Dashboard, báo cáo D1 - D10 của Campus HR không tính goal sheet của Campus HR (kể cả của chính mình); Apply, giao tự động, áp lại cho cả campus vẫn gồm các goal sheet này. Ví dụ C01: thẻ "% đã tự đánh giá Year-End" của Campus HR tính trên 18 người, của Corporate HR trên 21 (TS-37.3).
- (CR004_2 finding 1, áp từ INC-5) Người vào giữa chu kỳ được giao goal sheet vào ngày đủ cả ba điều kiện lần đầu: hồ sơ HRMS Active và eligible, có tài khoản; tới hết 31/07. Ví dụ: HRMS đưa giáo viên A vào 15/06, Corporate HR tạo tài khoản 16/06 → giao 16/06, hạn nhắc 23/06 (`statuses.yaml` event `create_account`).
- Backup "dùng được" = Active và có tài khoản PMS Active (decision 0004). Không dùng được (EMP-002 nghỉ, backup CEO chưa có tài khoản): ô ghi "Vị trí trống · Chưa có backup làm thay được".
- Panel 7.1, org chart, 7.2 của L1 / Employee: Reports To của người có L1 đã nghỉ ghi ô vị trí trống. 7.2 của Corporate HR / Campus HR ghi tên kèm "(đã nghỉ)" (đã chốt ở decision 0008, DR-38).
- Org chart thêm chế độ "cả đơn vị" (docx Hình 3, 4 vẽ cả campus) bên cạnh "Show details" từng department (DR-01). Người có L1 ở ngoài chart đứng đầu, kèm dòng "Báo cáo cho: …".
- Coordinator mới = hồ sơ dựng cho demo EMP-073 Mai Đức Khang (C02, Campus Academic, Segment Coordinator, Reports To / backup EMP-036); không có trong xlsx.
- Tạo tài khoản: username = email công việc; chỉ nhân viên Active, chưa có tài khoản. Campus phụ trách chỉ lưu khi có role Corporate HR.
- Role Employee vẫn theo quy tắc tạm (design 04 §3, đọc PMS eligible) tới INC-5, nên tắt cờ PMS eligible đổi role ngay; DR-19 (chỉ ảnh hưởng lần giao sau) kiểm ở INC-5.
- Số người ở tổng quan 7.1 chỉ đếm người Active (giống org chart, BR-30.1).
- (8, G4.1 F4) HRMS chuyển nhân viên Inactive → Active lại: tài khoản vẫn Locked tới khi Corporate HR mở khóa ở 8.3 (Q-12 chỉ nói tự khóa, không nói tự mở). Có test `test_back_to_active_keeps_account_locked_until_hr_unlocks`.
- (9, decision 0008) L1 ở campus có direct report ở campus khác: thấy người đó ở 7.2 và panel; org chart của campus kia vẫn chặn (mở chart là lộ cả campus). Lọc 7.2 theo đơn vị ngoài phạm vi vẫn 403.
- (10, decision 0008 Q2) Chặn ở 8.3 trả 409 mã `DEC-0008`. Vế (b) "Corporate HR cuối cùng" qua HTTP chỉ xảy ra khi người đó tự bỏ role của mình (người gọi luôn là một Corporate HR Active), nên test thêm hàm chặn trực tiếp. Khi tạo tài khoản mới, ô Campus HR vẫn hiện; backend chặn nếu nhân viên không thuộc campus.

### Sửa theo review G4.1 (10/11/2026, decision 0008)
- Q1: phạm vi `campus` = đơn vị theo cây Org Unit (`core/scope.org_subtree`): người ở HQ xem HQ + mọi campus; L1 thêm direct report (kể cả team làm thay); L1 / Employee chỉ người Active.
- Q2 (AC-13): không tự khóa, không tự bỏ CHR, không bỏ CHR của Corporate HR cuối cùng còn Active, Campus HR chỉ cho người thuộc campus; nút theo `allowed_actions` (`lock`, `remove_chr`, `assign_cahr`).
- Q3 (DR-38): 7.2 của CHR / CAHR ghi "EMP-037 Hoàng Gia Huy (đã nghỉ) · Backup đang làm thay: …".
- F3: câu PMS eligible đổi thành "Goal sheet đã giao giữ nguyên (áp dụng từ INC-5)". F4, F5: thêm test. F6 (Nit) để nguyên.
- 90 test xanh; `check_all --gate INC-1`: mọi bước OK trừ drift (12 ref chờ reviewer). Sau đó reviewer G4_1_recheck PASS và 12 ref đã stamp lúc 14:58 ngày 10/11.

## Ngày 16/11/2026: audit và góp ý sau demo INC-1
- Audit (Fable 5.2) tài liệu nghiệp vụ, master data, plan và các file md: 20 finding F-01 - F-20. **Chưa audit code, kiến trúc, test.** Con số "90 test xanh" chưa được chạy lại sau ngày 10/11.
- Bro đã chốt 12 điểm (decision 0009 mục A), trong đó: 6 chức danh HQ đổi PMS eligible = N; điểm 5B phần self vẫn tính vào điểm trung bình pool; không khiếu nại; không rating cho người vào / nghỉ giữa chu kỳ; làm đủ 9 increment theo đúng quy trình.
- Bro xem demo INC-1, có 3 góp ý: CR-001 (dữ liệu mẫu), CR-002 (giao diện org chart), CR-003 (D1 - D10 không là menu con). Phần sửa tài liệu gom vào CR-004 (v9.5, một lần build).
- Lượt 2 (tối 16/11): bro chốt thêm 8 điểm (decision 0009 mục C): hạn 22/11; hai ô achievement trên mỗi KPI (nhân viên nhập ở menu 6, L1 nhập ở menu 5); bộ dữ liệu cả năm và chức năng sinh dữ liệu trong Demo tools; giữ luật E2E gốc; làm lại org chart theo ảnh mẫu (CR-002); bộ 3 màu chủ đạo (CR-005). Ảnh mẫu giữ ở `_build_scripts/ref_ui/` (ngoài thư mục dự án).
- Lượt 3 (đêm 16/11): bro chốt thêm (decision 0009 mục E): cảnh báo ±5% ở cả Calibration Board và Overview, không thêm luật; KPI Automation thì nhân viên cũng sửa được ô achievement của mình; thêm tính năng nhân viên tải tài liệu lên KPI; "1 năm dữ liệu" là chu kỳ 2025 đã xong, 2026 là năm demo; org chart thêm kiểu xếp dọc; giữ 3 luật tự động khi quá hạn; CR-001, CR-003, CR-005 được duyệt. Đã kiểm theo yêu cầu của bro: số ngày gia hạn tự đánh giá tối đa do Corporate HR đặt ở Appraisal Policy (menu 8.1), Campus HR bấm gia hạn từng người; tài liệu v9.4b đã ghi đúng, không phải sửa.
- Đã đọc toàn bộ docx v9.4b (phần chữ và 44 bảng) trước khi vá v9.5 (0009 E11).
- Hôm nay chỉ thêm / sửa tài liệu quản lý: decision 0009, `docs/change_requests/CR-001` - `CR-005`, plan 0.5, `CLAUDE.md` (hạn nộp, bản plan), file này, CHANGELOG. Chưa sửa docx, xlsx, spec, brief, code.

## Ngày 17/11/2026: mở session (HANDOVER Bước 0, Bước 1)
- Fable 5.2 làm tiếp (không chuyển sang model khác); điểm bắt đầu là `docs/HANDOVER_Opus_5.5.md`.
- Bước 0, chạy lại sau 7 ngày nghỉ: `doctor` OK (sau khi bật DB); `check_drift` OK (322 ref, 0 chờ duyệt); **90 test backend xanh** (đếm lại, 8.8 giây); `check_all` OK (lint, type check frontend, briefs, api client, ERD, RTM INC-1 21/21, P3 16/16). Chưa có bài Playwright nào (đúng như đã ghi).
- Bước 1, dọn sổ: ghi trả lời F1 - F3 của bro vào decision 0009 mục G; cập nhật CR-004 (dòng 5, 9, 11, 12), CR-001; ghi 2 điểm mở đã hỏi bro vào decision 0009 mục H.
- Bước 2, phần chuẩn bị (không phụ thuộc H1, H2): snapshot `before-CR-004`; sao lưu nguồn build và bản v9.4b vào `_build_scripts/v94bbak/` (có `out/`); soạn `_build_scripts/patch_v95_xlsx.py` và `patch_v95_docx.py` cho đủ 12 dòng của CR-004. Chạy thử hai file vá trên bản sao ở thư mục tạm: mọi phép thay khớp đúng 1 lần; build thử ra xlsx 27 sheet, 46 business rule, 34 test scenario, vẫn 43 người được đánh giá; docx mục 8 có 57 dòng.
- Bro trả lời H1, H2 (decision 0009 mục I): H1 chốt như đề xuất; H2 không theo đề xuất: người vào giữa chu kỳ tới hết ngày đóng Mid-Year (31/07) vẫn được giao mục tiêu và đánh giá Year-End, vào sau 31/07 thì không có rating; người nghỉ việc trước khi publish không có final rating.
- Đã sửa các dòng `H2` trong hai file vá theo rule của bro và đề xuất ở decision 0009 mục J (BR-13 viết lại, BR-45 câu cuối, TS-35 mới; docx mục 1.2, 1.5, 3, mục 8 dòng 11 và 57; mục 5.2 E giữ nguyên). Chạy thử lại trên bản sao: 46 business rule, **35** test scenario, docx mục 8 có 57 dòng. Bro chốt khác mục J thì sửa đúng các dòng `H2` rồi mới chạy.
- Bro trả lời mục J (decision 0009 mục K): chốt J1, J2, J4, J6, J7, J8; J3, J5 chưa chốt; bảo build v9.5 trước. Hai file vá đã gỡ câu của J3, J5.
- **Build v9.5 (CR-004):** chạy `patch_v95_xlsx.py`, `patch_v95_docx.py` trên nguồn thật; build một lần; Excel tính lại (985 công thức, 0 lỗi); chép vào `Buiness Docs`. xlsx: 27 sheet, 46 business rule, 35 test scenario, 43 người được đánh giá; docx: mục 8 có 57 dòng. Bản v9.4b còn ở `_build_scripts/v94bbak/out/`.
- **Spec:** trích lại (`SOURCE.lock` mới); `check_drift` báo đúng 63 ref đổi theo CR-004. Đã sửa `business_rules.yaml` (BR-13, 14, 17, 18, 26, 27, 34, 36, 44, 45; thêm BR-46), `test_scenarios.yaml` (TS-08, 10, 12, 13, 18, 20, 22, 32; thêm TS-34, TS-35), `docx_rules.yaml` (mục 8 dòng 53 - 57, DR-18, 20, 34, 35; thêm DR-39), `permissions.yaml` (PM-16, 18, 23, 28, 29, 31, 35; thêm PM-42, 43, 44), `statuses.yaml`, `menu_access.yaml` (bỏ MN-1.2), `physical_overrides.yaml`; sinh lại data_dictionary, field_map, menu, glossary, 9 brief.
- **Truy vết (0009 A10):** `tools/speclib.py` thêm Overview của 4 actor (OV-CHR, OV-CAHR, OV-L1, OV-EMP) và 10 trang D1 - D10 vào RTM (owner INC-9), và tách vế BR có `also` cho increment khác. RTM: INC-1 22 / 22, INC-9 0 / 26.
- **Test INC-1:** bỏ MN-1.2 khỏi 3 file test menu; số ô quyền 100 → 109; thêm `test_hq_only_designations_are_not_pms_eligible` (DR-39). **91 test backend xanh.** `check_all`: chỉ còn `drift` FAIL (84 ref chờ reviewer soát rồi stamp).
- Chưa làm: reviewer, stamp, snapshot `after-CR-004`; phần giao diện của CR-003 (trang 1.2 ở frontend) làm ở Bước 3.
- **Chưa chạy file vá trên nguồn build thật, chưa build bản v9.5 chính thức.** docx, xlsx trong `Buiness Docs`, spec, brief, code chưa đổi.

## Ngày 18/11/2026: Opus 5.5 nhận việc; tài liệu v10
- Đọc HANDOVER, PROGRESS, 2 file PDF bro xuất từ session Fable (`docs/Unfinished Handover_Opus.pdf`, `docs/reviewer for CR004.pdf`), báo cáo `docs/reviews/CR004_1_report.md` (PASS sau khi sửa: 2 Major ở spec, 6 Minor / Nit).
- Bro chốt (decision 0009 mục L, N): J3 (hết 31/07 hệ thống nộp mục tiêu thay), J5 (target cả năm, không chia cho người vào giữa năm), Q1 (goal sheet của mọi Campus HR do Corporate HR xử lý), số ngày gia hạn lấy từ Appraisal Policy; M1 - M3 (KPI "Cộng dồn trong năm", Mid-Year so với mốc 50% target); mỗi campus 2 - 3 Campus HR (CR-006); bản tiếp theo tên v10.
- Snapshot `before-CR-006`; sao lưu nguồn build và bản v9.5 ở `_build_scripts/v95bak/` (có `out/`).
- **Build v10:** `patch_v10_xlsx.py`, `patch_v10_docx.py`, `patch_v10_org.py` (chạy thử trên bản sao trước), vẽ lại Hình 1, 3, 4, 5 (drawio → PNG) và Hình 16 (`bellcurve.py`, mới); Excel tính lại 1.015 công thức, 0 lỗi; chép vào `Buiness Docs`. xlsx: 27 sheet, 46 BR, 36 TS, 78 hồ sơ, 62 tài khoản, 49 người được đánh giá; docx mục 8 có 60 dòng. Mức gợi ý 5 pool và số của Cao Minh Quân không đổi. Bảng "trước / sau": `docs/change_requests/v10_truoc_sau.md`.
- **Spec:** trích lại; sửa `business_rules.yaml` (BR-13.6, 14.1, 17.5, 17.6, 26.1, 27.2, 30.2, 34.1, 42.1, 42.2, 43.6), `test_scenarios.yaml` (TS-13, 18, 27, 31; thêm TS-36), `permissions.yaml` (PM-16, 18, 23, 28), `statuses.yaml` (giao goal sheet khi HRMS đưa người mới vào; nộp thay lúc đóng Mid-Year), `physical_overrides.yaml` (progress và mức gợi ý tính khi hiển thị; cờ đã sửa tay cho từng ô; `goal_submitted_by`), `docx_rules.yaml` (dòng 58 - 60, DR-40 mới); `spec_check` hiểu `computed_fields`; sinh lại data_dictionary, field_map, milestones, menu, glossary, brief, RTM.
- **Test:** seed và 9 file test đổi số đếm theo CR-006; thêm test DR-40. **92 test backend xanh**; RTM INC-1 23 / 23; `check_all` chỉ còn `drift` đỏ (chờ reviewer).
- Reviewer recheck `docs/reviews/CR004_2_recheck.md`: PASS sau khi sửa. Finding 1 (Major): người vào giữa chu kỳ có hồ sơ HRMS trước, tài khoản tạo sau, nên điều kiện "có tài khoản" lúc HRMS đưa vào luôn sai. Đã sửa ở spec: thêm transition `create_account` (giao vào ngày đủ cả ba điều kiện lần đầu, tới hết 31/07), TS-35.1 ghi thứ tự và biến thể, note BR-13.2; thêm Nit 6 (TS-18.1), Nit 7 (DR-40: 2 - 3 là dữ liệu mẫu, 8.3 không giới hạn). 92 test xanh; stamp 125 ref (`spec/stamp_log.md`); `check_all` OK; snapshot `after-CR-006`.
- (Đã làm ở v11, CR-007) Lần build tài liệu sau (gom một lần, không build lắt nhắt): CR004_2 finding 2 (docx 3.2 "9 - 10 người" → "10 - 11 người"), finding 6 (chữ: bảng thuật ngữ "tối đa 5 ngày", ghi chú đầu sheet Role_Permission "goal sheet của chính mình", Status_Catalog Assigned → MY Completed chưa nhắc nộp thay, dòng phiên bản docx thiếu dòng 27, 53) và trả lời Q1, Q2 của bro nếu làm đổi tài liệu.
- Finding 3 (design 02 dòng 110, design 04 dòng 129 còn ghi một cờ `achievement_edited` của L1): đã sửa ngày 18/11 cùng v11 (CR-007).
- Chưa làm: CR-002, CR-003 (frontend), CR-005 trên INC-1.

## Ngày 18/11/2026 (tiếp): tài liệu v11 (CR-007)
- Bro chốt Q1, Q2 của reviewer CR004_2 và dặn ghi vào docx ngay (decision 0009 mục O): Campus HR không xem, không làm gì trên goal sheet của Campus HR khác (kể cả cùng campus); thuộc tính "Cộng dồn trong năm" chỉ cho KPI Percentage.
- Snapshot `before-v11`; sao lưu nguồn build v10 ở `_build_scripts/v10bak/`.
- **Build v11:** `patch_v11_xlsx.py`, `patch_v11_docx.py`, `patch_v11_org.py`; vẽ lại Hình 5; Excel tính lại 1.015 công thức, 0 lỗi; chép vào `Buiness Docs`. xlsx: 46 BR, 37 TS (thêm TS-37). docx: 15 đoạn đổi (dòng phiên bản, thuật ngữ, mục 3, 3.2 "10 - 11 người", 4.3, 5.1.1, Bảng 3, 6.3, mục 8 dòng 19, 44, 59, 60), đã soát từng đoạn.
- **Spec:** `permissions.yaml` (ghi chú phạm vi CAHR; PM-17, 19, 20, 21, 22, 27, 31, 35, 37, 44 thêm "trừ goal sheet của Campus HR"), `business_rules.yaml` (BR-36.9, BR-42.3), `test_scenarios.yaml` (TS-29.2, TS-37.1 - 37.3), `docx_rules.yaml` (dòng 19, 44, 59; DR-29, DR-40); sinh lại data_dictionary, menu, glossary, briefs, RTM. Sửa luôn CR004_2 finding 3 ở design 02, 04.
- 92 test xanh; stamp 37 ref; `check_all` OK; snapshot `after-v11`. Code chưa phải sửa (INC-3, INC-5 trở đi chưa build).

## Ngày 18/11/2026 (tiếp): sửa INC-1 theo CR-002, CR-003, CR-005; E2E INC-1
- CR-003: bỏ dòng MN-1.2 thừa ở frontend (menu lấy từ spec nên mục 1.2 đã không hiện từ v9.5).
- CR-005: bộ 3 màu ở một chỗ (`index.css`); đã gửi bro 3 ảnh, **chờ bro duyệt màu**.
- CR-002: làm lại 7.1 (2 chế độ xem, xếp ngang / dọc, Filter, tìm, breadcrumb, zoom); brief INC-01 sửa trước; tự kiểm với Corporate HR, Campus HR, L1, Employee và kịch bản TS-33.
- E2E: thư mục `e2e/` (Playwright + Edge, backend :8011 + Vite :5181 trên pms_test), 3 bài cho TS-16.1, TS-33.1, DR-01, DR-38, CR-002, CR-003; `check_all` chạy E2E.
- BUG: `scripts/reset-demo.ps1` gọi đường dẫn module cũ; đã sửa và nạp lại DB demo (78 hồ sơ, 62 tài khoản; trước đó DB demo còn dữ liệu cũ).
- Snapshot `before-CR-002-005`, `after-CR-002-005`.
- Reviewer (session riêng `inc1-cr-review`) `docs/reviews/G4_1_cr002_report.md`: **PASS sau khi sửa**, 1 Major (số direct report trên thẻ đếm thiếu ở chart theo department), 5 Minor, 4 Nit. Đã sửa cả 10: brief INC-01 sửa trước (API thêm 1 trường chỉ đọc `direct_report_count`; AC-1, AC-2, AC-8 theo số v10); 93 test backend, 4 E2E, `check_all` xanh; snapshot `before-G4.1-CR-fixes` (chụp sau khi sửa brief), `after-G4.1-CR-fixes`. Recheck `docs/reviews/G4_1_cr002_recheck.md` (cùng session reviewer): **PASS**, không còn Blocker / Major; đã thêm test cho ghi chú mục 3; snapshot `G4.1-CR-closed`.
- Chờ bro: duyệt màu CR-005 (kèm reviewer Q1: badge trạng thái trung tính đang be xám ấm theo theme; đề xuất cố định xám trong `src/lib/status.ts`); xem lại INC-1.

## Ngày 18/11/2026 (tiếp): CR-008 chuẩn UI/UX toàn hệ thống
- Bro yêu cầu làm lại UI/UX cho cả hệ thống, làm chuẩn cho các INC sau, tham khảo ui-ux-pro-max, GSAP, Taste skill. Tui đọc 4 skill (thêm frontend-design của Anthropic), không cài vào máy.
- Viết `docs/change_requests/CR-008.md` và chuẩn `docs/design/06_UI_Standard.md` trước, rồi áp vào frontend; gộp Q1 của CR-005 (badge xám cố định). Không thêm GSAP (lý do ở CR-008).
- 93 test backend, 4 E2E, `check_all` xanh; bài kiểm tương phản tự động 0 lỗi; snapshot `before-CR-008`, `after-CR-008`; ảnh trước / sau ở `docs/demo/CR-008/`.
- Bro góp ý lượt 2 (18/11): menu cha / con tô sáng cả hai, màu tertiary thử `#015AA9`. Đã áp, 93 test backend, 4 E2E, `check_all` xanh, snapshot `before-CR-008-r2`, `after-CR-008-r2`, ảnh `sau2_*`.
- Bro góp ý lượt 3 (18/11): UI vẫn xấu, có thể do bộ 3 màu, nhờ gợi ý bộ khác. Tui đề xuất và áp thử bộ "Mây – Navy – Cobalt" (`#F4F7FB` – `#102A43` – `#015AA9`, menu trái nền trắng); lý do và số đo ở CR-008 mục "Góp ý lượt 3". Snapshot `before-CR-008-r3`, `after-CR-008-r3`, ảnh `sau3_*`.
- Bro góp ý lượt 4 (18/11): bộ lượt 3 nhạt; bộ lọc không cùng kiểu; 7.2 thừa một status; tổng thể trông "slop", nên dựng lại design system. Tui đo lại trên server và ghi đánh giá ở CR-008 mục "Góp ý lượt 4" (chưa sửa code; demo vẫn chạy bộ lượt 3). Ảnh minh họa `de_xuat4_1_bang_mau.png`, `de_xuat4_2_man_hinh_mau.png`.
- Bro chốt lượt 5 (18/11, decision 0009 P1 - P5): bộ màu Rose `#BE185D` – Emerald `#047857` – Indigo `#3730A3` (bro đưa 2 bộ, tui chọn bộ 1); bộ lọc một kiểu; 7.2 một trạng thái; design system; cài GSAP skill và Taste skill. Đã làm: theme, font Be Vietnam Pro, `lib/motion.ts` (GSAP), `components/ds`, trang Demo tools → Design system, 7.1 / 7.2 / 8.3 / đăng nhập; chuẩn UI 06 viết lại; 4 GSAP skill ở `.claude/skills/`. Taste skill chưa cài (dành cho website giới thiệu, có hook tự chạy script; lý do ở CR-008 mục Lượt 5). Snapshot `before-CR-008-r5`, `after-CR-008-r5`, ảnh `sau5_*`.
- Bro ưng lượt 5 (18/11), góp ý lượt 6: menu trái tối quá, chữ menu to hơn và giãn hơn, cho thu gọn / mở rộng. Đã làm: menu nền trắng, chữ 15 px, dòng 42 px, nút thu gọn (72 px). Snapshot `before-CR-008-r6`, `after-CR-008-r6`, ảnh `sau6_*`.
- Bro duyệt lượt 6 ("good gòi"). Reviewer CR-008 (session riêng `cr008-review`) `docs/reviews/CR008_1_report.md`: PASS có điều kiện (1 Major ở tài liệu INC-1, 7 Minor, 2 Nit, 3 câu hỏi).
- Bro: "sửa hết" (decision 0009 mục Q). Đã sửa cả 10 (CR-008 mục "Sửa theo reviewer CR008_1"), gồm 1 BUG backend: API 7.2 chỉ gửi trạng thái tài khoản cho Corporate HR.
  - 94 test backend, 6 E2E, `check_all` xanh; snapshot `before-CR-008-review-fixes`, `after-CR-008-review-fixes`; ảnh INC-1 chụp lại.
- Recheck `docs/reviews/CR008_2_recheck.md` (cùng session reviewer): **PASS**, không còn Blocker / Major; Nit mới (câu lặp ở `03_Screens_API.md`) đã sửa. **CR-008 đóng**, snapshot `CR-008-closed`.
- Kế tiếp: INC-2 ở session mới (bro dặn: session này đã quá dài).

## Ngày 18/11/2026 (tối): INC-2 Appraisal Policy, Appraisal Cycle, Notification (session mới)
- Mở session: `doctor` OK, `check_drift` OK (332 ref), 94 test backend xanh. Snapshot `before-INC-2`.
- Brief INC-02 viết chi tiết trước khi code (DoR): màn hình, API, AC-1 - AC-11, mục "Chỗ tự diễn giải".
- **Backend:** bảng `appraisal_policy` (+ `appraisal_policy_campus`, `appraisal_policy_version`), `appraisal_cycle`, `notification_setting` (migration `0d105bbab312`); `services/policy` (kiểm tra khi lưu, trùng campus, khóa theo giai đoạn, version / History), `services/cycle` (tạo / clone / sửa / kích hoạt, mốc, job `cycle_stage` thứ tự 10), `services/notify` (18 loại, cấu hình 8.4, gửi qua cấu hình, ngày nhắc). Lỗi khi lưu trả thêm `fields` để form báo dưới từng ô.
- **Dữ liệu mẫu (lớp L1):** 4 policy kèm History (POL-2026 v2 "Tăng phần self lên 30%"), 5 CYC-2025 Closed, 18 loại thông báo. CYC-2026 không nạp sẵn: Campus HR làm TS-21.1 tại chỗ, hoặc chạy scenario `S-CYC2026` (02/01/2026, 5 campus).
- **Frontend:** 8.1 (danh sách có công tắc, chi tiết 3 tab, tạo / clone), 8.2 (danh sách, chi tiết có đường thời gian các mốc, tạo / clone), 8.4 (18 loại, hộp thoại sửa). Kiểm trên server riêng :8001 / :5174 (cổng 8000 / 5173 đang do server cũ của session khác giữ): dòng đầu bảng 253 px ở 1440 x 900, không cuộn ngang ở 1280 x 800.
- **Test:** 46 test backend INC-2 (tổng 140), 7 E2E INC-2 (tổng 13); RTM INC-2 34 / 34; `check_all --gate INC-2` xanh. Đổi tên `e2e/test_cr008_ui.py` → `e2e/test_inc1_cr008_ui.py` để RTM không báo marker sai chỗ.
- **Reviewer G4.2** (session riêng `inc2-review`): `docs/reviews/G4_2_report.md` PASS có điều kiện, 1 Major (chu kỳ đã qua Mid-Year / Closed vẫn bị coi là chưa giao mục tiêu, nên sửa được số ngày khóa của POL-2025), 7 Minor, 2 Nit, 1 câu hỏi. Đã sửa cả 10 (CHANGELOG); snapshot `before-G4.2-fixes`, `after-G4.2-fixes`. Recheck F1 trong cùng session reviewer (lượt đầu dừng vì hết giới hạn usage, gửi lại): `docs/reviews/G4_2_recheck.md` **PASS**; Nit của recheck (mã lỗi BR-35.6 / BR-35.7 theo field bị khóa) đã sửa. Snapshot `G4.2-review-closed`.
- Demo: `docs/demo/INC-2/demo_script.md` + 6 ảnh. DB demo đã reset (01/01/2026).
- **Sau G4.2 (18/11, tối):** bro chốt Q1: mỗi campus mỗi năm chỉ chạy một chu kỳ, chu kỳ thứ hai cùng năm giữ Draft, nút Kích hoạt tắt kèm lý do (DR-41, AC-12, 1 test mới). Docx định hướng lên **bản 12**: ô "Điểm mới" ghi bản 9 - 12 (trước chỉ ghi bản 9 nên nhìn như chưa cập nhật), mục 5.1.2, mục 8 dòng 61 - 63 (DR-41, 42, 43), sửa dòng 48 (DR-33); xlsx không đổi. Đã tắt các server cũ (cổng 5173, 8000 của session khác; 5174, 8001 của session này); chỉ còn Postgres 5432.
- **CR-009 (18/11, khuya, sau khi bro nhận docx bản 12):** (1) mọi mã của bản ghi tạo trong PMS do hệ thống sinh, không ai nhập hay sửa; tui đặt quy ước (docx 7.1): POL-<năm>(-02), CYC-<năm>(-02) theo campus, KRA-<số>, KPI <tiền tố của KRA>-<số>, TPL-<số>, REQ-<số>, GS-<năm>-<số nhân viên>; năm của policy và chu kỳ cố định từ lúc tạo (DR-44, BR-35.11). (2) Corporate HR tạo, clone, sửa, kích hoạt chu kỳ cho mọi campus (DR-45, PM-09). (3) Dòng 48, 61, 63 bro chốt. Docx / xlsx lên **bản 13**; 5 test mới, E2E 8 / 8 cho INC-2; ảnh 03 chụp lại, thêm ảnh 07.

### Chỗ tự diễn giải ở INC-2 (đã ghi vào docx v12 ngày 18/11, decision 0010; BA lead vẫn CR được)
- Chu kỳ Draft sửa được mọi field trừ mã; từ Active chỉ sửa tên và ngày mở Mid-Year (chỉ dời về sau hôm nay). Ví dụ: CYC-2026 C01 Active thì không dời hạn tự đánh giá 31/10.
- Khi lưu chu kỳ, các mốc theo đúng thứ tự thời gian.
- "Đã bắt đầu giao mục tiêu" = chu kỳ từ Mid-Year trở đi (Active: INC-5 tra goal sheet).
- `CYCLE_NO_POLICY`, `NORMALIZATION_START` gửi Corporate HR có campus đó trong campus phụ trách; không ai phụ trách thì mọi Corporate HR. Ví dụ C01: EMP-003, 004, 005, 006.
- 8.4 không sửa người nhận; lịch nhắc ít nhất 1 ngày, trong -30 đến +30.
- Lưu policy không đổi gì thì báo "Không có thay đổi", không lên version.

## Ngày 19/11/2026: INC-3 KRA - KPI Library và template bản gốc (session mới)
- Bro bảo làm tiếp INC-3 ("tiếp tục build INC-3 & nhớ keep consistent ... make no mistake"): coi như đóng G4.2, snapshot `G4.2`, `before-INC-3`. Mở session: `doctor` OK, `check_drift` OK (339 ref), 149 test backend xanh.
- Brief INC-03 viết chi tiết trước khi code (DoR): màn hình, API, dữ liệu, AC-1 - AC-8, 15 chỗ tự diễn giải. Spec: `physical_overrides.yaml` thêm 4 mục (kpi.target để trống được, template.revision cho DR-05, has_submitted_goal tính khi đọc, bảng nối template_designation): chờ reviewer rồi stamp.
- **Backend:** 10 bảng (migration `55804dc650bd`); `services/library` (KRA, KPI, khóa BR-42.2, mã KRA-<n> / <tiền tố>-<n>), `services/template` (lưu cấu trúc, trọng số 2 tầng, rubric mặc định / sửa / hàng loạt / reset, quy tắc range, gộp mức tắt, publish / revoke / xóa, version, History, DR-05). Revoke / publish lại chạy luôn bước của bản campus (owner INC-4).
- **Dữ liệu mẫu L2:** 9 KRA, 24 KPI, thang 10 mức, 9 template **ở Draft** (Template_Library publish 05/01/2026, sau ngày bắt đầu demo), 800 dòng rubric (45 dòng KPI Customized đúng Rubric_Custom); seed tự đối chiếu cột kiểm của xlsx. Scenario **`S-TPL2026`** (05/01/2026): sau `S-CYC2026`, EMP-004 publish 8 template v1, mỗi template 5 campus New.
- **Frontend:** 2.1 (tab KPI / KRA, tạo / chi tiết KPI), 2.2 (danh sách, tạo / sửa template, chi tiết 5 tab: Thông tin, KRA & KPI, Rubric, Campus, History). Kiểm trên server :8000 / :5173 (1280 x 800): không cuộn ngang, dòng đầu bảng 2.1 ở 325 px; không lỗi console; server đã tắt, DB demo reset.
- **Test:** 40 test backend INC-3 (tổng 189), 8 E2E INC-3 (đường chính TS-03.1, 04.1, 05.1, 06.1, 19.1, 25.1, 29.1, 29.2); RTM INC-3 53 / 53.
- Demo: `docs/demo/INC-3/demo_script.md`.

### Chỗ tự diễn giải ở INC-3 (BA lead có thể CR; chi tiết và ví dụ ở brief INC-03)
- 9 template mẫu nạp ở Draft, scenario `S-TPL2026` publish ngày 05/01/2026 (cùng cách INC-2 làm với CYC-2026).
- KRA không có vòng đời status (luôn Active); KRA của KPI chọn một lần lúc tạo; không xóa KRA / KPI.
- Target bắt buộc khi lưu và khi Kích hoạt KPI, phải > 0 (COM-04, ACA-06 để trống trong xlsx).
- Campus HR xem 2.1 chỉ KPI Active; 2.2 chỉ template Published / Revoked theo bản đã publish mới nhất, status là của campus mình.
- Enable Rating thuộc phần range; 5B không tắt được; cờ "còn mặc định" so đúng giá trị (VB-02 "Sửa range" có description khác mặc định nên tính cả hai phần đã sửa).
- Rubric chung của template thay cho sửa hàng loạt (CR-011); rubric sai quy tắc range bị chặn ngay khi lưu; KPI đổi target / cách đo thì chỉ rubric còn **cả 10 mức** range mặc định tính lại, rubric đã sửa range giữ nguyên (sửa theo G4.3 F1).
- Template không có chức danh vẫn Publish được (TS-25.1); Revoke bắt buộc lý do; DR-05 áp cho template bản gốc.

### Sửa theo review G4.3 (19/11/2026, `docs/reviews/G4_3_report.md`)
- **F1 (Major):** đổi target OPS-03 4.2 → 4 ở 2.1 từng làm TPL-NAS có 3A "đúng 4.0" nhưng 3B vẫn 4.0 - 4.2 (chồng mức), Publish không chặn. Nay chỉ rubric còn cả 10 mức range mặc định tính lại (TPL-01 mới: 1A 5.46 → 5.2), rubric đã sửa range giữ nguyên; Publish kiểm thêm to = from của mức kế trên.
- **F5:** template bị đổi theo KPI tăng số lần lưu (DR-05). **F6:** "Thêm KPI" lọc theo cờ `addable` backend trả về (BR-01.1). **F4:** TS-04.1 ở test, E2E, demo làm đúng trên ACA-01, ACA-02 là ví dụ phụ.
- **F2:** E2E TS-23.1 (INC-2) chập chờn 1 / 6 lượt ở máy reviewer; không tái hiện được (5 lượt toàn bộ E2E 24 / 24), đã thêm bước chờ rõ ràng. `check_all --gate INC-3` xanh 2 lần liền, rồi stamp `yaml::physical_overrides.yaml`.
- **Recheck PASS** (`docs/reviews/G4_3_recheck.md`): F1, F2 đóng, 0 Blocker / Major; `check_all --gate INC-3` xanh trên DB review. Snapshot `G4.3-review-closed`.
- Q1, F3, F7: xong ở CR-011; Q2: xong ở CR-012 (dưới).

### CR-011 rubric chung của template (19/11/2026, decision 0011 A1, `docs/change_requests/CR-011.md`)
- Bro chốt Q1: template có rubric chung do hệ thống sinh; sửa rubric chung thì mọi KPI còn Default đổi theo, KPI đã sửa riêng giữ nguyên. Dữ liệu mẫu vốn đúng luật này (TPL-AST: 4 KPI theo, ACA-01 giữ); chữ ở docx 6.3, BR-06, TS-05 sai nên prototype sai.
- Tài liệu bản 15: `_build_scripts/patch_v15_docx.py`, `patch_v15_xlsx.py` (sao lưu `v14bak/`); SP1.png vẽ lại; Excel tính lại 1.015 công thức, 0 lỗi; drift báo đúng 31 mục đã đổi; F7 (BR-13 → BR-14) sửa luôn.
- Code: bảng `template_rubric_line`, cột `template.rubric_status` (migration `c0110a1b2c3d`); `services/template/template_rubric.py`; API `PUT /api/templates/{code}/rubric`, `POST …/rubric/reset`; bỏ `POST …/rubrics/bulk`; tab Rubric có mục "Rubric chung".
- Test: 195 backend xanh (6 test mới ở `test_inc3_rubric_chung.py`); E2E TS-05.1 viết lại.
- Drift bản 15: bro cho stamp (decision 0012 A3: "chốt stamp"), đã stamp 31 mục. Reviewer chưa soát CR này.

### CR-012 KPI Number chỉ chiều Higher; 2.1 một danh sách lồng (19/11/2026, decision 0012 A1, A2, `docs/change_requests/CR-012.md`)
- Bro chốt Q2 (G4.3): KPI cách đo Number chỉ có chiều tốt Higher; KPI càng thấp càng tốt dùng Percentage. Phân biệt bằng thuộc tính "Chiều tốt" (Higher / Lower) Corporate HR chọn lúc tạo KPI. BR-42.4 mới; dữ liệu mẫu không đổi.
- Bro góp ý 2.1: KPI phải lồng dưới từng KRA trên một danh sách, không tách tab. docx mục 8 để cách hiện màn hình chốt qua prototype nên không đổi docx / xlsx.
- Tài liệu bản 16: `_build_scripts/patch_v16.py` (sao lưu `v15bak/`); Excel tính lại 1.015 công thức, 0 lỗi; drift báo 16 mục đã đổi, chờ bro cho stamp.
- Code: `kpi_rules.py` chặn Number + Lower (409 BR-42.4, báo dưới ô Chiều tốt); trang 2.1 dùng `LibraryTree` (dòng KRA thu gọn / mở được, KPI thụt vào); bỏ `KpiTable`, `KraTable`.
- Test: test mới TS-29.3 (API), E2E TS-29.3 và danh sách lồng 2.1; RTM INC-3 58 / 58.

### Bản xem web trên claude.ai (19/11/2026, decision 0012 A4)
- Bro dùng Claude web trên Mac, không mở được localhost. Bản xem web: https://claude.ai/artifact/PNrsg5vomAes2resK7Sg2i (riêng tư của bro).
- Cách làm: `tools/web_demo/record.py` ghi các câu trả lời GET của API cho 62 tài khoản demo trên DB demo (chỉ đọc); `frontend/vite.web.config.ts` build app với API giả lập (`frontend/web-demo/`), chuyển trang trong bộ nhớ. Chỉ xem: mọi thao tác lưu báo "Bản xem trên web chỉ để xem".
- Cập nhật sau mỗi lần prototype đổi: reset demo, chạy `record.py`, build `vite.web.config.ts`, publish lại cùng link.

### CR-013 khuôn danh sách theo UI mẫu, drawer, badge, từ ngữ, KPI kích hoạt lại, cửa sổ demo (19/11/2026, decision 0013, `docs/change_requests/CR-013.md`)
- Bro chê 2.1, 2.2 và tính nhất quán (9 ý, lời gốc ở decision 0013 mục A). Áp cho **mọi màn hình đã làm** (7.2, 8.1 - 8.4, 2.1, 2.2), không chỉ INC-3.
- Bộ khung chung mới (chuẩn UI mục 6, 7, 9, 11): `ListPanel` (khung trắng), `StatusTabs` (tab status kèm số đếm), `DataTable` (`#`, cột đặt sẵn độ rộng, phân trang `Pager`), `ChipList`, `RowActions` (chỉ một nút ⋮ mở menu chữ), `StatusBadge` ở mọi nơi (bỏ `StatusDot`), `FormDrawer` (mọi form tạo / sửa / clone; bỏ các trang `/new`, `/edit`).
- 2.1: bảng KRA, mở KRA ra thẻ KPI 2 cột kèm "Tạo KPI". 2.2: tab status, chip chức danh, ⋮; trang chi tiết: Publish / Revoke + ⋮ (Sửa, Xóa).
- Từ ngữ: "Đổi tên", "Sửa role" → "Sửa"; "Ngưng dùng" → "Hủy kích hoạt" (cả lời báo của backend).
- ~~Nghiệp vụ: KPI Inactive kích hoạt lại thành Active (BR-42.5, bản 17)~~: đã hủy bởi CR-014 (bật / tắt là thao tác thường, docx / xlsx về bản 16).
- Cửa sổ `Chạy Demo PMS.bat` hiện log `[BE]` / `[FE]`; trước đây log chỉ ghi ra file nên cửa sổ đứng im.
- Tự diễn giải (bro muốn khác thì báo): hộp hỏi lại trước Xóa / Publish / Revoke / Reset vẫn là hộp nhỏ giữa màn hình (không phải form); mặc định mở KRA đầu tiên như UI mẫu; bỏ bớt cột phụ ở bảng (8.1 "Cập nhật", 8.2 "Mở Mid-Year", "Khóa điều chỉnh", 8.3 "Role gán tay") để vừa laptop 1280 px, các thông tin đó vẫn ở trang chi tiết / drawer.
- Bản xem web cập nhật bản 3 (cùng link), sau khi reset demo.

### CR-014 bỏ bản 17, KRA - KPI bật / tắt, target bắt buộc, form template theo UI mẫu, nhãn khác giá trị (19/11/2026 khuya, decision 0014, `docs/change_requests/CR-014.md`)
- Tui sai ở CR-013 mục 6: coi bật lại KPI là luật mới (BR-42.5) và sửa docx / xlsx lên bản 17. Đã trả docx / xlsx về bản 16 (file bản 16 khớp sha256 trong SOURCE.lock cũ), nguồn build lấy lại từ `v16bak`, bỏ BR-42.5, TS-29.4, DR-49.
- KRA và KPI: Kích hoạt / Hủy kích hoạt là thao tác thường (spec ghi `note`, BR-42.1). KRA có ⋮ Kích hoạt / Hủy kích hoạt; chặn hủy khi có KPI trong template Published; KRA Inactive không thêm vào template, không tạo KPI mới, giữ Publish (tự diễn giải, ghi ở CR-014).
- Target bắt buộc: xlsx mẫu để trống target của ACA-06, COM-04 (trái Data_Dictionary). Dữ liệu demo điền 80 và 4; cột `kpi.target` NOT NULL (migration `d0140a1b2c3d`). Không sửa xlsx; chờ bro nói có muốn sửa 2 ô đó không.
- Form template theo UI mẫu: hàng Mã / Version / Status, Tên \*, chức danh chip có ×, khung xám KRA - KPI (hàng KRA cùng lưới, thùng rác, "+ Thêm KRA" / "+ Thêm KPI"), Mô tả đếm 0 / 1500 (field prototype, `physical_overrides.yaml`).
- Nhãn khác giá trị ở mọi màn hình: nhãn xám đậm 400 (`--muted-foreground` #6B6785), giá trị đen 15 px (`text-value`), ô và nút 40 px, dấu \* đỏ, `CountedTextarea`, khung nhóm ở form policy / chu kỳ.
- 4 mục bỏ khỏi bảng ở CR-013 (Cập nhật, Mở Mid-Year, Khóa điều chỉnh, Role gán tay): bro chỉ hỏi chỗ ở, không đưa lại bảng (CR-014 mục 5).

### CR-015 target mẫu trong xlsx, Tạo KPI, người / thời gian tạo và cập nhật, Mô tả có định dạng, nút ←, tab KRA & KPI (20/11/2026, decision 0015, `docs/change_requests/CR-015.md`)
- xlsx bản 16.1 (`_build_scripts/patch_v161.py`, sao lưu `v161bak/`): KPI_Library ACA-06 Target 80, COM-04 Target 4; so từng ô với bản 16 chỉ đổi 2 ô đó và dòng phiên bản; Excel tính lại 1.015 công thức, 0 lỗi. docx giữ bản 16. Seed bỏ phần tự điền.
- 2.1: nút viền Tạo KPI bên trái Tạo KRA (ô KRA để trống, chỉ KRA Active). Trang KRA mới `/library/kra/<mã>`.
- Người / thời gian tạo, cập nhật (`app/core/stamps.py`, một hook trước khi ghi): KRA, KPI, template, policy, chu kỳ, tài khoản (thông báo chỉ có cập nhật). Job, đồng bộ HRMS, Demo tools không đổi "cập nhật". Dữ liệu nạp: EMP-011, 15/12/2025 08:00. 2 cột Tạo / Cập nhật, 4 bộ lọc, 4 ô khóa trong form, dòng ở tab Thông tin và đầu trang.
- Mô tả / Ghi chú có định dạng (Tiptap 3.32.3; backend `app/core/rich_text.py` chỉ giữ p, br, strong, em, u, ul, ol, li, đếm chữ): KRA (mới, 1.000), chu kỳ (mới, 1.000), tài khoản Ghi chú (mới, 500); KPI (500, bắt buộc), template (1.500), policy (500). Cột mới ghi ở `physical_overrides.yaml` (migration `e0150a1b2c3d`).
- Trang chi tiết (template, KRA, KPI, policy, chu kỳ): nút ←, dòng "mã | Version | Cập nhật lần cuối"; bỏ breadcrumb ở 5 trang này; chu kỳ có thêm tab Thông tin.
- Tab KRA & KPI: 2 thẻ số, bảng KRA như 2.1, thẻ KPI có Xem rubric; popup lớn 2 bước Thêm KRA & KPI (lưu như form Sửa).
- Cho vừa 1280 px: năm policy, campus chu kỳ, số KRA · KPI template, đơn vị tài khoản gộp vào dòng dưới tên.

### CR-016 cột Thao tác, thứ tự cột, không xuống dòng, cuộn ngang khóa cột (20/11/2026, decision 0016, `docs/change_requests/CR-016.md`)
- `DataTable`: cột cuối có tiêu đề "Thao tác" (công tắc nếu có, rồi ⋮); thứ tự `#` → tên → dữ liệu → Tạo → Cập nhật → Status → Thao tác (2.1, 2.2, 7.2, 8.1 - 8.4, tab Campus, History chu kỳ).
- Bỏ `table-fixed`: cột có `width` là độ rộng tối thiểu, giá trị ngắn và tiêu đề một dòng (chip "C01 C02 +2", "40 : 60"); cột tên lấy phần còn lại.
- Cột không vừa khung thì khung bảng cuộn ngang (`lib/useStickyColumns.ts`, lớp `cell-lock` ở `index.css`): khóa `#` + cột tên (2.1, tab KRA & KPI khóa đến Tên KRA), khóa cột Thao tác bên phải; thẻ KPI mở dưới KRA rộng bằng khung.
- Đo ở 1440 px: 2.1, 8.1, 8.2, 8.3, 8.4 vừa khung; 2.2 và 7.2 cuộn. Ở 1280 px: 2.1 vừa khung; còn lại cuộn trong khung, trang không cuộn.

### Sửa theo review CR-015 + CR-016 (20/11/2026, `docs/reviews/G4_3_cr015_cr016_report.md`: PASS có điều kiện, 0 Blocker, 1 Major)
- F1 (Major): test "Demo tools và job không đổi Cập nhật" giờ chạy `S-CYC2026` rồi đẩy ngày tới 01/06/2026 (CYC-2026 C01 sang Mid-Year, `updated` giữ nguyên); bỏ nhánh `/api/demo` ở `current_actor` thì test đỏ (đã thử).
- F2: 2.1 không hiện nút "Tạo KPI" trong KRA Inactive (như trang KRA). F3: ghi diễn giải Mô tả chu kỳ ở brief INC-02, sửa docstring; chờ Q2. F4: thêm E2E (không có "Thêm KRA & KPI" ở template Published; trọng số KRA trống báo dưới ô; thứ tự cột 2.1, 2.2, 8.2, 8.3). F5: ghi chú vì sao policy, thông báo ghi "cập nhật" bằng tay. F6: CR-015 ghi chạy reset-demo sau migration. F8: tab Campus dùng `DataTable` (có `#`); dòng 8.2 của brief INC-02 khớp code.
- F7 (Nit) để lại: thêm ref drift cho mục KRA của `statuses.yaml` làm khi có việc sửa luồng KRA (thêm ref mới cần stamp riêng).

### CR-017 scenario ghi người đóng vai (20/11/2026, decision 0017, `docs/change_requests/CR-017.md`)
- `stamps.acting(db, actor)`: S-CYC2026 (Campus HR từng campus), S-TPL2026 (EMP-004), S-TS33-REPLACED (EMP-007) ghi người đóng vai; reset, job, HRMS, đẩy ngày vẫn là "Hệ thống". Mô tả chu kỳ: giữ như cũ (sửa được trừ Closed).

## Ngày 20/11/2026: INC-4 Template bản campus (menu 2.2 phía Campus HR, tab Chờ duyệt)
- Bro cho đóng G4.3 và mở INC-4: snapshot `G4.3`, `before-INC-4`; doctor OK, drift OK (341 ref), 206 test xanh lúc mở session.
- Brief INC-04 viết chi tiết (DoR): màn hình, API, dữ liệu, AC-1 - AC-10, 12 chỗ tự diễn giải.
- **Backend:** bảng `campus_snapshot` (bản đang dùng), `campus_request` (REQ), cột mới ở `campus_template` (migration `a0400a1b2c3d`); `services/campus/` (items, state, lock, campus_actions, proposal, send, apply, current, review, lock_job, views); API `api/campus.py`; revoke rút yêu cầu + báo Campus HR; job tự từ chối ở ngày khóa (thứ tự 30); scenario `S-CAMPUS2026` (14/01), `S-REQ2026` (25/04) dựng đúng bảng A, B của Local_Config_CR.
- **Frontend:** 2.2 có 2 tab Template | Chờ duyệt (Corporate HR); trang yêu cầu `/library/requests/REQ-…` (Duyệt, Từ chối có lý do từng dòng, Withdraw); trang template của Campus HR: badge status campus, Apply, Đề xuất thay đổi (drawer, Reset To Default về bản gốc), Xem thay đổi v2 (Theo / Giữ), dấu "Riêng C02" và icon thay đổi, tab Campus thêm Bản đang dùng / Yêu cầu chờ / Tạo / Cập nhật, History thêm bảng yêu cầu.
- **Test:** 17 test backend mới (tổng 223), 4 E2E mới (tổng 38: TS-06.2, TS-07.1, TS-24.1, TS-26.1); RTM INC-4 50 / 50; `check_all --gate INC-4`: mọi bước OK trừ drift (1 mục `physical_overrides.yaml` chờ reviewer soát rồi stamp). E2E bắt 1 BUG (⋮ Từ chối ở tab Chờ duyệt không mở drawer), đã sửa.
- Tự kiểm trên server :8001 / :5174: Chờ duyệt, trang yêu cầu, drawer từ chối, đề xuất → gửi duyệt → Withdraw, version mới v2 Theo → Apply; 1280 px không cuộn ngang trang.
- Demo: `docs/demo/INC-4/demo_script.md`.
- **Câu hỏi cho bro (Q1):** xlsx Local_Config_CR đánh REQ-005 cho yêu cầu C05 gửi 20/03 và REQ-004 cho yêu cầu C03 gửi 20/04, trái luật mã DR-44 (số sau = số lớn nhất + 1). Prototype theo DR-44: C05 = REQ-004, C03 = REQ-005. Bro chọn giữ như vậy, hay sửa mẫu xlsx (và câu TS-24.1 "REQ-004 của C03").

### Review G4.4 (20/11/2026, `docs/reviews/G4_4_report.md`, session riêng `inc4-review`)
- **PASS có điều kiện**, 0 Blocker, 0 Major, 7 Minor, 5 Nit; reviewer ghi không cần recheck. Đã sửa cả 12 (CHANGELOG dòng REVIEW G4.4): Reset To Default tính ở backend (`POST …/rubric-reset`), Sửa rubric cho KPI campus thêm, tab Chờ duyệt ưu tiên campus phụ trách, tab trên URL, drawer Version mới có ô khóa + Tạo / Cập nhật, hộp Apply lấy status từ backend, chữ REQ-004 / REQ-005 theo dữ liệu, chữ tự rút như xlsx, ConfirmBox vào `ds/`; `physical_overrides.yaml` sửa 4 dòng theo mục 3 của báo cáo.
- 228 test backend, 38 E2E, `check_all --gate INC-4`: mọi bước OK trừ drift (1 mục `physical_overrides.yaml`): reviewer đồng ý stamp sau khi sửa 4 dòng (đã sửa), **chờ bro cho stamp**.
- Một lượt E2E báo ERROR ở bài INC-3 TS-29.1 (lỗi dựng môi trường một lần); chạy riêng xanh, chạy lại cả bộ 38 / 38 xanh.
- Server demo 8000 / 5173 chạy code mới, DB demo ở trạng thái `S-REQ2026` (25/04/2026); bản xem web bản 11.

### CR-018 Cơ sở áp dụng, tab Yêu cầu sửa đổi, Withdrawn của yêu cầu, ô trống "—" (23/11/2026, decision 0018, `docs/change_requests/CR-018.md`)
- Bro review INC-4 ngày 23/11, chốt X1 - X5 (ý #3 của X1 chốt sau khi giải thích lại). docx / xlsx **bản 18** (`_build_scripts/patch_v18.py`), gồm luôn Q1 của G4.4 (REQ-004 = C05, REQ-005 = C03). Spec sửa theo bản 18; drift (khoảng 44 mục) chờ bro cho stamp sau review.
- Backend: bảng `template_applicable_campus`, `campus_request.status` (migration `b0180a1b2c3d`), máy trạng thái Campus Request, `GET /campus-requests` trả nhóm theo template, trang yêu cầu trả cả template, History theo role. Frontend: tab Yêu cầu sửa đổi cho 2 role (badge = số template chờ), trang yêu cầu 3 tab có khung Indigo New / Old, ô Cơ sở áp dụng, "—" cho mọi ô trống. Launcher `.bat`: Postgres kẹt thì tắt hẳn rồi bật lại.
- 237 test backend, E2E INC-4 + CR-018 6 / 6, RTM INC-3 63/63, INC-4 63/63. Server demo 8000 / 5173 chạy code mới, DB demo `S-REQ2026` (25/04/2026); bản xem web bản 12.
- Review CR018_1 (session mới `cr018-review`, 24/11): PASS có điều kiện, 0 Blocker, 1 Major (kịch bản demo), 6 Minor, 6 Nit. Đã sửa hết; docx / xlsx bản 18 build lại 2 ô (m6, n6). 238 test backend, E2E 40/40, RTM INC-4 63/63. Server demo chạy code mới, DB demo dựng lại `S-REQ2026`; bản xem web bản 13.
- Recheck CR018_2: M1 PASS; R1 - R3 (kịch bản demo) đã sửa.
- CR-019 (24/11, decision 0019): nút Revoke / Từ chối / Withdraw đỏ nhạt, Đề xuất thay đổi Rose; mọi số đếm ở tab là badge; Cơ sở áp dụng để trống khi tạo; version chỉ có khi publish; "Version nền" đổi tên "Global Version áp dụng" (giải thích ở docx / xlsx bản 18 build lại). Drift bản 18 đã stamp (0 chờ). Bản xem web bản 14.
- Đã xong (trước là chờ): bro trả lời Q1 (ô Cơ sở áp dụng mặc định khi tạo template), bro cho stamp drift (45 mục).

### Chỗ tự diễn giải ở INC-4 (chi tiết, ví dụ ở brief INC-04)
- Campus nhận template lần đầu (New) chưa có bản đang dùng tới khi Apply hoặc được duyệt; dữ liệu mẫu Apply ngày 06/01/2026.
- REQ-001: các mức COM-01 khác 1A, 3A hạ đều 0.2.
- Dòng thay đổi: Old = bản gốc của Global Version áp dụng, New = đề xuất; ghi Mới đề xuất / Giữ giá trị đang dùng / Đã duyệt trước.
- Reset To Default khi soạn đề xuất = rubric bản gốc; KPI campus thêm lấy rubric mặc định từ rubric chung; thuộc tính KPI campus thêm lấy từ library lúc gửi.
- Gửi duyệt bị chặn khi trùng bản gốc (dùng Apply nguyên bản gốc) hoặc không có gì cần duyệt; Theo hết version mới mà lệch 100% thì phải Đề xuất thay đổi.
- Ngày khóa theo chu kỳ đang chạy của campus; chỉ 2 loại thông báo có sẵn ở 8.4 (tự từ chối, rút do revoke), gửi mọi Campus HR của campus.

## Ngày 24/11/2026: INC-5 Employee Goal Setting (menu 3, session mới)
- Bro: "INC-4 đã ổn -> nhờ bro tiếp tục build INC-5" (decision 0020): snapshot `G4.4`, `before-INC-5`. Mở session: doctor OK, drift OK (348 ref), 238 test xanh.
- Brief INC-05 viết chi tiết trước khi code (DoR); 3 chỗ chưa rõ đã hỏi bro (decision 0020 B2 - B4): dữ liệu mẫu 2026 còn 3 người chưa nộp (EMP-022, EMP-031, EMP-032); template campus chưa Apply ở 2.2 → ngoại lệ "chưa có template"; áp lại xong chỉ mở lại rubric KPI có thay đổi.
- **Backend:** bảng `goal_sheet`, `goal_line` (migration `f0500a1b2c3d`, đủ cột Data_Dictionary, cột INC-6+ để trống); `services/goal/` (cycles, match, build, assign, joiner, reassign, submit, reapply, l1, reminders, goal_actions, list_view, detail_view, changes); API `api/goal_sheets.py`. Nối vào chỗ cũ: role Employee theo quy tắc thật (`core/roles.py`), phạm vi goal sheet (`core/scope.py`, BR-36.9), bản đang dùng đổi → áp lại (`services/campus/current.py`), dòng BR-39.5 ở 4 hộp xác nhận của 2.2, khóa BR-35.10 (policy, chu kỳ), xóa template BR-38.8 (`template/usage.py`), HRMS / tạo tài khoản → giao cho người mới (BR-13.2), HRMS đổi Reports To → L1 của goal sheet (BR-29.2), job `RESUBMIT_OVERDUE` (BR-39.8).
- **Dữ liệu mẫu:** seed L3 = 49 goal sheet CYC-2025 (Goal Submitted, decision 0009 F3); scenario `S-GOAL2026` (01/03), `S-REAPPLY2026` (15/03, TS-27.1); `S-REQ2026` nay chạy sau `S-GOAL2026`. HRMS giả lập thêm 2 bộ "Giáo viên A / B vào C03" (TS-35.1).
- **Frontend:** menu 3 `/goal-setting` (danh sách, Bộ lọc có Chu kỳ, nút Apply Template Library to Employee, hộp xác nhận do backend tính, drawer Giao lại thủ công), chi tiết `/goal-setting/GS-…` (tab Mục tiêu / Thông tin / History, popup rubric ghi "đã xem", Submit / Submit lại, New / Old sau khi áp lại).
- **Test:** 30 test backend mới (tổng 268), 4 E2E mới (tổng 44: TS-08.1, TS-27.1, TS-37.1, đường Submit); RTM INC-5 52 / 52. 4 test cũ sửa theo hành vi mới: tài khoản tạo trước lần giao đầu chưa có role Employee (EMP-042, EMP-073 ở TS-33.1), danh sách bộ HRMS, hộp Apply có thêm `resubmit`.
- Drift: 14 mục chờ reviewer (statuses.yaml Goal Sheet: actor giao lại thủ công thêm CHR theo PM-16 / DR-29; physical_overrides.yaml: cột kỹ thuật của goal sheet).
- Demo: `docs/demo/INC-5/demo_script.md`.
- **G4.5 (24/11, reviewer session riêng, Opus):** PASS có điều kiện (`docs/reviews/G4_5_report.md`): 1 Major (F1: template Revoked có goal sheet bị áp lại vẫn hiện nút Xóa, bấm thì lỗi 500), 5 Minor. Q1 - Q3 bro chốt (decision 0021): xóa template Revoked chưa ai Submit thì goal sheet Assigned về Exception "chưa có template", báo Corporate HR; bản mới không đổi mục tiêu thì chỉ ghi bản mới, không bắt Submit lại; giữ 18 thông báo (hạn hiện ở menu 3).
- Đã sửa F1 (đếm cả Submit trong History; xóa → Exception; hộp xác nhận Xóa báo trước số goal sheet), F2, F3 (Corporate HR: "Mọi campus"), F4 (câu giải thích Exception theo đúng nhãn, không trống), F6 (2 test); F5 không đổi code (Q3). Thêm: template Draft của seed (trước S-TPL2026) đã có goal sheet 2025 thì không xóa được (trước đây lỗi 500, BR-38.8). 8 test mới `test_inc5_g45_fixes.py`. Chờ recheck trong session reviewer.

- **27/11:**
  - **Demo sập sau đăng nhập:** DB demo còn ở migration CR-019, thiếu bảng `goal_sheet`. Đã sao lưu, chạy `alembic upgrade head` (giữ dữ liệu); launcher nay tự nâng DB (CHANGELOG 27/11).
  - **Recheck G4.5** dừng giữa chừng (reviewer hết hạn mức).
  - BA lead chỉ ra 2 chỗ tui hiểu lệch → **CR-020** (`docs/change_requests/CR-020.md`, chờ duyệt phương án):
    - chỉ một nút Apply ở 2.2, hệ thống tự giao; menu 3 chỉ xem và giao lại khi trùng;
    - template ở campus theo chu kỳ;
    - 2 màn mẫu.
  - Câu 6 → **CR-021** (thông báo nhắc nộp mục tiêu, `CR-021.md`).
  - Snapshot `before-CR-020`.
  - Bro duyệt CR-020 / CR-021 kèm các câu chốt thêm (decision 0022): template chưa Apply ở campus "chỉ là chưa giao"; library không gắn chu kỳ, campus Apply trong chu kỳ đang chạy, bộ chọn chu kỳ là bộ lọc chủ đạo; duyệt chỉ thành Approved, Campus HR vẫn bấm Apply; không gộp version vào status; chu kỳ sau bắt đầu từ bản campus đã duyệt và đã dùng (cách 2); status sau Apply là Applied; thêm thông báo "Yêu cầu được duyệt".
- **28/11: CR-020 / CR-021 làm xong** (`docs/change_requests/CR-020.md` mục D, D2):
  - **Tài liệu bản 19:** docx, xlsx build lại (Excel tính lại công thức, 0 lỗi); `spec/` sửa theo (TS-40 mới, BR-39.10, BR-40.7 mới; chuyển status `activate_cycle`, `becomes_eligible`).
  - **Backend:** `campus_template` một dòng mỗi template + campus + chu kỳ (migration `g0200a1b2c3d`, giữ dữ liệu cũ ở chu kỳ đang chạy); kích hoạt chu kỳ tạo New mang bản của chu kỳ trước; Apply 3 cách (theo hết / bản mang sang, bản đã duyệt, nguyên bản gốc) luôn thành Applied rồi giao mục tiêu cả campus; duyệt → Approved + `REQUEST_APPROVED`; bỏ API Apply ở menu 3; danh sách menu 3 theo nhân viên (có dòng "Chưa giao", thẻ số, nhóm Academic / Non-Academic, template trùng), giao lại nhiều dòng; `NO_TEMPLATE` gửi thêm Campus HR; job `GOAL_SUBMIT_REMINDER`; mở khóa tài khoản hoặc bật PMS eligible thì giao ngay.
  - **Frontend:** bộ chọn chu kỳ (góc phải, trên URL) và tab Academic / Non-Academic ở 2.2 và menu 3; 2.2 hộp xác nhận Apply có khối giao mục tiêu, nút "Apply bản đã duyệt"; menu 3 bỏ nút Apply, 4 thẻ số, ô chọn + "Giao lại template".
  - **Dữ liệu mẫu:** 14/01 mọi campus Apply (C02 TPL-TCH, C04 TPL-AST Apply bản đã duyệt), 49 goal sheet giao lúc đó.
  - **Test:** backend 283 xanh; E2E 44 / 44 xanh; RTM INC-4 65 / 65, INC-5 56 / 56; typecheck sạch. Kiểm trên trình duyệt (DB test): 2.2 Campus HR C02, menu 3 Corporate HR và Campus HR C03 (giao lại nhiều dòng).
  - **Bản xem web bản 16** (cùng link, sau review CR020_1): dữ liệu nén trong bundle vì đã vượt 16 MB.
  - Kịch bản demo INC-4 (thêm mục 7 chu kỳ mới), INC-5 sửa theo luồng mới.
  - **Review CR020_1** (session mới): PASS có điều kiện, 2 Major, 2 Minor, 2 Nit, 2 câu hỏi. Bro chốt (decision 0023): Apply lần đầu tới 31/07 + thông báo "Nhắc Apply template" (21 loại) + dải báo 2.2; goal sheet của Campus HR chưa có template chỉ báo Corporate HR. Đã sửa đủ 6 finding (CR-020 mục E); docx / xlsx bản 19 build lại (TS-41 mới). Backend 290 xanh, E2E 44 / 44, RTM INC-4 66 / 66, INC-5 58 / 58; kiểm trên trình duyệt (DB test): dải báo 2.2, Apply lần đầu TPL-NAS ngày 10/05 (hạn 17/05).
  - **Recheck CR020_1** (session mới, `docs/reviews/CR020_1_recheck.md`): **PASS**, F1, F2 đóng; mới 1 Minor (N1: dòng "Không được giao" vẫn đếm vào thẻ "Chưa giao - Trùng"), 3 Nit, không bắt sửa.
  - Chờ (cũ): bro cho stamp drift (59 ref); DB demo dựng lại `S-REQ2026` (cần bro đồng ý).
- **28/11: bro góp ý INC-5 → CR-022 (giao diện) + CR-023 (chức danh)** (decision 0024, snapshot `before-CR-022`):
  - Bro chốt 6 câu: Principal + Vice Principal (Academic) và Director, Vice Director mọi loại (Non-Academic) có PMS eligible = N, bỏ TPL-LDR; 5 chức danh HQ giữ N (DR-39); 16 chức danh mới 0 nhân viên; bố cục thẻ lọc A; N1 có thẻ "Không được giao" chỉ hiện khi có; cho dựng lại DB demo.
  - Lỗi "mọi người Chưa giao dù đã Apply": code đúng, do DB demo `pms_proto` nạp S-REQ2026 từ trước CR-020 (39 template Applied, 0 goal sheet).
  - **Tài liệu bản 20:** docx / xlsx build lại (Excel tính lại công thức; hình org chart, phân quyền, bell curve vẽ lại); 40 chức danh, 43 người được đánh giá, 7 template Published + TPL-DRAFT; mức gợi ý 5 pool giữ (3 điểm giả lập đổi); TS-33.3/33.4 ví dụ mới; DR-52 mới.
  - **Backend:** seed theo xlsx bản 20; API danh sách trả tên chu kỳ, campus (Corporate HR), dòng của mình đứng đầu, thẻ `not_given`; 2.2 Corporate HR không chọn chu kỳ.
  - **Frontend:** `HeaderSelect` / `CycleSelect` (không nhãn ngoài), `FilterCards` (thẻ bấm để lọc), menu 3 một hàng tab Academic / Non-Academic, bỏ cột Quan hệ, chip "Của tôi", cột Nhân viên 14rem; `CategoryTabs` xóa.
  - **"Không cuộn ngang được":** thanh cuộn ngang của khung bảng nằm dưới màn hình (màn 800 px, đáy bảng 1.161 px); nay thanh cuộn ngang dính đáy màn hình ở mọi bảng rộng (`StickyScrollbar`).
  - **Kiểm:** check_all `--gate INC-5`: backend xanh, E2E 46 / 46, typecheck, lint, RTM (INC-1 25/25, INC-4 66/66, INC-5 59/59), changelog OK; chỉ drift FAIL (88 ref chờ stamp). Kiểm trên localhost (DB test) bằng chữ trang: menu 3 Corporate HR / Campus HR / L1, 2.2 Corporate HR / Campus HR.
  - **DB demo `pms_proto` dựng lại S-REQ2026** (sao lưu `D:\DevTools\backups\pms_proto_before_CR022_20261128.dump`): 40 chức danh, 43 goal sheet 2026. Demo đang chạy từ 11:41 là code cũ: đóng demo rồi mở lại shortcut.
  - **Bản xem web bản 17** (cùng link). Snapshot `after-CR-022-023`.
  - Chờ: bro xem lại; stamp drift (88 ref, gồm 59 ref của CR-020 / CR-021) khi bro đồng ý.
- **28/11 (tối): bro xem lại, "mọi thứ khá ổn" → CR-024: menu 8.4 mọi role xem, chỉ Corporate HR sửa; stamp, đóng INC-5** (decision 0025, snapshot `before-CR-024`):
  - **Quyền:** PM-38 Campus HR, L1, Employee = R/all; MN-8.4 mọi role. L1 và Employee thấy menu 8 chỉ có 8.4. Tài khoản chưa có role giữ 1.1 + 7.1 (DR-32, chỗ tự diễn giải "mọi level" = 4 role).
  - **Giao diện 8.4:** cột Status "Đang bật / Đang tắt" cho mọi role (như 8.1); công tắc và ⋮ "Sửa" chỉ Corporate HR; role khác ⋮ "Xem chi tiết" (hộp thoại chỉ đọc, nút Đóng). API trả `{rows, can_edit}`; PUT của role khác 403.
  - **Tài liệu bản 21:** docx mục 5.1 (dòng 8.4, bảng menu theo role), mục 8 dòng 48, callout; xlsx Menu_Structure, Role_Permission, README. Spec: PM-38, MN-8.4, DR-33; DR-36 sửa cho khớp docx bản 20 (không còn cột Quan hệ).
  - **Drift:** stamp 90 ref, mỗi lần một ref (CR-020 tới CR-024), DRIFT OK (351 ref, 0 chờ).
  - **Kiểm:** `check_all --gate INC-5` **OK hết**: backend 297 xanh, E2E 47 / 47, typecheck, lint, drift OK, RTM gate INC-5 OK (INC-2 40/40, INC-5 59/59, P3 15/15), changelog OK. RTM gate bắt 2 marker sai chỗ: MN-8.4 chỉ để ở file P3; `e2e/test_cr022_ui.py` đổi tên `test_inc3_cr022_ui.py` (PM-05 thuộc INC-3).
  - Kiểm trên localhost (DB test) bằng chữ trang và API: Employee EMP-022 thấy menu 8 → 8.4, 21 loại, cột Status, không công tắc, ⋮ chỉ "Xem chi tiết", hộp thoại mọi ô khóa, chỉ nút Đóng; Campus HR EMP-027, L1 EMP-036 đọc được (`can_edit` = false, PUT 403); Corporate HR EMP-003 có công tắc + Sửa; tài khoản chưa có role EMP-002 không thấy 8.4 (403).
  - **Bản xem web bản 18** (cùng link). Snapshot `after-CR-024`, `G4.5`.
  - **INC-5 đóng** (G4.5, theo lệnh bro, decision 0025 A2). Chờ bro cho mở INC-6 (session mới, brief đầy đủ).

### Chỗ tự diễn giải ở INC-5 (chi tiết, ví dụ ở brief INC-05)
- Role Employee thật: có goal sheet trong chu kỳ mới nhất của campus đã có goal sheet (2025 còn tính tới khi campus giao 2026).
- Apply ở 2.2 giao mục tiêu khi chu kỳ Active / Mid-Year (v19: menu 3 không còn nút Apply): Apply lại chỉ trước ngày khóa (BR-39.6), lần Apply đầu của template ở campus tới hết 31/07 (BR-39.11, decision 0023); hạn nhắc của mọi lần giao = max(hạn nộp, ngày giao + 7), không quá 31/07.
- Áp lại chỉ goal sheet của chu kỳ đang chạy; Old = bản trước khi áp lại; Submit cũ chỉ còn ở History.
- Rubric "đã xem" chỉ tính khi chính nhân viên mở; `RESUBMIT_OVERDUE` của goal sheet Campus HR gửi Corporate HR thay cho Campus HR (DR-29).
- L1 của goal sheet theo Reports To khi chưa Published và chu kỳ chưa Closed; dữ liệu 2025 ở Goal Submitted tới INC-6 - INC-8.

## Ngày 28/11/2026 (tối): INC-6 Mid-Year (menu 5, 6 tab Mid-Year; menu 3 tab Mid-Year)
- Bro: "INC-5 đã done -> nhờ bro build tiếp INC-6 nhé" · "reviewer luôn ở fresh nested session" · "make no mistake" (decision 0026). Snapshot `before-INC-6`. Mở session: doctor OK, drift OK (351 ref), 297 test backend xanh.
- Brief INC-06 viết chi tiết trước khi code (DoR): khái niệm, bảng "Ai thấy gì", 5 màn hình, API, dữ liệu, AC-1 - AC-11, 9 chỗ tự diễn giải. 2 chỗ chưa rõ đã hỏi bro (decision 0026 B2, B3): thông báo comment chỉ cho người trong cuộc; comment và nhận xét là chữ thường.
- **Backend:** bảng `feedback` (comment MY, nhận xét MY-SELF / MY-L1), `kpi_attachment` (file trong DB), `achievement_feed` (số giả lập của KPI Automation), 2 cột thời điểm Submit Mid-Year ở `goal_sheet` (migration `h0600a1b2c3d`); `core/visibility.py` (ai thấy khối nào, dùng tiếp cho INC-7 - INC-9); `services/rating/progress.py` (progress, mốc giữa năm, gợi ý mức: dùng chung với Year-End); `services/midyear/` (cửa sổ, người chấm và backup, Lưu nháp / Submit hai bên, nhận xét, comment và thông báo, tài liệu, đồng bộ, job đóng Mid-Year thứ tự 20, 2 job nhắc thứ tự 40, danh sách menu 5 / 6); API `api/midyear.py`, `api/appraisal_lists.py`, `api/demo_achievements.py`. Menu 3: người nộp "Hệ thống nộp thay", History có sự kiện Mid-Year và "làm thay cho".
- **Dữ liệu mẫu:** seed L4 = Mid-Year 2025 (43 goal sheet MY Completed, mức = gợi ý, bộ sinh có seed cố định); scenario `S-MY2026` (01/07), `S-MYCLOSE2026` (01/08), `S-TS31` (01/08, nhánh: EMP-048 chưa nộp mục tiêu). `goals_2026` / `requests_2026` nhận thêm danh sách người chưa nộp (mặc định như cũ).
- **Frontend:** `/my-review` (menu 6), `/team-review` + `/team-review/GS-…` (menu 5), tab Mid-Year ở chi tiết menu 3 (`?tab=mid-year`), khối dùng chung `components/midyear/` (thẻ số, thẻ KPI hai bên, thanh progress, nhận xét, file, comment hội thoại), Demo tools → Achievement giả lập. Kiểm trên localhost (DB test, `S-MY2026`) bằng chữ trang: menu 6 của EMP-039 (đã chấm) và EMP-022 (gõ 80 → "Progress 100% · Gợi ý: 3A", Lưu nháp), menu 5 của EMP-037, tab Mid-Year menu 3 của EMP-041; không lỗi console, trang không cuộn ngang.
- **Test:** 25 test backend mới (`test_inc6_*`), 2 test INC-5 sửa vì chu kỳ 2025 nay MY Completed; 4 E2E mới (`e2e/test_inc6_midyear.py`: TS-36.1 / 36.2, TS-09.1, TS-31.1, TS-35.2); RTM INC-6 45 / 45.
- **Drift chờ duyệt:** `spec/physical_overrides.yaml` (feedback.phase thêm MY-SELF, MY-L1; goal_sheet.my_self_submitted_at, my_l1_submitted_at; kpi_attachment.content): chờ reviewer soát rồi bro cho stamp.
- Demo: `docs/demo/INC-6/demo_script.md`. Bản xem web bản 19 (cùng link, dữ liệu `S-MY2026`).
- **Review G4.6** (session mới `inc6-review`, Opus): `docs/reviews/G4_6_report.md` PASS có điều kiện, 0 Blocker, 1 Major, 2 Minor, 3 Nit; đồng ý stamp `physical_overrides.yaml`. Đã sửa F1 (Major: nút Đồng bộ nay tăng revision goal sheet, trang mở trước đó bị chặn DR-05 thay vì xóa số LMS; test mới, gỡ phần sửa thì đỏ), F2 (test goal sheet Exception giữ nguyên lúc đóng), F3 (test không nhắc sau 31/07 dù 8.4 đặt ngày muộn), F4, F5 (brief). F6 (Nit) để INC-7. Snapshot `after-G4.6-fixes`. **Recheck `docs/reviews/G4_6_recheck.md`: PASS** (F1 - F5 đóng, không còn Blocker / Major); ghi chú câu DR-05 đã sửa. Chờ bro: cho stamp 1 mục drift `physical_overrides.yaml` và xem demo INC-6.

### Chỗ tự diễn giải ở INC-6 (chi tiết, ví dụ ở brief INC-06)
- Tự đánh giá cần goal sheet đã nộp mục tiêu; Submit cần đủ achievement và mức mọi KPI (như Year-End); chọn khác gợi ý thì bắt buộc nhận xét ở cả hai bên (DR-18).
- Người khác thấy tự đánh giá từ lúc nhân viên Submit; L1 rating (cả file, nhận xét) từ lúc L1 Submit; bản dở chỉ người viết thấy.
- KPI Automation chỉ nhận số Mid-Year qua nút Đồng bộ ở Demo tools; comment không sửa, không xóa; file lưu trong DB, tải lên base64.
- Lúc đóng Mid-Year bản nháp chưa Submit giữ nguyên và khóa; menu 3 chỉ xem phần chấm, chấm ở menu 5 / 6.

## Ngày 29/11/2026: đưa dự án lên repo GitHub cho cả nhóm
- Bro: hết hạn mức tuần, cần cả nhóm build tiếp INC-7 - INC-9 kịp nộp trước 07/12/2026; tạo repo public `IS6301_T10_PMS_FinalProject`, đẩy đủ prototype, tài liệu nghiệp vụ, master data, CR, BR, progress, log, luật làm việc, skill. Bro chốt: giữ tên thư mục; không đẩy `_build_scripts` (ảnh tham khảo của hệ thống thật, file mẫu ngoài đồ án); git commit + tag thay snapshot zip (zip cũ để ở máy); giữ nguyên byte mọi file (`.gitattributes`); đẩy cả `backend/.env` (mật khẩu demo, DB: dữ liệu giả) để mọi người build và test.
- Không đẩy: `archive/`, file phân công, `HANDOVER_Opus_5.5.md`, `Unfinished Handover_Opus.pdf`, `reviewer for CR004.pdf`, `Review and Recommend for Fable - Multi-Agent Audit.md`, `frontend/web-demo/out/` (tự sinh).
- Thêm ở gốc repo: `README.md`, `AGENTS.md`, `CLAUDE.md` (trỏ AGENTS.md), `CONTRIBUTING.md`, `.gitignore`, `.gitattributes`. Thêm `docs/rules/` (16 luật bro đã chốt, chép từ bộ nhớ làm việc của agent) và `scripts/setup-db.ps1` (tạo DB lần đầu trên máy mới, đã chạy thử trên cluster tạm cổng 5433 rồi xóa).
- Tool chạy được trên mọi bản clone, không đổi hành vi trên máy bro: docx / xlsx tìm ở `../Buiness Docs` (không còn cần tên thư mục `2. Đồ án cuối kỳ`), `spec/SOURCE.lock` ghi đường dẫn tương đối (mã băm giữ nguyên), biến `PMS_DEVTOOLS` (mặc định `D:\DevTools`), `doctor` lấy mật khẩu DB từ `backend/.env` khi không có file mật khẩu. Drift sau khi sửa giống trước (351 ref, còn 1 mục `physical_overrides.yaml` chờ bro cho stamp).

## Ngày 29/11/2026 (chiều): CR-025 màn đánh giá Mid-Year theo UI mẫu (decision 0027, `docs/change_requests/CR-025.md`)
- **Cách làm:** Opus điều phối và soát, Sonnet 5.5 build ở session con (decision 0027 B1); quy trình gốc của BA lead (không git, snapshot `before-CR-025` / `after-CR-025`, không stamp).
- **Bước 1, tài liệu bản 22:** docx / xlsx thêm BR-16.5, 16.6, BR-47.1 - 47.4, TS-09.2, 09.3, TS-42.1, 42.2; bảng `review_summary`, `comment_reaction`, cột `feedback.parent_id`, `kpi_attachment.kpi_code` trống; đổi "chấm" → "đánh giá" toàn văn, vẽ lại 6 hình. Spec và brief AUTO sinh lại. Drift 95 ref chờ BA lead cho stamp (không stamp).
- **Bước 2, backend:** migration `i0250a1b2c3d`; `GET …/mid-year` thêm `summary`, comment thành cây có `reactions`, `description`, `comment_count`; `PUT …/mid-year/{self|l1}/summary`; `PUT /comments/{id}/reaction`; `parent_id` ở `POST …/comments`; `kpi_code` trống ở `POST …/attachments`. Test viết trước: 5 file `test_inc6_cr025_*`. Toàn bộ backend: 343 test xanh (326 trước CR + 17 mới).
- **Bước 3, frontend:** double-click mở chi tiết ở mọi bảng và thẻ có "Xem chi tiết"; status hiển thị "Self Rated" (vàng hổ phách) / "Manager Rated" (tím) / "Mid-Year Completed" (xanh lá); thanh bước; bảng KRA → KPI; drawer KPI (Trước / Sau tự lưu, hỏi khi bỏ thay đổi, progress to, thẻ mức, bên L1 nền tím nhạt); tab Tổng kết và bảng Kết quả Mid-Year; comment kiểu mạng xã hội (trả lời 1 cấp, 5 cảm xúc, drawer Comment có bộ lọc). Chuẩn UI mục 12 ghi lại.
- **Bước 4:** scenario `S-MY2026` / `S-MYCLOSE2026` có trả lời, cảm xúc, Tổng kết; E2E 55 test xanh (51 cũ, 4 mới ở test_inc6_cr025.py; 4 test INC-6 cũ và 1 test 8.4 sửa theo UI mới); ERD, RTM (INC-6 57 / 57) sinh lại; brief INC-06, demo script, `docs/rules/` cập nhật; "chấm" → "đánh giá" ở `docs/modules`, `docs/design`, `docs/demo`, `00_SDLC_Plan.md` (không sửa decision, review, CR, các dòng cũ của CHANGELOG / PROGRESS).
- **Chỗ tự diễn giải (BA lead có thể CR):** mô tả KPI trong drawer đọc từ library theo mã KPI vì goal line không giữ bản sao; Submit mà còn chữ chưa lưu ở tab Tổng kết thì lưu chữ đó trước; reaction gửi `null` khi bấm lại đúng loại đang chọn (backend đặt theo giá trị gửi lên); tên endpoint `POST /goal-sheets/{id}/comments` và `/attachments` giữ như INC-6 (brief CR ghi tắt `POST /comments`).

## Ngày 30/11/2026: CR-026 góp ý sau CR-025 (decision 0028, `docs/change_requests/CR-026.md`)
- **Cách làm:** như CR-025 (Opus điều phối và soát, Sonnet 5.5 build; không git, snapshot `before-CR-026` / `after-CR-026`, không stamp). Reviewer Opus mới sẽ soát chung CR-025 và CR-026 (decision 0028 B9).
- **Bước 1, tài liệu bản 23:** BR-16.5 sửa (trả lời tới 3 tầng), BR-16.7 mới (file trên comment, 5 file x 5 MB), BR-36.7 sửa ("L1 chưa đánh giá" ở Mid-Year), TS-09.2 sửa, TS-09.4 mới; cột `feedback.reply_to_id`, bảng `comment_attachment` (E30). Spec và brief AUTO sinh lại. Drift 95 ref chờ BA lead cho stamp (không tăng, không stamp).
- **Bước 2, backend:** migration `j0260a1b2c3d`; `POST …/comments` thành `multipart/form-data` có `files`; `GET /comment-attachments/{id}`; khối Mid-Year có cây comment tới tầng 3 (`depth`, `reply_to_name`, `attachments`), `rubric_status`, `kra_description`, `banner_kind`; câu lỗi chuyển status dùng tên hiển thị.
- **Bước 3, giao diện:** drawer KPI 896 px (khung KRA đóng / KPI mở, khối Tự đánh giá / L1 đánh giá, `ClampText`, `CollapseFrame`, `Labeled`); `NoticeBanner` và thanh hạn Mid-Year (đóng được, "Xem hạn"); bảng KRA / KPI không còn cột Tiến độ; comment 4 tầng có đường kẻ, ảnh nhỏ và file, drawer Comment 768 px. Chuẩn UI mục 1, 2, 4, 7, 10, 12 và `docs/rules/feedback-spacious-layout.md` ghi lại.
- **Scenario `S-MY2026`:** thêm trả lời tầng 3 (13/06, 14/06: câu mới ở tầng 3 có "trả lời Phan Trọng Nghĩa") và một comment kèm ảnh (15/06, EMP-039, ACA-01). Số comment của EMP-039 từ 7 lên 10, của ACA-01 từ 4 lên 7.
- **Kiểm:** backend 361 test xanh; E2E 68 test xanh; `check_all --gate INC-6` OK trừ drift (95 ref chờ stamp); RTM INC-6 59 / 59; kiểm giao diện bằng JS trong E2E ở 1280 và 1440 px (không cuộn ngang, drawer đúng độ rộng, tương phản thanh hạn ≥ 4,5 : 1).
- **Chỗ tự diễn giải (BA lead có thể CR):** mô tả KPI và KRA đọc từ library hiện hành; `rubric_status` lấy từ cờ đã chép vào goal line (không đọc lại template); lỗi không chữ và không file vẫn 409 `VALIDATION`, chỉ lỗi file là 422 `BR-16.7`; thanh hạn chỉ thay dải chữ khi `banner_kind = deadlines`.
- **BA lead chốt ngày 30/11/2026 (decision 0028 B10 - B12):**
  - Chưa mở reviewer Opus cho CR-025 + CR-026, vì hết token tuần.
  - 95 ref drift đã stamp từng ref theo lệnh BA lead, DRIFT OK.
  - Toàn bộ đẩy lên `main`.
  - Góp ý INC-6 còn lại của BA lead: agent của các thành viên làm theo `../AGENTS.md` / `../CONTRIBUTING.md` (branch riêng + PR).
- **Còn lại:**
  - `record.py` chưa ghi file đính kèm, nên ảnh trong comment không hiện ở bản xem web; bản xem web cũng chưa publish lại.
  - Lint E2E sửa sau lần chạy `check_all` cuối (ruff sạch, 2 file E2E chạy lại xanh).
  - INC-7 chờ BA lead cho phép.

## Dọn giao diện cuối (sau increment cuối; decision 0028 B8, CR-026)
Làm một lần sau INC-9, không làm giữa chừng. Hai việc:
1. **Thống nhất "Progress" / "Tiến độ":** hiện còn lẫn hai chữ ở nhiều màn (bảng, thẻ, drawer, dashboard). Chọn một cách gọi cho cả hệ thống, sửa hết một lượt, ghi vào `06_UI_Standard.md`. Không đổi số hay cách tính.
2. **Đổi mọi dải ghi chú sang `NoticeBanner`, màu theo nghĩa** (xanh dương = thông tin, hổ phách = cảnh báo, đỏ = lỗi / bị chặn; `06_UI_Standard.md` mục 7). CR-026 mới đổi thanh hạn Mid-Year khi `banner_kind = deadlines`; còn lại: các dòng báo khác của màn Mid-Year (`not_open`, `goal_first`, `closed`, `exception`), cờ "Mid-Year chưa hoàn tất", và các dải `bg-muted/40` ở menu 2 - 5, 7, 8 (tìm bằng `grep -rn "role=\"status\"" frontend/src`).

## Ngày 30/11/2026: chạy demo Ubuntu và tự cập nhật
- Docker Compose chạy PostgreSQL 18, FastAPI và Caddy phục vụ bản build React qua một cổng local (mặc định 5173). Service prestart chạy migration và nạp mẫu lần đầu. Demo Ubuntu yêu cầu mật khẩu và khóa JWT riêng từ file env local. Systemd kiểm origin/main mỗi 3 phút trong checkout riêng rồi kiểm /api/health trên cổng Compose publish. Đã chạy Compose thực tế ở 5173 và 5180, kiểm mật khẩu cũ bị từ chối ở 5180 và mô phỏng luồng cập nhật. Chưa bật timer trên máy.

## Ngày 30/11/2026: INC-7a Year-End phía nhân viên (thành viên Quốc Hưng, branch `quochung`, PR vào `main`)
- **Cho phép:** BA lead cho chạy 7a trước góp ý INC-6 ("uki a chạy trước ik", 30/11/2026). 7b (phía L1, tính điểm) là việc của thành viên khác. Mở phiên: doctor OK, drift OK (353 ref, 0 chờ), `check_all` OK (361 test backend, 68 E2E).
- **Brief:** mục "INC-7a" trong `docs/modules/INC-07_Year_End.md` (DoR): khái niệm, ai thấy gì, màn hình, API, dữ liệu, AC-a1 - AC-a10, chỗ tự diễn giải, phần để lại cho 7b.
- **Backend:** package `services/yearend/` (cửa sổ và hạn của từng người, tự đánh giá / Submit, gia hạn PM-23, job khóa khi hết hạn thứ tự 20 → YE Self-Missing + 5B, nhắc `YE_SELF_REMINDER` thứ tự 40, khối Year-End); `api/yearend.py`. Phần dùng chung với Mid-Year nhận thêm "đợt" (`Side.phase`; nhận xét YE-SELF, file và Tổng kết đợt YE, đồng bộ số Year-End, `visibility` khối `ye_self` / `ye_self_5b` / `ye_l1`), mặc định vẫn là MY nên INC-6 không đổi hành vi. Menu 3 thêm nút `extend_ye_self`; History ghi lần gia hạn kèm lý do.
- **Không bảng, cột, migration mới; không đổi `spec/`, không drift chờ stamp:** dùng các cột Year-End đã có; thời điểm Submit đọc từ audit log.
- **Frontend:** menu 6 tab Year-End (dùng lại khối Mid-Year với `phase="YE"`: không Comment, L1 ghi "Hiện sau khi công bố", thanh hạn của người, tỷ lệ 30 : 70, cờ Thiếu self-rating, ô 5 Tổng kết "Kế hoạch năm tới"); menu 3 tab Year-End chỉ xem + drawer "Gia hạn tự đánh giá"; Demo tools chọn đợt và nút "Đồng bộ Year-End".
- **Dữ liệu mẫu:** scenario `S-YE2026` (15/10/2026) và `S-YEDUE2026` (07/11/2026, TS-18.1), file riêng `scenarios/inc7a_yearend.py`, `scenarios/yearend_steps.py`.
- **Kiểm giao diện trên localhost** (dữ liệu `S-YE2026`, bằng chữ trang và JS): menu 6 của EMP-022 (tab Year-End mở trước, COM-02 gõ 95 → Progress 100% · gợi ý 3A, khối L1 "Hiện sau khi công bố", không nút Comment); menu 3 của EMP-027 (drawer gia hạn: để trống báo lỗi, 09/11 bị chặn "muộn nhất 06/11/2026", 04/11 thành công, History ghi "31/10/2026 → 04/11/2026"); không cuộn ngang.
- **Để 7b (phải làm tiếp để đóng gate INC-7):** menu 5 tab Year-End, L1 đánh giá / Submit, ô Manager do L1 sửa, nhận xét YE-L1, file của L1, trao đổi L1 ↔ HR, tính điểm (TS-18.1 phần 5.634 → 3A), YE Manager-Missing, nhắc L1. Các mục RTM có vế L1 (BR-09.2, BR-17.3, BR-18.1 - 18.3, BR-19.1, BR-34.2, BR-36.1, BR-36.7, BR-43.5, BR-46.3, BR-46.4, DR-18, DR-22, PM-44…) chưa gắn test ở 7a vì 7a chỉ kiểm được vế nhân viên.
- **Review G4.7a lượt 1** (phiên Opus riêng "[Check] Thiết lập dự án PMS", `docs/reviews/G4_7a_1_report.md`): PASS có điều kiện, 0 Blocker / Major, 4 Minor, 2 Nit. Đã sửa cả 6: F1 gắn BR-37.1, BR-43.5, DR-21@INC-7, PM-10@INC-7 vào test 7a và thêm bảng "mã → test đã kiểm vế nhân viên" ở brief (các mã có vế L1 để 7b gắn); F2 test Submit thiếu mức / thiếu số (BR-19.1); F3 đồng bộ Year-End chỉ khi chu kỳ đã sang Year-End + test không ghi đè ô đã sửa / đã Submit; F4 gia hạn đúng ngày nhắc của hạn mới thì nhắc ngay + test; F5 file Year-End phía L1 báo lý do thay vì lỗi 500 + test; F6 ô ngày của drawer gia hạn bắt đầu từ ngày sau hạn hiện tại. Không có Blocker / Major nên không cần recheck (luật reviewer).
- **Chưa làm:** BA lead xem demo; commit / PR.

## Ngày 30/11 - 01/12/2026: INC-7b Year-End phía L1 và tính điểm trước chuẩn hóa (thành viên Quốc Hưng, branch `quochung`, chung PR #3)
- **Cho phép:** Quốc Hưng chốt tự làm 7b (BA lead từng giao cho thành viên khác). Mở phiên: doctor OK, drift OK (353 ref, 0 chờ), 381 test backend xanh.
- **Brief:** mục "INC-7b" trong `docs/modules/INC-07_Year_End.md` (DoR): khái niệm, ai thấy gì, màn hình, API, dữ liệu, AC-b1 - AC-b12, chỗ tự diễn giải.
- **Engine tính điểm** `services/rating/score.py` (Decimal, giữ 6 chữ số, mức = làm tròn 6 chữ số rồi half-up). Oracle `test_inc7_l1_score.py` đọc thẳng sheet Sample_Calculation: 7.758 → 2A (self 8.08, L1 7.62), KRA 7.38 / 8.12 / 6.92 / 9 / 7.64, 7.49 → 2B, 7.50 → 2A, ACA-01 self 2A → 7.704, self 0% → 7.62, thiếu self → 5.634 → 3A.
- **Backend:** `services/yearend/` thêm `l1_rating` (Lưu nháp / Submit → YE Manager-Rated → Pre-Normalized ngay, ghi điểm), `scoring`, `talk` (trao đổi L1 ↔ HR, Feedback YE-HR), `l1_jobs` (khóa YE Manager-Missing sau 15/12; `YE_L1_REMINDER`, `YE_L1_LATE_REMINDER` cho L1 và Campus HR); `window` (cửa sổ L1 tới hạn tối đa, kể cả khi chu kỳ đã sang chuẩn hóa), `ye_actions` (`save_l1`, `submit_l1`, `file_l1`, `talk_hr`), `core/visibility.py` (`ye_l1`, `ye_score`, `ye_talk`). Menu 5 danh sách theo bước Year-End. L1 Submit sau 01/12 báo Corporate HR.
- **Không bảng, cột, migration mới; không đổi `spec/`:** dùng các cột Year-End / điểm đã có; thời điểm L1 Submit đọc từ audit log.
- **Dữ liệu:** bộ sinh mức theo điểm đích `services/rating/sample_targets.py` (điểm trước chuẩn hóa đúng bằng sheet Calibration_Pool, decision 0009 B1); nút Demo tools "Sinh đánh giá Year-End cho người còn lại" (CR-001); seed L5 Year-End 2025 (43 goal sheet → Pre-Normalized, POL-2025 20 : 80); scenario `S-YE2026L1` (05/11/2026), `S-YELATE2026` (16/12/2026, TS-32.1). `S-YE2026` của 7a nay dùng mức self của bộ sinh.
- **Frontend:** menu 5 tab Year-End (phía L1, mở trước khi chu kỳ đã sang Year-End), bảng "Điểm Year-End trước chuẩn hóa" ở tab Tổng kết, drawer "Trao đổi với HR" (menu 5 và menu 3), thẻ lọc Year-End ở danh sách menu 5, cờ "Thiếu L1 rating", nút sinh dữ liệu ở Demo tools.
- **Test:** `test_inc7_l1_score.py`, `test_inc7_l1_rating.py`, `test_inc7_l1_view_talk.py`, `test_inc7_l1_late_backup.py` (24 test); E2E `e2e/test_inc7_l1_yearend.py` (TS-10.2, TS-28.1). Sửa kỳ vọng cũ do 7b: 2025 nay Pre-Normalized (`test_inc5_reapply`, `test_inc5_seed_roles`, `test_inc6_joiner_lists`); 7a `test_inc7_self_view_files` (file L1, `talk_hr`, bản dở L1). `rtm --gate INC-7` 93/93.
- **Kiểm giao diện trên localhost** (dữ liệu `S-YE2026L1`, bằng chữ trang và JS): menu 5 của EMP-020 (thẻ Year-End, thanh hạn 30/11 · 15/12, Submit → Pre-Normalized, bảng điểm khớp Sample_Calculation từng dòng); menu 3 của EMP-027 (drawer trao đổi gửi được).
- **Review G4.7b lượt 1** (phiên Opus riêng, `docs/reviews/G4_7b_1_report.md`, soát oracle tính điểm + sau code, commit `258cfbd`): PASS có điều kiện, 0 Blocker / Major, 4 Minor, 1 Nit; reviewer tính tay độc lập khớp 7.758 / 5.634 / 7.49 / 7.50 / 7.704 / 7.62. Đã sửa cả 5: F1 nhắc trễ gửi Campus HR không đếm goal sheet của Campus HR + assert; F2 thêm assert nhắc ngày 0, +7, +14, không nhắc người không còn ai chờ, `NORMALIZATION_START` gửi đúng Corporate HR của campus và không gửi khi L1 Submit trước 01/12; F3 L1 xóa file trước Submit được, Campus HR không trao đổi trên goal sheet của chính mình (403); F4 ca tổng từ KRA làm tròn 4 chữ số khác tổng từ số lẻ (8.044359 ≠ 8.044362); F5 bỏ mã VIS-4 ở test bộ sinh. Không có Blocker / Major nên không cần recheck (luật reviewer).
- **Chưa làm:** BA lead xem demo; trả lời câu hỏi Calibration_Pool (mục "Câu hỏi mở chờ BA lead"); push.

## Ngày 01/12/2026: INC-8 Normalization pha 1, trước code (thành viên Quốc Hưng, branch `quochung`, chung PR #3)
- **Cho phép:** Quốc Hưng cho chạy cả quy trình INC-8 (01/12/2026); pha 1 = brief + test oracle cho lượt reviewer trước code (plan 0.5 mục 9). Mở phiên: doctor OK, drift OK (353 ref, 0 chờ), 406 test backend xanh.
- **Brief:** mục "INC-8" trong `docs/modules/INC-08_Normalization.md` (DoR): khái niệm (pool, mức gợi ý, áp mức / áp lại / mức riêng, Post Norm, cảnh báo, publish, đóng chu kỳ), ai thấy gì, màn hình (sample UI của BA lead chỉ tham khảo bố cục; bỏ Cost Summary, Additional Increment, Promotion, Increment Matrix vì không có gốc BR / docx), API, dữ liệu (migration mới cho 4 bảng đã có trong spec, không đổi `spec/`), golden pool thật, AC-n1 - AC-n10, chỗ tự diễn giải.
- **Test oracle (xfail strict tới pha 2):** `backend/tests/test_inc8_norm_oracle.py` (công thức, đọc thẳng sheet Normalization và Calibration_Pool: 70 ô tác động, 43 người, bảng 5 pool, phân bố trước / sau, làm tròn ra xa 0, 5B vẫn tính vào điểm TB) và `test_inc8_board_oracle.py` (API trên pool thật của `S-YELATE2026`: số người, điểm TB, mức gợi ý 5 pool; xem trước không ghi; C01 −15% → 6.5943 (2B), −5% rồi −10% → 6.9822, mức riêng 0% thắng mức pool; thiếu lý do 409; No Change C02).
- **Golden pool thật** (đề xuất reviewer G4.7b): C01 19 người, TB 6.581158 (sheet 6.760947: EMP-027, EMP-074 bị 5B ở TS-18.1), −15%; C02 6 người 5.6, 0%; C03 6 người 5.666667, −5%; C04 5 người 3.7 (EMP-059 thiếu L1 rating; đúng số tối thiểu 5 nên vẫn có gợi ý), +15%; C05 6 người 5.116667, +5%. Mức gợi ý 5 pool vẫn như sheet. EMP-023 thật đã tự đánh giá (5.0 như sheet), không bị 5B như review G4.7b ghi. Oracle công thức đã chạy thử với một bản cài đặt tham chiếu ở thư mục tạm (không đưa vào repo): 26/26 qua, nên số golden tự nhất quán.
- **Chưa làm:** lượt reviewer trước code (phiên Opus riêng); pha 2 (code) chờ Quốc Hưng nhắn sau lượt reviewer; push.
- **Lưu ý cho cả nhóm:** hai file oracle mang `pytestmark = xfail(strict=True)` để `check_all` vẫn xanh trên PR #3. Từ lượt sửa review G4.8 lượt 0, `tools/rtm.py` không tính marker trong file như vậy, nên RTM INC-8 ghi đúng **0 / 62** tới khi pha 2 bỏ xfail.
- **Review G4.8 lượt 0 trước code** (phiên Opus riêng, `docs/reviews/G4_8_0_precode_report.md`): PASS có điều kiện, 3 Major, 3 Minor, 4 Nit; reviewer tự viết `calc` tham chiếu (24/24 test công thức qua) và chạy lại scenario: 5 pool khớp golden. Đã sửa: F1 bỏ BR-34.2 (owner INC-7) khỏi marker oracle, `rtm --gate INC-7` lại 93/93; F2 test quyền: lấy `cycle_id` bằng Corporate HR, Campus HR và L1 bị 403 ở mọi `/pools` (kể cả danh sách); F3 `tools/rtm.py` bỏ qua file có `pytestmark = pytest.mark.xfail` (gate INC-1 - INC-7 không đổi); F4 brief ghi các vế pha 2 phải thêm test API (BR-25.1, TS-13.1, BR-27.1, BR-24.1, BR-28.1); F5 giữ nút ↑ ↓ trên Final Rating theo docx Bảng 41 (mỗi bước có lý do), thẻ mức thêm % lệch (`deviation`), phần bỏ dẫn docx Bảng 41 + Bảng 10 "Ngoài phạm vi"; F6 thêm AC cho BR-29.2 + DR-31 (publish chốt L1), BR-39.9, BR-13.4, DR-43; F7 sửa docstring EMP-023; F8 pool 0 người publish được; F9 guideline lưu phân số, nhập %, kiểm 0 … 100%, dung sai ≥ 0; F10 người Pre-Normalized có `pct` / `post_*` = null dù pool đã có mức. Chưa code pha 2; chờ reviewer recheck.

## Việc tiếp theo (theo thứ tự)
1. INC-3: reviewer G4.3 xong, recheck PASS; Q1 thành CR-011 (xong, đã stamp bản 15); Q2 và góp ý 2.1 thành CR-012 (xong); góp ý giao diện thành CR-013 (xong); ý #8 và form template thành CR-014 (xong, docx / xlsx về bản 16); 6 ý tiếp theo thành CR-015 (xong, xlsx bản 16.1); 4 ý về bảng thành CR-016 (xong). Reviewer CR-015 + CR-016 (session mới): PASS có điều kiện, F1 Major đã sửa và recheck đóng; đã stamp 19 ref drift từng ref (decision 0016 A5), DRIFT OK. Q1, Q2 của review bro đã chốt (decision 0017) → CR-017. Chờ bro: xem demo (bản web hoặc `docs/demo/INC-3/demo_script.md`). Bro cho phép thì mới mở INC-4 ở session mới; snapshot `G4.3` khi đóng gate.
2. INC-2 → INC-9 theo plan 0.5 (mỗi increment một session mới; viết acceptance criteria vào brief trước, gồm dữ liệu mẫu phải nạp; màn hình theo `docs/design/06_UI_Standard.md`, tự kiểm checklist mục 10). Tối 19/11 bro ngồi review 2 - 3 increment.
   - Nhớ khi làm: INC-3 chặn KPI Number có "Cộng dồn trong năm" = Y (BR-42.3, TS-29.2) và KPI Number chiều Lower (BR-42.4, TS-29.3). INC-5 bỏ goal sheet của Campus HR khỏi phạm vi Campus HR (BR-36.9, TS-37.1), làm một chỗ ở lớp scope như `own_appraisal`.
3. Mỗi lần mở session: chạy lại `doctor`, `check_drift`, toàn bộ test trước khi sửa gì.

Lịch từng ngày tới 22/11: plan 0.5 mục 6.1.

## Câu hỏi mở chờ BA lead
- **Review G4.8 lượt 0 (01/12/2026), INC-8 trước code; đang làm theo đề xuất, BA lead xác nhận khi xem demo:**
  - Q1: điểm chuẩn hóa mẫu lấy từ dữ liệu thật của scenario, không lấy nguyên sheet Calibration_Pool. Ví dụ pool C01: sheet ghi điểm trung bình 6.76, nhưng EMP-027 và EMP-074 bị tính 5B phần tự đánh giá ở TS-18.1 nên thật là 6.58; pool C04 thiếu EMP-059 (chưa có L1 đánh giá) nên còn 5 người. Mức gợi ý cả 5 pool vẫn như sheet (−15 / 0 / −5 / +15 / +5). Đề xuất: đồng ý.
  - Q2: bảng người ở menu 4 giữ nút ↑ ↓ trên Final Rating như docx Bảng 41; mỗi lần bấm đổi mức riêng của người đó một bước và phải ghi lý do. Ví dụ hạ EMP-022 từ −15% về −10% thì hiện ô lý do. Đề xuất: giữ ↑ ↓.
  - Q3: sau publish, L1 và Campus HR có thấy điểm sau chuẩn hóa dạng số lẻ không (ví dụ EMP-022: 6.5943 cạnh 2B)? Họ đã thấy điểm trước 7.758 nên không lộ thêm. Đề xuất: cho thấy.
  - Q4: menu 4 có thêm tab "Lịch sử chuẩn hóa" (các vòng áp mức của pool, ai áp, lý do), dù Menu_Structure ghi menu 4 là một màn hình. Đề xuất: giữ, không thêm menu.
- **Review G4.7b (01/12/2026), dữ liệu cho INC-8:** sheet Calibration_Pool ghi điểm cho EMP-027 = 10, EMP-074 = 7.4, EMP-023 = 5.0, EMP-059 = 7.3, nhưng các TS làm EMP-027, EMP-074 bị 5B (TS-18.1, tối đa 7.3), EMP-023 bị 5B (`S-YE2026L1`), EMP-059 thiếu L1 rating (TS-32.1, không vào pool). Nên ở `S-YELATE2026` pool C01 / C04 không đúng số người và điểm trung bình như sheet (mức gợi ý C01 −15%, C04 tính nhẩm vẫn không đổi). Đề xuất (đang làm theo, ghi ở "Chỗ tự diễn giải" brief INC-07): giữ TS; sheet chỉ là điểm đích cho người tự đánh giá đủ; golden INC-8 tính từ pool thật của scenario. Không sửa sheet. INC-8 pha 1 (01/12) đã làm theo: golden ở brief INC-08 mục "Dữ liệu"; thật ra chỉ EMP-027, EMP-074 (C01) và EMP-059 (C04) khác sheet, mức gợi ý 5 pool không đổi.
- **Review CR-015 Q1, Q2 (20/11):** đã chốt (decision 0017): scenario ghi tên người đóng vai → CR-017; Mô tả chu kỳ sửa được trừ khi Closed (giữ như cũ).
- **G4.3 Q1 (19/11):** đã chốt (decision 0011 A1) → CR-011, rubric chung của template.
- **G4.3 Q2 (19/11):** đã chốt (decision 0012 A1) → CR-012 phần A, BR-42.4: KPI Number chỉ chiều Higher; KPI càng thấp càng tốt dùng Percentage.
- G4.3 F7: đã sửa ở xlsx bản 15 (Data_Dictionary `Template | designation_codes` ghi BR-14).
- Không còn điểm nghiệp vụ chờ chốt (G4.2 Q1 đã chốt 18/11, decision 0010). Giao diện CR-008 bro đã duyệt (lượt 6); câu Q1 - Q3 của reviewer CR008_1 bro đã chốt (decision 0009 mục Q). H3 (docx còn ghi app demo do Huy làm): không sửa nếu bro không bảo.
- Đã chốt ngày 18/11: CR004_2 Q1, Q2 (decision 0009 mục O); J3, J5, Q1 của reviewer, số ngày gia hạn tự đánh giá lấy từ Appraisal Policy (decision 0009 mục L).
- Đã chốt: F1 - F3 (decision 0009 mục G); Q-01 - Q-24 (decision 0007).

## Mâu thuẫn nguồn
- **Đã chốt (G4.3 Q1, decision 0011 A1):** Rubric_Custom (4 KPI) đúng; TS-05.1, BR-06, docx 6.3 viết lại theo rubric chung ở bản 15 (CR-011).
- Đã giải hết ở v9.3 (Q-04, Q-06, Q-09, Q-16, Calibration_Pool EMP-022).
- INC-1: `docs/design/03_Screens_API.md` còn ghi "Corporate HR tạo / sửa department" và `POST/PATCH /departments`, `/designations` (trước Q-11). Đã sửa theo decision 0007 (thứ bậc cao hơn); không phải quyết định nghiệp vụ mới.
- Còn ghi chú: Status_Catalog không có New → Revoked, BR-41.4 có; theo BR (thứ bậc cao hơn), đã ghi ở `statuses.yaml`.
- Kiểu điểm: Data_Dictionary ghi Decimal(6,4); prototype lưu Numeric(12,6) để giữ số lẻ (ADR-09), hiển thị 4 chữ số.

## Quyết định
- 0000 baseline v9.2; 0001 - 0004 nghiệp vụ v9; 0006 cách làm prototype; **0007** Q-01 - Q-24, reviewer, tổ chức code; **0008** chốt sau review INC-1 (phạm vi xem của HQ, chặn ở 8.3, Reports To ở 7.2); **0009** chốt sau audit và sau demo INC-1 (`docs/decisions/`; không có số 0005).

## Môi trường
- Python 3.12.2, Node v24.22.2, npm 11.19.1, PostgreSQL 18.6 (ICU vi-VN, Asia/Ho_Chi_Minh), Python Playwright 1.64.1 + Edge.
- Lệnh: `python scripts/doctor.py`; `. scripts/env.ps1`; `scripts/db-start.ps1` / `db-stop.ps1`; `python scripts/check_all.py`; `python scripts/snapshot.py <tên>`; `python tools/snapdiff.py [A] [B] [--diff]`; `python tools/extract_raw.py`.
- **Chạy app không cần IDE:** double-click `Chạy Demo PMS.bat` (gốc thư mục dự án): bật DB, backend, frontend, mở trình duyệt mặc định; đóng mọi tab localhost (hoặc đóng cửa sổ đen) thì tự tắt cả 3 sau khoảng 10 giây. DB đã chạy sẵn trước đó thì launcher không tắt DB. Log ở `D:\DevTools\runlogs`. Mật khẩu demo ở `backend/.env`.
- Bật DB qua công cụ của AI: `Start-Process` gọi `pg_ctl ... start` và **không kèm `-Wait`** (kèm `-Wait` thì lệnh treo vì nó chờ cả tiến trình Postgres); kiểm bằng `pg_ctl status` ở lệnh sau.
- Chạy app kiểu dev (có reload): `scripts/db-start.ps1` → `scripts/dev.ps1` → http://localhost:5173.
- Build tài liệu: `_build_scripts` (patch → cat build_*.py → build → Excel recalc → copy). Bản trước: `v91bak/`, `v92cbak/`, `v92dbak/` (v9.2, có `out/`).

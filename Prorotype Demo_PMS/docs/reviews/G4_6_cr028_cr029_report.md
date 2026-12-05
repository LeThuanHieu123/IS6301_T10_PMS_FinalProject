# G4.6 Review INC-6 sau CR-028 (3 vòng) và CR-029 (gồm vòng 2) | 05/12/2026 | Thẩm định viên PMS (Opus, session mới)

- **Phạm vi:**
  - Quyết định 0031 mục B, C, E, F; quyết định 0032 toàn bộ (C1 - C6, E).
  - CR-028 mục 1 - 9, 11, 12; CR-029 toàn bộ, gồm mục 5 "Vòng 2".
  - Code: `snapdiff 20261203-225900_before-CR-028` → bản hiện tại (26 file mới, 77 file sửa, kể cả spec / docs). Bản hiện tại trùng khít `after-CR-029b` (0 file khác).
- **Máy kiểm:** `PMS_DB=review python scripts/check_all.py --gate INC-6` → **CHECK_ALL: OK**.
  - doctor OK; drift OK (353 ref, 0 chờ duyệt; 4 WARN "stamp without ref" Role_Permission có từ trước); briefs, backend tests, lint, typecheck, api client, ERD, số dòng (mọi file ≤ 300), changelog OK.
  - E2E 87 / 87 (17 phút 25 giây); RTM INC-6 59 / 59, INC-1 - INC-5 đủ.
- **Probe:** file nháp ngoài dự án, DB `pms_review`; tính tay bằng phân số (`fractions`), không dùng `score.py`.

## 1. Kết luận
- **PASS.** Không có Blocker / Major.
- Công thức mức Mid-Year đúng BR-20.2 / BR-21.1 và tỷ lệ 30 : 70 của POL-2026. Tính tay 3 goal sheet khớp API ở cả 4 người xem.
- "Ai thấy gì" đúng BR-36.7 / BR-47.3 / 0032 C3, C5, kể cả trong JSON thô: không rò mức L1 trước khi L1 Submit.
- Giao diện vòng 2 đúng ở cả 3 menu.
- Còn 2 Minor (một vế chưa có test, nguyên nhân test chập chờn INC-4) và 1 Nit. Không cần recheck.

## 2. Phát hiện

### F1 · Minor · Bỏ KPI trọng số 0 khỏi Kết quả Mid-Year chưa có test
- **Chỗ:** `backend/app/services/midyear/result.py:57`; `backend/tests/test_inc6_cr029_result.py` (cả file).
- **Bằng chứng:** gỡ thử dòng lọc (`lines = list(lines)`) trên bản chép ngoài dự án thì 9 / 9 test CR-028 / CR-029 vẫn xanh. Dữ liệu mẫu 2026 không có dòng mục tiêu nào trọng số 0 (đếm sau S-MY2026: 0 dòng), nên E2E cũng không chạm tới.
- **Vấn đề:** BR-02.5 / DR-10 nói KPI trọng số 0 không đánh giá. Nếu dòng lọc bị xóa hoặc sửa sai, chỉ cần một KPI trọng số 0 là `_both` không bao giờ thấy "đủ mức mọi KPI". Khi đó khối "Mức tổng Mid-Year" ghi mãi "Có kết quả khi cả hai bên đã Submit", dù hai bên đã Submit.
  - Ví dụ: Campus HR C01 đặt VB-04 của Cao Minh Quân (GS-2026-022) về 0%. Sau S-MYCLOSE2026 khối của Quân vẫn phải hiện 3A "Đạt kỳ vọng"; hiện chưa test nào giữ điều này.
- **Đề xuất sửa:** thêm một test đơn vị cho `result.view` với một dòng KPI trọng số 0 chưa có mức. Kết quả phải vẫn có mức tổng, và KRA chỉ có KPI 0% không phá mức KRA khác.

### F2 · Minor · Nguyên nhân test chập chờn INC-4 `test_ts07_1_rejected_then_sent_again_and_approved`
- **Chỗ:** `e2e/test_inc4_campus.py:83-84`.
- **Bằng chứng:**
  - Dòng 83 bấm "Gửi duyệt" trong hộp xác nhận lần gửi thứ hai (REQ-002).
  - Dòng 84 gọi ngay `login(CHR_012, '/library/requests/REQ-002')`, tức `page.goto('/')` rồi mở REQ-002, không chờ gì.
  - Lần gửi thứ nhất (dòng 69 - 70) có chờ `badge(page, 'Waiting Approval')`; lần thứ hai thì không.
  - Cả thư mục `e2e/` chỉ chỗ này bấm một nút ghi dữ liệu rồi đổi người dùng ngay (soát bằng grep).
- **Vấn đề:** hai đường cùng làm test đỏ, tùy máy nhanh hay chậm.
  - Trình duyệt rời trang khi lệnh POST tạo REQ-002 có thể chưa gửi đi, nên yêu cầu không được tạo.
  - Lệnh POST đã tới backend nhưng chưa commit lúc Corporate HR (EMP-012) mở `/library/requests/REQ-002`, nên trang báo không có, rồi `get_by_role('button', name='Duyệt')` hết giờ chờ.
  - Lần chạy check_all này test qua. CR-028 mục 12.5 ghi một lần đỏ giữa chừng, chạy riêng thì qua: đúng kiểu đua giờ này.
- **Đề xuất sửa (không tự sửa):** sau dòng 83 thêm `badge(page, 'Waiting Approval')` giống dòng 70, trước khi đổi người. Cách khác: chờ hộp xác nhận đóng và có thông báo gửi thành công.

### F3 · Nit · Test backend CR-029 cho mọi KPI cùng một mức
- **Chỗ:** `backend/tests/test_inc6_cr029_result.py:17-27` (`_all(b, level)`).
- **Bằng chứng:**
  - Test qua API chỉ dùng "mọi KPI 3A / mọi KPI 4B", nên không thử trọng số KPI trong KRA và trọng số KRA.
  - Gỡ thử "cộng tổng từ mức KRA đã làm tròn" (M1) chỉ bị test công thức một KPI (`3,9`) bắt.
  - E2E `e2e/test_inc6_cr029_result.py:26-27` có kiểm số thật (KRA-04 4A, KRA-09 3A của GS-2026-022) nhưng chạy chậm và chỉ một goal sheet.
- **Đề xuất sửa:** thêm một test thuần `score.compute` / `result.view` với dữ liệu GS-2026-022 sau S-MYCLOSE2026 (tổng 6,222 → 3A; KRA-09 tự 3A, L1 2B → 3A). Thêm một KRA mà mức kết quả khác mức làm tròn của một bên, vd KRA-09 của GS-2026-019: tự 3B (4,6), L1 4A (4,2) → 4A (4,32).

## 3. Câu hỏi cho BA lead
- Không có câu hỏi mới. C5 (L1 đang đánh giá đã thấy mức kết quả) và C6 BA lead đã giữ ở 0032 mục E; code làm đúng như vậy.

## 4. Đã kiểm tra mà không thấy lỗi

### Công thức (0032 C1, C2; BR-20.2, BR-21.1, BR-33.2)
- **`score.py` trùng nguyên văn nhánh `quochung`:**
  - `gh api repos/…/git/trees/quochung` cho `Prorotype Demo_PMS/backend/app/services/rating/score.py` sha `7ef1dcd68f95ca115c2946f10b62d92fa649c3dd`.
  - `git hash-object` file trong dự án cho cùng sha.
- **Decimal và làm tròn:** Decimal ở mọi bước. Mỗi tầng (KPI, KRA, tổng) làm tròn 6 chữ số half-up, rồi half-up ra mức. Tổng cộng từ điểm KRA thô, không từ mức đã làm tròn. Tỷ lệ đọc từ policy chốt vào chu kỳ (`result.weights`), không gõ cứng.
- **Tính tay sau S-MYCLOSE2026 (01/08/2026), khớp API:**
  - **GS-2026-022, Cao Minh Quân:**
    - KRA-01: tự 6,0 → 3A; L1 6,4 → 3A; kết quả 6,28 → 3A.
    - KRA-02, KRA-03: 6,6 → 2B ở cả ba cột.
    - KRA-04 (chỉ COM-03): tự 3A, L1 4B; 0,3 × 6 + 0,7 × 3 = 3,9 → 4A.
    - KRA-09: tự 6,2 → 3A; L1 6,6 → 2B; kết quả 6,48 → 3A.
    - Tổng: tự 6,32 → 3A, L1 6,18 → 3A, kết quả 6,222 → **3A "Đạt kỳ vọng"**.
  - **GS-2026-019, Mai Thị Diễm:** KRA-09 tự 4,6 → 3B, L1 4,2 → 4A, kết quả 4,32 → 4A (mức kết quả khác mức làm tròn của bên tự đánh giá). Tổng 4,152 → **4A "Đạt một phần"**.
  - **GS-2026-047:** tổng 6,556 → **2B "Vượt kỳ vọng"**.
  - Trên server: GS-2026-021 (Tô Thị Nhung) tự 3B, L1 3A → 3A.
- **Không lưu gì, không chạm Year-End (BR-33.2):** `result.py` chỉ đọc. Đọc block không làm đổi revision (test). Không chỗ nào ghi vào điểm Year-End.
- **Payload:** `result` chỉ có `kras`, `self_level`, `l1_level`, `level`, `label`, `self_weight`, `l1_weight`. Mỗi KRA chỉ có mã, tên, trọng số và 3 mức. Không có điểm số lẻ.

### Ai thấy gì (BR-36.7, BR-47.3, 0032 C3, C5)
- **Sau S-MYCLOSE2026:** nhân viên, L1, Campus HR C01, Corporate HR cùng thấy đủ cả ba cột. Campus HR C01 mở GS-2026-047 (C03) bị 403 PM-17, đúng phạm vi.
- **L1 chấm dở, xem JSON thô (S-MY2026):** L1 của GS-2026-020 lưu nháp mọi KPI 1A, achievement 987,6543, nhận xét "L1NOTE-XYZ".
  - L1 thấy mức kết quả 1B (C5).
  - Nhân viên và Corporate HR: `l1_level`, `level`, mức L1 từng KRA, `l1` từng KPI, `summary.l1`, `counts.l1` đều `null`. Chuỗi "987.6543" và "L1NOTE-XYZ" không có trong JSON.
- **L1 không Submit trước nhân viên (statuses.yaml):** `submit_my_l1` chỉ đi từ MY Self-Rated, nên không có ca nhân viên thấy "mức tổng" ghép từ bản nháp chưa Submit của mình.

### Giao diện vòng 2 (0032 E1, E2)
- Kiểm trên server tạm `pms_review` (8011 / 5181) bằng JS, không chụp ảnh.
- **E1, khối "Mức tổng Mid-Year":**
  - Nền `rgb(55, 48, 163)` Indigo đặc, viền 2 px.
  - Tương phản: chữ trắng 9,93 : 1; trắng 90 % và icon 8,39 : 1; chip tên mức 9,93 : 1; khối so với nền trang 9,16 : 1.
  - Mức to 36 px. Không cuộn ngang.
- **E2, thanh "Hạn đánh giá Mid-Year":**
  - Đứng trên `ReviewStepper` ở menu 6 (EMP-047), menu 5 (EMP-020 xem GS-2026-021, GS-2026-023) và tab Mid-Year của menu 3 (EMP-027 xem GS-2026-021).
  - Ở GS-2026-023 thứ tự là: thanh hạn → khung bước → thẻ "Tiến độ đánh giá".
  - X đóng được. Nút icon "Xem hạn Mid-Year" (44 px, không chữ, `aria-label`, cách nút chọn giai đoạn 8 px) mở lại và thanh vẫn đứng đầu. Ở menu 3, nút nằm dưới khung bước như CR-028 mục 12.3 ghi.

### CR-028 vòng 1 - 3 và hồi quy
- **Tổng kết bắt buộc (B2, C1, C2):**
  - Submit báo chung KPI và ô trống một lần. Mã `BR-47.1` khi chỉ thiếu ô. Lưu nháp vẫn được.
  - Ô chỉ có dấu cách bị cắt khi lưu, nên tính là trống.
  - BR-47.1 bản 24 / 25 khớp code.
- **Các mục giao diện có E2E riêng và qua:** B1, B3 - B9, E3, E5, E6, F1 - F4 (`test_inc6_cr028_ui.py`, `cr028b`, `cr028c`, `cr029_result`, `cr029b`).
- **Không hồi quy INC-1 - INC-5:** check_all chạy đủ backend và 87 E2E, gồm INC-1 - INC-5.

### Test có bắt lỗi thật (gỡ thử trên bản chép ngoài dự án)
- 11 lần gỡ, 9 lần test đỏ:
  - cộng tổng từ mức KRA đã làm tròn;
  - đảo tỷ lệ Self : L1;
  - bỏ tỷ lệ policy (50 : 50);
  - bỏ bước làm tròn 6 chữ số;
  - làm tròn mức KRA xuống;
  - hiện mức kết quả khi người xem chỉ thấy một bên;
  - mức KRA khi còn KPI chưa có mức;
  - mức tổng một bên khi còn KPI trống;
  - Submit bỏ qua ô Tổng kết trống.
- Còn xanh: lọc trọng số 0 (F1); ô chỉ có dấu cách (không phải lỗ hổng, vì `summary.save` đã cắt dấu cách).

### Luật code
- Mọi file ≤ 300 dòng.
- Tính mức chỉ ở backend. `LevelResultCard` / `LevelResultTable` chỉ hiện.
- `editing` lấy từ `allowed_actions`.
- Dùng lại `DataTable`, `ListPanel`, `LevelChip`, `WeightPill`, `NoticeBanner`, `StatusTabs`, tooltip có sẵn.
- Tên tiếng Việt của mức đọc từ sheet Rating_Scale, không gõ tay.

## 5. Ghi chú quy trình
- Lần chạy thử đầu tiên ở bản chép ngoài dự án, mình quên đặt `PMS_DB=review`. `tests/conftest.py` tự chọn `pms_test`, chạy `DROP SCHEMA` rồi dừng vì thiếu thư mục alembic.
- Mình đã dựng lại `pms_test` bằng `reset_demo()`, đúng như mọi lượt test tự làm lúc bắt đầu (01/01/2026, 1.247 dòng seed). Không đụng `pms_proto`.
- Lượt test kế tiếp trên `pms_test` vẫn tự dựng lại từ đầu, nên không mất gì. Báo ở đây cho minh bạch.
- Server tạm (8011 / 5181) đã tắt; Postgres 5432 vẫn chạy.
- F1 - F3 đã sửa ở CR-029 vòng 3 (05/12/2026, `docs/change_requests/CR-029.md` mục 6; F1 theo luật v26: CHECK trên `goal_line` và KPI 0% bị chặn khi lưu template / bản campus).

## 6. Tóm tắt
- **Kết luận:** PASS.
- **Phát hiện:** Blocker 0, Major 0, Minor 2 (F1 test trọng số 0, F2 nguyên nhân test chập chờn INC-4), Nit 1 (F3).
- **check_all --gate INC-6:** OK (E2E 87 / 87, RTM INC-6 59 / 59, drift 353 ref OK).

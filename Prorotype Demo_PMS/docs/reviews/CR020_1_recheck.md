# CR020_1 recheck: CR-020 sau khi sửa (chỉ Blocker / Major) | 28/11/2026 | Thẩm định viên PMS (Opus, session riêng)

Phạm vi: F1, F2 của `CR020_1_report.md` và phần sửa đi kèm. Nguồn: decision 0023 (B1 - B3), `CR-020.md` mục E, docx / xlsx bản 19 (BR-39, mục 5.2 E, mục 8 dòng 48, TS-41). Diff `after-CR-020` → `after-CR-020-review`: 6 file mới, 42 file sửa; thư mục hiện tại = `after-CR-020-review`. Chạy trên `PMS_DB=review`, có probe riêng (file nháp ngoài dự án).

## 1. Kết luận

**PASS.** F1, F2 đã đóng. Không còn Blocker / Major. Phần sửa sinh 1 Minor, 3 Nit (mục 3), không bắt sửa.

## 2. F1, F2

| # | Đã sửa? | Bằng chứng |
|---|---|---|
| F1 (Major): template chưa Apply tới ngày khóa thì người của nó mất cả năm | **Có** | **Code:** `campus/campus_actions.py:50` `_first_apply_lock`: template chưa có bản đang dùng thì cả 3 nút Apply bấm được tới hết `my_close_date`; sau đó chặn DR-24; đã có bản đang dùng thì vẫn chặn BR-39.6. Lần Apply đầu chỉ giao người chưa có goal sheet hoặc đang Exception (`goal/assign.plan`), không đụng goal sheet đã giao, đúng lý do của B1.<br>**Probe C03 quên TPL-NAS** (14/01 Apply mọi template khác): 15/06 TPL-NAS còn nút `apply`, TPL-TCH bị chặn BR-39.6. **31/07** Apply được, EMP-050, EMP-077 Assigned, hạn 31/07. 01/08 C05 TPL-NAS bị chặn DR-24 (test).<br>**Nhắc Apply:** `TEMPLATE_APPLY_REMINDER` có ở catalog, seed, migration (8.4 có 21 loại). Campus HR C03 (EMP-050, EMP-077) nhận ngày 25/02, 28/02, 07/03, 14/03, nội dung đúng ví dụ B2: "Còn 2 nhân viên ở C03 … TPL-NAS (2). Bấm Apply ở menu 2.2 (tới hết 31/07/2026)."<br>**Dải báo 2.2:** API `waiting` của Campus HR C03 = TPL-NAS (2), vẫn hiện ngày 15/06; Corporate HR trống. Trang template có dòng "lần Apply đầu vẫn bấm được tới hết ngày đóng Mid-Year" (`CampusActions.tsx`, chỉ khi `allowed_actions` có Apply).<br>**Menu 3:** 15/06 dòng "Chưa giao" của EMP-050, câu ghi chú bảo bấm Apply (đúng, vì còn bấm được). Từ 01/08 dòng thành **"Không được giao"**, lý do BR-13.3 / DR-24, không có chữ "bấm Apply". Dải báo menu 3 chỉ đếm dòng "Chưa giao".<br>**Test:** `test_inc4_cr020_review.py::test_first_apply_…`, `test_inc5_cr020_review.py::test_ts41_1_…` (TS-41.1), `::test_after_the_mid_year_close_…`. Bỏ phần sửa thì 3 test này đỏ. RTM BR-39.11, BR-39.12, TS-41.1 có test. |
| F2 (Major): nâng DB bản 18 giữ Approved với nghĩa cũ | **Có** | **Code:** migration `g0200a1b2c3d` `upgrade()`: dòng Approved có bản đang dùng thành Applied; nhãn ", Approved)" thành ", Applied)"; thêm 3 loại thông báo khi bảng đã có dữ liệu. `alembic/env.py` nhận kết nối của test, chạy trong transaction rồi rollback.<br>**Probe** (dữ liệu `campus_2026`, downgrade về `f0500a1b2c3d`, đặt TPL-TCH C02, TPL-AST C04 = Approved, nhãn "TPL-TCH v1 (C02, Approved)", 18 loại thông báo, rồi upgrade): 2 dòng thành Applied, gắn CYC-2026; không còn nhãn "Approved)"; 21 loại thông báo. Campus HR C02 mở TPL-TCH: `approved_request` = trống, `allowed_actions` = propose, apply_original (hết "Apply bản đã duyệt" REQ-001). Nhãn 2025 "(C02, dữ liệu 2025)" không đổi.<br>**Test:** `test_upgrade_of_a_v18_database_turns_approved_into_applied`; bỏ 2 lệnh UPDATE thì đỏ. Probe chạy sau test vẫn đúng: rollback không làm hỏng DB.<br>**DB demo** (không đụng `pms_proto`): bản ghi web `frontend/web-demo/out/data.json` lúc 11:00 cho thấy 8.4 có 21 loại, TPL-TCH C02 Applied, nhãn "(C02, Applied)". |

**Máy** (`check_all --gate INC-5`, `PMS_DB=review`): file size, doctor, briefs, backend test, lint, E2E 44 / 44, typecheck, api client, ERD, changelog: OK. RTM INC-4 66 / 66, INC-5 58 / 58. Chỉ drift FAIL (59 ref chờ stamp, dự kiến, không tính).

## 3. Finding mới (do phần sửa gây ra)

Không có Blocker / Major.

| # | Mức | Vị trí | Vấn đề | Đề xuất |
|---|---|---|---|---|
| N1 | Minor | `goal/list_view.py:89` (`'card': PENDING`); `GoalSheetList.tsx:31-32` | Sau 31/07, dòng "Không được giao" vẫn mang thẻ `pending`. Thẻ "Chưa giao - Trùng" đếm cả người không còn cách nào giao. Thẻ "Tất cả nhân viên" (gợi ý "đủ điều kiện nhận mục tiêu trong chu kỳ") đếm cả người vào sau 31/07. Ví dụ `test_inc5_joiner`: EMP-081 có tài khoản 06/08, BR-13.3 nói không thuộc chu kỳ 2026, nhưng vẫn là một dòng và được đếm ở cả 2 thẻ. Campus HR C03 sẽ tưởng còn việc phải làm. | Không đếm dòng "Không được giao" vào thẻ "Chưa giao - Trùng" (thẻ riêng hoặc không gắn thẻ); sửa gợi ý của thẻ "Tất cả nhân viên". |
| N2 | Nit | spec BR-39.11; xlsx BR-39; docx 5.2 E ("hạn nhắc = ngày giao + 7 ngày") | Thiếu "không quá 31/07" như BR-13.2. Code chặn trần đúng: Apply 31/07 thì hạn 31/07, không phải 07/08. | Lần build sau thêm "(không quá ngày đóng Mid-Year, BR-13.2)". |
| N3 | Nit | `CampusActions.tsx:93` | Sau 31/07, trang TPL-NAS của C05 chỉ hiện câu BR-39.6 của nút gửi duyệt. Không nói lý do DR-24, cũng không nói người của template này đã thành "Không được giao". | Khi `blocked.apply` là DR-24 thì hiện câu đó. |
| N4 | Nit | migration `g0200a1b2c3d` | Sửa thẳng file migration đã chạy, không thêm revision mới. DB nào đã ở bản `g0200` cũ thì không nhận phần sửa. Hiện không ảnh hưởng: `pms_test`, `pms_review` dựng lại mỗi lần test; `pms_proto` đã đúng (mục 2). | Không cần làm gì lúc này; lần sau thêm revision mới. |

## 4. Ghi chú

- Không soát lại F3 - F6 (Minor / Nit). Chỉ thấy khi đọc diff: F3 (`assign.no_template_to`) và F5 (History ghi "(CYC-2026)") đã có test.
- Giao diện: soát qua code và E2E 44 / 44, không mở trình duyệt.
- BR-43.6 (nộp thay hết 31/07) thuộc INC-6: probe 01/08 goal sheet EMP-050, EMP-077 còn Assigned là đúng phạm vi INC-5.

# G4.6 recheck: INC-6 sau khi sửa (F1 Major, kèm F2 - F5) | 28/11/2026 | Thẩm định viên PMS (Opus, cùng session với G4_6_report)

Phạm vi: F1 (Major) của `G4_6_report.md`, xem thêm F2 - F5; snapdiff `after-INC-6` → `after-G4.6-fixes` (1 file mới là báo cáo G4.6, 7 file sửa: `sync.py`, 3 file test INC-6, brief INC-06, CHANGELOG, `web-demo/out/data.json`; hiện tại không khác snapshot). Chạy trên `PMS_DB=review`, kèm probe (file nháp ngoài dự án).

## 1. Kết luận
**PASS.** F1 đã đóng, không còn Blocker / Major. F2, F4, F5 đóng; F3 đóng (ghi chú ở mục 3). F6 để INC-7 như đã đề xuất. `check_all --gate INC-6`: mọi bước OK (E2E 51 passed, RTM INC-6 45/45) trừ `drift`, vẫn đúng 1 mục `physical_overrides.yaml` chờ stamp; ý kiến của mình giữ như báo cáo trước: **đồng ý stamp**, chờ BA lead.

## 2. F1 (Major): PASS
- **Code:** `services/midyear/sync.py` gom các goal sheet có ít nhất một ô được ghi (`changed`), sau vòng lặp tăng `revision` đúng một lần mỗi goal sheet. Đồng bộ mà không có số mới thì không tăng. Frontend không đổi; vì revision nay đổi, `useSideDraft` tự nạp lại bản nháp khi trang lấy dữ liệu mới, nên quay lại menu 6 sau Đồng bộ thấy số mới.
- **Test mới** `test_inc6_self_rating.py::test_a_page_opened_before_the_sync_cannot_wipe_the_number`: mở block (COM-03 trống) → đồng bộ 15 giờ → Lưu nháp bằng revision cũ: 409 `DR-05`; COM-03 vẫn 15, cờ N; tải lại thấy 15 và revision lớn hơn.
- **Probe:**
  - Gỡ phần tăng revision (thay `sync.run` bằng bản của `after-INC-6`): test mới đỏ (AssertionError).
  - Đồng bộ lần hai khi không có số mới: `{'self': 0, 'l1': 0}`, revision không đổi.
  - Chạy lại đúng probe của lượt trước: revision 2 → 3 sau Đồng bộ; Lưu nháp bằng trang cũ → **409** (trước: 200); COM-03 giữ 15, cờ N; đồng bộ 16 giờ sau đó vào được ô (16, cờ N).
- Ghi chú (không chặn): câu báo DR-05 hiện ghi "ví dụ vừa được áp lại theo bản template mới"; ở Mid-Year nguyên nhân thường là Đồng bộ. Có thể đổi thành "vừa được đổi (ví dụ áp lại template, đồng bộ số từ hệ thống ngoài)" khi tiện.

## 3. F2 - F5
- **F2 (Minor): PASS.** `test_an_exception_goal_sheet_stays_exception_at_the_close`: dữ liệu TS-08, EMP-047 C03 Exception "trùng template" qua 01/08 vẫn Exception, không cờ, không người nộp, không dòng History `date_my_close`; EMP-048 cùng campus thành MY Completed. Thêm Exception vào danh sách đóng thì test này đỏ.
- **F3 (Minor): PASS, có ghi chú.** `test_no_mid_year_reminder_after_the_close_even_with_a_late_schedule`: lịch 8.4 có ngày sau 31/07 (nhắc L1 15/07 + 20 = 04/08, tự đánh giá 20/06 + 45 = 04/08); chạy tới 05/08 thì nhắc L1 chỉ có 12/07, 15/07, 22/07 và không nhắc tự đánh giá nào sau 31/07. Probe: chỉ gỡ điều kiện `my_close_date >= day` thì test vẫn xanh. Lý do: job đóng Mid-Year (thứ tự 20) chạy trước job nhắc (thứ tự 40) và đã đưa mọi goal sheet ra khỏi Assigned / Goal Submitted / MY Self-Rated từ 01/08, nên không còn ai để nhắc. Như vậy có hai lớp chặn, và hành vi AC-10 nay có test. Ở báo cáo trước mình viết "chỉ còn đúng một dòng code giữ cho không gửi"; câu đó nói quá, vì job đóng cũng chặn. Không cần sửa thêm.
- **F4 (Nit): PASS.** `test_inc6_comments.py` đọc lại status của EMP-039 sau 4 comment: vẫn Goal Submitted.
- **F5 (Nit): PASS.** Brief INC-06 mục API: `GET /team-review` → `{cycles, cycle, rows}`, mỗi dòng có `card`, thao tác chỉ có Xem chi tiết; khớp `services/midyear/lists.py`.

## 4. Đã kiểm tra mà không thấy lỗi
- Tăng revision lúc Đồng bộ không ảnh hưởng luồng khác: comment và file không đổi revision (bản nháp đang gõ không bị nạp lại); Submit, job đóng và áp lại vẫn tăng như trước; một goal sheet có nhiều KPI được ghi chỉ tăng một lần.
- Backend tests, lint, E2E, typecheck, api client, ERD, RTM, changelog: xanh ở lượt này. WARN "stamp without ref … SP7#PM-29" có từ trước, không thuộc INC-6.

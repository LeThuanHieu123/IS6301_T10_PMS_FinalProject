# G4.3 recheck: INC-3 sau khi sửa (chỉ Blocker / Major và mục chặn gate) | 19/11/2026 | Thẩm định viên PMS (Opus)

Phạm vi: F1 (Major) và F2 (chặn gate) của `G4_3_report.md`; snapdiff `after-INC-3` → `after-G4.3-fixes` (2 file mới, 16 file sửa; hiện tại không khác snapshot). Chạy trên `PMS_DB=review`, kèm lại các probe của lượt trước (scratch, không ghi vào dự án).

## 1. Kết luận

**PASS.** F1 và F2 đã đóng. Không còn Blocker / Major. `check_all --gate INC-3` xanh hết.

## 2. F1 (Major): PASS

- **Code:**
  - `services/template/rubric.py` (`refresh_defaults_for_kpi`): chỉ tính lại range khi cả 10 mức còn range mặc định. Rubric đã sửa range giữ nguyên số. Mọi dòng đều ghi lại qua `rubric.write`, nên `to` tính lại từ from của mức kế trên và cờ "còn mặc định" so lại với mặc định mới.
  - `range_errors` kiểm thêm: `to` của mỗi mức phải bằng from của mức kế trên (1A không có to). Publish dùng hàm này nên dữ liệu hỏng bị chặn.
  - `services/template/kpi_follow.py` (mới): chỉ đụng template không Published; template nào bị đổi target / Auto Rating / rubric thì tăng `revision` (kèm F5).
- **Test mới:**
  - `test_kpi_change_follows_only_rubrics_whose_ranges_are_all_default`: OPS-03 target 4.2 → 4. TPL-01 (mặc định) tính lại; TPL-02 (chỉ sửa 1A) và TPL-NAS giữ đủ 10 mức (from, to, bật / tắt); không có "Rubric sai"; 3 template tăng revision; đổi cách đo sang Percentage thì TPL-01 về 130%, TPL-NAS không đổi.
  - `test_publish_blocks_a_stored_rubric_whose_to_is_not_the_from_above`: ghi thẳng to của 3B thành 4.1 thì Publish bị chặn.
  - Bỏ phần sửa thì cả hai test đỏ.
- **Chạy lại probe của lượt trước:**
  - TPL-NAS OPS-03, target 4.2 → 4: 10 mức giữ nguyên (3A vẫn "đúng 4.2", 3B 4.0 - 4.2); `publish_problems` rỗng vì rubric liên tục.
  - TPL-01 có COM-01, chỉ sửa from 1A 5.46 → 5.0, rồi target 4.2 → 3: 10 mức giữ nguyên, không còn khoảng hở 3.45 - 4.83.
  - Probe mới, quét cả 9 template sau khi đổi target COM-01 → 3, VB-01 → 4.5, ACA-03 → 0.8 và OPS-03 sang Percentage: không mức nào có `to` khác from của mức kế trên, không template nào báo "Rubric sai".
  - DR-05: TPL-NAS revision 1 → 2 sau khi đổi target OPS-03.

## 3. F2 (chặn gate): PASS

- `e2e/test_inc2_config.py` TS-23.1: sau khi bật 2 công tắc thì mở thẳng trang POL-2027, chờ ô campus bật, kiểm C05 đã tick, chờ danh sách đóng, chờ câu báo tối đa 15 giây.
- Đã kiểm: công tắc policy lấy trạng thái từ backend sau khi lưu (`PolicySwitch.tsx`, không đổi trước), nên `to_be_checked()` chỉ qua khi lệnh lưu đã xong. Chuyển trang ngay sau đó không cắt ngang lệnh lưu.
- `check_all --gate INC-3` lượt này: mọi bước OK. Drift OK (339 ref, 0 chờ duyệt, đã stamp `physical_overrides.yaml`), 24 / 24 E2E, RTM INC-3 53 / 53.

## 4. Ghi chú (không chặn, không cần recheck)

- Theo đúng luật mới: rubric đã sửa range của KPI Number giữ số cũ khi target đổi. Ví dụ: COM-01 target 4.2 → 3 thì TPL-TCH vẫn ghi 3A "đúng 4.2". Corporate HR tự sửa range nếu muốn. Lúc demo nên nói rõ câu này (brief đã ghi).
- F3 chờ Q1, Q2 chờ BA lead, F7 chờ lần build docx / xlsx tới: ngoài phạm vi recheck.

# G4.2 recheck: INC-2 sau khi sửa (chỉ Blocker / Major) | 18/11/2026 | Thẩm định viên PMS (Opus)

Phạm vi: F1 của `G4_2_report.md`; snapdiff `before-G4.2-fixes` → `after-G4.2-fixes` (1 file mới, 16 file sửa). Chạy trên `PMS_DB=review`.

## 1. Kết luận

**PASS.** F1 đã đóng. Không còn Blocker / Major.

## 2. F1 (Major): đã sửa

- **Code:** `services/cycle/stage.py:11-15`: `goal_assignment_started` trả Có khi status không phải Draft / Active. Lệnh này được dùng ở cả `policy/locks.py:25` (khóa field của policy) và `cycle/cycles.py:51` (ngày mở Mid-Year của chu kỳ). Active vẫn trả Không tới INC-5, đúng phần INC-5 sẽ làm theo brief.
- **Test mới:** `test_lock_days_locked_once_a_fixed_cycle_is_past_active` kiểm 3 điều. POL-2025 có `goal_lock_days`, `goal_resubmit_days` trong `locked_fields`. PUT 30 → 10 bị 409 và ngày khóa của CYC-2025 C01 vẫn là 02/05/2025. POL-2026 chưa khóa lúc Active, khóa từ 01/06/2026. Nếu bỏ phần sửa thì test này đỏ.
- **Chạy lại 2 probe của lượt trước:**
  - POL-2025 sửa 30 → 10: **409**, ngày khóa CYC-2025 C01 giữ 02/05/2025.
  - POL-2026 sửa ngày 05/10/2026: **409**, ngày khóa CYC-2026 C01 giữ 02/05/2026.
- **Test:** `test_inc2_policy_locks.py` và `test_inc2_cycle.py` 16 / 16 xanh.

## 3. Ghi chú (không chặn, không cần recheck)

- **Nit:** lỗi do khóa ngày (F1) trả `code` = `BR-35.7`, còn câu báo dưới ô ghi `BR-35.6` (`policies.py`, biến `code_of`). Nên trả mã theo field bị khóa.
- Các Minor / Nit F2 - F10 không soát lại ở lượt này.
- Q1 (một campus hai chu kỳ cùng năm) chờ BA lead quyết.

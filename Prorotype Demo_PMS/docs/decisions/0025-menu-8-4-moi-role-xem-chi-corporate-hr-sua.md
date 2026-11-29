# 0025 - Menu 8.4 Notification: mọi role xem, chỉ Corporate HR sửa; đóng INC-5 | 28/11/2026 | Đã chốt

Bối cảnh: BA lead xem lại INC-5 sau CR-022 / CR-023, thấy ổn, chỉ còn một yêu cầu về quyền ở menu 8.4, và cho stamp drift để đóng INC-5.

Chi tiết việc và tác động: `docs/change_requests/CR-024.md`.

## A. Lời gốc của BA lead (28/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Quyền ở 8.4 | > "notification configuration phải allow to only view for everyone nhé (tức mục 8.4 cần view được ở mọi level nhưng chỉ có corp hr là edit được)" | B1 - B4 |
| A2 | Stamp, đóng INC-5 | > "sau khi update done thì cứ stamp để close INC-5 lun nhé" · "make no mistake" | B5 |

## B. Quyết định

### B1. Quyền (PM-38)
- **Corporate HR:** như cũ, bật / tắt, sửa mẫu nội dung và lịch nhắc của cả 21 loại (C R U).
- **Campus HR, L1 Manager, Employee:** xem cả 21 loại, chỉ đọc (R). Thấy được: loại thông báo, khi nào gửi, người nhận, lịch nhắc, mẫu nội dung, đang bật hay tắt, người và lúc cập nhật.
- Không lọc theo người nhận: Employee cũng thấy các loại chỉ gửi cho HR (ví dụ "Nhắc Apply template"). Đây là cấu hình chung, không có dữ liệu của người nào.
- Backend chặn mọi thao tác sửa của role khác (403), không chỉ ẩn nút.

### B2. Menu (MN-8.4)
- 8.4 hiện với Corporate HR, Campus HR, L1 Manager, Employee.
- **L1 Manager và Employee** trước không có menu 8: nay thấy nhóm "8. Configuration" chỉ có 8.4.
  - Ví dụ: Quách Minh Quân (EMP-022, Teacher C01, chỉ là Employee) thấy 8.4.
  - Ví dụ: Phạm Văn Toàn (EMP-036, Principal C02, chỉ là L1) thấy 8.4.
- **Chỗ tự diễn giải:** "mọi level" hiểu là 4 role người dùng.
  - Tài khoản chưa có role (DR-32, mục 8 dòng 47) vẫn chỉ thấy 1.1 và 7.1, vì không làm việc nào trong chu kỳ và không nhận thông báo nào.
  - Ví dụ: một Director ở HQ không có direct report được đánh giá.

### B3. Giao diện (giống 8.1: Campus HR xem policy)
- **Cột Status mới** "Đang bật / Đang tắt" cho mọi role, đứng trước cột Thao tác như 8.1 (decision 0016 B2).
  - Người chỉ xem không có công tắc, nên cần cột này để biết loại nào đang bật.
- **Cột Thao tác:**
  - Corporate HR: như cũ, có công tắc Bật / tắt và ⋮ "Sửa".
  - Role khác: chỉ có ⋮ "Xem chi tiết", mở hộp thoại chỉ đọc. Mọi ô bị khóa, không có nút chèn biến, không có nút Lưu, chỉ có nút "Đóng".
- **Hộp thoại (cả Corporate HR):** thêm ô Status bị khóa (mọi field của bản ghi là một ô, form standard). Bật / tắt vẫn làm bằng công tắc ở danh sách.
- **Dòng mô tả trang của người chỉ xem:** thêm câu "Chỉ Corporate HR bật / tắt và sửa; bạn chỉ xem."
- API `GET /api/notification-settings` trả `{rows, can_edit}`, giống `can_create` ở 8.1, 8.2. Trang hiện công tắc và nút Sửa theo `can_edit`.

### B4. Tài liệu bản 21
- **docx:**
  - Mục 5.1 (cây menu): dòng 8.4 cột "Ai dùng"; bảng menu theo role, dòng 8.
  - Mục 8 dòng 48.
  - Dòng phiên bản và callout "Bản 21".
- **xlsx:**
  - Menu_Structure: 2 bảng, cùng nguồn `menu.py`.
  - Role_Permission: dòng "Cấu hình thông báo" có Campus HR, L1 Manager, Employee = R (chỉ xem).
  - README bản 21.
- Không đổi business rule, status, dữ liệu mẫu, test scenario hay hình.
  - Hình ROLE1 nói về phạm vi dữ liệu, không nhắc 8.4.
- **Spec:**
  - `permissions.yaml` PM-38: CAHR, L1, EMP = R/all.
  - `menu_access.yaml` MN-8.4: mọi role = Y.
  - `docx_rules.yaml` DR-33 thêm câu về quyền.
  - DR-36 sửa câu "có cột Quan hệ" cho khớp docx bản 20 (CR-022 đã bỏ cột).

### B5. Stamp drift, đóng INC-5
- BA lead cho stamp. Stamp từng ref đang chờ (CR-020 tới CR-024), mỗi ref một lý do; không dùng `--stamp-all`.
- Đóng INC-5 khi `check_all --gate INC-5` xanh hết, kể cả drift.
- Mở INC-6 thì chờ BA lead cho phép, ở session mới.

# CR-008: recheck sau khi sửa theo CR008_1

- Người soát: reviewer PMS (session riêng, Opus), 18/11/2026. Chỉ đọc code. Mọi lệnh và server chạy trên `pms_review` (8011 / 5181), không đụng `pms_proto`.
- Phạm vi:
  - snapshot `before-CR-008-review-fixes` → `after-CR-008-review-fixes` (5 file thêm, 42 file sửa); bản hiện tại trùng bản sau, không đổi thêm;
  - chỉ kiểm lại finding 1 (Major) và soát hồi quy phần BUG ở backend (finding 7 cũ), vì phần này đụng phân quyền;
  - finding 2 - 6 và 8 - 10 (Minor, Nit) không soát lại, chỉ ghi nhận theo CR-008 mục "Sửa theo reviewer CR008_1".
- Lời gốc của bro: "sửa hết". Câu trả lời Q1 - Q3 ghi ở decision 0009 mục Q, khớp với đề xuất của báo cáo CR008_1.

## 1. Kết luận

**PASS.**
- Finding 1 (Major) đã sửa đủ.
- Phần BUG ở API 7.2 không làm đổi phạm vi dữ liệu PM-02, và hộp thoại tạo tài khoản ở 8.3 vẫn chạy.
- Không còn Blocker hay Major nào mở.

## 2. Finding 1 (Major): tài liệu INC-1 theo decision 0009 P3

| Chỗ phải sửa | Hiện tại | Kết quả |
|---|---|---|
| Brief INC-01 dòng 16 (panel 7.1) | "Functional manager chỉ có ở 7.2 … Email và trạng thái tài khoản không hiện ở 7.1, 7.2; tài khoản xem ở 8.3 (decision 0009 P3, Q1)" | Đã sửa |
| Brief dòng 24, 25 | "nhìn theo CR-008, `06_UI_Standard.md`"; nút **Bộ lọc**; Category không tính là đang lọc khi ở chế độ "Theo tổ chức" | Đã sửa |
| Brief dòng 35 - 37 (7.2) | Ô tìm và nút Bộ lọc gồm 5 trường (Trạng thái chỉ Corporate HR / Campus HR); danh sách cột ghi đủ; "Không có cột, bộ lọc tài khoản và không có email" | Đã sửa |
| Brief dòng 57 (API) | Ghi `has_account`, `account_status` chỉ cho Corporate HR (PM-03) | Đã sửa, khớp code |
| `03_Screens_API.md` dòng 28 | Panel 7.1 không có email, functional manager, tài khoản; email và tài khoản không hiện ở 7.1, 7.2 | Đã sửa (câu lặp ý, xem mục 3) |
| Kịch bản demo INC-1 dòng 8, 16 | "78 nhân viên, 62 tài khoản"; "Email và tài khoản không hiện ở 7.1, 7.2 (tài khoản xem ở 8.3)" | Đã sửa |
| Ảnh `docs/demo/INC-1/*.jpg` | Cả 5 ảnh đều đổi trong diff (tui không mở ảnh) | Đã chụp lại |
| CR-008 dòng 211 | Thêm "brief INC-01 có ghi ô lọc này (session INC-1 tự thêm, docx / xlsx không có); brief đã sửa theo P3" | Đã sửa |
| CR-008 mục "Tác động" | Viết lại theo lượt 6: chữ trên giao diện đã đổi, tài liệu đã sửa, 1 BUG backend tách riêng | Đã sửa |
| CR-005 mục "Gộp vào CR-008" | "Bộ màu Porcelain – Terracotta – Cobalt … đã thay bằng Rose – Emerald – Indigo" | Đã sửa |

- Đã dò lại `docs/modules`, `docs/design`, `docs/demo`, `docs/RTM.md`, plan, `CLAUDE.md`, `e2e/`:
  - không còn chữ "có tài khoản" nào tả ô lọc của 7.2;
  - không còn nút "Filter", "màu theo CR-005", hay "email … chỉ ở 7.2".
  - `e2e/test_inc1_org.py:40` gọi `has_account=false` bằng tài khoản Corporate HR: vẫn hợp lệ.

## 3. Soát hồi quy phần BUG (API 7.2 gửi trạng thái tài khoản)

- **Code** (`services/org/directory.py`):
  - Có quyền đọc PM-03 (`grants(actor, 'PM-03', 'R')`) thì mới thấy dữ liệu tài khoản. Theo `permissions.yaml`, chỉ Corporate HR có PM-03.
  - Người không có quyền mà gửi lọc `has_account` thì bị 403.
  - Hai trường tài khoản chỉ gắn vào dòng khi có quyền; nếu không, API trả `null` (`org_models.py`).
  - Phạm vi dòng vẫn do `employee_condition` quyết (PM-02, DR-37), không đổi.
- **Đo trên server riêng (`pms_review`, seed mới):**

| Tài khoản | Dòng ở 7.2 (Active / `status=all`) | `can_see_inactive` | Dòng có trạng thái tài khoản | Gọi `has_account=false` |
|---|---|---|---|---|
| EMP-003 Corporate HR | 78 / 78 | có | 62 | 16 dòng |
| EMP-027 Campus HR C01 | 21 / 21 | có | 0 (đều `null`) | 403 `PM-03` |
| EMP-020 L1 C01 | 21 / 21 | không | 0 | 403 |
| EMP-022 Employee C01 | 21 / 21 | không | 0 | 403 |
| EMP-036 L1 C02 | 10 / 10 | không | 0 | 403 |

  - Số dòng của EMP-003, EMP-027, EMP-020, EMP-022 trùng với lần đo ở CR008_1, nên phạm vi PM-02 không đổi.
  - Hộp thoại "Tạo tài khoản" ở 8.3 (EMP-003) vẫn liệt kê 16 người chưa có tài khoản, đúng như trước.
  - Đi qua 7.2 (EMP-027, EMP-022) và 7.1 (EMP-022): không có lỗi JavaScript, không có API nào trả lỗi.
  - Hộp thoại chỉ được gắn trong trang 8.3, mà 8.3 chỉ Corporate HR mở được, nên không role nào khác gặp lỗi 403 mới.
- **Test:**
  - `PMS_DB=review pytest` (backend): **94 passed**, có `test_account_fields_only_for_corporate_hr` (Campus HR, L1, Employee nhận `null` và bị 403; Corporate HR thấy EMP-017 `Active`).
  - `PMS_DB=review pytest -c e2e/pytest.ini e2e`: **6 passed**, có `e2e/test_cr008_ui.py` mới.
- **Một Nit mới** (không bắt buộc sửa): `03_Screens_API.md` dòng 28 lặp ý: "không có email, functional manager, tài khoản; functional manager chỉ ở 7.2; email và tài khoản không hiện ở 7.1, 7.2…". Có thể gọn lại thành "không có email, tài khoản (không hiện ở 7.1, 7.2; tài khoản xem ở 8.3); functional manager chỉ ở 7.2".

## 4. Câu hỏi cho BA lead

Không có.

# Reviewer G2, xác nhận cuối (09/11/2026)

## 1. Kết luận

**G2 PASS.** R1 - R11 đã đóng. Không có Blocker, Major hay Minor mới. Chỉ còn 6 Nit, không chặn gate.
- **Stamp được:**
  - `yaml::menu_access.yaml`: không đổi, khớp nguồn 14 / 14 dòng.
  - `yaml::physical_overrides.yaml`: đúng hướng, không thêm rule nghiệp vụ. Nên bổ sung 4 dòng ở N1 rồi mới stamp, để khỏi phải stamp hai lần. Việc này không chặn gate.
- **Snapshot G2:** chụp được.

## 2. R1 - R11 (đã kiểm tận file)

| # | Trạng thái | Bằng chứng |
|---|---|---|
| R1 | Đóng | 04 mục 5: "Cột SYS chỉ nhận đúng `X`". Các cột khác theo mẫu. Test đọc mọi ô. Tui quét 92 ô: 78 ô khớp mẫu, 14 ô SYS = `X`. |
| R2 | Đóng (còn N2) | 02 mục 3: rubric scope = campus tham chiếu `campus_template` + `kpi`. KPI bị bỏ xử lý bằng Theo / Giữ (BR-40.3 - 40.5), không thêm rule. |
| R3 | Đóng | 04 mục 3: "chu kỳ mới nhất của campus mình, kể cả khi chu kỳ đã Published / Closed"; gộp vào Q-18. |
| R4 | Đóng | 04 mục 4, scope team: "trừ goal sheet của chính mình (BR-45.4)". |
| R5 | Đóng (còn N3) | 04 mục 6: đồng bộ chỉ qua nút hoặc job, "không chạy khi xem", chỉ ghi dòng L1 chưa sửa và goal sheet chưa Submit. |
| R6 | Đóng | Brief INC-01: panel khớp 03; tài khoản của Coordinator mới tạo bằng bước `create_account` do Corporate HR làm. |
| R7 | Đóng | 02: `published_date` giữ kiểu Date. ADR-04 đã sửa câu, khớp ADR-10. |
| R8 | Đóng (còn N1) | Có `spec/physical_overrides.yaml`; `check_drift` theo dõi (dòng 107). |
| R9 | Đóng | 01 mục 4 trỏ `menu_access.yaml`; ADR-01 có @types/react và @types/react-dom; PROGRESS đã cập nhật. |
| R10 | Đóng | `check_all` có thêm bước "vite config typecheck" (`tsconfig.node.json`), kết quả OK. |
| R11 | Đóng | 02 mục 2: độ chính xác các số, JSONB cho `offset_days` / `recipients`. 04 mục 2: `allowed_actions` dùng chung hàm guard với API ghi. 04 mục 4: scope Policy của L1 có cả L1 ở HQ (EMP-002). Biên độ số đủ cho KPI_Library (lớn nhất FIN-01 = 1500). |

## 3. `spec/physical_overrides.yaml`

- **Không thêm rule nghiệp vụ.** Các giá trị đều có gốc:
  - "chỉ role gán tay" khớp DD ("L1 Manager do hệ thống tự gán") và menu 8.3;
  - "Tất cả" = 5 dòng khớp BR-12.1;
  - norm_pct -0.15 … 0.15 khớp BR-23.1;
  - YE-SELF có ghi đang chờ Q-21;
  - `on_behalf_of` có gốc BR-45.2.
- **Đủ và đúng:**
  - 7 / 7 field List của DD;
  - các kiểu điểm, giờ, `updated_at`, `template_code` để trống được;
  - các cột kỹ thuật của goal_sheet, goal_line, campus_template, normalization_record;
  - 15 bảng bổ sung khớp 02 mục 4.
- **Còn thiếu:** xem N1.

## 4. Nit còn lại (không chặn gate)

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| N1 | Nit | `spec/physical_overrides.yaml` ↔ 02 | Danh sách `types` có `kpi.target`, `goal_line.target`. 02 mục 2 ghi "target … `Numeric(14,4)`". | File chưa liệt kê đủ chỗ khác DD:<br>- `template_kpi_line.target`, `rating_scale.default_from` / `default_to` (DD ghi Decimal);<br>- `goal_sheet.source_version` để trống được khi Exception "chưa có template" (DD ghi Y);<br>- khóa ngoại khác DD của `rubric_line` khi scope = campus;<br>- `feedback.on_behalf_of` có trong file nhưng 02 không nhắc.<br>Ngoài ra `src: None`: DD đổi thì file này không bị báo soát lại. | Thêm 4 dòng; ghi `on_behalf_of` vào 02; gắn `src` = hash sheet Data_Dictionary (giống cách làm cho `menu_access`). |
| N2 | Nit | 02 mục 1, dòng `rubric_line` | "(template_code, kpi_code) → template_kpi_line" | Bảng ở mục 1 chưa sửa theo mục 3 (dòng scope = campus không qua `template_kpi_line`). Một khóa ngoại có điều kiện không khai báo thẳng được ở Postgres. | Ghi 2 đường tham chiếu theo scope, và nói rõ chỗ kiểm: ứng dụng hoặc 2 cột khóa ngoại để trống được. |
| N3 | Nit | 04 mục 6 (R5) | "Chỉ ghi vào dòng mà L1 chưa tự sửa achievement" | Chưa có cột để biết L1 đã sửa achievement (goal_line và overrides đều không có). | Thêm cột kỹ thuật, ví dụ `achievement_source` (feed / L1), vào 02 và overrides. Làm trước INC-7. |
| N4 | Nit | `scripts/check_all.py` | Nay đã có `backend/tests`, nên `check_all` chạy pytest. Tui chạy lúc kiểm và pytest tạo `backend/.pytest_cache/` (4 file cache). | `check_all` lại ghi file, dù chỉ là cache. Tui không xóa vì phải giữ chỉ đọc. | Chạy pytest với `-p no:cacheprovider`. Xóa thư mục `backend/.pytest_cache/` do lượt kiểm của tui tạo ra. |
| N5 | Nit | PROGRESS; `backend/app/` | "P3 bắt đầu song song với lượt xác nhận cuối của G2". Đã có code trong `backend/app/core`, `modules`, `seed`, `scenarios`. `check_all` báo changelog FAIL cho 4 file `__init__.py` của modules. | Bắt đầu P3 trước khi G2 PASS, trái câu "Qua gate mới làm tiếp" (plan mục 0). Kết quả không đổi vì G2 nay PASS, nhưng cần bro biết. | Báo bro. Ghi CHANGELOG cho các file P3. |
| N6 | Nit | `docs/design/05_Notification_Catalog_Draft.md` | File mới | Không nằm trong phạm vi lượt này; tui chưa đọc. | Soát cùng Q-19 trước INC-2. |

## 5. Câu hỏi cho BA lead (mới, cần trước INC-7)

- **KPI "càng thấp càng tốt" mà achievement = 0.**
  - BR-17.1 và docx 6.3 tính progress = target ÷ achievement × 100, nên achievement = 0 thì phép chia không xác định.
  - Ví dụ: OPS-02 Work Errors (Lower, target 3) với 0 lỗi; FIN-01 (Lower) với chi phí 0.
  - **Đề xuất:** achievement = 0 với KPI Lower thì hệ thống gợi ý mức cao nhất đang bật (1A, hoặc 1B nếu 1A đã tắt). L1 vẫn chọn lại được (BR-18.3).
  - Lý do: 0 lỗi là kết quả tốt nhất, và rule không cần thêm chức năng.

## 6. Công cụ

- `check_drift`: 300 ref; chỉ còn 2 ref chờ duyệt (`menu_access`, `physical_overrides`), đúng như dự kiến.
- `check_all`:
  - OK: doctor, briefs, 2 bước typecheck, `rtm --check`;
  - FAIL: drift (2 ref đang chờ stamp), backend tests ("no tests ran", P3 đang làm), changelog (P3 chưa ghi).
- Ngoài `backend/.pytest_cache` (N4), không file dự án nào đổi (đã so giờ sửa trước / sau).

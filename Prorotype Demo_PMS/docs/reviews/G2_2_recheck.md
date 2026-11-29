# Reviewer G2, lượt soát lại (09/11/2026)

Tui soát lại 25 finding của `G2_report.md`, đọc trực tiếp các file đã sửa, không dựa vào phần tác giả tự kể. Các file đã đọc:
- `docs/design/01`, `02`, `03`, `04`;
- brief INC-01, INC-08;
- plan mục 4 và 13, PROGRESS, CHANGELOG;
- `tools/check_drift.py`, `scripts/check_all.py`, `spec/permissions.yaml`, `spec/field_map.yaml`, `spec/raw`.

## 1. Kết luận

**PASS có điều kiện**: cả 8 Major đã đóng. Còn 6 Minor và 5 Nit, không có Blocker / Major mới.
- **Điều kiện (hạn sửa của từng Minor):**
  - R1 trước khi code P3;
  - R6 trước INC-1;
  - R2 trước brief INC-4;
  - R3 trước INC-5;
  - R4 trước INC-6;
  - R5 trước INC-7.
- Theo plan mục 2.7, dời Minor sang increment sau cần bro đồng ý.
- `spec/menu_access.yaml`: không đổi, khớp nguồn 14 / 14 dòng. Stamp được.

## 2. Trạng thái 25 finding cũ

| # | Mức cũ | Trạng thái | Bằng chứng đã kiểm |
|---|---|---|---|
| 1 | Major | Đóng (còn R2) | 02 mục 3: `template_version` có content JSONB; có `campus_snapshot` và `current_snapshot_id`; có `source_snapshot_id` / `previous_snapshot_id`; goal_line có unit, progress_type, direction, auto_rating, rubric JSONB; ADR-11; "không đọc library". |
| 2 | Major | Đóng | 03 menu 4 có Settings; có `GET/PUT /normalization/settings`; có bảng `normalization_setting`; brief INC-08 có Settings. |
| 3 | Major | Đóng | `change_lines` có `reject_reason` theo từng dòng; YE-SELF chờ Q-21; cách lưu List ở 02 mục 2. |
| 4 | Major | Đóng (còn R7) | ADR-10: "ngày hệ thống + giờ thật"; `updated_at` lưu `timestamptz`. |
| 5 | Major | Đóng | 04 mục 7: phân biệt "từ ngày X" / "tới hết ngày X"; điều kiện chạy theo trạng thái (`due < today()`); ngày làm việc thứ Hai - thứ Sáu (Q-15); một thứ tự chung, có BR-39.8. |
| 6 | Major | Đóng (còn R4) | Có `visibility.py` (VIS-1 … VIS-8, một chỗ); bảng scope theo entity; Campus HR tự loại goal sheet của mình (Q-14). |
| 7 | Major | Đóng | 04 mục 8 có golden 9 ngày, scenario khói, BR-32.1 / PM-39. Plan mục 4: scoring không làm ở P3, thêm khối visibility. |
| 8 | Major | Đóng (còn R3) | Tui chạy công thức của 04 mục 3 trên `spec/raw`: **43 Employee, 56 / 56 tài khoản khớp** cột "Role trong PMS". Có vế backup; role tính lại mỗi request; `user_account_role` chỉ nạp CHR / CAHR. |
| 9 | Minor | Đóng | Cột khóa ngoại viết tay, đúng từng cột. |
| 10 | Minor | Đóng phần lớn (R11) | Có ADR-09; PROGRESS ghi mâu thuẫn kiểu điểm. |
| 11 | Minor | Đóng (còn R8) | Có `cycle_id` và giữ `cycle_code`; `UNIQUE (cycle_id, emp_code)`; có `exception_reason`; `cloned_from` hiểu theo cùng campus. |
| 12 | Minor | Đóng | Có `user_account_campus`; "Tất cả" = 5 dòng; luật `spec_check` cho field List. |
| 13 | Minor | Đóng | ADR-06 chỉ đồng bộ L1 khi goal sheet chưa Published; scope team tính từ `reports_to` (Q-17). |
| 14 | Minor | Đóng | 04 mục 3: mỗi request kiểm tài khoản và nhân viên còn Active. |
| 15 | Minor | Đóng phần lớn (R11) | Có `POST /goal-sheets/apply`, bộ lọc `assign_result`, mã lỗi 401 / 403 / 409 / 422, `allowed_actions` theo từng dòng. |
| 16 | Minor | Đóng phần lớn (R6) | Q-16 có trong plan và PROGRESS; panel ở 03 đã giới hạn field. |
| 17 | Minor | Đóng | `check_drift.py` dòng 107: `src` = hash cả sheet Menu_Structure. |
| 18 | Minor | Đóng | 04 mục 6: cách xử lý nguồn thiếu (CYC-2025, EMP-011 = ví dụ của DD, Q-19); publish ngày 05/01 bằng scenario; đếm 7 / 9 / 24 / 72 / 56. Mã Org_Unit (ORG-00, HQ, C01 - C05) ra đúng 7. |
| 19 | Minor | Đóng phần lớn (R1) | 04 mục 5 có luật đọc ô quyền. |
| 20 | Minor | Đóng phần lớn (R6) | 04 mục 6: `create_account` là bước riêng, actor Corporate HR. |
| 21 | Minor | Đóng | Tui chạy `check_all` và so giờ sửa của mọi file dự án (trừ venv, node_modules) trước và sau: **không file nào đổi**. |
| 22 | Minor | Đóng phần lớn (R5, R9) | `spec.py` có `menu_access`; scenario luôn bắt đầu từ reset; có ngoại lệ ghi thẳng DB; có thiết kế đồng bộ achievement. |
| 23 | Nit | Đóng (R9) | ADR-01 đã thêm các gói còn thiếu. |
| 24 | Nit | Đóng | `/demo/layouts` nằm trong Demo tools; ERD và OpenAPI sinh ở P3 (04 mục 1). |
| 25 | Nit | Đóng (R9) | CHANGELOG có 2 dòng mới. |

## 3. Finding còn lại

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| R1 | Minor | 04 mục 5; `spec/permissions.yaml` | Mẫu ô quyền: "`<quyền>/<phạm vi>[ <điều kiện>]`" và "Ô không đúng mẫu thì nạp spec báo lỗi, kể cả ô chỉ có X của System". Tui quét cả 92 ô: 14 ô System chỉ ghi `X` (PM-06, 07, 09, 10, 14, 15, 20, 24, 25, 26, 27, 29, 30, 39). | Đọc đúng chữ thì 14 ô này không khớp mẫu, nên app không khởi động được ở P3. Câu "kể cả ô chỉ có X" có thể hiểu theo hai nghĩa ngược nhau. | Ghi rõ: cột SYS chỉ nhận `X`, không có phạm vi. Thêm test đọc 92 / 92 ô. **Sửa trước khi code P3.** |
| R2 | Minor | 02 mục 1 (`rubric_line`) và mục 3; ADR-11 | Khóa ngoại `(template_code, kpi_code) → template_kpi_line`. ADR-11: rubric riêng của campus "chỉ lưu ở `rubric_line` (scope = mã campus)". BR-10.1 / BR-40.1 cho campus thêm KPI (ví dụ REQ-004 thêm ACA-05 vào TPL-TCH ở C03). | KPI do campus thêm không có dòng `template_kpi_line` ở bản gốc, nên rubric campus của KPI đó không ghi được (vướng khóa ngoại). Cũng chưa có luật khi Corporate HR bỏ một KPI của bản gốc lúc Revoked mà campus còn rubric riêng của KPI đó. | Dòng scope = campus tham chiếu `(template_code, org_code)` → `campus_template` và `kpi_code` → `kpi`, không qua `template_kpi_line`. Ghi luật xóa / giữ khi bản gốc bỏ KPI. **Trước brief INC-4.** |
| R3 | Minor | 04 mục 3 (Employee, quy tắc thật) | "có goal sheet trong chu kỳ **đang chạy** của campus mình" | Sau khi chu kỳ Published / Closed (Q-06), nhân viên mất role Employee. Họ không mở được menu 6 / D9 để xem final rating hoặc dòng "Chưa có kết quả: thiếu L1 rating" (BR-36.5, BR-44.6). | Đổi thành "chu kỳ mới nhất của campus, kể cả Published / Closed, cho tới khi chu kỳ sau có goal sheet". Gộp vào Q-18. **Trước INC-5.** |
| R4 | Minor | 04 mục 4 (scope team); BR-45.4 | Team: "cộng goal sheet của direct report của L1 Inactive mà mình là backup". BR-45.4: "không chấm goal sheet của chính mình". | Backup của L1 có thể chính là một direct report của L1 đó. Khi ấy scope team chứa goal sheet của chính backup. Chỉ có Campus HR được loại bản thân (Q-14). | Thêm "trừ goal sheet của chính mình" cho cả hai vế team. Goal sheet đó thành "chưa có người chấm" (BR-45.5). **Trước INC-6.** |
| R5 | Minor | 04 mục 6 (achievement giả lập); BR-18.3, BR-37.3 | "Service đồng bộ … chép sang goal line … Lúc chạy: khi mở tab Year-End" | Mỗi lần mở tab là một lần ghi. Việc này có thể ghi đè achievement L1 đã sửa (BR-18.3: L1 sửa được achievement ở cả hai chế độ) và đổi số liệu sau khi L1 đã Submit (BR-37.3: khóa). Như vậy một lựa chọn thiết kế đang làm đổi rule. | Chỉ đồng bộ vào dòng Auto Rating = On mà L1 chưa sửa và goal sheet chưa khóa. Giữ giá trị từ nguồn tách khỏi giá trị L1 sửa. Kích hoạt bằng nút ở Demo tools hoặc job mở Year-End, không chạy khi xem. **Trước INC-7.** |
| R6 | Minor | Brief INC-01 (mục Màn hình 1 và 4) ↔ 03, 04 | Brief: panel gồm "Reports To (L1), functional manager"; HRMS giả lập "Coordinator mới thay EMP-037 (hồ sơ từ onboarding, có tài khoản)". 03: panel "không có email, functional manager, tài khoản". 04: `create_account` là bước riêng của Corporate HR. | Brief mâu thuẫn với 03 và 04 ở hai chỗ. INC-1 code theo brief thì sai thiết kế. | Sửa brief INC-01: panel theo 03; bộ HRMS chỉ tạo hồ sơ, tài khoản tạo bằng `create_account`. **Trước INC-1.** |
| R7 | Nit | 02 mục 2 (ADR-10); 01 ADR-04 | 02 xếp `published_date` vào nhóm `timestamptz`; DD Template / Goal Sheet ghi `published_date` kiểu Date. ADR-04: "giờ thật chỉ dùng cho nhật ký". | Đổi kiểu Date thành timestamptz mà không ghi lại. ADR-04 nói ngược với ADR-10. | Giữ `published_date` kiểu `date` (hoặc ghi rõ việc đổi). Sửa câu ADR-04 cho khớp ADR-10. |
| R8 | Nit | 02 mục 2 (Goal sheet Exception) | "Data_Dictionary ghi `template_code` bắt buộc; ghi chú ở `field_map` override." | `field_map.yaml` là file sinh, không có ghi chú nào như vậy (tui đã grep). `spec_check` không có chỗ đọc các chỗ đổi so với DD (nullable, cột kỹ thuật của goal_line). | Ghi chỗ đổi vào một file máy đọc riêng (ví dụ `spec/design_overrides.yaml`) hoặc sửa câu cho đúng. |
| R9 | Nit | 01 mục 4; ADR-01; PROGRESS | 01: "menu trái theo role (`spec/menu.yaml`, role_scope)". ADR-01 thiếu @types/react, @types/react-dom. PROGRESS "Đang làm" chỉ nêu 01 - 03. | Còn tham chiếu cũ; ADR-01 chưa đủ gói; PROGRESS chưa ghi 04 và vòng sửa G2. | Đổi sang `menu_access.yaml`; bổ sung ADR-01; cập nhật PROGRESS. |
| R10 | Nit | `scripts/check_all.py` | `tsc -p tsconfig.app.json --noEmit` | Không còn kiểm `tsconfig.node.json` (`vite.config.ts`). Trước đây `tsc -b` có kiểm. | Thêm bước `tsc -p tsconfig.node.json --noEmit` (cũng không ghi file vì không bật incremental). |
| R11 | Nit | 02 mục 2; 04 mục 2 và 4 | - | Còn mấy điểm chưa ghi:<br>- cách lưu `offset_days` và `recipients` của Notification Setting;<br>- độ chính xác của target, achievement, range, norm_pct;<br>- `allowed_actions` có dùng chung guard với API ghi không;<br>- scope Policy của L1 ghi "chu kỳ mình đang thuộc". EMP-002 ở HQ không thuộc chu kỳ nào, mà PM-10 cho L1 xem theo team. | Ghi JSONB; Numeric(18,6); một hàm `allowed_actions`; scope Policy của L1 = chu kỳ của direct report. |

## 4. Câu hỏi cho BA lead

- Không có câu mới.
- A - H của lượt trước đã vào plan thành Q-14 - Q-21.
- R3 nên gộp vào Q-18 (người không còn chu kỳ đang chạy thì thấy gì).

## 5. Đã kiểm mà không thấy lỗi

- **02:**
  - 22 bảng giữ đúng số cột;
  - cột khóa ngoại đúng từng cột;
  - bảng nối, JSONB, `normalization_setting`, `template_version`, `campus_snapshot` đều có nguồn;
  - bất biến được viết lại theo snapshot và theo ADR-06 mới.
- **04:**
  - quy ước ngày khớp TS-27.2 (02/05), TS-31.1 (01/08), TS-32.1 (16/12) và 31/10 + 5 ngày làm việc = 06/11;
  - G3 khớp plan mục 6;
  - bảng mã lỗi khớp 01 và 03;
  - công thức role ra 56 / 56 (tui tự chạy).
- **03:** có Settings, có Apply to Employee, panel đã giới hạn field, `/demo/layouts` nằm trong Demo tools.
- **Plan mục 13:** có Q-14 - Q-21. **PROGRESS:** đã ghi mâu thuẫn Q-16 và ADR-09.
- **Công cụ:**
  - `check_drift`: chỉ còn `yaml::menu_access.yaml` chờ duyệt, ref này nay đã gắn hash của Menu_Structure;
  - `rtm.py --check` OK; briefs up to date; typecheck OK;
  - `check_all` không ghi file nào (đã so giờ sửa trước / sau); nó FAIL chỉ vì ref đang chờ stamp.

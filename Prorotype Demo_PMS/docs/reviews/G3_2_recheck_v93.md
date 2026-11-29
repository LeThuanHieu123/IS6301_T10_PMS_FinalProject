# Báo cáo reviewer G3.2: recheck G3 + dọn code 10/11 + soát v9.3, 10/11/2026

Phạm vi: (A) 3 Major + Minor của `G3_1_report.md`; (B) snapdiff `before-move` → `after-cleanup`; (C) docx / xlsx v9.3 so với decision 0007 và bản v9.2 (`_build_scripts/v92dbak/out`), spec YAML, brief INC-01. Test chạy trên `pms_review`. Không sửa file nào ngoài file này.

## 1. Kết luận

- **G3 recheck: PASS.** Cả 3 Major và 10 Minor / 2 Nit của G3.1 đã đóng thật (có code + test sẽ đỏ nếu sửa hỏng). Chỉ còn vài chỗ sót nhỏ (#8 - #10).
- **Dọn code 10/11: PASS.** Không đổi hành vi: route, schema, logic giữ nguyên; chỉ đổi import, tách file, bỏ trùng.
- **v9.3: PASS có điều kiện.** Có **3 Major**: spec menu chưa theo v9.3 (app đang hiện sai menu 7.2), Q-17 mâu thuẫn với BR-29, và còn nội dung cũ của Q-11 / Q-13 trong docx / xlsx. Sửa 3 Major xong mới stamp.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| 1 | Major | `spec/menu_access.yaml:16`; `backend/tests/test_p3_auth_menu.py:18-19`, `test_p3_core_more.py:86-87` | YAML: `MN-7.2 … L1: N, EMP: N, note: "L1 và Employee: … (chỉ 7.1)"`. snapdiff G2 → v9.3-docs: file **không đổi**. Menu_Structure v9.3: 7.2 = "Campus HR, L1, Employee (campus mình)"; bảng menu theo role: "org chart, Employee Directory: campus mình". Drift: `source changed since review: yaml::menu_access.yaml`. | Spec trái với nguồn v9.3 (Q-16). L1 và Employee không thấy 7.2, trái với brief INC-01 (mục 2, AC-4). Hai test đang khóa hành vi cũ. Nếu `--stamp-all` bây giờ thì lệch này bị đánh dấu là đã duyệt. | Sửa MN-7.2: `L1: Y, EMP: Y`, bỏ note cũ. Sửa `EXPECTED` trong 2 test. Rà lại cả 14 dòng MN với 2 bảng của Menu_Structure v9.3. |
| 2 | Major | xlsx Business_Rules BR-29; Data_Dictionary `Goal Sheet.l1_emp_code`; `spec/business_rules.yaml:151` (BR-29.2) | Docx mục 8 dòng 46 / DR-31: "Goal sheet đã Published giữ L1 lúc publish". BR-29: "goal sheet luôn theo L1 hiện tại". BR-29.2: "l1 suy ra từ Reports To, **không chép cố định**". Data_Dictionary: l1_emp_code "đổi khi HRMS đổi Reports To". Design 02:88 đã làm theo Q-17 nhưng vẫn ghi "câu hỏi Q-17". | Hai nguồn cùng cấp (docx mục 8 và Business_Rules) nói ngược nhau. INC-5 sẽ code theo BR-29.2, sai với Q-17. | `build_xlsx.py:446` BR-29 thêm: "trừ goal sheet đã Published: giữ L1 lúc publish (lịch sử)". Data_Dictionary l1_emp_code ghi cùng ý đó. BR-29.2 thêm vế / note Q-17. Design 02:88 bỏ chữ "câu hỏi". |
| 3 | Major | docx 7.1 "Danh sách entity" (`build_docx.py:1147`); xlsx Entity_Overview E02 (`build_xlsx.py:160`); sheet Designation (`build_xlsx.py:580`); README dòng Designation | Docx: `Designation \| Master \| Corporate HR \| Nền, SP1 \| DES-ACC (kế toán trường, Non-Academic, TPL-NAS)`; `Org Unit, Department \| Corporate HR (Dev seed)`. E02 Department: người tạo "Corporate HR". Sheet Designation: cột "Template" và câu "Employee Category và template lấy theo chức danh". README: "Designation: … dùng template nào". | Còn nội dung đã bỏ: Corporate HR quản lý department / designation (Q-11) và designation mang template (Q-13). Hiện cột Template của sheet Designation khớp Template_Library (24 / 24, tôi đã đối chiếu), nhưng người đọc sẽ hiểu đây là field của Designation, trái với Data_Dictionary v9.3. | Docx 7.1: Org Unit, Department, Designation ghi "HRMS (Dev seed); Corporate HR chỉ bật / tắt PMS eligible", ví dụ bỏ TPL-NAS. E02: "HRMS (chỉ xem)". Sheet Designation: bỏ cột Template, hoặc đổi tên thành "Template áp dụng (suy ra từ Template_Library, không lưu ở Designation)". Sửa câu mô tả và dòng README. |
| 4 | Minor | xlsx BR-09; docx 2.x thuật ngữ "Enable Rating" và 5.x "Tắt một mức" (dump dòng 135, 800) | "Mức tắt thì **L1** không chọn được". DR-27 / docx mục 8 dòng 43: "cả nhân viên cũng không chọn được". | Q-10 mới chỉ có ở mục 8 và note của BR-09.2; ba chỗ định nghĩa vẫn chỉ nhắc L1. | Thêm "L1 và nhân viên (tự chấm)" vào BR-09 và 2 câu docx. |
| 5 | Minor | xlsx Status_Catalog Normalization Record Confirmed; `spec/statuses.yaml` (Applied → Confirmed) | Status_Catalog: "Corporate HR hài lòng \| Satisfied? = Yes". YAML: `event: confirm, actor: SYS`. DR-23: "sang Confirmed khi Corporate HR publish pool; không có nút riêng". | Status_Catalog chưa theo Q-05. Tên sự kiện `confirm` dễ bị hiểu là có nút Confirm. | Status_Catalog ghi "Hệ thống đặt khi Corporate HR publish pool (DR-23)". YAML đổi event thành `publish_pool`. |
| 6 | Minor | `frontend/src/main.tsx:19`; design 04:72; `test_p3_core_more.py:88`; `spec/docx_rules.yaml:93` (DR-32) | Màn NoRole ghi "chờ câu hỏi mở Q-18". Design 04: "câu hỏi Q-18. Đề xuất…". Test: `assert ids(set()) == []`. DR-32 có owner INC-5. | Q-18 đã chốt: tài khoản không có role thấy 1.1 và 7.1. Ca này xảy ra ngay ở INC-1 (Corporate HR bỏ role CHR của một tài khoản HQ ở 8.3). Nếu chờ tới INC-5 thì INC-1 demo sai, và một test đang khóa hành vi trái quyết định. | Chuyển DR-32 sang INC-1 (cùng `menu_for` cho tập role rỗng), sửa test và câu chữ ở NoRole và design 04. Nếu giữ ở INC-5 thì ghi rõ việc hoãn vào brief INC-01. |
| 7 | Minor | `spec/docx_rules.yaml` section8 dòng 33 | `"33": {maps_to: [BR-30.1, BR-30.3, BR-45.1]}` | Vế "Corporate HR vẫn khóa / mở tay ở 8.3" của dòng 33 không trỏ tới chỗ nào, dù `TR-user_account.unlock_account>active` đã có. | Thêm `statuses.yaml` và note "PM-03, unlock_account". |
| 8 | Nit | `app/core/permissions.py:9`; `tests/test_p3_permissions_scope.py:77-79` | "open question Q-14 proposal"; "Q-14 PROPOSAL (not yet confirmed…)". | Q-14 đã chốt (DR-29). | Sửa comment, docstring và gắn DR-29. |
| 9 | Nit | `tests/test_p3_permissions_scope.py:44-54` (G3.1 #1b) | Không có bước "đổi Reports To sang L1 mới thì EMP-022 mất L1". | Vế cuối của đề xuất G3.1 #1b chưa có test. | Thêm 3 dòng vào test này. |
| 10 | Nit | Calibration_Pool G10; `spec/permissions.yaml:50` (PM-40); docx 3.6 dòng Corporate HR | G10 = `7.757999999999999` (định dạng 0.000 nên hiển thị 7.758). PM-40 `CAHR: R/campus` trong khi Designation là danh mục chung, không thuộc campus. Cột "Làm gì" của 3.6 chưa có: bật / tắt PMS eligible, khóa / mở khóa tài khoản, đóng chu kỳ. | Số bị nhiễu dấu phẩy động; phạm vi `campus` vô nghĩa với một danh mục chung; bảng 3.6 thiếu việc mới của Corporate HR. | Ghi G10 = 7.758 (giá trị nhập tay); PM-40 CAHR dùng `R/all`; thêm 3 việc vào bảng 3.6. |

## 3. Câu hỏi cho BA lead

1. **Employee Directory (7.2) có hiện người đã nghỉ việc không, và hiện cho ai?**
   - Q-12 chỉ nói org chart không hiện người đã nghỉ. Trong khi đó 7.2 có cột trạng thái Active / Inactive, và sau Q-16 Employee và L1 cũng xem được 7.2.
   - **Đề xuất:** Corporate HR và Campus HR thấy cả người Inactive (lọc theo trạng thái, mặc định chỉ Active). L1 và Employee chỉ thấy người Active, giống org chart.

## 4. Đã kiểm tra mà không thấy lỗi

- **Máy kiểm** (`check_all`, `PMS_DB=review`):
  - 46 test xanh; ruff 0 lỗi; tsc (app + node) 0 lỗi;
  - `gen_frontend`, `erd`, `briefs` khớp; file size ≤ 300; changelog OK;
  - RTM: P3 16 / 16, INC-1 0 / 18 (marker sai chỗ không còn được tính);
  - drift: FAIL đúng như dự kiến, 78 ref chờ duyệt (đã soát ở mục C).
- **G3.1 Major:**
  - #1: có test campus / self; test backup EMP-037 → EMP-036 cho ra {038, 039, 040}; test ca dựng EMP-022 (L1 chỉ nhờ backup, team không có chính mình). Bỏ nhánh backup hoặc BR-45.4 thì test đỏ.
  - #2: marker TR đã bỏ khỏi test engine; `rtm.py` không tính marker nằm ngoài file của owner.
  - #3: bỏ luật "role rộng nhất"; `grants` + `pick` chọn theo quan hệ, có `own_appraisal`; lọc dòng = OR các phạm vi; có test cho L1 + EMP và CAHR trên hồ sơ của chính mình.
- **G3.1 Minor:**
  - #4: SYS chỉ dùng được với `actor.is_system`; đích giả phải có status thật nằm trong tập nguồn hợp lệ.
  - #5: regex có khoảng trắng; chặn chữ quyền lặp và khóa lạ.
  - #6: 404 / 500 trả `{code, message}`; scenario không có trả 404; `errorText` có giá trị dự phòng.
  - #7: có màn NoRole (câu chữ cũ: finding 6).
  - #8 (a)-(d): mỗi vế có test.
  - #9: 04 mục 6 và ADR-05 đã ghi DROP SCHEMA.
  - #10: hoãn `visibility.py` sang INC-6, đã ghi ở 04 và brief INC-06.
  - #11: AC-8 và plan theo 04 mục 3.
  - #12: ruff đã vào `check_all`.
  - #13: `core/actions.py` (allowed_actions / ensure dùng chung guard) có test.
  - #14: Login báo lỗi khi không tải được danh sách tài khoản.
  - #15: snapshot trong PROGRESS đúng; có `docs/reviews/`; `ROLE_SHORT` chỉ còn một chỗ.
- **Dọn code (B):**
  - 14 route giữ nguyên path, method, response_model;
  - core chỉ đổi import;
  - bảng (`system_tables`, `access_tables`, `org_tables`, `db`) giống hệt bản cũ, chỉ thêm `release()` gom từ demo router (cùng thứ tự rollback → close);
  - `TokenOut` trùng hai nơi gộp còn một;
  - frontend chỉ đổi đường dẫn (`api/client` → `data/api`, `lib/auth` → `data/auth`, `app/Shell` → `components/AppShell`, `modules/demo/*` → `pages/*`), `ROLE_LABEL` tách sang `lib/roles.ts`;
  - không còn tham chiếu đường dẫn cũ trong code, docs, scripts, tools.
- **v9.3 có mặt đúng chỗ:**
  - docx mục 8 dòng 31 - 51 đủ 21 quyết định, đúng lời gốc của Q-11, Q-12, Q-16;
  - 3.1 (dòng "Ai xem được"), 3.6 (bỏ "Đã nghỉ việc", thêm tự khóa và ô vị trí trống);
  - 4.10 (Notify một lần ngày 01/12), Bảng 3 (VIS-4, VIS-8), menu 5.1 (7.1, 7.2, 8.2, 8.3).
- **xlsx khớp quyết định:**
  - Role_Permission: dòng PM-01, 02, 03, 31, 40, 41 khớp `permissions.yaml` (kể cả ô có điều kiện);
  - BR-30 ↔ BR-30.1 / 30.3; TS-33 ↔ TS-33.1; Status_Catalog User Account, Appraisal Cycle Closed;
  - Data_Dictionary: bỏ `Designation.template_code`, có `Template.designation_codes`, ghi chú `pms_eligible`;
  - Calibration_Pool EMP-022: 7.758 → 6.594 (2A → 2B), khớp Sample_Calculation (7.758, 6.5943).
- **Spec và brief:**
  - DR-19 - DR-36 khớp văn bản mục 8; owner hợp lý (trừ DR-32: finding 6);
  - statuses.yaml có `unlock_account`, Exception tới 31/07, close_cycle CHR;
  - physical_overrides `feedback.phase` có YE-SELF (Q-21);
  - migration `b93a0c1d2e4f` bỏ cột, có `downgrade`;
  - brief INC-01 đúng Q-11 (chỉ xem, chỉ PMS eligible, AC-9 không có API sửa department / designation), Q-12 (tự khóa, mở khóa chỉ khi Active, ô vị trí trống), Q-16 (tổng quan toàn tập đoàn; org chart theo người và 7.2 theo campus).

**Đồng ý stamp: KHÔNG**. Lý do: finding 1 (`menu_access.yaml` lệch nguồn mà drift đang chặn đúng), finding 2 và finding 3. Sửa xong 3 Major thì các ref còn lại stamp được, không cần recheck toàn bộ.

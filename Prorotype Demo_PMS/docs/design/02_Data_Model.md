# 02. Mô hình dữ liệu (P2, bản sửa sau reviewer G2)

> Nguồn: `spec/data_dictionary.yaml` và `spec/field_map.yaml` (sinh từ xlsx Data_Dictionary v9.2). Mọi field phân tích có cột tương ứng; từ P3, `spec_check` kiểm model ORM so với `field_map.yaml`.

## 1. Bảng nghiệp vụ (22 bảng, đúng Data_Dictionary)

| Bảng | Entity | Cột | Khóa chính (phân tích) | Khóa ngoại (cột vật lý → bảng) |
|---|---|---|---|---|
| `org_unit` | Org Unit | 7 | org_code | parent_org_code → org_unit |
| `department` | Department | 4 | dept_code | - |
| `designation` | Designation | 7 | designation_code | dept_code → department; template_code → template (xem Q-13) |
| `employee` | Employee | 11 | emp_code | org_code → org_unit; dept_code → department; designation_code → designation; reports_to, functional_manager, backup_resource → employee |
| `user_account` | User Account | 5 | username | emp_code → employee (unique); role_codes → bảng nối `user_account_role`; assigned_campus → bảng nối `user_account_campus` |
| `kra` | KRA | 3 | kra_code | - |
| `kpi` | KPI | 11 | kpi_code | kra_code → kra |
| `rating_scale` | Rating Scale | 6 | level_code | - |
| `template` | Template | 10 | template_code | published_by → employee; revoked_by → employee (revoked_at, revoke_reason không phải khóa ngoại) |
| `template_kra_line` | Template KRA line | 4 | template_code, kra_code | template_code → template; kra_code → kra |
| `template_kpi_line` | Template KPI line | 8 | template_code, kpi_code | template_code → template; kpi_code → kpi; (template_code, kra_code) → template_kra_line |
| `rubric_line` | Rubric line | 10 | template_code, kpi_code, scope, level_code | scope = Global: (template_code, kpi_code) → template_kpi_line. Scope = mã campus: (template_code, scope) → campus_template và kpi_code → kpi (mục 3; kiểm ở service vì Postgres không có khóa ngoại có điều kiện). level_code → rating_scale |
| `appraisal_cycle` | Appraisal Cycle | 21 | cycle_code, org_code | org_code → org_unit; policy_code → appraisal_policy; cloned_from → appraisal_cycle (id, cùng campus) |
| `appraisal_policy` | Appraisal Policy | 18 | policy_code | applicable_campus → bảng nối `appraisal_policy_campus`; cloned_from → appraisal_policy; created_by, updated_by → employee |
| `campus_template` | Campus Template | 6 | template_code, org_code | template_code → template; org_code → org_unit |
| `campus_request` | Campus Request | 10 | req_code | (template_code, org_code) → campus_template; requested_by, reviewed_by → employee |
| `goal_sheet` | Goal Sheet | 26 | goal_sheet_id | cycle → appraisal_cycle (`cycle_id`); emp_code, l1_emp_code, self_ext_by, my_l1_submitted_by, ye_l1_submitted_by → employee; template_code → template |
| `goal_line` | Goal Line | 14 | goal_sheet_id, kpi_code | goal_sheet_id → goal_sheet; kpi_code → kpi; kra_code → kra |
| `feedback` | Feedback | 8 | feedback_id | goal_sheet_id → goal_sheet; kpi_code → kpi; from_emp_code → employee |
| `notification_setting` | Notification Setting | 6 | event_code | updated_by → employee |
| `guideline_distribution` | Guideline Distribution | 3 | level_code | level_code → rating_scale |
| `normalization_record` | Normalization Record | 10 | norm_id | cycle → appraisal_cycle (`cycle_id`); level_code → normalization_level; applied_by → employee |

## 2. Quy tắc chuyển sang bảng

- **Tên cột:** đúng tên field phân tích. Field gộp tách theo `field_map.yaml`; kiểu dữ liệu cũng tách theo đúng vị trí.
- **Khóa:**
  - Bảng có khóa ghép thêm cột `id` tự tăng, kèm `UNIQUE` theo khóa ghép phân tích.
  - `appraisal_cycle` có `UNIQUE (cycle_code, org_code)`. Mọi bảng tham chiếu chu kỳ dùng `cycle_id`; vẫn giữ cột `cycle_code` cho đúng Data_Dictionary.
  - `goal_sheet` có `UNIQUE (cycle_id, emp_code)`: một nhân viên một goal sheet trong chu kỳ.
- **Status:** text. Chỉ đổi qua `state_machine` (`spec/statuses.yaml`). Test kiểm tập giá trị đúng tập state.
- **Field kiểu List:**
  - Danh mục tham chiếu thì dùng bảng nối:
    - `appraisal_policy_campus` (đúng ghi chú Data_Dictionary);
    - `user_account_role`, chỉ lưu role gán tay (Corporate HR, Campus HR);
    - `user_account_campus` (campus phụ trách). Giá trị "Tất cả" của sheet User_Account thành 5 dòng C01 - C05.
  - Danh sách dòng thay đổi thì dùng `JSONB`, mỗi phần tử có `item`, `old`, `new`:
    - `campus_template.override_lines`;
    - `campus_request.change_lines`. Mỗi phần tử có thêm `reject_reason` để ghi lý do từ chối theo từng dòng (BR-11.1). `review_comment` là lý do chung.
  - `spec_check` coi một field List là đủ khi có bảng nối hoặc cột `JSONB` cùng tên.
- **Điểm (ADR-09):**
  - Data_Dictionary ghi `Decimal(6,4)`; prototype lưu `Numeric(12,6)` (rộng hơn) để giữ số lẻ xuyên suốt (BR-21.1). Giao diện hiện 4 chữ số lẻ như ví dụ của Data_Dictionary (8.0800, 7.7580, 6.5943).
  - Progress: `Numeric(12,6)`.
  - Trọng số: `Numeric(5,2)` (đúng Data_Dictionary).
- **Ngày và giờ nghiệp vụ (ADR-10):**
  - Ngày nghiệp vụ (`date`) lấy từ `clock.today()`.
  - Thời điểm nghiệp vụ (`*_at`: requested_at, revoked_at, policy_fixed_at, feedback.created_at, updated_at…) dùng `timestamptz` = **ngày hệ thống + giờ thật lúc thao tác**. `published_date` giữ kiểu Date như Data_Dictionary. Vì vậy:
    - số ngày chờ (D3) tính đúng theo đồng hồ demo;
    - thứ tự trong ngày vẫn đúng.
  - Cột ghi giờ thật thuần (`audit_log.real_at`) chỉ dùng để gỡ lỗi.
  - `updated_at` của policy kiểu Text ở Data_Dictionary được lưu là `timestamptz`.
- **Goal sheet Exception (BR-14):**
  - `template_code` để trống khi chưa có template.
  - Cột kỹ thuật `exception_reason`: `no_template` hoặc `multiple_templates`, phục vụ bộ lọc menu 3 và D2.
  - Data_Dictionary ghi `template_code` bắt buộc; chỗ khác này ghi ở `spec/physical_overrides.yaml`.

- **Mọi chỗ khác Data_Dictionary** (kiểu số, kiểu giờ, cột để trống được, cột kỹ thuật thêm, bảng nối) liệt kê ở `spec/physical_overrides.yaml` (máy đọc được). `spec_check` dùng file này, `check_drift` theo dõi nó.
- **Độ chính xác của số khác** (R11):
  - target, achievement, range_from / range_to: `Numeric(14,4)` (Data_Dictionary chỉ ghi Decimal);
  - norm_pct: `Numeric(6,4)` (-0.1500 … 0.1500);
  - trọng số, tỷ lệ chuẩn, dung sai: `Numeric(5,2)`.
- **Field List không phải danh mục** (`notification_setting.offset_days`, `recipients`): `JSONB` mảng. `recipients` là tên role.

## 3. Phiên bản và snapshot (BR-38, BR-39, BR-40)

| Khái niệm | Lưu ở đâu | Ghi chú |
|---|---|---|
| Bản gốc đang soạn (Draft / Revoked) | `template_kra_line`, `template_kpi_line`, `rubric_line` có `scope = 'Global'` | Corporate HR sửa trực tiếp ở đây |
| Version bản gốc đã publish | `template_version (template_code, version, content JSONB, published_at, published_by)` | `content` chụp đủ KRA, KPI, trọng số 2 tầng, rubric 10 mức, cùng thuộc tính KPI lúc publish (target, đơn vị, progress_type, direction, auto_rating). Không bao giờ sửa |
| Phần riêng đã duyệt của campus | Trọng số, KRA - KPI thêm / bỏ: `campus_template.override_lines`. Rubric riêng của campus: `rubric_line` có `scope = mã campus` | Rubric chỉ lưu ở một chỗ. Trong `override_lines`, dòng rubric chỉ là con trỏ, ví dụ `{item: "rubric COM-01"}` để hiện icon và lịch sử, không chứa giá trị. Dòng `rubric_line` có scope = campus tham chiếu `campus_template (template_code, org_code)` và `kpi (kpi_code)`, không qua `template_kpi_line`; nhờ vậy KPI do campus thêm (BR-10.1, ví dụ REQ-004 thêm ACA-05 ở C03) có rubric riêng. Corporate HR bỏ một KPI ở bản gốc thì đó là một item thay đổi của version mới: campus chọn Theo (bỏ KPI, rubric riêng thôi hiệu lực, lịch sử vẫn giữ) hoặc Giữ (phải gửi duyệt) theo BR-40.3 - 40.5 |
| Bản đang dùng của campus | `campus_snapshot (id, template_code, org_code, base_version, content JSONB, created_at, reason)` | Tạo mới mỗi lần bản đang dùng đổi (Apply, hoặc duyệt yêu cầu). `content` = version bản gốc + phần riêng đã duyệt. `campus_template.current_snapshot_id` trỏ tới bản mới nhất |
| Goal sheet | `goal_sheet.source_snapshot_id` → `campus_snapshot`; `source_version` (text, đúng Data_Dictionary, ví dụ "TPL-TCH v1 (C01, Applied)"); `previous_snapshot_id` khi được áp lại | New / Old khi áp lại = so `previous_snapshot_id` với `source_snapshot_id` |
| Goal line | Chép từ snapshot lúc giao: kra, kpi, trọng số, target. Cột kỹ thuật thêm: `unit`, `progress_type`, `direction`, `auto_rating`, `rubric JSONB` (10 mức: enabled, from, to, description) | BR-39.1: goal sheet là snapshot. Không đọc lại library hay template sau khi giao |

- **Template bản gốc (INC-3):** trọng số lưu theo % (30 = 30%); `version` = số lần publish (BR-38.6), cột kỹ thuật `revision` = số lần lưu để chặn người lưu sau (DR-05); `has_submitted_goal` tính khi đọc (INC-5 nối goal sheet).
- **Field suy ra:** effective_weight, progress, suggested_level, các điểm.
  - Chỉ một hàm được ghi vào, và hàm chỉ tính từ snapshot của chính goal sheet cùng dữ liệu đã nhập; không đọc library.
  - Sửa template, publish v2 hay revoke đều không đổi goal sheet đã giao, trừ khi áp lại theo BR-39.4.
- **`goal_sheet.l1_emp_code` (ADR-06, sửa):**
  - Chỉ đồng bộ theo Reports To khi goal sheet chưa Published.
  - Goal sheet Published giữ L1 lúc publish (lịch sử; Q-17 chốt 10/11/2026, DR-31, BR-29.2).
  - Phạm vi "team" khi lọc dữ liệu tính trực tiếp từ `employee.reports_to` và quy tắc backup; không dựa vào cột này.

## 4. Bảng bổ sung để chạy prototype (không thêm rule)

| Bảng | Vì sao cần | Nguồn |
|---|---|---|
| `role` | Danh mục 4 role (ROLE-CHR, ROLE-CAHR, ROLE-L1, ROLE-EMP) | xlsx Functional_Role |
| `user_account_role`, `user_account_campus`, `appraisal_policy_campus` | Field List (mục 2) | Data_Dictionary |
| `normalization_level` | Danh mục mức chuẩn hóa NL-M15 … NL-P15 | xlsx Normalization |
| `normalization_setting` | Cấu hình ở nút Settings của menu 4: số người tối thiểu của pool (mặc định 5) | Menu_Structure menu 4, BR-25.2 |
| `template_version`, `campus_snapshot` | Version và snapshot (mục 3) | BR-38.6, BR-39.1, BR-40.2 |
| `template_designation` | Field List `template.designation_codes` (chức danh áp dụng, INC-3) | DR-20 |
| `appraisal_policy_version` | Lịch sử mỗi lần lưu (tab History New / Old). Bật / tắt ghi sự kiện, không tạo version | BR-35.9 |
| `notification` | Hộp chuông, nhật ký gửi | BR-32.1 |
| `audit_log` | Mọi chuyển status: người thực sự làm, "làm thay cho", lý do, ngày hệ thống, giờ thật | BR-29.3, BR-45.2 |
| `system_clock`, `job_run` | Đồng hồ demo; job đã chạy cho ngày nào | Demo clock (câu 4), plan mục 4 |
| `hrms_change` | Nhật ký thay đổi từ HRMS giả lập | BR-45, Demo tools |
| `achievement_feed` | Achievement giả lập của KPI Automation (thay CRM, LMS, helpdesk) | BR-18.1, Demo tools |

**Feedback:**
- `phase` dùng đúng giá trị của Data_Dictionary: MY, YE-L1, YE-HR.
- Cột kỹ thuật `on_behalf_of`: backup làm thay cho L1 cũ (BR-45.2).
- **Goal line:** 4 cột kỹ thuật `my_self_ach_edited`, `my_l1_ach_edited`, `ye_self_ach_edited`, `ye_l1_ach_edited` (một cờ cho từng ô achievement: bên nhân viên / L1, Mid-Year / Year-End) = Y khi người nhập đã tự sửa ô đó; đồng bộ giả lập không ghi đè ô đã sửa (BR-18.1, BR-18.2; `physical_overrides.yaml`; CR004_1 finding 1, CR004_2 finding 3).
- Nhận xét của nhân viên khi tự đánh giá khác mức gợi ý (DR-18) cần thêm giá trị `YE-SELF`. Ai thấy và lúc nào: câu hỏi Q-21.

## 5. Bất biến kiểm bằng test (từ P3, theo increment sở hữu)

- Status của mọi bản ghi nằm trong tập state của `statuses.yaml`.
- L1 của goal sheet chưa Published = Reports To hiện tại (BR-29.2).
- Goal line không đổi khi template, library hay campus đổi, trừ lần áp lại (BR-39.1).
- Tổng 2 tầng của template Published = 100% (BR-02.2); range rubric liên tục (BR-08.1).
- Một campus một policy Active mỗi năm (BR-35.3). Một nhân viên một goal sheet mỗi chu kỳ.

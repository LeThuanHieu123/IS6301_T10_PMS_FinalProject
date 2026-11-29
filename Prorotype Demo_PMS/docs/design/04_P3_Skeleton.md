# 04. Thiết kế khung chạy P3 (walking skeleton), bản sửa sau reviewer G2

> Mục tiêu P3 (plan mục 6):
> - đăng nhập từng role thấy đúng menu;
> - seed đủ 72 nhân viên, 56 tài khoản;
> - dựng được scenario theo ngày;
> - đủ các khối lõi dùng chung.
>
> Chưa có màn hình nghiệp vụ của INC-1 trở đi.

## 1. Cấu trúc

```
backend/app/main.py                 FastAPI, router, CORS cho :5173
backend/app/core/config.py          .env: DATABASE_URL, TEST_DATABASE_URL, JWT_SECRET, DEMO_MODE, DEMO_PASSWORD, SPEC_DIR
backend/app/core/spec.py            nạp spec/*.yaml lúc khởi động: statuses, permissions (+ visibility), menu_access, milestones, glossary
backend/app/core/clock.py           today(), now() = ngày hệ thống + giờ thật (ADR-10), advance_to(date)
backend/app/core/dates.py           add_working_days, các hàm tính ngày khóa, hạn Submit lại, hạn tối đa… (golden test ngày)
backend/app/core/jobs.py            registry job, run_day(day), job_run (idempotent)
backend/app/core/auth.py            đăng nhập demo, JWT, kiểm tài khoản + nhân viên còn Active ở mỗi request
backend/app/core/roles.py           role của người dùng, tính lại ở mỗi request (mục 3)
(menu theo role nằm ở spec.menu_for: menu = hợp menu_access.yaml của các role; không cần file menu.py riêng)
backend/app/core/scope.py           phạm vi theo dòng: bảng mục 4
backend/app/core/visibility.py      ai thấy field nào theo giai đoạn: VIS-1 … VIS-8 (docx Bảng 3), một chỗ duy nhất. Làm ở INC-6 (VIS do INC-6 trở đi sở hữu; reviewer G3 chấp nhận hoãn)
backend/app/core/permissions.py     require(pm_id, right) theo permissions.yaml (luật đọc ô ở mục 5)
backend/app/core/state_machine.py   transition(entity, obj, event, ctx) theo statuses.yaml
backend/app/core/audit.py, notifications.py, errors.py, spec_check.py
backend/app/api/                    cửa vào HTTP, một file một nhóm: auth (đăng nhập, me), notifications, demo_guard, demo_accounts (danh sách tài khoản, đổi người dùng), demo_clock, demo_scenarios (reset, scenario)
backend/app/data/db.py              engine, SessionLocal, Base, release()
backend/app/data/*_tables.py        bảng: system_tables (clock, job, audit, notification, HRMS change), org_tables, access_tables; all_tables gom lại
backend/app/data/seed/              nạp từ spec/raw theo lớp (mục 6)
backend/app/services/               nghiệp vụ từng chức năng (từ INC-1), một file một việc
backend/app/scenarios/              scenario theo ngày (mục 6)
backend/alembic/, backend/tests/
frontend/src/pages (Login, Placeholder, DemoTools, PageLayouts = wireframe 4 khuôn trang), components (AppShell, ui/), data (api, auth, schema.d.ts), lib (format, menu, roles, status); xem frontend/src/README.md
```

- **ERD:** sinh từ model ở P3 (`tools/erd.py` → `docs/design/ERD.md`, Mermaid).
- **OpenAPI:** do FastAPI sinh. Cả hai đều có từ P3, vì P2 chỉ thiết kế ở mức bảng và nhóm API (03).

## 2. Lỗi và quyền ở API

| Trường hợp | HTTP | Body |
|---|---|---|
| Chưa đăng nhập, token hết hạn, tài khoản bị khóa | 401 | `{code: "AUTH"}` |
| Không có quyền theo `permissions.yaml` hoặc ngoài phạm vi | 403 | `{code: "PM-xx", message}` |
| Vi phạm rule nghiệp vụ | 409 | `{code: "BR-xx.y" hoặc "DR-xx", message}` |
| Bước chuyển status không có trong spec | 409 | `{code: "TR", message}` |
| Dữ liệu gửi lên sai kiểu (FastAPI) | 422 | `{code: "VALIDATION", message, detail}` |
| Không tìm thấy (route, đối tượng, scenario) | 404 | `{code: "NOT_FOUND", message}` |
| Demo tools khi tắt demo mode / đồng hồ bị lùi | 403 / 409 | `{code: "DEMO", message}` |
| Lỗi không lường trước | 500 | `{code: "SERVER", message}` (chi tiết chỉ ở log backend) |

- API chi tiết và **từng dòng của API danh sách** đều trả `allowed_actions`.
- Frontend chỉ hiện nút có trong danh sách đó.
- `allowed_actions` tính bằng **chính các hàm guard** mà API ghi dùng (`can_<hành động>(ctx, obj)`), nên nút hiện ra và API chấp nhận không bao giờ lệch nhau.

## 3. Đăng nhập và role

- Đăng nhập demo bằng mật khẩu chung trong `.env`, trả JWT.
- **Mỗi request đều đọc lại DB:** tài khoản phải Active và nhân viên phải Active. Nhờ vậy tài khoản vừa khóa không dùng được token cũ.
- **Role tính lại ở mỗi request:**
  - **Corporate HR, Campus HR:** theo `user_account_role` (seed từ cột "Role trong PMS"; chỉ nạp 2 role này).
  - **Employee:**
    - tạm thời (P3 - INC-4): tài khoản Active, designation `pms_eligible = Y`, và đơn vị của nhân viên là campus (đơn vị có chu kỳ đánh giá);
    - thật (từ INC-5): có goal sheet trong chu kỳ mới nhất của campus mình, kể cả khi chu kỳ đã Published / Closed. Nhờ vậy vẫn xem được final rating, hoặc dòng "Chưa có kết quả: thiếu L1 rating" (BR-36.5, BR-44.6). Gộp vào Q-18.
  - **L1:**
    - có ít nhất một direct report (Reports To = mình) đang có role Employee;
    - hoặc là backup resource của một nhân viên Inactive mà người đó còn direct report có role Employee (BR-45, Functional_Role ROLE-L1).
- **AC-8 của INC-01:** quy tắc trên phải cho ra đúng cột "Role trong PMS" của 56 / 56 tài khoản. Reviewer G2 đã chạy thử: 43 Employee.
  - Test không đọc cột này để tính role; chỉ dùng nó làm đáp án.
- **Tài khoản chưa có role nào** thấy 1.1 (ghi "chưa có việc") và 7.1 (Q-18 chốt 10/11/2026, DR-32; `menu_access.yaml` khóa `no_role`).

## 4. Phạm vi theo entity (scope)

| Entity | all (CHR) | campus (CAHR) | team (L1) | self (EMP) |
|---|---|---|---|---|
| Employee, org chart | mọi người | 7.2: nhân viên có `org_code` = campus mình. 7.1: xem câu hỏi Q-16 | 7.1: mọi người (xem cây) | 7.1: mọi người (xem cây) |
| Goal sheet và dữ liệu của nó | mọi goal sheet | goal sheet của nhân viên thuộc campus mình, **trừ goal sheet của chính mình** khi làm việc của HR (câu hỏi Q-14) | goal sheet của nhân viên có Reports To = mình; cộng goal sheet của direct report của L1 Inactive mà mình là backup, **trừ goal sheet của chính mình** (BR-45.4); chỉ người Active (decision 0004; docx 3.6: biến động khác của người được đánh giá nằm ngoài phạm vi) | goal sheet của chính mình |
| Template, bản campus, yêu cầu | mọi template, mọi campus | template đã publish (kể cả Revoked) cùng status của campus mình | - | - |
| Policy | mọi policy | policy Active hoặc đã chốt vào chu kỳ của campus mình | tham số của các chu kỳ mà direct report của mình đang thuộc (L1 ở HQ như EMP-002 không thuộc chu kỳ nào vẫn xem được) | tỷ lệ ở tab Year-End |
| Chu kỳ | mọi chu kỳ | chu kỳ của campus mình | - | - |
| Pool, Normalization | mọi pool | - | - | - |

- Campus của Campus HR = `employee.org_code` của chính họ.
- "Phụ trách" của Corporate HR chỉ để ưu tiên hiển thị (BR-12.1).
- **`visibility.py`** nhận vào người xem, quan hệ (self / L1 / backup / CAHR / CHR), goal sheet và giai đoạn (trước publish, đang chuẩn hóa, sau publish), rồi trả về các field được thấy, theo VIS-1 … VIS-8.
  - Mọi API của INC-6 tới INC-9 lọc field qua hàm này, không tự viết lại.

## 5. Đọc ô quyền trong `permissions.yaml`

- **Cột SYS** chỉ nhận đúng `X` (System thực thi), không có phạm vi.
- **Các cột CHR, CAHR, L1, EMP** theo mẫu `<quyền>/<phạm vi>[ <điều kiện>]`.
  - Quyền là chữ C R U A X; phạm vi là all, campus, team hoặc self.
  - Phần chữ sau đó là điều kiện, ví dụ "(tới khi Submit)", "(sau publish)", "+ Submit lại".
- `permissions.py` chỉ đọc quyền và phạm vi. **Không có luật "role rộng nhất thắng"** (reviewer G3, finding 3):
  - `grants()` trả mọi cặp (role, quyền) của người dùng có quyền đó;
  - màn hình danh sách lọc dòng bằng phép OR các phạm vi (`scope.employee_filter_any`);
  - hành động trên một đối tượng chọn quyền theo quan hệ (`permissions.pick`): của chính mình → quyền Employee; direct report → L1; cùng campus → Campus HR; mọi campus → Corporate HR;
  - với dữ liệu đánh giá của chính mình (`own_appraisal`), chỉ quyền Employee được dùng (đề xuất Q-14, BR-45.4).
- `core/actions.py` gom hành động = dòng PM + quyền + guard. `allowed_actions` và API ghi cùng gọi `evaluate`, nên nút hiện ra luôn được API nhận.
- Điều kiện thì service kiểm, có comment trỏ về BR / DR. Test của PM id đó phải có cả ca điều kiện đúng và ca điều kiện sai.
- **Ô không đúng mẫu thì nạp spec báo lỗi.** Test P3 đọc mọi ô có giá trị của `permissions.yaml` và phải đọc được tất cả.

## 6. Seed, reset, scenario

- **Seed theo lớp**, đọc `spec/raw` (bản trích xlsx v9.2). Mỗi bảng một hàm map; tên department trong sheet Employee đổi sang `dept_code` qua sheet Department.

| Lớp | Nội dung | Dùng từ |
|---|---|---|
| L0 | Org Unit, Department, Designation, Employee, User_Account, role gán tay, campus phụ trách | P3 |
| L1 | Appraisal Policy (sheet Appraisal_Cycle mục A), CYC-2025 của 5 campus (Closed) | INC-2 |
| L2 | KRA, KPI, Rating_Scale, template ở Draft | INC-3 |

- **Nguồn còn thiếu và cách xử lý:**
  - Mốc chi tiết của CYC-2025: sheet chỉ có ngày kích hoạt, ngày mở Mid-Year, ngày khóa. Các mốc còn lại lấy mốc 2026 lùi 1 năm, ghi "dữ liệu dựng cho chu kỳ đã đóng".
  - Người tạo / sửa policy: Corporate HR EMP-011 (ví dụ của Data_Dictionary).
  - Notification Setting chưa có danh mục mẫu: câu hỏi Q-19, cần trước INC-2.
- **Template publish ngày 05/01/2026** là scenario chạy service Publish của Corporate HR, không nạp sẵn là Published. Nhờ vậy TS-04 và TS-05 (Draft trước 05/01) chạy đúng luật.
- **Đếm sau seed:** chỉ tính dòng dữ liệu, tức dòng có mã đúng mẫu (EMP-xxx, ORG / HQ / Cxx, DEP-xxx, DES-xxx, email). Phải ra đúng 7 / 9 / 24 / 72 / 56.
- **`reset-demo`:** `DROP SCHEMA public CASCADE` → Alembic upgrade head → seed các lớp đã có → đồng hồ 01/01/2026. Dùng DROP SCHEMA thay cho downgrade (ADR-05) vì nhanh hơn, và không phụ thuộc script `downgrade()` (prototype không cần lùi migration). Endpoint reset và scenario nhả session của request trước khi xóa schema (lỗi tự treo đã gặp ở P3, có test HTTP).
- **Scenario:**
  - Luôn bắt đầu bằng `reset-demo`, rồi chạy thao tác qua service thật với đúng actor, xen kẽ với `advance_to(ngày)`.
  - Ngoại lệ được ghi thẳng: dữ liệu của hệ thống ngoài, gồm `hrms_change` (và hồ sơ nhân viên do HRMS gửi) và `achievement_feed`.
  - Tạo tài khoản cho Coordinator mới (TS-33) là một bước riêng `create_account` với actor Corporate HR, không do HRMS giả lập làm.
- **Achievement giả lập:**
  - Demo tools ghi vào `achievement_feed`.
  - Service đồng bộ của BR-18.1 chép sang goal line của KPI Auto Rating = On. Chỉ chạy bằng nút "Đồng bộ" ở Demo tools hoặc bằng job hằng ngày trong Year-End; **không chạy khi xem**.
  - Chỉ ghi vào ô achievement mà bên đó (nhân viên hoặc L1) chưa tự sửa và chưa Submit: ô của nhân viên theo PM-18, ô của L1 theo PM-28 (BR-18.1, BR-18.2; cờ `*_ach_edited` của từng ô; CR004_2 finding 3). Ví dụ COM-03 của Cao Minh Quân: nhân viên sửa 36 thành 34 giờ thì lần đồng bộ sau không ghi đè 34; ô của L1 vẫn nhận số mới nếu L1 chưa sửa, chưa Submit.

## 7. Đồng hồ, ngày và job

- **Quy ước ngày:**
  - Mốc "từ ngày X" chạy vào ngày X. Ví dụ chu kỳ sang Mid-Year ngày 01/06, sang Year-End ngày 01/10, sang Normalization ngày 01/12.
  - Mốc "tới hết ngày X" chạy vào ngày X + 1. Ví dụ tự đóng Mid-Year ngày 01/08; khóa self vào ngày hạn của từng người + 1; khóa L1 ngày 16/12.
  - Ngày khóa điều chỉnh (02/05) là ngày bắt đầu bị khóa, nên tự Rejected chạy ngày 02/05.
- **Điều kiện chạy là trạng thái**, không phải `ngày == hạn`. Mỗi job chọn mọi bản ghi đã tới hạn mà chưa xử lý (`due < today()`, hoặc `<=` với mốc "từ ngày"). Vì vậy:
  - nhảy đồng hồ xa vẫn không sót việc;
  - chạy lại không làm hai lần.
- **Ngày làm việc:** thứ Hai - thứ Sáu, chưa tính ngày lễ (câu hỏi Q-15). Golden: 31/10/2026 + 5 ngày làm việc = 06/11/2026.
- **Thứ tự trong `run_day`** (một danh sách dùng chung cho 01 và 04):
  1. đổi status chu kỳ;
  2. khóa và tự đóng: Mid-Year, self Year-End, L1 Year-End;
  3. tự Rejected ở ngày khóa;
  4. nhắc hạn và nhắc quá hạn theo 8.4, gồm nhắc quá hạn Submit lại (BR-39.8).
- Ở P3 registry còn rỗng; từng increment tự đăng ký job của mình.

## 8. Gate G3 (khớp plan mục 6)

- Test menu MN-x.y xanh cho 4 role và cho tài khoản nhiều role.
- Golden test ngày (`dates.py`) xanh: 02/05, 01/05, 28/02, 27/04, 08/05, 22/03, 06/11, 01/08, 16/12.
- Seed L0 đếm đúng. Một scenario khói chạy được: reset, rồi `advance_to` qua nhiều ngày, job idempotent, không lùi được.
- State machine chặn bước chuyển không có trong spec. `spec_check` xanh.
- RTM: 2 mục BR-32.1 (hạ tầng thông báo) và PM-39 (gửi thông báo) của P3 có test.
- `check_all` xanh; reviewer PASS.

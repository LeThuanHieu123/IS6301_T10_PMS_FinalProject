# G4.1: review INC-1 Organization + Access (sau code) | 10/11/2026 | Thẩm định viên PMS (Opus)

Phạm vi: snapdiff `G3` → `INC-1-built` (47 file mới, 15 file sửa), `backend/app/{api,services}` của INC-1, `backend/tests/test_inc1_*.py`, frontend pages / components INC-1, brief INC-01 (AC-1 - AC-12), decision 0004, 0007, PROGRESS "Chỗ tự diễn giải ở INC-1". Thử API thật trên `pms_review` (TestClient, đã reset seed lúc đầu và lúc cuối).

## 1. Kết luận

**PASS có điều kiện.** Không có Blocker / Major. Phạm vi theo campus, khóa / mở khóa, BR-30.1, BR-45.1, DR-37, DR-32 đều đúng khi gọi thẳng API. Còn 5 Minor (2 lỗ hổng test, 1 chỗ tự diễn giải chưa ghi, 2 chỗ 8.3 chưa chặn) và 1 câu hỏi nghiệp vụ thật (Q1: L1 ở HQ không xem được direct report của mình). Sửa F3 - F5 trước demo; F1, F2 chờ Q2.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| 1 | Minor | `services/access/lock.py:19` `_can_lock`; `services/access/accounts.py:72` `update_roles` | Thử: `allowed_actions` của chính EMP-003 = `['edit_roles','lock']`; EMP-003 PATCH chính mình `manual_roles: []` → 200, ngay sau đó `GET /accounts` → 403 PM-03. Bỏ được CHR của cả 12 tài khoản. | Corporate HR tự khóa được chính mình, tự bỏ được role CHR của mình, và bỏ được role CHR của người cuối cùng. Sau đó không ai vào 8.3 được nữa (chỉ cứu bằng reset demo). | Chờ Q2. Nếu bro duyệt: chặn `lock` và bỏ CHR trên tài khoản của chính mình, chặn bỏ CHR cuối cùng (`RuleError`), ẩn nút theo `allowed_actions`; thêm 1 test. |
| 2 | Minor | `api/accounts.py:17` `RolesIn`; `accounts._set_roles` | Thử: gán `CAHR` cho `bao.tq.002` (EMP-002, HQ) → 200, roles `['CAHR','L1']`. Phạm vi "campus" = Org Unit của người xem, nên người này thành "Campus HR của HQ": xem được cả hồ sơ HQ, kể cả người đã nghỉ. | Role Campus HR gán được cho người ở HQ. Mọi tài khoản CAHR trong xlsx User_Account đều ở campus. | Chờ Q2. Đề xuất: chỉ cho gán CAHR khi nhân viên thuộc một campus (`org_type = Campus`), 422 nếu không; thêm 1 test. |
| 3 | Minor | `core/roles.py:22` (role EMP đọc `pms_eligible`); `pages/OrgStructure.tsx:39` | Màn hình ghi "đổi cờ chỉ ảnh hưởng lần giao mục tiêu sau", nhưng tắt cờ thì role Employee mất ngay (PROGRESS, chỗ tự diễn giải 6). | Chữ trên màn hình hứa một điều mà hệ thống chưa làm. Nếu quy tắc tạm này còn tới INC-5, người đang có goal sheet sẽ mất quyền xem bản của chính mình, trái DR-19. | Ghi vào DoR của brief INC-05: role Employee giữ nguyên khi người đó đã có goal sheet trong chu kỳ đang chạy (suy ra từ DR-19, không cần hỏi lại). Tới lúc đó, demo INC-1 không bấm tắt cờ, hoặc đổi câu thành "goal sheet đã giao giữ nguyên (INC-5)". |
| 4 | Minor | `services/hrms_mock/apply.py:6` | Docstring ghi "status → Active again: the account stays Locked until Corporate HR unlocks it". Thử: EMP-036 Inactive → Active thì tài khoản vẫn `Locked`, `allowed_actions` có `unlock`. | Đây là chỗ tự diễn giải thứ 8 nhưng không có trong 7 mục ở PROGRESS và không có test. Hỏng rule này (tự mở lại, hoặc không mở được) thì không test nào đỏ. | Thêm vào PROGRESS mục "Chỗ tự diễn giải"; thêm 1 test vào `test_inc1_hrms.py`: Inactive → Active thì vẫn Locked, CHR mở khóa được, đăng nhập lại được. |
| 5 | Minor | `services/org/org_chart.py:47` (`_has_active_below`); `tests/test_inc1_hrms.py` | Cả hai test BR-30.1 đều dùng L1 nghỉ việc mà còn direct report (EMP-037, EMP-002). EMP-039 Inactive chỉ được test ở 7.2. | Vế "người Inactive không hiện" của BR-30.1 với người không có direct report chưa có test đỏ. Nếu `_has_active_below` luôn trả True, người nghỉ việc nào cũng thành một ô "Vị trí trống", và không test nào bắt được. | Thêm test: EMP-040 Inactive → chart C02 không có EMP-040, số ô `vacancy` = 0, tổng quan C02 = 8. |
| 6 | Nit | `services/org/visibility.py:17` | `ACTIVE_ONLY = 'chỉ người Active'`, so khớp chuỗi con trong `condition` của PM-02. | DR-37 phụ thuộc đúng câu chữ trong xlsx. Test DR-37 sẽ đỏ nếu câu đổi, nên chỉ là Nit. | Để nguyên, hoặc chuẩn hóa thành cờ `active_only` trong `spec/permissions.yaml` khi có dịp. |

## 3. Câu hỏi cho BA lead

- **Q1 (nghiệp vụ thật, nên chốt trước demo).** EMP-002 (Director Academics, ở HQ) là L1 và backup của 5 Principal ở C01 - C05. Theo PM-02 (L1: R/campus, "người ở HQ: HQ"), EMP-002 bị chặn khi mở panel, 7.2 và org chart của chính 5 direct report đó (thử: `GET /employees/EMP-017` → 403). Test `test_directory_rows_follow_campus_scope` cũng đang khóa cứng hành vi này. Khi cả EMP-037 và EMP-036 nghỉ, chart C02 ghi "Backup đang làm thay: Trần Quốc Bảo (EMP-002)", nhưng chính EMP-002 không mở được chart C02.
  - **Đề xuất:** PM-02 cho L1 = campus mình **cộng** direct report (kể cả team làm thay qua backup, BR-45), chỉ người Active. Áp cho 7.2 và panel; org chart theo người giữ theo campus. Đổi qua CR: sửa ô L1 của PM-02 trong Role_Permission, rồi thêm 1 test.
- **Q2 (chặn thao tác ở 8.3, không có BR làm gốc nên cần bro duyệt).** Có chặn những việc sau không: (a) Corporate HR tự khóa chính mình hoặc tự bỏ role CHR của mình; (b) bỏ role CHR của người cuối cùng; (c) gán Campus HR cho người không thuộc campus?
  - **Đề xuất:** chặn cả 3. Đây là chặn kỹ thuật của 8.3, không đổi luồng PMS.
- **Q3 (nhỏ, có thể giữ nguyên).** Chỗ tự diễn giải 2: ở 7.2, Corporate HR / Campus HR thấy được dòng EMP-037 (Inactive, DR-37), nhưng cột Reports To của EMP-038 lại ghi "Vị trí trống · …", không ghi EMP-037, tức là giấu một dữ liệu HRMS mà chính HR có quyền xem.
  - **Đề xuất:** riêng CHR / CAHR ở 7.2 hiện "EMP-037 Hoàng Gia Huy (đã nghỉ) · Backup đang làm thay: …". Panel 7.1, org chart, L1 và Employee giữ như hiện tại.

**Đánh giá 7 chỗ tự diễn giải ở PROGRESS:**
- (1) Backup "dùng được" = Active và có tài khoản Active: đúng decision 0004 ("backup cần có tài khoản PMS") và TS-33.3. OK.
- (2) Reports To ghi ô vị trí trống: xem Q3.
- (3) Chế độ "cả đơn vị": theo docx Hình 3, 4, không mở thêm dữ liệu ngoài PM-02. OK.
- (4) EMP-073 dựng cho demo: TS-33.1 chỉ ghi "Coordinator mới", đã ghi rõ là không có trong xlsx. OK.
- (5) Username = email; campus phụ trách chỉ cho CHR: theo cột của xlsx User_Account. OK.
- (6) Tắt PMS eligible đổi role ngay: xem F3 (việc của INC-5, không phải câu hỏi nghiệp vụ).
- (7) Số người chỉ đếm Active: nhất quán với BR-30.1. OK.
- Thêm một chỗ thứ 8 chưa được ghi: xem F4.

## 4. Đã kiểm tra mà không thấy lỗi

- `check_all --gate INC-1`: OK (drift, briefs, 78 test, ruff, typecheck, api client, ERD, RTM 20/20, changelog, mọi file ≤ 300 dòng).
- Phạm vi campus (thử API thật):
  - Campus HR C02 gọi org chart C04 / HQ và panel người C04 → 403 PM-02.
  - Lọc `dept` mà không có `org` vẫn chỉ ra C02.
  - L1 / Employee gọi `status=Inactive|all` hoặc panel của người đã nghỉ → không thấy / 403 (DR-37).
  - Người nhiều role (CAHR + EMP) thấy hợp các phạm vi, kể cả người đã nghỉ.
  - Corporate HR phụ trách C02 mở được C04 (BR-12.1, TS-16.1).
- DR-32: tài khoản không có role chỉ thấy MN-1.1, MN-7.1; mọi API PM-02 trả 403; tổng quan không có nút "Show details".
- Khóa và trạng thái:
  - SYS tự khóa khi nhân viên Inactive, audit ghi `SYS`; token cũ bị chặn ngay, cả khi khóa tay.
  - Mở khóa bị chặn khi nhân viên Inactive (409 BR-30.2).
  - `create_account` đi qua state machine, kiểm actor có role CHR.
  - Không tạo được tài khoản trùng hoặc cho người Inactive.
- BR-30.1 / BR-45.1:
  - TS-33.1 trọn vẹn: ô vị trí trống không lộ tên người đã nghỉ; vị trí trống lồng nhau (EMP-037 rồi EMP-036 nghỉ) hiện đúng 2 ô và đúng nhãn backup.
  - Biến thể EMP-002 khớp TS-33.3.
  - Panel hiện backup của cả 72 người đúng như sheet Employee.
- AC-9:
  - OpenAPI không có route ghi department / designation / employee / backup, ngoài PM-40.
  - HRMS giả lập trả 403 khi tắt demo mode; chặn Reports To tạo vòng lặp hoặc trỏ tới người đã nghỉ.
  - Demo tools mở cho mọi người dùng khi bật demo mode: đúng plan (vùng đã duyệt).
- Frontend chỉ dựa vào `allowed_actions` / `can_see_inactive`, có ghi "Nguồn: HRMS". Code chia đúng pages / components / data, services mỗi file một việc, dùng lại `core` (scope, actions, state_machine, audit).

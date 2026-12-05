# INC-05 Employee Goal Setting (menu 3)

> **CR-020 / CR-021 (27/11/2026, decision 0022, docs v19)** đổi brief này: menu 3 không còn nút Apply (goal sheet giao khi Campus HR bấm Apply ở 2.2), danh sách theo nhân viên của chu kỳ (có người chưa giao), thẻ số, giao lại template nhiều dòng một lần, thêm "Nhắc nộp mục tiêu". Chi tiết ở mục "CR-020 / CR-021" cuối phần viết tay.

- **Nguồn:** docx 4.5 (SP3), 4.6 (SP4), 5.1 (menu 3), 5.2 E (cửa sổ điều chỉnh); BR-13 - BR-15, BR-29 (vế goal sheet theo L1 hiện tại), BR-32 (Automatically Assign Goal), BR-38 (vế campus Revoked), BR-39 (vế áp lại).
- **Phụ thuộc:** INC-1 (Employee, Reports To, tài khoản), INC-2 (chu kỳ, goal_lock_days, goal_resubmit_days), INC-4 (bản đang dùng của campus).
- **Trạng thái brief:** sẵn sàng (DoR) ngày 24/11/2026. Giao diện theo `docs/design/06_UI_Standard.md` (khuôn L, khuôn T, form mục 9, bảng CR-016, người / thời gian tạo - cập nhật CR-015, "—" cho ô trống, badge đếm và màu nút CR-019).
- **Quyết định riêng của INC-5:** decision 0020 (B2 dữ liệu mẫu 2026, B3 template chưa Apply ở campus, B4 mở lại rubric sau khi áp lại); decision 0009 F3 / G3 (bộ dữ liệu 2025).
- **DoR thêm (reviewer G4.1 F3, suy ra từ DR-19):** khi chuyển role Employee sang quy tắc thật, người đã có goal sheet trong chu kỳ đang chạy giữ role Employee dù cờ PMS eligible bị tắt; cờ chỉ ảnh hưởng lần giao mục tiêu sau.
- **Tài khoản dùng trong TS:** Campus HR C01 EMP-027 `phuong.qt.027` (TS-27.1, TS-37.1), C03 EMP-050 `nhung.th.050` (TS-08.1, TS-35.1), C05 EMP-069 `anh.htm.069` (TS-08.1, TS-08.2); Corporate HR EMP-004 `long.pd.004` (publish, sửa chức danh template), EMP-011 `thao.bt.011` (xóa TPL-TCH, TS-24.2), EMP-007 `nam.pv.007` (tạo tài khoản TS-35.1); Employee EMP-022 Cao Minh Quân (Submit mục tiêu khi demo).

## Khái niệm dùng trong increment
- **Goal sheet** (Data_Dictionary Goal Sheet): một nhân viên một goal sheet mỗi chu kỳ của campus mình. Mã `GS-<năm>-<số của mã nhân viên>` do hệ thống sinh (DR-44), ví dụ EMP-022 năm 2026: GS-2026-022.
- **Goal line:** một dòng mỗi KPI, chép từ **bản đang dùng của campus lúc giao** (`campus_snapshot`, INC-4): KRA, trọng số 2 tầng, target và thuộc tính KPI, rubric 10 mức (BR-39.1). Sửa library, template, publish version mới sau đó không đổi goal sheet, trừ lần áp lại (BR-39.4).
- **Kết quả giao** (bộ lọc của menu 3, docx 4.5): Đã giao (Assigned trở đi) / Chưa có template / Trùng template (Exception, cột `exception_reason` = `no_template` / `multiple_templates`).
- **Khớp template** của một nhân viên: template Published có chức danh của người đó (DR-20) và có campus của người đó trong Cơ sở áp dụng của bản đã publish gần nhất (BR-38.9), campus không ở status Revoked. Khớp 0 → chưa có template; khớp 2 trở lên → trùng template; khớp 1 mà campus chưa có bản đang dùng (New lần đầu, chưa Apply ở 2.2) → chưa có template (decision 0020 B3).
- **Lần giao đầu của campus:** lần đầu Campus HR bấm Apply Template Library to Employee trong chu kỳ (chu kỳ đã có goal sheet). Sau đó người mới vào được giao tự động (BR-13.2).

## Màn hình
1. **Menu 3 danh sách goal sheet** `/goal-setting` (khuôn L; một màn hình cho mọi role, DR-36)
   - Đầu trang: tiêu đề "Employee Goal Setting", số goal sheet. Ô **Chu kỳ** nằm trong **Bộ lọc** (CYC-2026, CYC-2025; mặc định chu kỳ mới nhất có goal sheet trong phạm vi, Campus HR: chu kỳ đang chạy của campus mình). Chu kỳ 2025 chỉ xem.
   - Nút chính (Rose) của Campus HR: **Apply Template Library to Employee** (PM-13, theo `allowed_actions`; bị chặn thì nút tắt kèm lý do, ví dụ "CYC-2026 (C01) chưa kích hoạt" hoặc "Đã qua ngày đóng Mid-Year 31/07/2026"). Bấm → hộp xác nhận do backend tính (chạy thử, chưa lưu): "Sẽ giao N người (theo template); trùng template M người; chưa có template K người (báo Corporate HR); đã có goal sheet X người (giữ nguyên)" → **Apply**.
   - `StatusTabs` theo status goal sheet: "Tất cả" + các status đang có goal sheet trong phạm vi và chu kỳ đang chọn, theo thứ tự Status_Catalog (13 status, không hiện tab rỗng).
   - Bộ lọc: Kết quả giao; Campus (Corporate HR); Template; Quan hệ (chỉ hiện khi người xem có từ 2 quan hệ trở lên: Của tôi / Direct report / Campus mình, DR-36); Tạo; Cập nhật. Ô tìm: tên, mã nhân viên, mã goal sheet.
   - `DataTable`: `#` | Nhân viên (`PersonCell`: tên; dòng dưới: mã · chức danh) | Goal sheet (GS-…) | Campus | Template (mã; dòng dưới: bản lúc giao, ví dụ "v1 + phần riêng") | L1 | Kết quả giao (badge: Đã giao / Chưa có template / Trùng template) | Nộp mục tiêu (ngày Submit hoặc "—"; dòng dưới: hạn, đỏ khi quá hạn) | Quan hệ (khi có từ 2 quan hệ) | Tạo | Cập nhật | Status | Thao tác (⋮: Xem chi tiết, Giao lại thủ công theo `allowed_actions`). Khóa `#` + Nhân viên và cột Thao tác khi cuộn ngang (CR-016).
   - Không có dòng: "Chưa có goal sheet nào trong chu kỳ này".
2. **Chi tiết goal sheet** `/goal-setting/GS-2026-022` (khuôn T)
   - Đầu trang: ←, "Goal sheet: Cao Minh Quân", badge status; meta "GS-2026-022 | CYC-2026 (C01) | TPL-TCH v1 | Cập nhật lần cuối …". Nút theo `allowed_actions`: Employee **Submit mục tiêu** (Rose; tắt kèm lý do "Mở rubric của 2 KPI còn lại: ACA-02, COM-01", BR-15.1); Campus HR / Corporate HR **Giao lại thủ công** (goal sheet Exception trùng template).
   - Dải báo: goal sheet được áp lại ("Áp lại ngày 15/03/2026 theo TPL-NAS v2: Submit lại trước 22/03/2026", đỏ khi quá hạn); Exception ("Trùng template: TPL-TCH, TPL-SRT. Campus HR chọn một template" / "Chưa có template cho Teacher ở C05: đã báo Corporate HR" / "TPL-XYZ chưa có bản đang dùng ở C03 (Apply ở 2.2)").
   - Tab **Mục tiêu** (mặc định): thẻ số (KRA, KPI, Rubric đã xem a / b: chỉ hiện cho chính nhân viên); bảng KRA như 2.2 (Mã, Tên KRA, Trọng số KRA), mở ra thẻ KPI: mã, tên, trọng số trong KRA, trọng số hiệu lực, target + đơn vị, cách đo, chiều tốt, cộng dồn, Auto Rating; nút **Xem rubric** (popup 10 mức: Mức, Range, Description, mức tắt ghi "Tắt"); chip "Đã xem" / "Chưa xem" cho chính nhân viên. KPI có thay đổi sau khi áp lại: khung indigo + chip "Có thay đổi", New ở trên, Old (bản trước khi áp lại) đóng mở được (giống trang yêu cầu CR-018).
   - Tab **Thông tin**: `FieldList` Mã goal sheet, Nhân viên, Chức danh, Campus (pool), Chu kỳ, L1 hiện tại, Template, Bản lúc giao (`source_version`), Kết quả giao, Hạn nộp mục tiêu, Ngày Submit, Người Submit, Ngày áp lại, Hạn Submit lại, Tạo, Cập nhật lần cuối.
   - Tab **History**: các lần giao (tự động / thủ công / người mới vào), Submit, áp lại (version, ngày, hạn), người làm, ngày.
   - Tab Mid-Year, Year-End: INC-6, INC-7.
3. **Drawer "Giao lại thủ công"** (`FormDrawer`): ô khóa Mã goal sheet | Nhân viên | Chức danh | Campus; `Select` **Template \*** (chỉ các template đang trùng có bản đang dùng ở campus); dòng xem trước "TPL-TCH v1 + phần riêng · 3 KRA · 6 KPI"; 4 ô Tạo / Cập nhật chỉ đọc; đáy Hủy, **Giao**.
4. **Hộp xác nhận ở 2.2 (BR-39.5, sửa màn hình INC-4):** Apply, Tiếp tục (Version mới), Gửi duyệt, Duyệt thêm dòng do backend tính: "8 nhân viên đang có goal sheet TPL-NAS ở C01 sẽ phải Submit lại, hạn 22/03/2026". Gửi duyệt (chưa biết ngày duyệt): "… sẽ phải Submit lại khi yêu cầu được duyệt, hạn 7 ngày sau ngày duyệt (không sớm hơn 28/02/2026)". Không có goal sheet nào thì không hiện dòng này.
5. **Demo tools → HRMS giả lập:** thêm 2 bộ thay đổi cho TS-35.1: "Giáo viên A vào C03" (EMP-080) và "Giáo viên B vào C03" (EMP-081), hồ sơ minh họa không có trong xlsx; tạo tài khoản vẫn là bước của Corporate HR ở 8.3.

## API (prefix `/api`)
- `GET /goal-sheets?cycle=CYC-2026` → `{cycles, cycle, rows, relations, apply: {org_code, cycle_code, allowed, blocked}}`; mỗi dòng có `relation`, `assign_result`, `exception_note`, `due`, `overdue`, `allowed_actions`. Lọc khác làm ở frontend trên `rows` (như 2.2).
- Hộp xác nhận ở 2.2 (BR-39.5): các câu trả lời chạy thử (`check`) của Apply, Version mới, Đề xuất thay đổi và trang yêu cầu (Duyệt) có thêm khối `resubmit {count, due, text}`.
- `POST /goal-sheets/apply {cycle, check}`: Campus HR, chu kỳ đang chạy của campus mình. check = chạy thử (đếm, không lưu).
- `GET /goal-sheets/{id}`: thông tin, KRA - KPI, thay đổi New / Old, rubric đã xem, `allowed_actions`, `blocked`, `revision`.
- `POST /goal-sheets/{id}/rubric-viewed {kpi_code}`: ghi "đã xem" khi chính nhân viên mở rubric (người khác mở không tính).
- `POST /goal-sheets/{id}/submit {revision}`; `POST /goal-sheets/{id}/reassign {template_code, revision, check}`; `GET /goal-sheets/{id}/history`.
- Lệnh mang `revision` cũ bị chặn 409 `DR-05` (ví dụ goal sheet vừa được áp lại trong lúc nhân viên đang xem).

## Dữ liệu
- Bảng `goal_sheet`, `goal_line` đủ cột của Data_Dictionary (cột của INC-6 trở đi để trống) + cột kỹ thuật ở `spec/physical_overrides.yaml`: goal_sheet `goal_due` (hạn nhắc nộp mục tiêu), `goal_submitted_at`, `revision`, người / thời gian tạo - cập nhật; goal_line `kra_name`, `kpi_name`, `kra_order`, `kpi_order`, `rubric_viewed_at`. Migration riêng.
- **CYC-2025 (lớp seed L3, decision 0009 F3):** 49 goal sheet GS-2025-…, cùng 49 người, KRA - KPI của template theo chức danh (nội dung bản gốc như v1, không có phần riêng của campus), status **Goal Submitted** (INC-6 - INC-8 nạp tiếp Mid-Year, Year-End, chuẩn hóa, publish); giao 15/01/2025, nộp rải 03/02 - 27/02/2025; Tạo = Hệ thống 15/01/2025, Cập nhật = nhân viên lúc Submit.
- **Scenario `S-GOAL2026` (01/03/2026)**, sau `S-CAMPUS2026` (decision 0020 B2): 15/01 Campus HR đầu tiên của mỗi campus bấm Apply Template Library to Employee (49 goal sheet, 0 ngoại lệ); 46 người Submit rải 02/02 - 27/02; còn Assigned: EMP-022, EMP-031, EMP-032.
- **Scenario `S-REQ2026` chạy sau `S-GOAL2026`** (không đổi dữ liệu Local_Config_CR: REQ-004 rút trước khi duyệt, REQ-005 còn chờ, nên không goal sheet nào bị áp lại).
- **Scenario `S-REAPPLY2026` (15/03/2026, TS-27.1)**, nhánh riêng sau `S-GOAL2026`: 10/03 EMP-004 revoke TPL-NAS, sửa description 3A của OPS-01, publish v2; 15/03 Campus HR C01 chọn Theo, Apply → 8 goal sheet TPL-NAS của C01 về Assigned, hạn Submit lại 22/03/2026.
- reset-demo (01/01/2026): có 49 goal sheet 2025; chưa có goal sheet 2026.

## Acceptance criteria
- **AC-1 Dữ liệu mẫu:** reset-demo: 49 goal sheet CYC-2025 Goal Submitted; role của 62 tài khoản theo quy tắc thật khớp cột "Role trong PMS" của xlsx. `S-GOAL2026`: 49 goal sheet CYC-2026 (46 Goal Submitted, 3 Assigned), goal sheet TPL-TCH ở C02 có rubric COM-01 riêng (REQ-001), TPL-AST ở C04 có KRA-03 = COM-02 60%, COM-01 40% (REQ-003); 49 thông báo `GOAL_ASSIGNED`. `S-REQ2026`: vẫn 49 goal sheet, không goal sheet nào bị áp lại.
- **AC-2 Apply và giao tự động (BR-13.1, BR-14.1, BR-14.2, BR-32.2, BR-38.5, BR-02.5, DR-10, DR-20, TS-08.1, decision 0020 B3):** hộp xác nhận đếm đúng trước khi lưu; khớp 1 template → Assigned theo bản đang dùng; trùng → Exception trùng template; thiếu, template Revoked hoặc chưa có bản đang dùng → Exception chưa có template + `NO_TEMPLATE` cho Corporate HR; KRA / KPI trọng số 0% không thành dòng; bấm lại không tạo trùng, goal sheet Exception đã đủ điều kiện sang Assigned; Corporate HR không Apply được.
- **AC-3 Giao lại thủ công (BR-14.1, DR-24, DR-29, PM-16, TS-08.2):** chỉ goal sheet trùng template, chọn một trong các template đang trùng; Campus HR cho goal sheet campus mình trừ goal sheet của Campus HR; Corporate HR cho goal sheet của Campus HR; sau 31/07 bị chặn, goal sheet giữ Exception.
- **AC-4 Submit (BR-15.1, PM-17, DR-05):** chỉ chính nhân viên; nút tắt tới khi đã mở rubric của mọi KPI; Submit xong Goal Submitted, ghi ngày và người nộp; L1, Campus HR, Corporate HR chỉ xem.
- **AC-5 Áp lại (BR-39.4, BR-39.5, BR-15.2, DR-08, TS-27.1, decision 0020 B4):** bản đang dùng đổi trong cửa sổ → mọi goal sheet Assigned / Goal Submitted của template ở campus (kể cả Campus HR) về Assigned, có New / Old, hạn Submit lại = max(hạn nộp, ngày áp lại + 7); chỉ KPI có thay đổi phải mở lại rubric; báo nhân viên và L1 (`GOAL_REAPPLIED`); goal sheet chu kỳ khác (CYC-2025) và Exception không đổi; hộp xác nhận ở 2.2 báo số người và hạn. Bản mới mà mục tiêu không đổi (ví dụ chỉ thêm chức danh) thì không áp lại: goal sheet chỉ ghi bản mới và History, giữ status (decision 0021 B2).
- **AC-6 Người mới vào (BR-13.2, BR-13.3, DR-09, TS-35.1):** sau lần giao đầu, tới hết 31/07: hồ sơ HRMS mới + tài khoản → giao tự động theo bản đang dùng lúc giao, hạn nhắc = max(hạn nộp, ngày giao + 7), không quá 31/07; sau 31/07 không giao.
- **AC-7 Phạm vi và role (BR-36.9, DR-29, DR-36, DR-40, PM-13 - PM-17, TS-37.1):** Corporate HR mọi goal sheet; Campus HR campus mình trừ goal sheet của Campus HR (kể cả cùng campus), goal sheet của chính mình chỉ quyền Employee; L1 direct report (chỉ xem); Employee của mình; mở thẳng đường dẫn ngoài phạm vi → 403. Role Employee theo quy tắc thật cho cùng kết quả với quy tắc tạm ở dữ liệu mẫu.
- **AC-8 Khóa và template (BR-35.10, DR-42, TS-21.3, BR-38.8, BR-38.10, TS-24.2):** chu kỳ đã có goal sheet: khóa ngày mở Mid-Year, số ngày khóa, số ngày Submit lại; template Revoked có goal sheet đã Submit (kể cả đã Submit rồi bị áp lại) không xóa được; template Revoked chưa ai Submit xóa được, goal sheet Assigned giao từ đó về Exception "chưa có template" và báo Corporate HR (decision 0021 B1); bỏ campus khỏi template Revoked không đổi goal sheet đã giao.
- **AC-9 Mã, L1, snapshot (DR-44, BR-29.2, BR-39.1, DR-19):** mã GS-<năm>-<số>; L1 của goal sheet chưa Published theo Reports To hiện tại; sửa template / library sau khi giao không đổi goal line; tắt PMS eligible không đổi goal sheet đã giao.
- **AC-10 Nhắc quá hạn Submit lại (BR-39.8):** `RESUBMIT_OVERDUE` theo lịch 8.4 (sau hạn 1, 3 ngày) cho nhân viên và Campus HR của campus (goal sheet của Campus HR: Corporate HR).
- **AC-11 Giao diện:** checklist mục 10 của chuẩn UI; E2E Playwright cho TS-08.1, TS-27.1, TS-37.1 và đường Submit (BR-15.1) với đúng tài khoản.

### Chỗ tự diễn giải ở INC-5 (BA lead có thể CR)
- **Role Employee thật (design 04 §3):** có goal sheet trong chu kỳ mới nhất (theo năm) của campus mình **đã có goal sheet**. Ví dụ 02/01/2026: CYC-2026 C01 Active nhưng chưa giao, nên mọi người vẫn là Employee nhờ goal sheet CYC-2025; từ 15/01 tính theo CYC-2026. L1 = có direct report Active mang role Employee (như cũ).
- **Khi nào bấm Apply được:** chu kỳ của campus Active hoặc Mid-Year, tới hết ngày đóng Mid-Year (31/07). Chu kỳ Draft, Year-End trở đi hoặc Closed: nút tắt kèm lý do.
- **Hạn nhắc nộp mục tiêu của mọi lần giao** = max(hạn nộp mục tiêu, ngày giao + số ngày Submit lại), không quá ngày đóng Mid-Year; lần giao đầu 15/01 → 28/02. Công thức của BR-13.2 dùng cho cả người được giao lại thủ công hoặc giao lại từ Exception sau hạn (ví dụ giao lại 15/03 → hạn 22/03).
- **Áp lại:** chỉ goal sheet của chu kỳ đang chạy; người đã Submit thì ngày / người Submit cũ chỉ còn trong History; Old = bản trước khi áp lại (không phải bản gốc).
- **Rubric đã xem:** chỉ tính khi chính nhân viên mở rubric; L1 / HR mở không tính. Chỉ trọng số KRA đổi thì không KPI nào phải mở lại (decision 0020 B4).
- **Thông báo:** `GOAL_ASSIGNED` gửi người vừa được giao (kể cả giao lại từ Exception); `NO_TEMPLATE` gửi Corporate HR phụ trách campus (không ai phụ trách thì mọi Corporate HR, như INC-2), chỉ khi goal sheet mới vào "chưa có template"; `RESUBMIT_OVERDUE` của goal sheet Campus HR gửi Corporate HR thay cho Campus HR (DR-29).
- **L1 của goal sheet (BR-29.2):** HRMS đổi Reports To thì goal sheet chưa Published của chu kỳ chưa Closed đổi L1 theo; chu kỳ Closed là lịch sử, giữ nguyên.
- **Dữ liệu 2025** ở status Goal Submitted cho tới khi INC-6 - INC-8 nạp tiếp; L1 của goal sheet 2025 là Reports To lúc nạp (decision 0009 F3: không dựng lại nhân sự 2025).
- **Tab status** chỉ hiện status đang có goal sheet (13 status của Status_Catalog quá nhiều cho một hàng tab). Ô **Chu kỳ** nằm trong Bộ lọc (một kiểu lọc, chuẩn UI mục 7); chu kỳ mở mặc định không hiện thành chip.
- **Người / thời gian tạo - cập nhật** của goal sheet: tạo = người có thao tác làm hệ thống giao (Campus HR bấm Apply, Corporate HR tạo tài khoản ở 8.3), Hệ thống khi HRMS đưa người mới vào; cập nhật = người Submit, người giao lại thủ công, hoặc người làm bản đang dùng đổi (Apply, duyệt) khi goal sheet được áp lại (như decision 0015 B3 ở bản campus). History ghi người thực sự làm; việc hệ thống làm ghi "Hệ thống" kèm lý do (ví dụ "Apply Template Library to Employee: Quách Thị Phương").
- **Role Employee của tài khoản tạo trước lần giao đầu** (ví dụ EMP-073 ở TS-33.1 ngày 01/01/2026): chỉ có role L1 (direct report đã có goal sheet 2025) cho tới khi campus giao goal sheet 2026; lần Apply sau giao cho người đó (BR-13.1).
- **"Có tài khoản" (BR-13.1)** = tài khoản Active (tài khoản Locked không giao, vì người đó không đăng nhập Submit được).
- **Sau G4.5 (decision 0021):** cột Quan hệ của Corporate HR ghi "Mọi campus" (chỉ người có quyền theo campus mới thấy "Campus mình"); câu giải thích của goal sheet Exception tính theo đúng lý do của nhãn và không bao giờ trống, template đổi sau đó thì nói việc cần làm (ví dụ "Nay chỉ còn TPL-SRT…"); không thêm thông báo nhắc nộp mục tiêu, hạn hiện ở cột Nộp mục tiêu (BR-13.2, Q-19; CR-021 đổi lại, xem mục cuối).

### CR-020 / CR-021 (27/11/2026, decision 0022, docs v19): thay các mục trên khi khác
- **Không có nút Apply ở menu 3 (decision 0022 B1):**
  - Goal sheet được giao khi Campus HR bấm Apply ở 2.2 (INC-4, Apply Template Library to Employee). Bỏ `POST /goal-sheets/apply`.
  - Mỗi lần Apply, hệ thống xét cả campus trong chu kỳ của template:
    - khớp 1 template đã Apply ở campus → Assigned;
    - trùng → Exception trùng template;
    - không có template → Exception chưa có template;
    - khớp 1 template **chưa Apply** ở campus → **chưa giao**: chưa có goal sheet, không Exception, không thông báo (thay decision 0020 B3).
  - Goal sheet Exception đã đủ điều kiện ở lần Apply sau → Assigned.
  - "Lần giao đầu của campus" = lần đầu campus bấm Apply ở 2.2 trong chu kỳ. Corporate HR không Apply.
- **Menu 3 là danh sách nhân viên của chu kỳ:**
  - Đầu trang: tiêu đề, số nhân viên, bộ chọn **Chu kỳ** ở góc phải (bộ lọc chủ đạo, giữ trên URL `?cycle=`; Campus HR mặc định chu kỳ đang chạy của campus mình). Ô Chu kỳ không còn trong Bộ lọc.
  - Tab **Academic / Non-Academic** (badge số) và 4 thẻ số: **Tất cả nhân viên / Chưa giao - Trùng / Assigned / Đã nộp mục tiêu**. Employee chỉ có goal sheet của mình nên không hiện tab và thẻ.
  - Người đủ điều kiện chưa có goal sheet (HR, chu kỳ còn giao được) là một dòng: Goal sheet "—", Template "—", Kết quả giao **Chưa giao**, Status "—", không mở chi tiết. Dải báo: "N nhân viên chưa được giao: template của họ ở campus chưa Apply … bấm Apply ở menu 2.2".
  - Dòng trùng template: cột Template ghi các template đang trùng kèm dấu cảnh báo.
  - Ô chọn ở cột đầu cho dòng trùng mà người xem được giao lại. Nút **Giao lại template** (badge số dòng đã chọn) mở drawer:
    - danh sách người đã chọn;
    - Template \* (chỉ template mà mọi người đã chọn đều khớp; chọn xong backend chạy thử, lỗi hiện dưới ô);
    - Giao. Một dòng bị chặn thì cả lượt không lưu.
  - ⋮ của dòng và trang chi tiết: "Giao lại thủ công" đổi tên thành **Giao lại template** (cùng một việc, SP3 Manually Re-Assign Goal).
- **API:**
  - `GET /goal-sheets?cycle=` → `{cycles, cycle, rows, relations}` (bỏ `apply`). Dòng chưa giao có `goal_sheet_id`, `status`, `revision` rỗng. Mỗi dòng thêm `category`, `card` (pending / assigned / submitted), `candidates`, `revision`.
  - `POST /goal-sheets/reassign {sheets: [{goal_sheet_id, revision}], template_code, check}`: giao lại nhiều dòng.
  - Apply ở 2.2 trả thêm khối `assign` cho hộp xác nhận.
- **`NO_TEMPLATE`** gửi Corporate HR phụ trách campus **và Campus HR của campus** (decision 0022 B4).
- **Người vừa đủ điều kiện (event `becomes_eligible`):**
  - Sau lần giao đầu, tới hết 31/07: mở khóa tài khoản (8.3) hoặc bật PMS eligible = Y cho chức danh (7) thì hệ thống giao ngay (Assigned hoặc Exception), vì menu 3 không còn nút Apply.
  - Ví dụ: EMP-026 bị khóa lúc C01 Apply ngày 14/01; mở khóa thì có ngay GS-2026-026 từ TPL-TCH.
- **Dữ liệu mẫu:** goal sheet 2026 được giao ngày 14/01 lúc Apply trong `S-CAMPUS2026`; `S-GOAL2026` không còn bước 15/01. Hạn 28/02; 46 người Submit, 3 người còn Assigned như cũ.
- **CR-021 Nhắc nộp mục tiêu (`GOAL_SUBMIT_REMINDER`):**
  - Gửi nhân viên có goal sheet còn Assigned theo lịch ở 8.4 quanh hạn nộp mục tiêu (mặc định 3 ngày trước, đúng ngày, 7 và 14 ngày sau), không gửi sau ngày đóng Mid-Year.
  - Goal sheet đang được áp lại thì nhận `RESUBMIT_OVERDUE` thay, không bao giờ cả hai.
  - Ví dụ EMP-022 (hạn 28/02/2026): 25/02, 28/02, 07/03, 14/03.
  - 8.4 có 21 loại (DR-33).
- **Sau review CR020_1 (decision 0023):**
  - **Nhắc Apply template (`TEMPLATE_APPLY_REMINDER`, BR-39.12, TS-41.1):** còn nhân viên chưa được giao vì template chưa Apply ở campus thì hệ thống nhắc Campus HR của campus theo lịch 8.4 (mặc định 3 ngày trước, đúng ngày, 7 và 14 ngày sau hạn nộp mục tiêu); dừng khi đã giao đủ hoặc sau ngày đóng Mid-Year. Ví dụ 25/02 C03 chưa Apply TPL-NAS: "Còn 2 nhân viên ở C03 … TPL-NAS (2)".
  - **Lần Apply đầu tới 31/07 (BR-39.11, INC-4):** người chờ được giao ngay, hạn = ngày giao + số ngày Submit lại (10/05 → 17/05).
  - **Sau ngày đóng Mid-Year:** người chưa có goal sheet vẫn là một dòng, Kết quả giao **Không được giao** kèm lý do (không bảo bấm Apply); dải báo "chưa được giao" chỉ đếm dòng còn Apply được.
  - **`NO_TEMPLATE` của goal sheet một Campus HR** chỉ gửi Corporate HR (như `RESUBMIT_OVERDUE`, DR-29, BR-36.9). Ví dụ GS-2026-050 không báo EMP-077.

### CR-022 / CR-023 (28/11/2026, decision 0024, docs v20): thay các mục trên khi khác
- **Bộ chọn đầu trang:** bộ chọn chu kỳ không có nhãn ngoài, ô chọn hiện tên chu kỳ ("Appraisal Year 2026"). Corporate HR có thêm **bộ chọn campus** ("Tất cả campus", C01 - C05) cạnh bộ chọn chu kỳ; bộ lọc Campus trong Bộ lọc bỏ. API `GET /goal-sheets`: `cycles` = [{code, name}], `campuses` (Corporate HR).
- **Thẻ số bấm để lọc:** Tất cả nhân viên / Chưa giao - Trùng / Assigned / Đã nộp mục tiêu; thẻ **Không được giao** (đỏ) chỉ hiện khi có người tới sau ngày đóng Mid-Year vẫn chưa có goal sheet (N1 của recheck CR020_1: không còn đếm ở "Chưa giao - Trùng"; dòng có `card` = `not_given`). Thẻ "Tất cả nhân viên" ghi "kể cả n người không được giao".
- **Một hàng tab trong khung:** Tất cả / Academic / Non-Academic; status vào Bộ lọc. Không còn tab nhanh phía trên.
- **Cột Quan hệ bỏ:** dòng của chính mình có chip "Của tôi" sau tên và luôn đứng đầu (mọi view); bộ lọc Quan hệ giữ.
- **Bảng:** cột Nhân viên rộng 14rem (xuống dòng được), bảng rộng hơn khung thì cuộn ngang, khóa ☐ / # + Nhân viên và Thao tác.
- **Cấp lãnh đạo không đánh giá (DR-52):** 5 Principal và Vice Principal C01 không có goal sheet 2025, 2026; vẫn là L1 của người báo cáo cho mình (Vice Principal C01 thấy 2 Coordinator ở menu 3). Dữ liệu mẫu: 43 goal sheet 2026 (40 nộp tới 27/02), 43 goal sheet 2025; pool C01 19 người.

## Không làm
- Gia hạn tự đánh giá (INC-7). Comment Mid-Year (INC-6). Hệ thống nộp thay lúc đóng Mid-Year (INC-6, BR-43.6). Trang D2 (INC-9).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-5 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 58 mục. Gate G4 của INC-5 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-5`).

**Vế BR**

- `BR-02.5` Mọi KRA - KPI của template đều được giao xuống goal sheet; goal sheet không có dòng trọng số 0%. _(v26 (decision 0032 F1); trước v26: KRA 0% không giao.)_
- `BR-13.1` Hệ thống tự giao mục tiêu theo designation cho nhân viên Active có pms_eligible = Y và có tài khoản, lần đầu khi chu kỳ giao mục tiêu (SP3).
- `BR-13.2` Sau lần giao đầu, mỗi khi HRMS đưa hồ sơ người mới vào PMS tới hết ngày đóng Mid-Year (31/07), hệ thống tự giao goal sheet theo bản đang dùng của campus lúc giao (BR-39); người mới xem và Submit mục tiêu được tới hết 31/07; hạn để hệ thống nhắc = max(hạn nộp mục tiêu, ngày giao + goal_resubmit_days), không quá 31/07. _(v19 (decision 0022 B5, CR-021): hệ thống nhắc bằng thông báo GOAL_SUBMIT_REMINDER (8.4). BA lead chốt 17/11/2026 (decision 0009 I2, K1). Người mới chưa Submit mục tiêu tới hết 31/07: BR-43.6; target của người vào giữa năm: BR-13.6 (0009 L1, L2). Hồ sơ HRMS vào trước, tài khoản tạo sau: giao vào ngày đủ cả ba điều kiện lần đầu, tới hết 31/07 (tự diễn giải, CR004_2 finding 1; statuses.yaml event create_account).)_
- `BR-13.3` Người được HRMS đưa vào sau 31/07 không có goal sheet của chu kỳ, không được rating, bắt đầu từ chu kỳ sau; nếu là L1 thì vẫn đánh giá cho direct report (BR-29).
- `BR-14.1` Nhân viên khớp hơn một template (cùng chức danh và cùng campus trong Cơ sở áp dụng, v18; publish không chặn) thì vào danh sách ngoại lệ (goal sheet Exception), Campus HR giao lại thủ công; goal sheet của Campus HR (kể cả Campus HR khác cùng campus) thì Corporate HR giao lại. _(Vế Corporate HR: cùng DR-29 (0009 L3).)_
- `BR-14.2` Nhân viên chưa có template thì hệ thống báo Corporate HR bổ sung và báo cả Campus HR của campus; goal sheet của Campus HR thì chỉ báo Corporate HR. _(v19 (decision 0022 B4): thêm Campus HR; sau review CR020_1 (decision 0023 B3): goal sheet của Campus HR chỉ báo Corporate HR, như DR-29. Câu 'goal sheet Exception chỉ giao được tới hết ngày đóng Mid-Year (31/07)' của BR-14 đã là DR-24.)_
- `BR-15.1` Nhân viên nộp mục tiêu trước hạn (28/02); nút Submit chỉ bật khi đã mở rubric của mọi KPI.
- `BR-15.2` Goal sheet được áp lại trong cửa sổ điều chỉnh thì Submit lại theo hạn ở BR-39.
- `BR-29.2` Goal sheet luôn theo L1 hiện tại (l1 suy ra từ Reports To, không chép cố định), trừ goal sheet đã Published: giữ L1 lúc publish (lịch sử). _(Vế trừ Published: Q-17 chốt 10/11/2026 (DR-31), BR-29 sửa ở v9.3c.)_
- `BR-32.2` SP3: Automatically Assign Goal, Notify Employee (đã có mục tiêu), Notify Corporate HR và Campus HR (chưa có template; goal sheet của Campus HR chỉ Corporate HR, BR-14.2) là system task.
- `BR-35.10` Từ khi chu kỳ bắt đầu giao mục tiêu (đã có goal sheet): ngày mở Mid-Year của chu kỳ, số ngày khóa và số ngày Submit lại của policy đã chốt bị khóa, để ngày khóa không bị dời.
- `BR-36.9` Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì Campus HR không xem (mục tiêu, tự đánh giá, rating, điểm, nhận xét, tài liệu), không comment, không trao đổi với L1. Mọi việc HR trên goal sheet của Campus HR do Corporate HR làm. Apply, giao tự động, áp lại trong cửa sổ điều chỉnh cho cả campus vẫn gồm các goal sheet này. Số liệu Dashboard của Campus HR không tính goal sheet của Campus HR. _(Decision 0009 O1 (CR004_2 Q1, BA lead 18/11/2026). Ví dụ EMP-027 không thấy điểm trước chuẩn hóa 8.10 (2A) của EMP-075; Corporate HR thấy. TS-37.)_
- `BR-38.5` Template Revoked: không Apply cho nhân viên mới (chức danh vào lọc 'chưa có template'); goal sheet đã giao giữ nguyên.
- `BR-38.10@INC-5` Bỏ một campus khỏi template Revoked thì lần publish sau campus đó không nhận New, không thấy template; yêu cầu và bản campus cũ giữ làm lịch sử; goal sheet đã giao giữ nguyên. _(v18 (decision 0018 B1.3, BA lead chốt 23/11/2026). Tự diễn giải: campus đã bị bỏ vẫn xem được yêu cầu cũ ở tab Yêu cầu sửa đổi (chỉ xem); thêm lại thì lần publish sau nhận New, bản đang dùng cũ giữ hiệu lực (BR-40.3).)_
- `BR-38.8` Template Revoked đã có goal sheet được Submit thì không xóa được (chỉ giữ Revoked hoặc publish lại).
- `BR-39.1` Goal sheet là snapshot bản đang dùng của campus lúc giao.
- `BR-39.10` Campus HR bấm Apply thì hệ thống tự giao mục tiêu ngay (SP3, Automatically Assign Goal) cho người của campus trong chu kỳ; menu 3 không có nút Apply riêng, chỉ để xem kết quả giao và giao lại khi trùng. _(v19 (decision 0022 B1): người mà template của campus chưa Apply thì chưa giao (không Exception, không thông báo).)_
- `BR-39.4` Trong cửa sổ, bản đang dùng đổi thì áp lại cho mọi goal sheet của template đó ở campus trong chu kỳ (Assigned hoặc Goal Submitted), không trừ ai, không có bước duyệt riêng: về Assigned, có New / Old; hạn Submit lại = max(hạn nộp mục tiêu, ngày áp lại + goal_resubmit_days).
- `BR-39.5` Trước khi Apply, hệ thống báo số người sẽ được giao, số người trùng template, số nhân viên phải Submit lại và hạn.
- `BR-39.12` Còn nhân viên chưa được giao vì template chưa Apply thì hệ thống nhắc Campus HR (Nhắc Apply template, lịch ở 8.4). _(decision 0023 B2: TEMPLATE_APPLY_REMINDER, mặc định 3 ngày trước, đúng ngày, 7 và 14 ngày sau hạn nộp mục tiêu; 2.2 có dải báo số người chờ theo template.)_
- `BR-39.8` Quá hạn Submit lại thì hệ thống nhắc nhân viên và Campus HR.

**Rule chỉ có trong docx**

- `DR-08` Áp lại xong, hệ thống báo nhân viên và L1.
- `DR-09` Người được giao sau khi bản đang dùng đổi (nhân viên mới vào) nhận luôn bản mới; từ ngày khóa, version mới không đổi bản đang dùng, kể cả cho nhân viên mới vào.
- `DR-19` Đổi cờ PMS eligible chỉ ảnh hưởng lần giao mục tiêu sau; goal sheet đã giao giữ nguyên.
- `DR-20@INC-5` Danh sách chức danh áp dụng và Cơ sở áp dụng lưu ở template bản gốc (Corporate HR sửa ở 2.2); cùng chức danh và cùng campus ở hai template Published là ngoại lệ trùng template: publish không chặn, Campus HR chọn một template ở menu 3 (BR-14). _(v18 (decision 0018 B1.4).)_
- `DR-24` Goal sheet Exception chỉ giao được tới hết ngày đóng Mid-Year (31/07); sau đó giữ Exception, không được đánh giá trong chu kỳ.
- `DR-29` Campus HR với goal sheet của chính mình chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả cùng campus) thì không xem, không comment, không trao đổi với L1; mọi việc HR trên goal sheet của Campus HR (giao lại, gia hạn, comment Mid-Year, trao đổi Year-End với L1) do Corporate HR làm; Apply, giao tự động, áp lại cho cả campus vẫn gồm các goal sheet này (BR-36.9).
- `DR-36` Người nhiều role: menu 3 là một danh sách gộp có bộ lọc 'Quan hệ' (Của tôi / Direct report / Campus mình); goal sheet của chính mình có dấu 'Của tôi' và đứng đầu (v20, CR-022, không còn cột Quan hệ); nút theo quan hệ với từng dòng; D1 - D10 lấy phạm vi rộng nhất; Overview vẫn 2 tab.
- `DR-40@INC-5` Mỗi campus có 2 - 3 Campus HR (C01: 3, C02 - C05: 2); ai cũng có đủ quyền Campus HR của campus mình; không ai xem hay làm việc HR trên goal sheet của Campus HR khác (Corporate HR làm, DR-29). _(CR-006; seed 6 người EMP-074 - EMP-079 kiểm ở INC-1. Số 2 - 3 là dữ liệu mẫu: menu 8.3 không giới hạn số Campus HR của một campus (CR004_2 finding 7).)_
- `DR-42@INC-5` Sửa chu kỳ: Draft sửa tên và các mốc (trong năm của chu kỳ); từ Active chỉ tên và ngày mở Mid-Year, ngày mở Mid-Year sửa được tới khi bắt đầu giao mục tiêu (đã có goal sheet được giao hoặc đã sang Mid-Year) và chỉ dời về sau ngày hiện tại; Closed chỉ xem; các mốc theo đúng thứ tự thời gian. _(INC-5 thêm phần tra goal sheet khi chu kỳ còn Active (services/cycle/stage.py).)_
- `DR-44@INC-5` Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (POL-<năm>, CYC-<năm> theo campus, KRA-<số>, KPI <tiền tố>-<số>, TPL-<số>, REQ-<số>, GS-<năm>-<số nhân viên>; số tiếp theo = số lớn nhất + 1); không ai nhập hay sửa; mã đã cấp không đổi; năm của policy và chu kỳ đặt một lần lúc tạo. _(INC-2: policy, chu kỳ; INC-3: KRA, KPI, template; INC-4: yêu cầu duyệt; INC-5: goal sheet.)_
- `DR-52` Chức danh cấp lãnh đạo có PMS eligible = N và không thuộc template nào: Principal, Vice Principal (Academic); Director, Vice Director mọi loại (Non-Academic). Họ không có goal sheet, vẫn là L1 của người báo cáo cho mình và vẫn làm backup resource được. Chức danh quản lý khác vẫn Y. Dữ liệu mẫu: 40 chức danh, 43 người được đánh giá; 5 Principal và Vice Principal C01 không có goal sheet. _(v20 (decision 0024 B6, B7, CR-023). TPL-LDR bỏ khỏi dữ liệu mẫu.)_

**Bước TS**

- `TS-08.1` Campus HR C03, C05 bấm Apply ở 2.2; hệ thống chạy Automatically Assign Goal; Campus HR C03 giao lại thủ công. → Trùng → goal sheet Exception, Campus HR giao lại thủ công được; thiếu → goal sheet Exception, Corporate HR và Campus HR nhận thông báo; template của campus chưa Apply → chưa giao, menu 3 vẫn hiện người đó (v19). _(Điều kiện đầu: Dữ liệu kiểm thử đúng như TS-08 ghi: Corporate HR thêm DES-SRT vào chức danh áp dụng của TPL-TCH (DES-SRT thuộc 2 template Published) và gỡ DES-AST khỏi TPL-AST (DES-AST không còn template); xét nhân viên DES-SRT của C03 và DES-AST của C05. Mapping lưu ở template (designation_codes, DR-20).)_
- `TS-08.2` Để goal sheet Exception của C05 qua hết 31/07 rồi thử giao. → Sau 31/07 không giao được nữa; goal sheet giữ Exception và người đó không được đánh giá trong chu kỳ.
- `TS-21.3` Sau khi chu kỳ đã giao mục tiêu: Corporate HR sửa số ngày khóa; Campus HR sửa ngày mở Mid-Year. → Cả hai đã khóa.
- `TS-24.2` Campus HR C01 thử Apply cho người mới; Corporate HR thử xóa TPL-TCH. → Apply bị chặn; goal sheet đã giao giữ nguyên; xóa bị chặn (đã có goal sheet được Submit).
- `TS-27.1` Dựng trạng thái 15/03/2026 (một số người C01 đã Submit goal TPL-NAS); Corporate HR publish TPL-NAS v2 (sửa description OPS-01); Campus HR C01 chọn Theo, Apply ngày 15/03. → Không cần duyệt; hệ thống báo trước số người phải Submit lại; cả 8 goal sheet TPL-NAS của C01 về Assigned (kể cả người đã Submit), có New / Old ở OPS-01, hạn Submit lại 22/03/2026.
- `TS-35.1` HRMS đưa hồ sơ A vào PMS ngày 15/06; A mở menu 3, Submit mục tiêu ngày 20/06; HRMS đưa hồ sơ B vào ngày 05/08. → A được giao goal sheet theo bản đang dùng của C03, hạn nhắc nộp mục tiêu 22/06; B không có goal sheet 2026 (menu 3 không có dòng của B). _(Điều kiện đầu: Dựng 2 hồ sơ HRMS minh họa (không có trong dữ liệu mẫu), chức danh Teacher ở C03, có tài khoản: giáo viên A vào ngày 15/06/2026, giáo viên B vào ngày 05/08/2026. Thứ tự: HRMS đưa hồ sơ vào, rồi Corporate HR tạo tài khoản ở menu 8.3 cùng ngày.)_ _(Biến thể (CR004_2 finding 1): tài khoản của A tạo ngày 16/06 thì A được giao lúc tạo tài khoản, hạn nhắc 23/06; tài khoản của B tạo ngày 06/08 thì vẫn không giao (sau 31/07).)_
- `TS-37.1` EMP-027 mở menu 3; mở thẳng đường dẫn goal sheet của EMP-075. → Danh sách của EMP-027 không có goal sheet của EMP-074, EMP-075; mở thẳng bị chặn; goal sheet của chính EMP-027 chỉ mở được với quyền Employee; Corporate HR thấy cả 3. _(Điều kiện đầu: C01 có 3 Campus HR: EMP-027, EMP-074, EMP-075 (L1 của cả 3 là EMP-017). CYC-2026 sau khi giao mục tiêu.)_
- `TS-41.1` Đẩy ngày tới 25/02/2026, Campus HR C03 mở chuông và 2.2; đẩy ngày tới 10/05/2026 (sau ngày khóa 02/05), mở TPL-NAS bấm Apply; mở menu 3. → 25/02: Campus HR C03 nhận Nhắc Apply template (TPL-NAS: 2 nhân viên), 2.2 có dải báo TPL-NAS chưa Apply: 2 nhân viên chưa được giao. 10/05: TPL-NAS vẫn Apply được (lần đầu), thành Applied; 2 nhân viên có goal sheet, hạn nộp 17/05; menu 3 không còn dòng Chưa giao. _(Điều kiện đầu: 7 template Published 05/01/2026; 14/01 Campus HR C03 Apply mọi template trừ TPL-NAS (2 nhân viên TPL-NAS của C03 chưa được giao).)_

**Chuyển status**

- `TR-goal_sheet.auto_assign_goal>assigned` Goal Sheet: - → Assigned (auto_assign_goal, SYS) _(Chạy ngay khi Campus HR bấm Apply ở menu 2.2 (Apply Template Library to Employee, docx Phụ lục A: SP2 Apply → SP3 Automatically Assign Goal; v19, decision 0022 B1). Người mà template của campus chưa Apply thì chưa giao (không goal sheet).)_
- `TR-goal_sheet.auto_assign_goal>exception` Goal Sheet: - → Exception (auto_assign_goal, SYS) _(Mỗi lần campus Apply, hệ thống rà cả campus trong chu kỳ; chưa có template thì báo Corporate HR và Campus HR (v19, decision 0022 B4).)_
- `TR-goal_sheet.hrms_new_employee>assigned` Goal Sheet: - → Assigned (hrms_new_employee, SYS) _(Không cần Campus HR bấm Apply; người vào sau 31/07 không có goal sheet (BR-13.3). CR004_1 finding 2.)_
- `TR-goal_sheet.hrms_new_employee>exception` Goal Sheet: - → Exception (hrms_new_employee, SYS)
- `TR-goal_sheet.create_account>assigned` Goal Sheet: - → Assigned (create_account, SYS) _(Tự diễn giải (CR004_2 finding 1): hồ sơ từ HRMS vào trước, tài khoản tạo sau, nên người mới được giao goal sheet vào ngày đủ cả ba điều kiện lần đầu (Active, eligible, có tài khoản), miễn là tới hết 31/07. Ví dụ: HRMS đưa giáo viên A vào 15/06, tài khoản tạo 16/06 → giao 16/06, hạn nhắc 23/06.)_
- `TR-goal_sheet.create_account>exception` Goal Sheet: - → Exception (create_account, SYS)
- `TR-goal_sheet.becomes_eligible>assigned` Goal Sheet: - → Assigned (becomes_eligible, SYS) _(v19 (decision 0022 B1): menu 3 không còn nút Apply để giao người này, hệ thống tự giao (G4.5 F6).)_
- `TR-goal_sheet.becomes_eligible>exception` Goal Sheet: - → Exception (becomes_eligible, SYS)
- `TR-goal_sheet.manual_reassign_goal>assigned` Goal Sheet: Exception → Assigned (manual_reassign_goal, CAHR, CHR) _(Chỉ giao được tới hết 31/07 (Q-07 chốt 10/11/2026, DR-24). Corporate HR giao lại goal sheet của Campus HR (PM-16, DR-29, BR-14.1 vế Corporate HR); Campus HR giao lại các goal sheet khác của campus mình.)_
- `TR-goal_sheet.auto_assign_goal>assigned<exception` Goal Sheet: Exception → Assigned (auto_assign_goal, SYS) _(Chạy khi campus Apply ở 2.2 một template khớp người đó (sau khi Corporate HR bổ sung template, docx 4.2: quay lại SP1; v19, decision 0022 B1).)_
- `TR-goal_sheet.submit_goal>goal_submitted` Goal Sheet: Assigned → Goal Submitted (submit_goal, EMP)
- `TR-goal_sheet.reapply_template>assigned` Goal Sheet: Assigned/Goal Submitted → Assigned (reapply_template, SYS) _(Bản mới mà mục tiêu không đổi: chỉ ghi bản mới vào goal sheet và History, giữ status, không phải Submit lại (decision 0021 B2).)_
- `TR-goal_sheet.delete_template>exception` Goal Sheet: Assigned → Exception (delete_template, SYS) _(Bỏ dòng mục tiêu, template, bản lúc giao, hạn nộp; báo Corporate HR và Campus HR (NO_TEMPLATE); hết Exception khi campus Apply ở 2.2 một template khớp (decision 0021 B1, 0022 B6).)_

**Quyền (Role_Permission)**

- `PM-13` Apply template (bản đang dùng của campus) cho nhân viên | SP2 | CHR: R/all, CAHR: X/campus
- `PM-14` Áp lại mọi goal sheet của template khi bản đang dùng của campus đổi (trong cửa sổ điều chỉnh) | SP2, SP3 | CHR: A/all, CAHR: X/campus, L1: R/team, EMP: R/self + Submit lại, SYS: X
- `PM-15` Giao mục tiêu tự động | SP3 | CAHR: R/campus, SYS: X
- `PM-16` Giao lại mục tiêu thủ công (tới hết 31/07) | SP3 | CHR: X/all (goal sheet của Campus HR), CAHR: X/campus (trừ goal sheet của Campus HR) _(DR-24, DR-29; kể cả Campus HR khác cùng campus (0009 L3).)_
- `PM-17` Xem mục tiêu và rubric; nộp mục tiêu | SP4 | CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team, EMP: X/self

**Ai thấy gì (docx Bảng 3)**

- (không có)

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

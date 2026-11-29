# INC-01 Organization + Access (menu 7.1, 7.2, 8.3)

- **Nguồn:** docx 3.1 - 3.6 (tổ chức, org chart, phân cấp tài khoản), 5.1 (menu 7, 8.3), mục 8 dòng 31 - 34; xlsx Org_Unit, Department, Designation, Employee, User_Account, Functional_Role, Menu_Structure (bảng menu theo role); decision 0004, 0007.
- **Phụ thuộc:** P3 (đăng nhập demo, khung 8 menu, scope, demo clock, Demo tools). Không phụ thuộc increment nào.
- **Trạng thái brief:** sẵn sàng (DoR) sau G3 recheck và reviewer duyệt v9.3. Q-11, Q-12, Q-16 đã chốt ngày 10/11/2026 (decision 0007).

## Màn hình

> **CR-013 (19/11/2026, decision 0013):** danh sách, nút, status và form của các màn hình dưới đây theo chuẩn UI mới (`06_UI_Standard.md` mục 6, 9, 11): khung trắng có tab status (nếu bản ghi có vòng đời), bảng có `#` và cột đặt sẵn độ rộng, chân bảng phân trang; status là badge; thao tác của dòng nằm trong nút ⋮; mọi form tạo / sửa / clone là drawer bên phải. Chỗ nào bên dưới còn ghi hộp thoại, trang tạo riêng hay `StatusDot` thì đọc theo chuẩn mới.

1. **7.1 Org Structure** (mọi role xem; Corporate HR chỉ bật / tắt PMS eligible)
   - **Tổng quan** (mọi người, toàn tập đoàn, PM-01): cây HQ → campus → department, có số người. Không hiện tên người.
   - Bấm **"Show details"** ở một department thì mở organization chart của department đó (DR-01, docx 3.1).
     - Org chart theo người là dữ liệu nhân viên nên theo phạm vi PM-02: HQ là văn phòng tập đoàn, không phải campus, nên Corporate HR và mọi người làm ở HQ xem mọi campus; Campus HR, L1, Employee làm ở campus chỉ xem campus mình; L1 xem thêm direct report (kể cả team làm thay, BR-45) (decision 0008). Department ngoài phạm vi thì không có nút "Show details", gọi API thì bị chặn (403).
   - Organization chart theo Reports To. Bấm vào một người thì mở panel gồm:
     - mã, họ tên, đơn vị, department, designation;
     - Reports To (L1);
     - **backup resource**, trạng thái.
     - Functional manager chỉ có ở 7.2 (03 mục 2). Email và trạng thái tài khoản không hiện ở 7.1, 7.2; tài khoản xem ở 8.3 (decision 0009 P3, Q1).
   - **Người đã nghỉ việc (Inactive) không hiện** (BR-30.1).
     - Vị trí L1 đã nghỉ mà HRMS chưa gán người thay hiện thành ô **"Vị trí trống · Backup đang làm thay: <tên>"**; các direct report vẫn nằm dưới ô này.
     - HRMS gán L1 mới thì ô trống biến mất, direct report nằm dưới L1 mới.
   - Tab **Designation**: danh mục chức danh, Employee Category, PMS eligible. Dữ liệu từ HRMS, chỉ xem.
     - **Corporate HR chỉ bật / tắt cờ PMS eligible** (PM-40). Đổi cờ chỉ ảnh hưởng lần giao mục tiêu sau, goal sheet đã giao giữ nguyên (DR-19, test ở INC-5).
     - Không còn cột template: template lưu danh sách chức danh áp dụng (DR-20, INC-3).
   - Department: chỉ xem (từ HRMS). Không có nút tạo / sửa.
   - **Giao diện (CR-002, bro duyệt 16/11/2026; nhìn theo CR-008, `docs/design/06_UI_Standard.md`).** Không đổi rule. API chỉ thêm 1 trường chỉ đọc `direct_report_count` cho mỗi thẻ của `/api/org-chart` (reviewer G4.1 lượt CR-002, finding 1):
     - Thanh công cụ đầu trang: ô chọn **Theo tổ chức** / **Theo quan hệ báo cáo**; hai nút **Xếp ngang** / **Xếp dọc** (dùng cho cả hai chế độ; máy người dùng nhớ lựa chọn lần trước); nút **Bộ lọc** (department; category chỉ lọc ở chế độ theo quan hệ báo cáo, sang chế độ theo tổ chức thì không tính là đang lọc); ô tìm theo tên / mã nhân viên (trong phạm vi PM-02, cùng dữ liệu với 7.2; gõ không dấu vẫn tìm ra, ví dụ "ngoc" ra Tạ Bảo Ngọc).
     - Đường dẫn "Organization Chart › đơn vị › department" ở trên chart; bấm từng cấp để quay lại.
     - Theo tổ chức: cây Tập đoàn → HQ → campus → department; mỗi ô ghi tên, số department, số người; nút (+) / (−) mở, thu từng nhánh; đường nối vuông góc, mảnh. Lọc department thì các campus có department đó tự mở ra. Nút "Org chart cả đơn vị" ở đơn vị và "Show details" ở department chỉ hiện khi backend cho phép (DR-01, PM-02).
     - Theo quan hệ báo cáo: mỗi người một thẻ (chữ cái đầu tên, họ tên, mã, chức danh, số direct report); thẻ đang chọn có viền nổi; ô "Vị trí trống" giữ như trên (BR-30.1).
     - Số direct report do backend đếm: số ô nằm ngay dưới người đó trên org chart cả tập đoàn, gồm người Active và ô "Vị trí trống" (BR-30.1); người đã nghỉ không tính. Số này không đổi theo department đang xem. Ví dụ: xem C01 › School Leadership & Administration, thẻ Đinh Thị Kim (EMP-017) vẫn ghi "7 direct report" dù chỉ 2 người cùng department. Nút thu / mở nhánh chỉ có khi bên dưới có thẻ đang vẽ.
     - Bấm thẻ: panel bên phải như trước (Reports To, backup resource) và thêm dòng "Direct report" (CR-002, dòng "Chi tiết một người").
     - Cụm nút thu nhỏ / phóng to / vừa màn hình ở góc dưới phải; kéo để di chuyển chart.
     - Tìm một người: mở org chart department của người đó, đánh dấu thẻ và đưa thẻ vào giữa khung.
2. **7.2 Employee Directory** (Corporate HR và người làm ở HQ: mọi campus; Campus HR, L1, Employee làm ở campus: campus mình; L1 thêm direct report; PM-02)
   - Cột Reports To: Corporate HR / Campus HR thấy tên L1 đã nghỉ kèm "(đã nghỉ)" và backup đang làm thay (DR-38); L1, Employee thấy "Vị trí trống".
   - Ô tìm (tên / mã, không cần gõ dấu) và nút **Bộ lọc**: đơn vị, department, designation, category, trạng thái (chỉ Corporate HR / Campus HR, DR-37).
   - Cột: Nhân viên (tên + mã), Đơn vị, Department, Designation, Reports To (L1), Functional manager, Backup, Trạng thái (chỉ Corporate HR / Campus HR).
   - Không có cột, bộ lọc tài khoản và không có email (decision 0009 P3, Q1): tài khoản xem ở 8.3.
   - **Người đã nghỉ việc** (DR-37): Corporate HR, Campus HR thấy cả người Inactive (bộ lọc trạng thái, mặc định chỉ Active); L1, Employee chỉ thấy người Active.
   - Hồ sơ nhân viên đến từ HRMS: màn hình chỉ xem, ghi rõ "nguồn: HRMS".
   - Không có ô sửa và không có nút import trong menu. Việc giả lập HRMS nằm ở vùng Demo tools (bro đã duyệt).
3. **8.3 Access Management** (Corporate HR mọi tài khoản; Campus HR tài khoản của campus mình từ CR-010, DR-46)
   - Danh sách tài khoản: username, nhân viên, role, campus phụ trách, status.
   - **Tạo / khóa / mở khóa tài khoản**; gán role Corporate HR / Campus HR; gán campus phụ trách.
     - HRMS chuyển nhân viên sang Inactive thì hệ thống **tự khóa** tài khoản (BR-30.3). Mở khóa chỉ được khi nhân viên còn Active.
   - **Xem phạm vi dữ liệu của từng role** (cố định trong hệ thống). L1 Manager và Employee hệ thống tự gán.
   - Sơ đồ phân cấp tài khoản theo docx 3.6.
4. **HRMS giả lập** (chỉ ở vùng Demo tools, ngoài 8 menu)
   - Các bộ thay đổi dựng sẵn cho TS-33:
     - "EMP-037 nghỉ việc";
     - "Coordinator mới thay EMP-037" (HRMS gửi hồ sơ từ onboarding và đổi Reports To). Tạo tài khoản cho Coordinator mới là bước riêng `create_account` do Corporate HR làm ở 8.3 (scenario chạy bước này với actor Corporate HR);
     - "EMP-002 nghỉ việc".
   - Form đổi Trạng thái / Reports To của một nhân viên.
   - Mọi thay đổi ghi nhật ký "nguồn: HRMS (giả lập)".

## API (khung, chốt ở P2)
- `GET /org-units`, `GET /departments`, `GET /designations`, `PATCH /designations/{code}/pms-eligible` (CHR)
- `GET /org-chart?org=…&dept=…` (bỏ `dept` = cả đơn vị, như Hình 3, 4 của docx), `GET /employees/{code}` (panel), `GET /employees?filters…` (theo scope; trường `has_account`, `account_status` và lọc `has_account` chỉ trả / chỉ nhận khi người gọi là Corporate HR, PM-03; BUG sau reviewer CR008_1, finding 7)
- `GET/POST /demo/hrms/changesets/{id}`, `POST /demo/hrms/employee-change`, `GET /demo/hrms/log` (chỉ khi bật demo mode)
- `GET/POST/PATCH /accounts`, `POST /accounts/{username}/lock`, `POST /accounts/{username}/unlock` (CHR), `GET /roles/scopes`

## Acceptance criteria
- **AC-1** Seed đúng số dòng của xlsx (số liệu v10, CR-006; v11 không đổi):
  - 7 org unit, **9 department**, 24 designation, 78 nhân viên, 62 tài khoản;
  - category của nhân viên lấy theo designation (BR-31.1).
- **AC-2** 62 tài khoản đăng nhập được bằng mật khẩu demo chung. 16 nhân viên không có tài khoản, và tài khoản Locked, không đăng nhập được (BR-30.2, TS-16.1).
- **AC-3** Menu hiện đúng theo `spec/menu_access.yaml` (MN-x.y, chuẩn hóa từ Menu_Structure) với cả 4 role và tài khoản nhiều role. Phần khung test ở P3; INC-1 chạy lại với dữ liệu thật.
- **AC-4** Phạm vi dữ liệu:
  - Corporate HR phụ trách C02 xem được dữ liệu C04 (BR-12.1, TS-16.1);
  - mọi role xem tổng quan toàn tập đoàn ở 7.1 (PM-01);
  - Campus HR, L1, Employee làm ở campus chỉ thấy người của campus mình ở org chart và 7.2; gọi API của campus khác thì bị chặn (403) (PM-02);
  - người làm ở HQ (ví dụ EMP-002) xem được org chart và 7.2 của mọi campus; L1 ở campus xem được direct report ở campus khác (nếu có) (decision 0008).
- **AC-5** L1 của mỗi nhân viên = Reports To; functional manager không phải L1 (BR-29.1).
- **AC-6** Panel của mọi người hiện đúng backup resource như sheet Employee. Không có chỗ nào gán backup (BR-45.1).
- **AC-7** Kịch bản HRMS giả lập (BR-30.1, BR-30.3, TS-33.1):
  - Chạy "EMP-037 nghỉ việc": tài khoản EMP-037 tự Locked, EMP-037 không đăng nhập được; org chart không hiện EMP-037, vị trí đó ghi "Vị trí trống · Backup đang làm thay: EMP-036"; EMP-038/039/040 vẫn nằm dưới ô đó.
  - Corporate HR khóa / mở khóa tay được ở 8.3; mở khóa tài khoản của nhân viên Inactive thì bị chặn.
  - Chạy tiếp "Coordinator mới thay EMP-037": org chart hiện Coordinator mới ở vị trí đó, ô "Vị trí trống" biến mất.
- **AC-8** Quy tắc gán role tạm (design 04 §3) cho ra đúng cột "Role trong PMS" của cả 62 tài khoản (test P3, 62 / 62):
  - Corporate HR / Campus HR: theo gán ở 8.3;
  - Employee: tài khoản Active, nhân viên Active, designation PMS eligible = Y, đơn vị là campus;
  - L1: có direct report mang role Employee, hoặc là backup của L1 Inactive còn direct report như vậy (BR-45).
- **AC-9** Chỉ Corporate HR và Campus HR (CR-010) mở được 8.3, gọi được API tài khoản; chỉ Corporate HR bật / tắt PMS eligible. Role khác bị chặn ở cả menu và API. Không API nào tạo / sửa department, designation, hồ sơ nhân viên. API HRMS giả lập chỉ chạy khi bật demo mode.
- **AC-10** "Show details" một department mở đúng org chart của department đó (DR-01).
- **AC-11** Employee Directory: Corporate HR / Campus HR lọc ra được người Inactive; L1 / Employee không thấy người Inactive kể cả khi gọi API có lọc trạng thái (DR-37).
- **AC-13** Chặn ở 8.3 (decision 0008, Q2): Corporate HR không tự khóa và không tự bỏ role CHR của chính mình; không bỏ được role CHR của Corporate HR cuối cùng còn Active; chỉ gán được Campus HR cho nhân viên thuộc một campus. Nút ẩn theo `allowed_actions`, API trả lỗi; mỗi vế có test.
- **AC-14** (CR-010, DR-46) Campus HR ở 8.3 chỉ thấy tài khoản của nhân viên campus mình; tạo tài khoản cho nhân viên Active của campus; gán / bỏ role Campus HR; khóa / mở khóa. Không khóa / mở khóa và không sửa role của tài khoản Corporate HR và nhân sự cấp cao (CEO, Director, Finance Controller, Principal, Vice Principal); không gán role Corporate HR, không đặt campus phụ trách; không tự khóa, không tự bỏ role Campus HR của mình. Người làm ghi đúng role ở History. Ví dụ Campus HR C01 khóa được tài khoản giáo viên C01, không khóa được Principal C01. Mỗi vế có test.
- **AC-12** Tài khoản chưa có role nào (ví dụ Corporate HR bỏ role CHR của một tài khoản HQ ở 8.3) thấy 1.1 (ghi "chưa có việc") và 7.1 (DR-32). Ở 7.1 chỉ xem tổng quan (Org Unit, Department, số người), không có org chart theo người; có test API.

## Không làm
- Tạo / sửa department, designation, hồ sơ nhân viên trong PMS (từ HRMS, chỉ xem; trừ cờ PMS eligible).
- Gán backup resource.
- Onboarding thật.
- SSO.
- Biến động khác của người được đánh giá (BR-45).

## Đã chốt (10/11/2026, decision 0007)
- Q-11: department, designation, hồ sơ nhân viên từ HRMS, chỉ xem; Corporate HR chỉ bật / tắt PMS eligible.
- Q-12: tài khoản tự khóa khi HRMS chuyển Inactive; org chart không hiện người đã nghỉ; vị trí L1 trống hiện backup.
- Q-16: mọi người xem tổng quan toàn tập đoàn; org chart theo người và 7.2 theo đơn vị mình (Corporate HR và người làm ở HQ: mọi campus; L1 thêm direct report; decision 0008).
- G4.1 (decision 0008): Q1 phạm vi HQ; Q2 chặn ở 8.3 (AC-13); Q3 Reports To ở 7.2 cho HR (DR-38).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-1 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 25 mục. Gate G4 của INC-1 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-1`).

**Vế BR**

- `BR-12.1` Corporate HR xem và quản lý mọi campus; campus phụ trách chỉ để chia việc, không giới hạn quyền.
- `BR-29.1` L1 của nhân viên = reports_to hiện tại trong hồ sơ Employee (HRMS), theo org chart; functional manager không phải L1.
- `BR-30.1` Org chart hiện mọi Employee Active; người Inactive không hiện. Vị trí L1 đã nghỉ mà chưa có người thay hiện ô 'Vị trí trống · Backup đang làm thay: <tên>', direct report vẫn nằm dưới ô đó tới khi HRMS gán L1 mới.
- `BR-30.3` HRMS chuyển nhân viên sang Inactive thì User Account tự Locked.
- `BR-30.2` Chỉ Employee có User Account Active mới đăng nhập được PMS (78 nhân viên, 62 tài khoản).
- `BR-31.1` Employee Category (Academic / Non-Academic) lấy theo Designation, không nhập tay.
- `BR-45.1` Mỗi nhân viên có thể có một backup resource, dữ liệu từ HRMS, PMS chỉ đọc, không có chức năng gán; bấm vào một người trên org chart thì hiện backup resource. _(v9.5: câu phạm vi cuối BR-45 chỉ còn chuyển campus, đổi chức danh; người vào hoặc nghỉ giữa chu kỳ theo BR-13.)_

**Rule chỉ có trong docx**

- `DR-01` Ở màn hình Org Structure, bấm 'Show details' một department thì mở organization chart của department đó.
- `DR-32` Tài khoản chưa có role thấy 1.1 (ghi 'chưa có việc') và 7.1.
- `DR-37` Employee Directory: Corporate HR, Campus HR thấy cả người đã nghỉ việc (lọc theo trạng thái, mặc định chỉ Active); L1, Employee chỉ thấy người Active.
- `DR-38` Ở 7.2, cột Reports To của Corporate HR / Campus HR ghi tên L1 đã nghỉ kèm '(đã nghỉ)' và backup đang làm thay; org chart, panel 7.1, L1, Employee ghi 'Vị trí trống'.
- `DR-39` 8 chức danh chỉ có ở HQ (DES-DACA, DES-HRD, DES-DOPS, DES-DMKT, DES-CHRM, DES-CHRE, DES-FC, DES-FINS) có PMS eligible = N và không thuộc template nào, giống CEO; không làm đổi số người được đánh giá. _(v20 (decision 0024 B6): thêm DES-DOPS, DES-DMKT (chưa có nhân viên mẫu).)_
- `DR-40` Mỗi campus có 2 - 3 Campus HR (C01: 3, C02 - C05: 2); ai cũng có đủ quyền Campus HR của campus mình; không ai xem hay làm việc HR trên goal sheet của Campus HR khác (Corporate HR làm, DR-29). _(CR-006; seed 6 người EMP-074 - EMP-079 kiểm ở INC-1. Số 2 - 3 là dữ liệu mẫu: menu 8.3 không giới hạn số Campus HR của một campus (CR004_2 finding 7).)_
- `DR-46` Ở 8.3 Campus HR xem và quản lý tài khoản của nhân viên campus mình: tạo, gán / bỏ role Campus HR, khóa / mở khóa. Không khóa / mở khóa, không sửa role của tài khoản Corporate HR và nhân sự cấp cao (CEO, Director Academics, Director HR, Finance Controller, Principal, Vice Principal); không gán role Corporate HR, không đặt campus phụ trách; không tự khóa, không tự bỏ role của mình. _(CR-010 (v14); PM-03 Campus HR C R U / campus. Chức danh cấp cao: DES-CEO, DES-DACA, DES-HRD, DES-FC, DES-PRIN, DES-VP.)_
- `DR-52@INC-1` Chức danh cấp lãnh đạo có PMS eligible = N và không thuộc template nào: Principal, Vice Principal (Academic); Director, Vice Director mọi loại (Non-Academic). Họ không có goal sheet, vẫn là L1 của người báo cáo cho mình và vẫn làm backup resource được. Chức danh quản lý khác vẫn Y. Dữ liệu mẫu: 40 chức danh, 43 người được đánh giá; 5 Principal và Vice Principal C01 không có goal sheet. _(v20 (decision 0024 B6, B7, CR-023). TPL-LDR bỏ khỏi dữ liệu mẫu.)_

**Bước TS**

- `TS-16.1` Corporate HR phụ trách C02 mở dữ liệu C04; người không có tài khoản thử đăng nhập. → Corporate HR xem được C04; người không có tài khoản không đăng nhập được.
- `TS-33.1` Import HRMS giả lập: EMP-037 (L1 C02) sang Inactive, Reports To của EMP-038/039/040 chưa đổi; bấm vào ô vị trí trống, backup EMP-036 trên org chart; rồi import Reports To mới sang Coordinator mới. → Tài khoản EMP-037 tự Locked. Trước khi có người thay: org chart không hiện EMP-037, vị trí đó ghi 'Vị trí trống · Backup đang làm thay' kèm tên backup; panel hiện backup của từng người; sau khi đổi: org chart hiện Coordinator mới ở vị trí đó.

**Chuyển status**

- `TR-user_account.create_account>active` User Account: - → Active (create_account, CHR, CAHR) _(Menu 8.3: tạo tài khoản. Campus HR: nhân viên campus mình (DR-46).)_
- `TR-user_account.lock_account>locked` User Account: Active → Locked (lock_account, CHR, CAHR) _(Menu 8.3: Corporate HR khóa tài khoản; Campus HR khóa tài khoản campus mình, trừ Corporate HR và nhân sự cấp cao (DR-46).)_
- `TR-user_account.employee_inactive>locked` User Account: Active → Locked (employee_inactive, SYS) _(Q-12 (BA lead 10/11/2026): hệ thống tự khóa khi HRMS chuyển nhân viên sang Inactive.)_
- `TR-user_account.unlock_account>active` User Account: Locked → Active (unlock_account, CHR, CAHR) _(Q-12: Corporate HR mở khóa tay ở 8.3; chỉ khi nhân viên còn Active. Campus HR: như khóa (DR-46).)_

**Quyền (Role_Permission)**

- `PM-01` Xem org structure / organization chart | Nền | CHR: R/all, CAHR: R/all tổng quan; org chart theo người theo PM-02, L1: R/all tổng quan; org chart theo người theo PM-02, EMP: R/all tổng quan; org chart theo người theo PM-02 _(Q-16 (BA lead 10/11/2026): mọi người xem tổng quan toàn tập đoàn (Org Unit, Department, số người); nút theo người (org chart) là dữ liệu nhân viên nên theo phạm vi PM-02 (người làm ở HQ: mọi campus; L1 thêm direct report), nhưng org chart không bao giờ hiện người đã nghỉ (BR-30.1). Tài khoản chưa có role (DR-32): chỉ xem tổng quan, không có org chart theo người.)_
- `PM-02` Xem hồ sơ nhân viên, department, designation (dữ liệu từ HRMS, PMS chỉ xem) | Nền | CHR: R/all cả người đã nghỉ, CAHR: R/campus cả người đã nghỉ, L1: R/campus chỉ người Active; cộng direct report (team, kể cả team làm thay, BR-45), EMP: R/campus chỉ người Active, SYS: X _(Q-11, Q-16 (BA lead 10/11/2026): dữ liệu tổ chức từ HRMS, chỉ xem; prototype giả lập HRMS ở vùng Demo tools. campus = đơn vị của người xem theo cây Org Unit (BR-12): HQ là văn phòng tập đoàn, không phải campus, nên người làm ở HQ xem HQ và mọi campus; người làm ở campus chỉ campus mình (BA lead 10/11/2026, decision 0008). "cả người đã nghỉ" chỉ áp cho 7.2 (DR-37); org chart theo BR-30.1.)_
- `PM-03` Quản lý tài khoản, gán role, gán campus phụ trách | Nền | CHR: CRU/all, CAHR: CRU/campus, SYS: X _(SYS = tự khóa khi HRMS chuyển nhân viên sang Inactive (Q-12). v14 (CR-010): Campus HR quản lý tài khoản của nhân viên campus mình; chỉ role Campus HR; không khóa / mở khóa, không sửa role của tài khoản Corporate HR và nhân sự cấp cao (DR-46).)_
- `PM-40` Bật / tắt PMS eligible của designation (menu 7.1, tab Designation) | SP3 | CHR: U/all, CAHR: R/all _(Q-11 (BA lead 10/11/2026): field duy nhất của Department / Designation mà PMS sửa; chỉ ảnh hưởng lần giao mục tiêu sau.)_

**Ai thấy gì (docx Bảng 3)**

- (không có)

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

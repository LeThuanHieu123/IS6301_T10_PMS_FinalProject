# Kế hoạch SDLC xây prototype PMS (bản 0.5, BA lead đã duyệt ngày 08/11/2026; cập nhật 16/11/2026)

> **Bản 0.5 (16/11/2026, sau audit và sau khi bro xem demo INC-1; decision 0009):**
> - Hạn nộp và demo dời sang **Chủ nhật 22/11/2026**; lịch mới ở mục 6.1.
> - Prototype này là **sản phẩm demo chính** của nhóm, không còn là bản dự phòng.
> - Vẫn làm đủ 9 increment và giữ nguyên gate, reviewer, quy trình CR và luật E2E ở mục 8. INC-1 viết bù bài Playwright còn thiếu.
> - Nghiệp vụ nguồn lên **v9.5** qua CR-004 (một lần build): 6 chức danh HQ không eligible, hai ô achievement trên mỗi KPI, nhân viên tải tài liệu lên KPI, có dữ liệu chu kỳ 2025, bỏ mục menu con 1.2, cảnh báo ±5% tính trên nhóm đang xem. Sau v9.5 dự kiến có 46 business rule và 34 test scenario.
> - Sửa INC-1 theo CR-002 (org chart), CR-003 (menu Dashboard), CR-005 (bộ 3 màu) trước khi sang INC-2.
> - INC-7 chia 2 lát 7a / 7b (mục 7). Dữ liệu demo theo CR-001: mỗi increment nạp dữ liệu mẫu cho màn hình của nó; chu kỳ 2025 đã xong; các mốc nạp sẵn của chu kỳ 2026; nút sinh dữ liệu cho người còn lại.
> - RTM theo dõi thêm Overview của 4 actor và 10 trang D1 - D10 (thêm khi làm CR-004).

> **Bản 0.4 (10/11/2026):** nghiệp vụ theo docx / xlsx **v9.3** (Q-01 - Q-23 đã chốt, decision 0007); thư mục dự án chuyển sang `2. Đồ án cuối kỳ/Prorotype Demo_PMS`; luật tổ chức code (pages / components / data, một file một việc, ≤ 300 dòng); reviewer Opus chạy ở session riêng, phạm vi hẹp (mục 9); mỗi increment một session làm việc mới.

> Ngày 08/11/2026. Người soạn: Claude (cùng BA lead Lê Thuận Hiếu). Nghiệp vụ nguồn: docx và xlsx **phiên bản 9.2** (build ngày 08/11/2026).
> Bản 0.2 đã sửa theo 12 finding của reviewer khi soát bản 0.1. Bản 0.3 cập nhật theo câu trả lời của BA lead cho mục 13 (không dùng git, FastAPI, demo sau từng increment, hạn nộp và demo 16/11/2026) và quyết định về L1 đánh giá trễ (v9.2).
> File này là "hiến pháp" của prototype. Mọi session làm prototype phải đọc file này và `CLAUDE.md` trước khi làm.

---

## 0. Tóm tắt nhanh

- **Mục tiêu:** một prototype **chạy thật**, demo được trọn chu kỳ đánh giá 2026 với 4 role (Corporate HR, Campus HR, L1 Manager, Employee) và System, dùng đúng master data của `PMS_Master_Data_Mau.xlsx` v9.2. Prototype là sản phẩm demo chính của nhóm (bro chốt 16/11/2026, decision 0009 A2).
- **Hạn:** nộp và demo đồ án **Chủ nhật 22/11/2026** (dời từ 16/11/2026). Lịch chi tiết ở mục 6.1.
- **Cách làm:** spec-driven và làm theo từng lát (incremental).
  - 8 phase (P0 - P7). Riêng phase build chia thành **9 increment theo đúng thứ tự phụ thuộc của cây menu**: master data trước, giao dịch sau, Dashboard cuối cùng.
  - Mỗi phase và mỗi increment có **quality gate**. Qua gate mới làm tiếp.
- **Chống lệch (context drift):**
  - Nghiệp vụ trong docx / xlsx được trích thô rồi **chuẩn hóa bằng tay** thành spec máy đọc được, mỗi mục trỏ về đúng dòng nguồn.
  - Code, test và ma trận truy vết (RTM) đều bám spec đó. Có script **phát hiện lệch**.
  - Có **golden test** cho mọi con số mẫu.
  - Có **sub-agent reviewer độc lập** (Thẩm định viên PMS) ở mọi gate.
  - Không dùng git trong giai đoạn prototype (bro chốt). Thay bằng nhật ký thay đổi và **snapshot ở mỗi gate** (mục 3.6).
- **Stack (đã chốt):**
  - Frontend: React + Vite + TypeScript + shadcn/ui (Tailwind v4).
  - Backend: **FastAPI** + SQLAlchemy 2 + Alembic.
  - Database: PostgreSQL 18.
  - Test: pytest và Playwright.
- **Trạng thái:** bro đã trả lời đủ mục 13 (ngày 08/11/2026). P0 đang làm.

---

## 1. Phạm vi prototype

**Trong phạm vi**
- Toàn bộ 8 menu và sub menu đã chốt (docx mục 5.1): Dashboard (Overview theo actor, D1 - D10), Library (KRA - KPI, Template bản gốc / bản campus), Employee Goal Setting, Normalization, Team Appraisal Review, My Appraisal Rating & Review, Organization, Configuration (Policy, Cycle, Access, Notification).
- Đủ 45 business rule (BR-01 - BR-45), đủ status trong Status_Catalog, đủ quyền trong Role_Permission và phạm vi dữ liệu theo cây Org Unit.
- 56 tài khoản demo, 72 hồ sơ nhân viên, 8 template, dữ liệu mẫu từ Excel v9.2.
- **Giả lập (mock), có ghi rõ trên màn hình:**
  - Đồng bộ HRMS: import file hồ sơ nhân viên, Reports To, backup resource, trạng thái nghỉ việc. Dùng để demo BR-45.
  - Achievement của KPI Automation: bảng dữ liệu mẫu hoặc file import.
  - Thông báo: hộp chuông trong app và nhật ký gửi. Không gửi email thật.
  - **Đồng hồ demo (demo clock):** đặt "ngày hệ thống" để nhảy qua các mốc 2026. Đây là cách duy nhất để demo được khóa, hạn, tự đóng, tự từ chối trong vài phút.
  - Các công cụ trên (demo clock, đổi người dùng, import HRMS mock, import achievement mock, dựng scenario) nằm trong **một vùng "Demo tools" riêng**, ngoài 8 menu, chỉ hiện khi bật demo mode. Bro đã duyệt (câu 7, mục 13).

**Ngoài phạm vi prototype**
- SSO, email thật, tích hợp thật (CRM, LMS, HRMS).
- Triển khai lên server, bảo mật cấp production, tải lớn.
- Giao diện mobile (chỉ cần chạy tốt trên laptop, Chrome / Edge).
- Mọi thứ đồ án đã để ngoài phạm vi (Group KPI, L2, lương thưởng…).

---

## 2. Nguyên tắc nền (sẽ chép vào `CLAUDE.md` của dự án)

1. **Không có rule nào trong code mà không có BR-xx hoặc mục docx làm gốc.** Không thêm màn hình ngoài cây menu đã chốt, trừ vùng "Demo tools" (bro đã duyệt).
2. **Tài liệu trước, code sau.**
   - Nghiệp vụ đổi thì sửa docx / xlsx (qua build scripts) trước.
   - Sau đó trích lại spec, sửa test, rồi mới sửa code.
   - Không bao giờ sửa code để "chữa" nghiệp vụ.
3. **Logic nghiệp vụ chỉ nằm ở backend.**
   - Frontend không tự tính điểm, không tự quyết quyền, không tự đổi status.
   - Frontend chỉ ẩn / hiện nút theo dữ liệu backend trả về (`allowed_actions`).
4. **Mỗi loại logic chỉ có một chỗ:**
   - status machine;
   - phạm vi dữ liệu (data scope) và quyền;
   - engine tính điểm;
   - đồng hồ hệ thống;
   - lịch job theo ngày.
5. **Tính toán đúng BR-20 - BR-23:**
   - Dùng `Decimal`, giữ số lẻ xuyên suốt.
   - Làm tròn half-up sau khi làm tròn 6 chữ số.
   - Điểm tổng cộng từ số lẻ, không cộng từ mức đã làm tròn.
6. **Task nhỏ, test trước:**
   - Mỗi task làm trong 1 session.
   - Viết test từ BR / TS trước, code cho test xanh, rồi ghi một dòng vào `docs/CHANGELOG.md` (mục 3.6).
7. **Reviewer độc lập ở mọi gate.** Finding mức Blocker / Major phải đóng mới qua gate; Minor chỉ được bỏ qua khi BA lead đồng ý.
8. **Không dữ liệu thật, không tên khách hàng, không nhắc tới môn học khác.**

---

## 3. Nguồn sự thật và cơ chế chống lệch

### 3.1 Thứ bậc nguồn sự thật (cao xuống thấp)

1. Quyết định của BA lead, ghi trong `docs/decisions/` (mỗi quyết định một file, có ngày, có trích lời gốc).
2. `PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx` v9.2 và `PMS_Master_Data_Mau.xlsx` v9.2 (BR, Status_Catalog, Data_Dictionary, Role_Permission, Menu_Structure, Test_Scenarios, Sample_Calculation, Calibration_Pool).
3. `spec/*.yaml` trong thư mục dự án: bản **chuẩn hóa** của xlsx, mỗi mục trỏ về đúng dòng nguồn (mục 3.2), reviewer duyệt ở G1.
4. Module brief, ERD, API (OpenAPI) trong thư mục dự án.
5. Code.

Hai nguồn mâu thuẫn nhau thì dừng lại, ghi vào `docs/PROGRESS.md` mục "Mâu thuẫn chờ chốt" và hỏi BA lead. Không tự chọn.

### 3.2 Spec-as-code: chuẩn hóa nghiệp vụ thành file máy đọc

Các ô trong xlsx là chữ tự do, ví dụ ô "Status kế tiếp": "MY Self-Rated / MY Completed (hệ thống đóng Mid-Year, BR-43) / Assigned (áp lại…)". Nếu parse tự động, state machine và test quyền sẽ sai. Vì vậy cách làm như sau:

- **Bước 1, trích thô:** `tools/extract_raw.py` chép từng dòng của các sheet nghiệp vụ ra `spec/raw/*.json`. Mỗi dòng có ID (BR-xx, TS-xx, entity + status, entity + field, chức năng) và hash nội dung. Không diễn giải gì.
- **Bước 2, chuẩn hóa bằng tay** (tui viết ở P1, reviewer duyệt ở G1). Các file `spec/*.yaml`:
  - `business_rules.yaml`: mỗi BR tách thành **vế** (BR-44.1 đánh giá trễ tới hạn tối đa, BR-44.2 khóa quá hạn, BR-44.3 publish pool…). Mỗi vế có đúng **một** increment sở hữu.
  - `statuses.yaml`: bảng chuyển status dạng máy (từ, đến, sự kiện, ai / System, BR).
  - `permissions.yaml`: role × hành động × phạm vi dữ liệu, giá trị chuẩn (C, R, U, A, X, kèm scope).
  - `data_dictionary.yaml` cộng `field_map.yaml` (tên field phân tích sang tên cột DB, vì sheet ghi "Dev có thể đổi tên cột"; một dòng xlsx gộp nhiều field thì tách ra).
  - `test_scenarios.yaml`: mỗi TS tách thành **bước**, mỗi bước gán increment có đủ dữ liệu (mục 7).
  - `milestones.yaml`, `menu.yaml`, `glossary.yaml` (thuật ngữ docx mục 2, dùng làm nhãn giao diện).
- **Mỗi mục YAML có `source:`** gồm sheet, ID dòng và hash nội dung lúc chuẩn hóa. `spec/SOURCE.lock` ghi hash của file docx / xlsx đã dùng.
- **`tools/check_drift.py` báo lỗi khi:**
  - một dòng xlsx đổi (hash khác) mà mục YAML trỏ tới chưa được xem lại; có dòng xlsx mới chưa có mục YAML;
  - enum status, bảng chuyển status hoặc bảng quyền trong code khác `spec/*.yaml` (code đọc thẳng từ YAML hoặc sinh từ YAML);
  - model ORM thiếu field có trong `field_map.yaml`;
  - có vế BR hoặc bước TS của các increment đã xong mà chưa có test nào tham chiếu.

### 3.3 Ma trận truy vết (RTM)

- `tools/rtm.py` quét code và test để sinh `docs/RTM.md`.
  - Quét theo tag: test gắn `@pytest.mark.br("BR-39")`, `ts("TS-27")`; service gắn comment `# BR-39`.
  - Mỗi BR → module → API → màn hình → test. Mỗi TS → test E2E / API.
- Gate của mỗi increment yêu cầu **100% vế BR và bước TS do increment đó sở hữu có test xanh**. RTM ghi rõ vế nào, bước nào đã phủ ở increment nào.

### 3.4 Golden test (con số mẫu phải ra đúng từng chữ số)

- **Điểm của Cao Minh Quân (EMP-022):**
  - self 8.08, L1 7.62 → Year-End 7.758 → 2A;
  - pool C01 −15% → 6.594 → 2B;
  - thiếu self thì theo BR-34.
- **Mức gợi ý theo pool:** C01 −15%, C02 0%, C03 −5%, C04 +15%, C05 +5%. Phân bố trước / sau chuẩn hóa như docx 6.7.
- **Ngày:**
  - ngày khóa 02/05/2026, ngày cuối còn áp lại 01/05;
  - hạn Submit lại 28/02 (áp ngày 10/02), 27/04 (áp ngày 20/04), 08/05 (áp ngày 01/05);
  - gia hạn tự đánh giá tới 06/11; Mid-Year tự đóng 31/07; comment khóa 01/10; L1 đánh giá trễ tối đa 15/12.
- **Ranh giới:**
  - làm tròn 7.49 → 2B, 7.50 → 2A;
  - range 100% → 3A, 100.5% → 2B, 130% → 1A;
  - tắt mức 1A thì range gộp xuống 1B.
- Golden value đọc từ xlsx (Sample_Calculation, Calibration_Pool), không gõ tay vào test:
  - chỉ đọc file đã được **Excel tính lại và lưu**, vì file do openpyxl tạo chưa có giá trị của ô công thức;
  - extractor báo lỗi nếu ô công thức chưa có giá trị;
  - so sánh sau khi làm tròn 6 chữ số, để tránh nhiễu dấu phẩy động (7.758000000000001).

### 3.5 Hợp đồng API (contract-first)

- FastAPI sinh OpenAPI. Frontend dùng **client TypeScript sinh tự động** từ OpenAPI, nên kiểu dữ liệu hai bên không lệch.
- Script kiểm tra client đã sinh lại sau mỗi lần đổi API. Đây là một mục của gate.

### 3.6 Kỷ luật session cho AI (chống trôi ngữ cảnh)

- **`CLAUDE.md` ngắn, dưới 1 trang:** nguyên tắc mục 2, nơi để nguồn sự thật, lệnh chạy, cách test. Chỉ trỏ tới tài liệu, không chép nghiệp vụ vào.
- **Module brief** (`docs/modules/INC-xx_<tên>.md`, 1 - 2 trang mỗi increment):
  - phạm vi màn hình, BR, TS, status, quyền, API;
  - acceptance criteria;
  - "không làm".
- **Mỗi session bắt đầu bằng 4 việc:**
  1. Đọc `CLAUDE.md`, `docs/PROGRESS.md` và module brief đang làm.
  2. Chạy `scripts/doctor`.
  3. Chạy `check_drift`.
  4. Chạy toàn bộ test.

  Không làm từ trí nhớ của session trước.
- **`docs/PROGRESS.md`:** đang ở phase / increment nào, task xong / dở, mâu thuẫn chờ chốt, quyết định mới. Cập nhật cuối mỗi task, để session sau (hoặc sau khi compact) đọc là làm tiếp được.
- **Không dùng git trong giai đoạn prototype** (bro chốt câu 3: sau các vòng CR bro mới đưa lên repo cho Huy). Thay bằng 3 thứ:
  - `docs/CHANGELOG.md`: mỗi task một dòng gồm ngày, mã `INC-xx` / `CR-xxx` / `BUG-xxx`, vế BR / bước TS, ID test, các file đã đổi.
  - **Snapshot:** `scripts/snapshot <tên>` nén mã nguồn (bỏ `node_modules`, venv, cache) vào `D:\DevTools\snapshots\<ngày-giờ>_<tên>.zip`, kèm manifest hash từng file. Chụp ở mỗi gate, trước và sau mỗi CR. Lùi lại bằng cách giải nén snapshot trước đó.
  - `tools/snapdiff.py`: so hai snapshot, hoặc snapshot với thư mục hiện tại, ra danh sách file thêm / sửa / xóa và diff. Reviewer dùng bản này thay cho `git diff`.
- **Không gộp 2 increment trong một lượt làm.** Increment sau chỉ bắt đầu khi gate của increment trước đã qua và bro đã xem demo.

### 3.7 Nhất quán giao diện

- Chỉ dùng component shadcn/ui và 4 khuôn trang:
  - danh sách có bộ lọc;
  - chi tiết theo tab;
  - board (Calibration Board);
  - dashboard.
- Màu status định nghĩa ở **một file duy nhất** (badge theo `spec/statuses.yaml`).
- Nhãn giao diện lấy theo `spec/glossary.yaml`: tiếng Việt, giữ thuật ngữ PMS tiếng Anh như trong docx.
- Chuẩn UI/UX chi tiết (màu, chữ, khoảng cách, khung app, 4 khuôn trang, checklist): `docs/design/06_UI_Standard.md` (CR-008).

---

## 4. Kiến trúc và cấu trúc thư mục dự án

```
2. Đồ án cuối kỳ/Prorotype Demo_PMS/   # thư mục thường, không phải git repo (chuyển từ pms-prototype ngày 10/11/2026)
  reviewer/pms-reviewer.md      # định nghĩa reviewer (bản duy nhất)
  CLAUDE.md                     # nguyên tắc + nơi để nguồn sự thật + lệnh chạy
  docs/
    00_SDLC_Plan.md             # file này
    PROGRESS.md                 # trạng thái hiện tại, việc dở, mâu thuẫn chờ chốt
    CHANGELOG.md                # mỗi task một dòng (thay cho commit)
    decisions/NNNN-*.md         # quyết định của BA lead (ADR rút gọn)
    modules/INC-xx_*.md         # module brief từng increment
    design/                     # ERD, API overview, state machine, screen inventory, wireframe
    reviews/Gx_*.md             # báo cáo của reviewer ở từng gate
    change_requests/CR-xxx.md   # change request và phân tích tác động
    RTM.md                      # sinh tự động
  spec/                         # raw/ trích thô từ xlsx v9.2; *.yaml chuẩn hóa, có source + SOURCE.lock
  tools/                        # extract_raw.py, check_drift.py, rtm.py, snapdiff.py
  backend/
    app/api/                    # cửa vào HTTP, một file một nhóm màn hình
    app/services/<chức năng>/   # nghiệp vụ (BR), một file một việc
    app/data/                   # lưu và tải: db, bảng (*_tables.py), seed/
    app/core/                   # khối lõi dùng chung: config, clock, scope, permissions, state machine, jobs, notifications
    app/scenarios/              # scenario theo ngày
    alembic/                    # migration
    tests/                      # unit, api, golden, permission
  frontend/
    src/components/ui/          # shadcn/ui
    src/pages/                  # mỗi file một màn hình
    src/components/             # mảnh giao diện dùng chung (AppShell, ui/ của shadcn)
    src/data/                   # lưu và tải: gọi API (client sinh từ OpenAPI), phiên đăng nhập
    src/lib/                    # hàm nhỏ không có giao diện
  e2e/                          # Playwright (Python, chạy bằng Edge của máy) theo role và theo TS
  scripts/                      # env, doctor, db-start/stop, dev, reset-demo, snapshot, check_all
```

**Các khối lõi ở backend (làm trong P3, dùng chung cho mọi module; riêng `scoring` làm ở INC-7 / INC-8):**
- `clock`: ngày hệ thống (demo clock). Mọi so sánh ngày đều qua đây.
- `jobs`: khi đồng hồ chạy qua một ngày, chạy các job tới hạn theo thứ tự cố định. Danh sách job sinh từ `spec/milestones.yaml` và các BR có mốc ngày, đầy đủ gồm:
  - chuyển status chu kỳ theo mốc: 01/06 sang Mid-Year; 01/10 sang Year-End, đồng thời khóa comment Mid-Year (BR-16); 01/12 sang Normalization;
  - 02/05: tự Rejected yêu cầu còn chờ, khóa đổi bản đang dùng (BR-39);
  - hết 31/07: tự đóng Mid-Year, gắn cờ (BR-43);
  - hết hạn gia hạn: khóa self rating, ghi 5B (BR-34);
  - hết hạn đánh giá tối đa của L1 ghi ở Appraisal Policy (POL-2026: 15/12): khóa phần đánh giá của L1, chuyển YE Manager-Missing (BR-44);
  - nhắc hạn theo Notification Setting ở 8.4.

  Chạy lặp lại không đổi kết quả (idempotent). **Đồng hồ chỉ chạy tới;** muốn lùi thì dùng `reset-demo`, nạp lại dữ liệu rồi chạy tới ngày cần.
- `scenario`: dựng trạng thái mẫu ở một ngày (ví dụ 15/03, 25/04, 05/11, 10/12) bằng cách chạy các thao tác thật qua service, không ghi thẳng vào DB. Làm ngay ở P3, vì từ INC-4 đã có TS cần "dựng trạng thái ngày 25/04/2026".
- `scope`: lọc dữ liệu theo role và cây Org Unit (BR-10, BR-12), L1 theo org chart hiện tại, backup resource (BR-29, BR-45).
- `state_machine`: chuyển status chỉ qua bảng sinh từ spec. Chuyển không có trong bảng thì báo lỗi.
- `visibility`: ai thấy field nào theo giai đoạn (docx Bảng 3, VIS-1 … VIS-8), một chỗ duy nhất cho INC-6 - INC-9.
- `scoring`: **không làm ở P3.** Điểm KPI → KRA → Year-End làm ở INC-7 (BR-20, BR-21, BR-33); chuẩn hóa, mức gợi ý ở INC-8 (BR-22 - BR-28). Vẫn là một module dùng chung.
- Chi tiết thiết kế khung P3: `docs/design/04_P3_Skeleton.md`.
- `notifications`: hộp chuông, mẫu và lịch theo Notification Setting.

**Đăng nhập demo** (bro đã đồng ý, câu 4): chọn tài khoản trong 56 tài khoản. Mật khẩu demo chung đặt trong file cấu hình, không ghi vào tài liệu. Có thanh "đổi người dùng" khi bật chế độ demo.

**Gán role trước khi có goal sheet (P3 - INC-4):**
- Role L1 Manager và Employee tự gán theo Reports To và Goal Sheet của chu kỳ, mà goal sheet tới INC-5 mới có.
- Vì vậy từ P3 tới hết INC-4 dùng quy tắc tạm (design 04 §3): Employee = tài khoản Active, nhân viên Active, designation PMS eligible = Y, đơn vị là campus; L1 = có direct report mang role Employee, hoặc là backup của L1 Inactive còn direct report như vậy. Cột "Được đánh giá (CYC-2026)" và "Role trong PMS" chỉ dùng làm đáp án để test (56 / 56 khớp).
- Từ INC-5 chuyển sang quy tắc thật; test quyền menu chạy lại với cả hai cách và phải ra cùng kết quả.

---

## 5. Môi trường (đã cài ngày 08/11/2026)

- **Máy:** C còn khoảng 30 GB, D còn khoảng 84 GB. Python 3.12 và Git có sẵn ở ổ D (Git không dùng cho prototype). Không dùng thư mục temp.
- **Đã cài ở `D:\DevTools`** (bản zip, không cần quyền admin, không đụng PATH hệ thống):
  - **Node.js v24.22.2 LTS** tại `D:\DevTools\node` (107 MB). File `node-v24.22.2-win-x64.zip` tải từ nodejs.org, SHA-256 khớp `SHASUMS256.txt`.
  - **PostgreSQL 18.6** tại `D:\DevTools\pgsql` (162 MB). Giải nén từ `postgresql-18.6-5-windows-x64-binaries.zip` (get.enterprisedb.com), bỏ pgAdmin 4, StackBuilder và tài liệu.
    - Dữ liệu ở `D:\DevTools\pgdata`, log ở `D:\DevTools\pglog`. Chạy bằng `pg_ctl` khi làm việc, không cài Windows service.
    - Chỉ nghe `localhost:5432`; múi giờ `Asia/Ho_Chi_Minh`; database UTF-8, sắp xếp tiếng Việt (ICU `vi-VN`).
    - User `pms_app`, 3 database: `pms_proto` (demo), `pms_review` (reviewer), `pms_test` (test tự động, để chạy test không xóa dữ liệu demo).
    - Mật khẩu sinh ngẫu nhiên, để ở `D:\DevTools\secrets` và file `.env` của backend; không ghi vào tài liệu.
  - Máy đã có VC++ Redistributable 14.44, Postgres chạy được.
  - File zip giữ ở `D:\DevTools\_downloads` (khoảng 420 MB); xóa khi bro muốn.
- **Thư mục dự án:** `C:\Users\Admin\Downloads\Advanced BA course\2. Đồ án cuối kỳ\Prorotype Demo_PMS` (thư mục thường, không phải git repo; chuyển từ `pms-prototype` ngày 10/11/2026 theo yêu cầu của bro). Python venv và `node_modules` nằm trong đó (ổ C, ước tính 0.8 - 1.1 GB).
- **Cache để ở `D:\DevTools\cache`, không để ở ổ C:**
  - npm: file `.npmrc` của frontend ghi `cache=D:/DevTools/cache/npm`;
  - pip: file `pip.ini` trong venv ghi `cache-dir`;
  - Playwright (Python 1.64 có sẵn): chạy bằng Edge của máy (`channel="msedge"`), như script render hình đang làm; không tải trình duyệt.
- **`scripts/env`** thêm Node và Postgres vào PATH cho phiên làm việc. **`scripts/doctor`** kiểm phiên bản Node, Python, Postgres, cổng, kết nối 3 database, dung lượng trống, spec đã đồng bộ. Đây là bước đầu của mọi session.

---

## 6. Các phase và quality gate

| Phase | Làm gì | Đầu ra chính | Gate (điều kiện qua) |
|---|---|---|---|
| **P0. Chốt kế hoạch và môi trường** | Bro duyệt plan này, trả lời mục 13. Cài Node, Postgres, tạo thư mục dự án, `CLAUDE.md`, `PROGRESS.md`, `CHANGELOG.md`, script env / doctor / snapshot | Plan đã duyệt; `scripts/doctor` xanh; quyết định ghi ở `docs/decisions/`; snapshot đầu tiên | **G0:** BA lead duyệt (08/11/2026); doctor xanh |
| **P1. Baseline yêu cầu** | Đóng băng docx / xlsx v9.2 làm baseline; trích thô (`extract_raw.py`); chuẩn hóa `spec/*.yaml` (vế BR, bước TS, field map); viết module brief cho 9 increment; khung RTM | `spec/raw`, `spec/*.yaml`, `SOURCE.lock`, 9 module brief, bảng tách TS theo bước, RTM rỗng | **G1:** reviewer PASS về độ đủ (mỗi vế BR và mỗi bước TS thuộc đúng một increment; mọi status có đường vào / ra; mọi màn hình trong menu có chỗ). Tui gửi bro danh sách brief để xem nhanh, không chặn tiến độ |
| **P2. Thiết kế** | ERD (từ Data_Dictionary), state machine, thiết kế quyền và data scope, demo clock và jobs, danh mục màn hình, wireframe low-fi theo 4 khuôn trang, API skeleton | `docs/design/*`, OpenAPI skeleton, ADR cho các lựa chọn kỹ thuật | **G2:** reviewer PASS (ERD khớp Data_Dictionary, transition khớp Status_Catalog). Danh mục màn hình và wireframe gửi bro xem, chậm nhất là lúc demo INC-1 |
| **P3. Nền móng (walking skeleton)** | Thư mục dự án, lint, type check, test runner, `scripts/check_all` (mục 10), migration, seed từ xlsx, đăng nhập demo, khung 8 menu theo role (quy tắc gán role tạm, mục 4), các khối lõi (clock, jobs, scope, state machine, notifications, scenario) | App chạy được: đăng nhập từng role thấy đúng menu; seed đủ 72 / 56; dựng được scenario theo ngày | **G3:** test quyền menu cho 4 role xanh; golden test ngày xanh; drift xanh; reviewer PASS |
| **P4. Build theo 9 increment** (mục 7) | Mỗi increment là một vòng nhỏ: brief → test (từ BR / TS) → backend → frontend → E2E → reviewer → bro xem demo | Tính năng của increment, test, RTM cập nhật | **G4.x** (mục 8) cho từng increment |
| **P5. Tích hợp và hồi quy** | Chạy trọn chu kỳ 2026 bằng demo clock; mọi TS tự động (TS-01 - TS-34 sau v9.5); kiểm tra quyền chéo; chuẩn bị scenario pack | Báo cáo hồi quy; `reset-demo` | **G5:** mọi TS xanh (34 / 34 sau v9.5); không còn Blocker / Major |
| **P6. UAT với BA lead (vòng UI/UX)** | Bro dùng thử theo kịch bản; ghi CR; phân loại lỗi hay CR; xử lý theo quy trình CR (mục 10) | CR log, bản sửa | **G6:** BA lead ký UAT |
| **P7. Sẵn sàng demo** | Kịch bản demo theo role; hướng dẫn chạy; snapshot bản demo | Demo script, hướng dẫn chạy, snapshot `G7-demo` | **G7:** chạy thử demo trọn vẹn trên máy bro |
| **Sau đồ án (khi bro yêu cầu)** | Sau khi các vòng CR đã ổn, bro đưa code lên repo git cho Huy; tui tạo 3 bộ file md đã thống nhất (khái niệm / quy trình / kế hoạch; viết báo cáo; build hệ thống) | Repo git, bộ md | Bro duyệt |

### 6.1 Lịch theo hạn nộp và demo Chủ nhật 22/11/2026

Lịch cũ (tới 16/11/2026) dừng ở G4.1 ngày 10/11/2026; dự án nghỉ từ 10/11 tới 16/11.

| Ngày | Việc của tui | Việc của bro |
|---|---|---|
| T2 16/11 (đã xong) | Audit; decision 0009; CR-001 - CR-005; plan 0.5 | Trả lời 3 lượt; xác nhận F1 - F3 |
| T3 17/11 | CR-004: tài liệu v9.5, trích lại spec, reviewer một lượt. CR-002, CR-003, CR-005 trên INC-1 và bài Playwright còn thiếu của INC-1 | Xem bảng "trước / sau" của v9.5; xem lại INC-1 |
| T4 18/11 | INC-2 → G4.2, INC-3 → G4.3 | Xem demo INC-2, INC-3 |
| T5 19/11 | INC-4 → G4.4, INC-5 → G4.5 | Xem demo INC-4, INC-5 |
| T6 20/11 | INC-6 → G4.6, INC-7a | Xem demo INC-6, INC-7a |
| T7 21/11 | INC-7b → G4.7, INC-8 → G4.8 | Xem demo INC-7b, INC-8 |
| CN 22/11 | INC-9 → G4.9; P5 hồi quy trọn chu kỳ; P7 kịch bản demo; snapshot `G7-demo` | Xem demo INC-9; chạy thử demo trọn vẹn; nộp |

- Lịch sát như bản cũ: 6 ngày cho 8 increment còn lại và 5 CR, không có ngày đệm. Tui không bỏ bước gate nào để kịp lịch. Trễ quá nửa ngày so với bảng thì tui báo bro ngay.
- Lịch chỉ giữ được khi bro xem demo của increment trong ngày nó xong.
- Mỗi increment xong, tui gửi: kịch bản demo 5 - 10 phút, ảnh chụp các màn hình chính, báo cáo reviewer. App chạy ở `http://localhost:5173` trên máy bro. Bro đang dùng Remote Control trên MacBook thì xem bằng ảnh chụp và báo cáo.
- **CR từ demo:** lỗi thì sửa ngay trong increment. CR nghiệp vụ hoặc giao diện thì làm trước increment sau nếu increment sau phụ thuộc vào nó; còn lại xếp hàng và báo bro ngày làm. Từ tối 21/11 chỉ nhận sửa lỗi, không nhận CR mới để giữ bản demo ổn định.

---

## 7. Thứ tự build theo cây menu (9 increment)

**Phụ thuộc:** dữ liệu nền → cấu hình → tiêu chí → giao mục tiêu → đánh giá → chuẩn hóa → báo cáo.

```
INC-1 Organization + Access ──► INC-2 Policy, Cycle, Notification ──► INC-3 Library (bản gốc)
                                                                          │
                                                                          ▼
INC-9 Dashboard ◄── INC-8 Normalization ◄── INC-7 Year-End ◄── INC-6 Mid-Year ◄── INC-5 Goal Setting ◄── INC-4 Template bản campus
```

| Inc | Menu | Nội dung chính | BR (vế cụ thể chốt ở P1) | Bước TS sở hữu |
|---|---|---|---|---|
| **INC-1** | 7.1, 7.2, 8.3 | Org structure, org chart (bấm vào người thì thấy backup resource), Employee Directory, mô phỏng import HRMS, tài khoản và role, data scope | BR-12, BR-29, BR-30, BR-31, BR-45 (vế hiển thị backup); phạm vi dữ liệu theo docx 3.2, 3.6 | TS-16; TS-33 (bước org chart, trạng thái nghỉ việc) |
| **INC-2** | 8.1, 8.2, 8.4 | Appraisal Policy (Active / Inactive, trùng campus, khóa field theo giai đoạn), Appraisal Cycle (tạo / clone / kích hoạt, chốt policy, các mốc), Notification Setting | BR-35, BR-39.3, DR-02, DR-15, DR-16; cấu hình thông báo 8.4 (hạ tầng thông báo BR-32.1 làm ở P3) | TS-21 (bước policy, kích hoạt, clone, khóa tỷ lệ từ 01/10), TS-23, TS-30 |
| **INC-3** | 2.1, 2.2 (Corporate HR) | KRA - KPI library (thuộc tính, khóa khi nằm trong template Published), template bản gốc (trọng số 2 tầng, rubric sinh tự động, sửa từng KPI / bulk, reset từng phần, Enable Rating), Publish / Revoke / version / xóa | BR-01 - BR-09, BR-38, BR-42 | TS-03, TS-04, TS-05, TS-06 (bản gốc), TS-19, TS-25, TS-29 |
| **INC-4** | 2.2 (Campus HR) | Bản campus, status chung 7 giá trị, gửi duyệt / duyệt / từ chối / Withdraw / Withdrawn, version mới Theo / Giữ, tab Chờ duyệt, ngày khóa và tự từ chối | BR-10, BR-11, BR-39 (vế ngày khóa, tự từ chối), BR-40, BR-41 | TS-06 (bước campus), TS-07, TS-24 (bước revoke, Withdrawn, publish v2), TS-26, TS-27 (bước tự Rejected, chặn ở ngày khóa) |
| **INC-5** | 3 | Apply, tự giao mục tiêu, ngoại lệ (trùng / thiếu template), nộp mục tiêu, áp lại trong cửa sổ điều chỉnh, Submit lại | BR-13, BR-14, BR-15, BR-32 (Automatically Assign Goal, Notify), BR-39 (vế áp lại) | TS-08, TS-27 (bước áp lại); TS-21 (bước khóa số ngày và ngày mở Mid-Year sau khi giao mục tiêu); TS-24 (bước xóa bị chặn vì đã có goal sheet được Submit) |
| **INC-6** | 5, 6 (tab Mid-Year), 3 (HR mở goal sheet để comment) | Tự đánh giá, L1 đánh giá, comment chung và theo KPI (cả HR), khóa comment khi mở Year-End, tự đóng Mid-Year 31/07, backup làm thay ở Mid-Year | BR-16, BR-33 (vế Mid-Year không tính), BR-43, BR-45 (vế Mid-Year) | TS-09, TS-31.1 |
| **INC-7a** | 6 (tab Year-End), 3 (gia hạn) | Phía nhân viên: self rating, ô Achievement (Emp.) Manual / Automation (mock), gợi ý mức, chọn khác mức gợi ý thì ghi nhận xét, tải tài liệu lên KPI, Submit, gia hạn và 5B | BR-17, BR-18 (vế nhân viên), BR-19, BR-34, BR-36 (vế self), BR-46 | TS-05 (bước đánh giá), TS-10 (bước Automation), TS-11, TS-18, TS-31.2, TS-34 |
| **INC-7b** | 5 (tab Year-End), 3 (HR trao đổi với L1) | Phía L1: ô Achievement (Manager), L1 đánh giá và khóa, L1 đánh giá trễ và khóa ở hạn tối đa, trao đổi nội bộ L1 ↔ HR, backup resource làm thay, **engine tính điểm Year-End trước chuẩn hóa**, nút sinh dữ liệu cho người còn lại (CR-001) | BR-17, BR-18 (vế L1), BR-20, BR-21, BR-32 (Calculate), BR-33 (vế tính điểm), BR-36 (vế Year-End), BR-37, BR-44 (vế đánh giá trễ, khóa), BR-45 (vế Year-End) | TS-10 (bước L1), TS-12, TS-17, TS-28 (bước trước publish), TS-32 (bước L1), TS-33 (bước làm thay, biến thể) |
| **INC-8** | 4 | Calibration Board, bell curve, mức gợi ý, Scale Up / No Change / Scale Down, Post Norm, publish theo pool, quyền xem trước publish | BR-19 (vế vào chuẩn hóa), BR-22 - BR-28, BR-32 (Re-Calculate), BR-36 (vế chuẩn hóa, publish), BR-37 (vế publish), BR-44 (vế pool, publish) | TS-13 - TS-15, TS-22, TS-28 (bước sau publish), TS-32 (bước publish) |
| **INC-9** | 1 | Overview theo actor (đa role có 2 tab), D1 - D10, bộ lọc, xuất Excel, quy tắc xem theo giai đoạn | BR-36 (Bảng 3) | TS-20; TS-01, TS-02 chạy trọn ở P5 |

- **Chỉnh ở bản 0.5 (16/11/2026, decision 0009):**
  - **INC-1 làm lại theo CR** trước INC-2: org chart có 2 chế độ xem và 2 kiểu xếp ngang / dọc (CR-002), bỏ mục menu con 1.2 (CR-003), bộ 3 màu (CR-005), bài Playwright đường chính của TS-16 và TS-33 (bước org chart).
  - **INC-7 chia 2 lát** vì đây là phần nặng backend nhất. Mỗi lát có test riêng và một lần bro xem demo. Reviewer vẫn như mục 9: một lượt trước code cho cả INC-7, một lượt sau code khi xong 7b; gate G4.7 đóng sau 7b. Vế BR và bước TS của từng lát chốt lại trong brief INC-07 sau khi có spec v9.5.
  - **Dữ liệu mẫu (CR-001):** mỗi increment nạp sẵn dữ liệu của xlsx cho màn hình của nó và ghi thành acceptance criteria trong brief. Chu kỳ 2025 (đã xong) nạp dần: mục tiêu ở INC-5, Mid-Year ở INC-6, Year-End ở INC-7, chuẩn hóa và publish ở INC-8. Chu kỳ 2026 có các mốc nạp sẵn (đã nộp mục tiêu ở INC-5, xong Mid-Year ở INC-6, đang mở Year-End ở INC-7). Mọi dữ liệu sinh ra đi qua lớp nghiệp vụ, không ghi thẳng điểm vào DB.
  - **Màn hình cũ phải đụng lại:** brief INC-05, INC-06, INC-08 ghi rõ màn hình của increment trước mà increment đó sửa thêm (ví dụ menu 3 nhận thêm nút gia hạn ở INC-7a).
  - **INC-9:** menu 1 chỉ còn Overview; 10 trang báo cáo mở từ thẻ, biểu đồ và danh sách "Tất cả báo cáo" trong Overview. Các trang phải truy vết trong RTM: Overview của Corporate HR, Campus HR, L1 Manager, Employee; D1 Tiến độ chu kỳ; D2 Giao mục tiêu và ngoại lệ; D3 Template và phê duyệt; D4 Tự đánh giá Year-End và gia hạn; D5 Chênh lệch Self và L1; D6 Xu hướng đánh giá của L1; D7 Phân bố rating; D8 Phân tích KPI / KRA; D9 Kết quả và lịch sử cá nhân; D10 Tác động chuẩn hóa. D7 và D9 có dữ liệu của 2 chu kỳ 2025, 2026.
  - **Acceptance criteria:** viết vào brief trước khi bắt đầu mỗi increment (Definition of Ready, mục 8); điểm nào chưa rõ thì hỏi bro trước.
- **Chỉnh ở P1 (08 - 09/11/2026, sau reviewer G1):**
  - Engine tính điểm Year-End trước chuẩn hóa (BR-20, BR-21, BR-33) và TS-12, TS-17 chuyển từ INC-8 sang INC-7, vì BR-36 cho L1 và Campus HR xem điểm này ngay khi L1 Submit.
  - TS-27.2 và TS-27.3 (tự Rejected, chặn ở ngày khóa) thuộc INC-4; TS-31.2 (Year-End sau cờ Mid-Year) thuộc INC-7; vế khóa sau khi giao mục tiêu (BR-35.10) thuộc INC-5.
  - Thêm `spec/docx_rules.yaml` (rule chỉ có trong docx, DR-xx).
  - RTM theo dõi cả quyền (PM), Bảng 3 (VIS), chuyển status (TR). Danh sách đầy đủ của từng increment ở phần AUTO của module brief.
- **Quy tắc tách TS theo bước:**
  - TS nào cần dữ liệu của increment sau thì tách thành bước; bước chưa đủ dữ liệu giao cho increment sở hữu dữ liệu đó.
  - Không dựng giả trạng thái chỉ để qua gate.
  - Bảng tách đầy đủ chốt ở P1, reviewer kiểm ở G1.
- **Các diễn giải nghiệp vụ v9.1** (mục 13, câu 8) bro đã duyệt ngày 08/11/2026; riêng L1 đánh giá trễ đổi theo quyết định mới, docx / xlsx sửa ở v9.2. INC-6, INC-7, INC-8 không còn điều kiện chờ.
- **Vì sao Dashboard đi cuối:** mọi số liệu của D1 - D10 đến từ dữ liệu của INC-1 - INC-8. Làm sớm thì phải làm lại.
- **Vì sao Organization đi đầu:** L1, phạm vi dữ liệu, pool và backup resource đều dựa vào org chart.

---

## 8. Checklist của một gate increment (G4.x)

1. **Spec:** `check_drift` xanh; module brief đã cập nhật nếu có quyết định mới.
2. **Test:** 100% BR và TS của increment có test và đều xanh, gồm golden test. Test cũ của các increment trước vẫn xanh (hồi quy).
3. **Quyền:** test ma trận quyền cho 4 role trên mọi API mới (được làm / bị chặn / chỉ thấy dữ liệu trong phạm vi).
4. **Hợp đồng:** client TypeScript đã sinh lại; type check frontend xanh.
5. **E2E:** mỗi TS của increment có ít nhất đường chính chạy bằng Playwright với đúng tài khoản trong TS; các nhánh còn lại phủ bằng test API. Luật này giữ nguyên ở bản 0.5 (decision 0009 C5); INC-1 chưa có bài nào nên viết bù cùng CR-002.
6. **Reviewer:** báo cáo ở `docs/reviews/G4.x.md`; Blocker / Major đã đóng.
7. **Demo cho bro:** 5 - 10 phút theo kịch bản của increment. Góp ý ghi thành CR (mục 10) hoặc lỗi.
8. **Đóng gate:** `scripts/check_all` xanh; cập nhật `PROGRESS.md`, `CHANGELOG.md`, RTM; chụp snapshot `G4.x`.

**Definition of Ready (task được bắt đầu khi):**
- có BR / TS / mục docx làm gốc;
- đã biết màn hình, API, status, quyền liên quan;
- có acceptance criteria kiểm được.

**Definition of Done (task xong khi):**
- test xanh;
- không còn TODO;
- RTM có dòng của task;
- đọc lại phần đã đổi một lượt (`tools/snapdiff.py` so với snapshot gần nhất);
- `PROGRESS.md` và `CHANGELOG.md` đã ghi.

---

## 9. Sub-agent reviewer (Thẩm định viên PMS)

- **Định nghĩa:** một bản duy nhất ở `reviewer/pms-reviewer.md` trong thư mục dự án (không chép sang chỗ khác, để không có hai bản lệch nhau).
  - Vai trò: chuyên gia PMS khó tính, chỉ đọc, không sửa file.
  - Nguồn sự thật theo thứ bậc ở mục 3.1. Báo cáo theo format cố định: kết luận, bảng finding có mức độ và bằng chứng, câu hỏi cho BA lead, những gì đã kiểm.
- **Cách chạy (bro chốt ngày 10/11/2026 để tiết kiệm usage limit):**
  - Reviewer chạy ở **một session riêng song song** (không phải sub-agent trong session đang làm), model **Opus**.
  - Reviewer ghi báo cáo vào `docs/reviews/`; session đang làm chỉ đọc bảng finding.
  - Mỗi increment một session làm việc mới (đọc `CLAUDE.md` + `PROGRESS.md` là vào việc được).
- **Số lượt:**
  - Mỗi increment **1 lượt sau khi code**; tối đa **1 lượt recheck**, chỉ xem các finding Blocker / Major.
  - Lượt **trước khi code** (test oracle) chỉ làm cho INC-7 (tính điểm) và INC-8 (chuẩn hóa).
  - Không còn review nền sau mỗi 3 - 5 task.
- **Phạm vi đọc:** module brief, các mục spec YAML liên quan, phần đã đổi (`tools/snapdiff.py`), test của increment. Không đọc lại docx / xlsx (đã có `check_drift`), trừ khi lượt đó sửa docx / xlsx. Không chụp ảnh màn hình.
- **Thứ tự ưu tiên:** (1) tính điểm, chuẩn hóa; (2) chuyển status, khóa, mốc ngày; (3) quyền, phạm vi dữ liệu; (4) mỗi BR có test; (5) giao diện theo `allowed_actions`; (6) luật tổ chức code; (7) câu chữ.
- **Gọi reviewer ở:** G3 (recheck), mọi G4.x, G5, mỗi CR, và mỗi lần sửa docx / xlsx.
- **Không đụng dữ liệu đang làm:** reviewer vẫn chỉ đọc file dự án. Khi chạy test hoặc Playwright, reviewer dùng database riêng `pms_review`, mọi output (test-results, ảnh chụp) để trong thư mục scratch của nó.
- **Đã dùng thật trong lượt này:**
  - Reviewer đã phân tích độc lập 4 điểm nghiệp vụ bro vừa chốt (27 finding, 5 câu hỏi) trước khi tui sửa v9.
  - Soát bản v9 (PASS có điều kiện, 10 finding Minor, đã sửa ở v9.1).
  - Soát plan 0.1 (PASS có điều kiện, 3 Major và 9 Minor / Nit, đã sửa ở bản 0.2).
  - Phân tích độc lập quyết định L1 đánh giá trễ trước khi sửa v9.2, rồi soát lại sau khi sửa.

---

## 10. Quy trình Change Request (khi bro review prototype)

Mọi góp ý sau khi xem prototype đều đi qua các bước này, kể cả khi rất nhỏ:

1. **Ghi CR:** `docs/change_requests/CR-xxx.md` gồm lời gốc của bro, màn hình, ảnh chụp nếu có, ngày. Chụp snapshot `before-CR-xxx`.
2. **Phân loại** (reviewer xác nhận phân loại, để không ai né bước "tài liệu trước"):
   - **Lỗi** (code khác spec): sửa thẳng, thêm test bắt lỗi đó.
   - **CR nghiệp vụ** (spec đổi): đi tiếp các bước dưới.
   - **CR giao diện** (không đổi rule): cập nhật wireframe / brief rồi sửa.
3. **Phân tích tác động:**
   - Tool liệt kê BR, status, field, quyền, TS, màn hình, API, mục docx, sheet xlsx bị ảnh hưởng (dựa trên RTM).
   - Reviewer phân tích tác động độc lập, rồi so với tui.
4. **Bro duyệt:** phương án và danh sách tác động; ghi quyết định vào `docs/decisions/`.
5. **Cập nhật tài liệu nguồn:** sửa build scripts → build lại docx / xlsx (lên phiên bản) → **mở xlsx bằng Excel, tính lại và lưu** → trích thô lại → `check_drift` báo đúng các dòng đã đổi → chuẩn hóa lại các mục YAML đó.
6. **Test trước:** sửa hoặc thêm test cho rule mới (thấy đỏ).
7. **Code:** sửa cho xanh, chạy hồi quy toàn bộ.
8. **Reviewer soát** (so snapshot `before-CR-xxx` với hiện tại), rồi demo lại cho bro; đóng CR, cập nhật RTM, `PROGRESS.md`, `CHANGELOG.md`; chụp snapshot `after-CR-xxx`.

Không có đường tắt "sửa code trước, tài liệu sau". Đây là chốt chặn chính chống lệch giữa tài liệu và prototype.

**Chốt chặn bằng công cụ (thay cho commit hook vì không dùng git):**
- Mỗi dòng `CHANGELOG.md` bắt buộc có mã `CR-xxx`, `BUG-xxx` hoặc `INC-xx`, kèm ID test.
- `scripts/check_all` (làm ở P3) chạy drift, toàn bộ test, type check, RTM, và đối chiếu: file trong `backend/app/` đổi so với snapshot gần nhất mà `CHANGELOG.md` không có dòng mới ghi file đó thì báo đỏ. Không đóng task, CR hay gate khi `check_all` đỏ.

---

## 11. Rủi ro và cách giảm

| Rủi ro | Cách giảm |
|---|---|
| Logic phụ thuộc ngày (khóa, hạn, tự đóng) khó demo, dễ sai | Demo clock + job runner idempotent làm từ P3; golden test cho mọi ngày mẫu; scenario pack để nhảy tới đúng trạng thái |
| Template bản gốc / bản campus / version / áp lại là phần phức tạp nhất | Tách INC-3 và INC-4; state machine sinh từ spec; TS-24 - TS-27 tự động trước khi làm UI |
| Sai số làm tròn | Decimal, round 6 chữ số rồi half-up; golden test 7.49 / 7.50 và 7.758 |
| Lộ dữ liệu giữa role (ví dụ Employee thấy điểm L1 trước publish) | Lọc ở backend qua `scope`; test ma trận quyền tự động theo Role_Permission và Bảng 3 |
| Trôi ngữ cảnh giữa nhiều session dài | `CLAUDE.md` ngắn, module brief, `PROGRESS.md`, mỗi session bắt đầu bằng doctor + drift + test; một increment một lượt |
| Lỗi môi trường Windows (Postgres zip, PATH, cổng) | Script `doctor`, `db-start/stop`; cài ở `D:\DevTools`, không đụng PATH hệ thống (script tự thêm PATH cho phiên làm việc) |
| Phình phạm vi | Nguyên tắc 1; mọi ý mới đi qua quy trình CR |
| Prototype là bản demo duy nhất của nhóm (bro chốt 16/11/2026) | Giữ đủ gate, reviewer và hồi quy ở P5; bro xem demo từng increment trong ngày; snapshot ở mỗi gate để lùi lại được |
| Hạn 22/11 rất sát (6 ngày, 8 increment còn lại và 5 CR) | Lịch mục 6.1; không gộp increment, không bỏ gate; báo bro ngay khi trễ quá nửa ngày; từ tối 21/11 chỉ sửa lỗi |
| Phần Year-End và chuẩn hóa nặng backend, dễ lỗi nhất | INC-7 chia 2 lát; reviewer soát trước code cho INC-7, INC-8; golden test theo Sample_Calculation và Calibration_Pool; bộ sinh dữ liệu đi qua lớp nghiệp vụ nên chính nó cũng là một lượt kiểm |
| Snapshot chỉ nằm trên máy (bro chốt không sao lưu ra ngoài, decision 0009 A11) | Giữ ở `D:\DevTools\snapshots`; snapshot trước và sau mỗi CR và ở mỗi gate |
| Không có git nên khó lùi lại và khó xem phần đã đổi | Snapshot ở mỗi gate và quanh mỗi CR, kèm manifest hash; `snapdiff` cho reviewer; `CHANGELOG.md` thay cho lịch sử commit |

---

## 12. P0: đã làm và còn lại

**Đã làm (08/11/2026):**
1. Tải Node và Postgres vào `D:\DevTools\_downloads` (bro cho phép từ đầu: "cứ tải về và setup những gì cần thiết"), kiểm SHA-256 của Node, giải nén vào `D:\DevTools`.
2. Kiểm VC++ Redistributable: máy đã có bản 14.44.
3. `initdb` vào `D:\DevTools\pgdata`; tạo user `pms_app` và 3 database `pms_proto`, `pms_review`, `pms_test`.
4. Sửa docx / xlsx lên v9.2 theo quyết định L1 đánh giá trễ, reviewer soát trước và sau khi sửa.

**Còn lại để qua G0:**
5. Tạo thư mục dự án, `CLAUDE.md`, `docs/PROGRESS.md`, `docs/CHANGELOG.md`, `docs/decisions/` cho các quyết định đã chốt tới v9.2.
6. Viết `scripts/env`, `db-start` / `db-stop`, `doctor`, `snapshot` và `tools/snapdiff.py`.
7. Chạy `scripts/doctor`, ghi phiên bản và dung lượng thực tế vào `PROGRESS.md`, chụp snapshot `G0`.

---

## 13. Câu trả lời của bro cho các câu hỏi (08/11/2026)

1. **Vị trí:** "hiện tại chưa cần quan tâm và tạo repo git". Giữ thư mục `pms-prototype` như đề xuất, Node và Postgres ở `D:\DevTools`.
2. **Backend:** FastAPI.
3. **Git:** không tạo repo, không commit trong giai đoạn prototype, vì sẽ có nhiều vòng CR. Khi ổn thì bro đưa lên repo cho Huy, kèm 3 bộ file md đã thống nhất. Thay git bằng `CHANGELOG.md` và snapshot (mục 3.6).
4. **Demo clock và đăng nhập demo:** đồng ý.
5. **Nhịp duyệt:** bro xem demo sau **từng increment**, không gộp, để giảm rủi ro lệch.
6. **Hạn:** nộp và demo đồ án ngày **16/11/2026** (lịch ở mục 6.1).
7. **Vùng "Demo tools":** đồng ý.
8. **Các diễn giải nghiệp vụ v9.1:** đồng ý, trừ điểm (d) L1 chấm trễ. Bro thấy "tự động, không cần ai gia hạn; tính theo ngày lịch" lệch với điểm (e) và với rule "gia hạn tối đa L1 chấm Year-End là tới 15/12". Bro chọn cách sau (sửa ở v9.2):
   - Appraisal Policy ghi thẳng **hạn chấm tối đa của L1** ở Year-End: POL-2026 là 15/12/2026. Bỏ cách đếm số ngày lịch.
   - Từ 01/12 tới hết 15/12, L1 vẫn chấm và Submit được, không ai phải bấm gia hạn. Hệ thống chỉ báo hạn và nhắc theo menu 8.4. Không thêm chức năng.
   - Quá 15/12 mà L1 chưa Submit thì khóa, goal sheet sang YE Manager-Missing, như điểm (e).

### Câu hỏi Q-01 - Q-23: **đã chốt hết ngày 10/11/2026** (decision 0007, docx / xlsx v9.3, docx mục 8 dòng 31 - 51)

- Bro giao: các câu còn lại làm theo cột "Đề xuất" bên dưới.
- Ba câu bro chốt khác đề xuất:
  - **Q-11:** department, designation, hồ sơ nhân viên đều từ HRMS, chỉ xem; Corporate HR chỉ bật / tắt cờ PMS eligible.
  - **Q-12:** tự khóa tài khoản như đề xuất; thêm: org chart không hiện người đã nghỉ, vị trí L1 trống hiện "Vị trí trống · Backup đang làm thay".
  - **Q-16:** mọi người xem tổng quan toàn tập đoàn; org chart theo người và 7.2 chỉ campus mình (Corporate HR mọi campus).
- Bảng dưới giữ lại để truy vết; cột "Đề xuất" là câu trả lời đã chốt (trừ 3 câu trên).

Q-01 - Q-03 từ ngày 08/11; Q-04 - Q-13 do reviewer G1, Q-14 - Q-22 do reviewer G2, Q-23 do reviewer G3 phát hiện ngày 09/11 (nguồn mâu thuẫn, hoặc nguồn chưa nói). **Q-11, Q-12, Q-16 cần trước INC-1.**

| # | Câu hỏi | Đề xuất | Cần trước |
|---|---|---|---|
| Q-01 | Các mốc "từ ngày" trong bảng mốc có chặn thao tác không, hay chỉ là mốc kế hoạch: L1 đánh giá Mid-Year từ 21/06, L1 đánh giá Year-End từ 01/11, công bố từ 21/12 (TS-32 cho publish ngày 16/12)? | Chỉ là mốc kế hoạch. Hệ thống chỉ chặn / chuyển giai đoạn ở các ngày có trong BR hoặc Data_Dictionary: 01/06, 31/07, 01/10, hạn tự đánh giá, 15/12, ngày khóa 02/05, 01/12. | INC-6 |
| Q-02 | Chọn khác mức hệ thống gợi ý thì nhận xét có bắt buộc không? Áp cho cả L1 và nhân viên (KPI Automation, docx mục 8 dòng 18). | Bắt buộc nhận xét khi chọn khác mức gợi ý. | INC-7 |
| Q-03 | ~~"Lệch quá ±5%" tính thế nào~~: **đã rõ từ nguồn**. Sheet Normalization ghi dung sai 0.05 cùng đơn vị với tỷ lệ chuẩn, nên tính theo điểm phần trăm. | Đóng | - |
| Q-04 | Sau publish, Employee thấy những gì? Role_Permission dòng 35 và Bảng 3 (dòng 4) cho Employee thấy "điểm Year-End trước chuẩn hóa" sau publish. Bảng 3 (dòng 8), docx 4.10, menu 6, D9 và BR-28 chỉ nói final rating, điểm self, điểm L1, nhận xét. | Employee thấy: final rating, điểm self và điểm L1 tổng, mức self / L1 từng KPI, nhận xét của L1. Không thấy điểm số lẻ trước chuẩn hóa và mức % chuẩn hóa. Sửa Role_Permission dòng 35, Bảng 3 dòng 4, docx 5.1.1 ở v9.3. | INC-8 |
| Q-05 | Normalization Record sang Confirmed bằng sự kiện nào? Nguồn ghi "Satisfied? = Yes", mà theo nguyên tắc của bro, Yes / No ở BPMN là sự hài lòng, không phải nút. | Hệ thống tự đặt Confirmed khi Corporate HR publish pool; không có nút riêng. | INC-8 |
| Q-06 | Ai đóng chu kỳ (Published → Closed), ở màn hình nào? Status_Catalog ghi Corporate HR đóng, nhưng Role_Permission dòng 13 và menu 8.2 chỉ cho Corporate HR xem. | Corporate HR bấm "Đóng chu kỳ" ở menu 8.2 sau khi pool đã publish. Bổ sung X cho Corporate HR vào Role_Permission dòng 13 và menu 8.2 ở v9.3. | INC-8 |
| Q-07 | Goal sheet Exception (chưa có hoặc trùng template) có được giao sau 31/07 không? Nếu được thì nó kẹt ở Assigned, vì Mid-Year đã đóng. | Chỉ giao được tới hết ngày đóng Mid-Year (31/07). Sau đó giữ Exception, người đó không được đánh giá trong chu kỳ. | INC-5 |
| Q-08 | Pool đã áp mức chuẩn hóa, sau đó L1 đánh giá trễ thêm người (BR-44) thì người mới có tự nhận mức của pool không? | Không tự áp. Người mới ở Pre-Normalized; Corporate HR áp lại mức (có lý do) rồi mới publish được. | INC-8 |
| Q-09 | "Notify Corp HR to start Normalization" chạy khi nào? Docx 4.10 ghi chạy ngay khi L1 nộp điểm; Status_Catalog và mốc norm_start gắn với 01/12. | Một lần ngày 01/12 (chu kỳ sang Normalization). L1 Submit trễ sau đó thì báo Corporate HR có người mới vào pool. Sửa câu ở docx 4.10 ở v9.3. | INC-2 |
| Q-10 | (a) Mức đã tắt Enable Rating thì nhân viên cũng không chọn được khi tự đánh giá? (b) Mức gợi ý rơi đúng giữa hai bước 5% (ví dụ -7.5%) thì làm tròn thế nào? | (a) Có. (b) Làm tròn ra xa 0 (-7.5% thành -10%), cùng kiểu half-up của BR-21. | INC-7 / INC-8 |
| Q-11 | Role_Permission dòng 6 cho Corporate HR C R U "hồ sơ nhân viên, department, designation", trong khi menu 7.2 ghi hồ sơ "import từ HRMS" và decision 0004 nói dữ liệu đến từ HRMS / onboarding. | C R U áp cho department và designation (menu 7.1, tab Designation). Hồ sơ nhân viên đến từ HRMS, PMS chỉ xem; prototype giả lập HRMS ở vùng Demo tools đã duyệt (không đặt nút import trong menu). | INC-1 |
| Q-12 | Nhân viên nghỉ việc (HRMS chuyển Inactive) thì tài khoản tự khóa, hay chờ Corporate HR khóa ở 8.3? Status_Catalog ghi "bị khóa khi nhân viên nghỉ". | Tự khóa; Corporate HR vẫn khóa tay được ở 8.3. Nhờ vậy L1 đã nghỉ không thao tác song song với backup (BR-45). | INC-1 |
| Q-13 | Mapping chức danh ↔ template lưu ở đâu, và "trùng template" xảy ra thế nào? Data_Dictionary có Designation.template_code (một template), sheet Template_Library có cột "Designation áp dụng", TS-08 ghi theo campus (C03, C05). | Lưu ở template bản gốc, áp toàn tập đoàn, do Corporate HR sửa ở menu 2.2. Trùng template xảy ra khi hai template Published cùng liệt kê một chức danh. Dữ liệu TS-08 dựng bằng scenario. | INC-3 |

**Câu hỏi do reviewer G2 phát hiện (09/11):**

| # | Câu hỏi | Đề xuất | Cần trước |
|---|---|---|---|
| Q-14 | Campus HR cũng được đánh giá ở chính campus mình. Với goal sheet của chính họ, họ có dùng quyền Campus HR không (xem L1 rating trước publish, đọc trao đổi nội bộ về mình, tự gia hạn cho mình)? | Không. Với goal sheet của chính mình, họ chỉ có quyền Employee; việc HR cho họ do Corporate HR làm. | INC-5 |
| Q-15 | Gia hạn tự đánh giá Year-End: được gia hạn sau khi hạn hiện tại đã qua không, được gia hạn nhiều lần không, "ngày làm việc" tính thế nào? | Chỉ gia hạn trước khi hạn qua; nhiều lần được nếu tổng ≤ số ngày tối đa của policy; ngày làm việc = thứ Hai - thứ Sáu, chưa tính ngày lễ. | INC-7 |
| Q-16 | Campus HR có xem org chart của campus khác không? Role_Permission dòng 5 ghi Campus HR "R (tất cả)"; bảng menu theo role ghi menu 7 của Campus HR là "Campus mình (xem)". | Có, ở 7.1 (org chart xem được toàn tập đoàn); "campus mình" chỉ áp cho 7.2 Employee Directory. | INC-1 |
| Q-17 | Goal sheet đã Published có đổi L1 khi HRMS đổi Reports To không? L1 mới có xem D9 (lịch sử) của direct report mới không? | Không đổi sau Published (giữ L1 lúc publish). L1 hiện tại vẫn xem D9 lịch sử của direct report hiện tại. | INC-8 |
| Q-18 | Tài khoản chưa có role nào (ví dụ trước khi giao mục tiêu) thấy gì? | Thấy 1.1 (trống, ghi "chưa có việc") và 7.1. | INC-5 |
| Q-19 | Notification Setting (menu 8.4) chưa có danh mục mẫu trong xlsx. | Danh mục mẫu đã soạn ở `docs/design/05_Notification_Catalog_Draft.md` (18 loại, chỉ lấy từ BR, DR, system task, Data_Dictionary); bro duyệt hoặc sửa trước INC-2. | INC-2 |
| Q-20 | Không có dữ liệu 2025 để so nhiều chu kỳ ở D7, D9. | Chỉ hiện 2026, ghi chú "chưa có dữ liệu chu kỳ trước"; không bịa dữ liệu 2025. | INC-9 |
| Q-21 | Nhận xét của nhân viên khi tự đánh giá khác mức gợi ý (DR-18) lưu ở đâu, ai thấy? | Lưu ở Feedback với phase YE-SELF; L1, Campus HR, Corporate HR thấy khi nhân viên Submit. | INC-7 |
| Q-22 | KPI "càng thấp càng tốt" tính progress = target ÷ achievement (BR-17.1); achievement = 0 (ví dụ OPS-02 không có lỗi nào, FIN-01 chi phí 0) thì phép chia không xác định. | Gợi ý mức cao nhất đang bật của rubric; L1 vẫn chọn mức khác được (BR-18.3). | INC-7 |
| Q-23 | Người có nhiều role (L1 + Employee, Campus HR + Employee) mở một màn hình dùng chung (menu 3, D1 - D10) thì thấy danh sách gộp hay tách theo role? Menu_Structure ghi menu 3 là "một màn hình". | Menu 3 là một danh sách gộp, có cột và bộ lọc "Quan hệ" (Của tôi / Direct report / Campus mình); nút hiện theo quan hệ với từng dòng. D1 - D10 lấy phạm vi rộng nhất của người đó. Overview vẫn 2 tab như docx. | INC-5 |

**Lỗi số liệu trong xlsx (không phải câu hỏi): đã sửa ở v9.3** (Calibration_Pool hiện 3 chữ số: 7.758 → 6.594).
- Sheet Calibration_Pool ghi điểm Year-End của EMP-022 là 7.76, nên ra 6.596 sau chuẩn hóa. Sample_Calculation và BR-22 ra 7.758 → 6.594.
- Golden test dùng 7.758 / 6.594 theo BR-22 (thứ bậc cao hơn). Sửa ô đó ở v9.3, cùng lúc với các câu Q-04, Q-06, Q-09 nếu bro chốt theo đề xuất.

---

## 14. Phụ lục: mẫu các tài liệu thiết kế

**A. Module brief** (`docs/modules/INC-xx_<tên>.md`, 1 - 2 trang)

```
# INC-05 Employee Goal Setting
Nguồn: docx 4.5, 4.6, 5.1 (menu 3), 5.2 E; xlsx BR-13, BR-14, BR-15, BR-39; TS-08, TS-27; Status_Catalog (Goal Sheet: Exception → Assigned → Goal Submitted)
Phụ thuộc: INC-1 (Employee, Reports To), INC-2 (Cycle, Policy: goal_lock_days, goal_resubmit_days), INC-4 (bản đang dùng của campus)
Màn hình: danh sách goal sheet (bộ lọc status / kết quả giao), chi tiết goal sheet, xem rubric từng KPI
API: liệt kê theo scope, apply, tự giao, giao lại, submit, áp lại
Quyền (Role_Permission): Corporate HR R mọi campus; Campus HR X campus mình; L1 R direct report; Employee X bản thân
Acceptance criteria: AC-1 … AC-n, mỗi dòng gắn BR / TS, kiểm được bằng test
Không làm: gia hạn tự đánh giá (để INC-7), comment (INC-6)
Câu hỏi mở: (ghi vào PROGRESS.md và hỏi BA lead, không tự quyết)
```

**B. Change request** (`docs/change_requests/CR-xxx.md`)

```
CR-007 | Ngày | Người yêu cầu: BA lead | Lời gốc: "…"
Loại: Lỗi / CR nghiệp vụ / CR giao diện
Tác động (từ RTM + reviewer): BR …; status …; field …; quyền …; TS …; màn hình …; API …; docx mục …; xlsx sheet …
Phương án đề xuất và phương án BA lead chọn
Việc cần làm: tài liệu → spec → test → code → reviewer → demo lại
Kết quả: snapshot before / after, dòng CHANGELOG, ngày đóng
```

**C. Decision record** (`docs/decisions/NNNN-<tên>.md`)

```
0005 - Mid-Year dùng tính năng comment, không có nút Yes / No | Ngày 08/11/2026 | Trạng thái: Đã chốt
Lời gốc của BA lead: "…"
Quyết định, hệ quả (BR, status, màn hình), tài liệu đã cập nhật (docx, xlsx: phiên bản)
Thay thế quyết định: (nếu có)
```

**D. PROGRESS.md**

```
Phase / increment hiện tại | Gate gần nhất đã qua | Phiên bản docx / xlsx đang bám
Task đang làm, task xong (dòng CHANGELOG) | Snapshot gần nhất | Mâu thuẫn chờ chốt | Quyết định mới (link decision)
Lệnh chạy và phiên bản môi trường (Node, Python, Postgres)
```

---

## 15. Nguồn tham khảo đã đọc

- Spec-driven development và chống drift: [The Spec Growth Engine (arXiv 2606.27045)](https://arxiv.org/pdf/2606.27045); [Karakun: Guided AI coding, spec-driven development](https://dev.karakun.com/2026/07/01/guided-ai-coding-spec-driven-development.html); [DEV: Specification-driven development](https://dev.to/pockit_tools/specification-driven-development-how-to-stop-vibe-coding-and-actually-ship-production-ready-5788); [DVT: How spec-driven development keeps you in control of AI code](https://dvt.co.za/news-insights/insights/111-artificial-intelligence/831-how-spec-driven-development-keeps-you-in-control-of-ai-code).
- GitHub Spec Kit (constitution → specify → plan → tasks → implement): [Augment Code guide](https://www.augmentcode.com/guides/github-spec-kit-practical-guide-sdd-workflow); [Bitovi analysis](https://wiki.at.bitovi.com/wiki/spaces/AIEnabledDevelopment/pages/1799847940/Spec+Kit+-+Analysis); [codemyspec guide](https://codemyspec.com/blog/github-spec-kit-guide).
- Quality gate, phase gate, RTM: [Gate criteria by phase (aiwg)](https://unpkg.com/aiwg@2026.5.10/agentic/code/frameworks/sdlc-complete/flows/gate-criteria-by-phase.md); [Waterfall phase gate checklist (BGSTM)](https://bg-playground.github.io/BGSTM/methodologies/waterfall-phase-gate-checklist); [Requirements metrics & quality gates](https://www.skills.lc/peterbamuhigire/srs-skills/peterbamuhigire-srs-skills-02-requirements-engineering-fundamentals-after-10-requirements-metrics-skill-md).
- Claude Code cho dự án lớn (CLAUDE.md ngắn, plan file, subagent, checkpoint): [OpenHands: Claude Code best practices](https://www.openhands.dev/blog/claude-code-best-practices-agentic-coding); [PubNub: subagents from prompts to pipelines](https://www.pubnub.com/blog/best-practices-claude-code-subagents-part-two-from-prompts-to-pipelines/).
- ADR / decision log: [Martin Fowler: Architecture Decision Record](https://www.martinfowler.com/bliki/ArchitectureDecisionRecord.html); [adr.github.io](https://adr.github.io).
- Stack: [Full Stack FastAPI Template: kiến trúc frontend / backend](https://docs-1222830210-full-stack-fastapi-template.pages.dev/v1/architecture/architecture-overview/component-architecture-of-frontend-and-backend); [shadcn/ui: cài với Vite](https://ui.shadcn.com/docs/installation/vite); [shadcnstudio: shadcn + Tailwind 4 + Vite](https://shadcnstudio.com/blog/how-to-set-up-shadcn-with-tailwind-4-using-vite/).
- Postgres không cần installer trên Windows: [Portable PostgreSQL on Windows (PG18)](https://notepad.onghu.com/2025/portable-postgresql-on-windows-without-installation-pg18/); [Marc Nuri: Windows PostgreSQL without installation](https://blog.marcnuri.com/windows-postgresql-without-installation-portable).
- Lịch phát hành Node.js: [InfoQ: Node.js release changes (06/2026)](https://infoq.com/news/2026/06/nodejs-release-changes). Phiên bản cụ thể sẽ kiểm lại trên nodejs.org lúc cài.

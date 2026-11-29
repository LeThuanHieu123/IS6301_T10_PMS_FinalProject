# G4.1 (làm lại): soát phần sửa INC-1 ngày 18/11/2026 (CR-002, CR-003, CR-005, E2E, BUG reset-demo)

- Người soát: reviewer PMS (session riêng, Opus), 18/11/2026. Chỉ đọc code; mọi lệnh chạy trên `pms_review` (`PMS_DB=review`), không đụng `pms_proto`.
- Phạm vi: snapshot `before-CR-002-005` → `after-CR-002-005` (27 file; bản hiện tại = `after-CR-002-005`, không đổi thêm) và `frontend/src/lib/menu.ts`.

## 1. Kết luận

**PASS sau khi sửa.** Giao diện 7.1 làm đủ các dòng của bảng CR-002, không đổi rule, không đổi backend, máy kiểm đều xanh. Còn 1 lỗi Major: con số "N direct report" trên thẻ người sai ở org chart theo department (đường chính "Show details"), nên màn hình hiện sai số liệu.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| 1 | **Major** | `frontend/src/components/org/PersonCard.tsx:19`, 37 - 40 | `const reports = node.children.length` | Số direct report trên thẻ chỉ là số thẻ đang vẽ bên dưới, không phải số người báo cáo thật. Ở chart theo department (bấm "Show details" hoặc tìm người), cấp dưới nằm ở department khác bị đếm thiếu. Chạy trên `pms_review` (tài khoản EMP-003): **11 thẻ sai**. Ví dụ: C01 › School Leadership & Administration, Hiệu trưởng Đinh Thị Kim (EMP-017) ghi "2 direct report", thật là 7; C04, Tạ Bảo Ngọc (EMP-055) không có số nào, thật là 6; C02, Phạm Văn Toàn (EMP-036, backup trong TS-33) không có số nào, thật là 6. Trần Quốc Bảo (EMP-002, L1 của 5 Principal) sai ở cả chart HQ. | Backend thêm trường chỉ đọc `direct_report_count` (chỉ đếm người Active, BR-30.1) cho mỗi người trong `/org-chart`; thẻ hiện số này; nút thu / mở nhánh vẫn theo các thẻ đang vẽ. Thêm test backend (EMP-017 = 7, EMP-055 = 6, EMP-002 = 5) và một dòng E2E (thẻ EMP-017 ở C01 › School Leadership & Administration ghi "7 direct report"). Brief INC-01 dòng 24: đổi "không đổi API" thành "thêm 1 trường chỉ đọc". |
| 2 | Minor | `e2e/test_inc1_org.py:60 - 61`, 53 - 56, 69 - 70 | `expect(page.get_by_role('dialog')).to_contain_text('Backup resource')` | Kiểm tra này **luôn đúng**: "Backup resource" là tên dòng, panel nào cũng có, kể cả panel ô trống mở ngay trước đó. TS-33.1 đòi "panel hiện backup của từng người" nhưng E2E không kiểm giá trị. Test cũng không kiểm EMP-038/039/040 nằm dưới ô trống, rồi dưới Coordinator mới (AC-7). | Sau khi chạy "EMP-037 nghỉ việc", panel EMP-038 phải có "Phan Trọng Nghĩa (EMP-039)" (backup) và "Vị trí trống · Backup đang làm thay: Phạm Văn Toàn (EMP-036)" (Reports To, vế panel của DR-38); ô trống ghi "3 direct report"; sau khi đổi L1, thẻ EMP-073 ghi "3 direct report". |
| 3 | Minor | `e2e/conftest.py:26`, 54 - 59 | `os.environ.setdefault('PMS_DB', 'test')`; `backend/tests/conftest.py:5 - 6` thì chặn | Không đặt `PMS_DB` thì an toàn (dùng `pms_test`). Nhưng nếu ai đặt `PMS_DB=demo` rồi chạy E2E hoặc `check_all`, `reset_demo()` sẽ xóa schema và nạp lại `pms_proto`: ngày hệ thống về 01/01/2026, mọi thao tác đã làm trên DB demo mất. Bộ test backend đã có rào chặn này, E2E thì chưa. Ngoài ra, nếu cổng 8011 / 5181 đang có server khác, uvicorn / Vite mới không lên được nhưng `_up()` vẫn thấy cổng trả lời, nên test chạy vào server lạ. (Chỉ đọc code, không chạy thử trên demo.) | Chép 2 dòng rào chặn của `backend/tests/conftest.py` (chỉ nhận `test` / `review`). Sau `_up()` thêm `assert be.poll() is None and fe.poll() is None`. |
| 4 | Minor | `OrgToolbar.tsx:98 - 99`; `AppShell.tsx:77`; `index.css:73` | Đo lại (WCAG): breadcrumb Terracotta trên nền Porcelain **4.38 : 1**; nhãn nhóm menu (chữ trắng 75%) trên Terracotta **3.78 : 1**; chữ lỗi `--destructive` trên Porcelain **3.91 : 1** (trên nền trắng cũ là 4.77) | Các số ghi ở CR-005 đều đúng (12.9; 5.3; 5.6; 7.0; 4.8; 6.2; 4.4). Nhưng có 3 chỗ chữ nhỏ CR-005 chưa đo, nay dưới mức 4.5 : 1 mà chính CR-005 đặt ra. Ví dụ: "Campus Hà Nội" trên đường dẫn 7.1 (chữ 14px); "7. Organization" ở thanh menu (12px); câu lỗi "Đơn vị này ngoài phạm vi dữ liệu của bạn". | Breadcrumb dùng `text-secondary-foreground` #6E3F28 (7.16 : 1). Nhãn nhóm menu dùng chữ trắng đặc (5.34 : 1). `--destructive` đổi sang đỏ đậm hơn, ví dụ #B91C1C (5.31 : 1): vẫn là màu đỏ báo lỗi, nghĩa không đổi. |
| 5 | Minor | `components/org/OrgUnitView.tsx:16` | 5 campus thu sẵn; Filter không mở chúng | Ở chế độ "Theo tổ chức", chọn Filter Department = "Admissions" thì màn hình gần như không đổi: HQ không có Admissions, 5 campus có Admissions thì đang thu. Người xem sẽ tưởng bộ lọc không chạy. | Khi có lọc department thì mở các campus có department đó (hoặc bỏ thu khi đổi lọc). |
| 6 | Minor | `e2e/test_inc1_org.py` | 3 bài đều dùng Corporate HR (EMP-007, EMP-003), là người thấy mọi campus | CR-002 nói nút "Show details" / "Org chart cả đơn vị" chỉ hiện khi backend cho phép, và ô tìm chỉ tìm trong phạm vi PM-02. API đã có test, nhưng giao diện chưa có bài nào kiểm điều này. | Thêm 1 bài với Campus HR EMP-027 (C01): thẻ C04 không có "Org chart cả đơn vị"; tìm "EMP-055" ra câu "Không tìm thấy trong phạm vi của bạn". |
| 7 | Nit | `OrgToolbar.tsx:62 - 63` | `.toLowerCase().includes(f)` | Phải gõ đúng dấu mới tìm ra: gõ "ngoc" không ra Tạ Bảo Ngọc. | So khớp sau khi bỏ dấu (`normalize('NFD')`, bỏ dấu, đổi đ → d). |
| 8 | Nit | `OrgToolbar.tsx:88 - 104`; `lib/orgLayout.ts:22 - 27`; `PersonCard.tsx:24 - 26, 34` | | Một file một việc / dùng lại: `Breadcrumb` (mảnh dùng chung, trang D1 - D10 ở INC-9 cũng cần) nằm trong file toolbar. `initials()` nằm trong file lưu kiểu xếp. Vòng chữ cái đầu tự vẽ trong khi đã có `components/ui/avatar.tsx`. Ô trống dùng màu amber ghi thẳng trong component, trong khi CR-005 nói màu trạng thái chỉ ở `src/lib/status.ts`. | Tách `components/Breadcrumb.tsx`; chuyển `initials` sang `lib/format.ts`; dùng `AvatarFallback`; ô trống lấy `TONE_CLASS.warning`. |
| 9 | Nit | `scripts/check_all.py:55` | `CODE_DIRS` không có `e2e` | Luật "không file nào quá 300 dòng" không kiểm thư mục `e2e/` (hiện mỗi file dưới 120 dòng). | Thêm `'e2e'` vào `CODE_DIRS`. |
| 10 | Nit | `docs/change_requests/CR-002.md:22`; brief INC-01 dòng 58 - 61, 74 | "panel … như hiện nay (Reports To, backup resource, direct report)"; "72 nhân viên, 56 tài khoản" | Panel (không đổi từ G4.1) và brief đều không có direct report trong panel, nên chữ ở CR sai. AC-1, AC-2, AC-8 còn số của v9.3; seed hiện là 78 hồ sơ, 62 tài khoản (trang đăng nhập đã sửa lý do này). | Bỏ "direct report" khỏi dòng CR-002 (hoặc thêm vào panel số của finding 1). Ghi số v11 vào AC-1, AC-2, AC-8. |

## 3. Câu hỏi cho BA lead

- **Q1 (CR-005, màu trạng thái "xám").** Badge trạng thái trung tính (Inactive, Closed, Draft) lấy màu nền phụ của theme. Theme đổi sang Porcelain nên badge này giờ là **be xám ấm**, không còn xám lạnh như bảng CR-005 ghi ("xám: khóa / không dùng"). Ví dụ: ở 7.2, Corporate HR lọc Inactive thì badge "Inactive" màu be. Bro có giữ màu này không? **Đề xuất:** cố định màu xám trung tính trong `src/lib/status.ts` (dòng 14), để màu trạng thái không đổi theo theme. Bro chốt khi xem ảnh màu.

## 4. Đã kiểm tra mà không thấy lỗi

- **Máy kiểm:** `PMS_DB=review python scripts/check_all.py --gate INC-1` → **CHECK_ALL: OK** (file size, doctor, drift, briefs, 92 test backend, lint gồm `e2e/`, E2E 3 / 3, typecheck, api client, erd, RTM INC-1 23 / 23, changelog). `python tools/check_drift.py` → DRIFT OK (332 ref). Có vài WARN "stamp without ref" (PM-16, 18, 23, 28, 29), đều là dấu stamp cũ còn sót sau v10; không thuộc phạm vi lần soát này.
- **E2E tự chạy:** `PMS_DB=review backend/.venv/Scripts/python.exe -m pytest -c e2e/pytest.ini e2e` → 3 passed (13 s); cổng 8011 / 5181 trống trước khi chạy. Backend con nhận `PMS_DB` qua `env`; reset trước mỗi bài; bài fail nếu trang có lỗi JavaScript.
- **CR-002, từng dòng của bảng:**
  - đủ hai chế độ xem;
  - hai nút xếp ngang / xếp dọc nằm cạnh Filter, nhớ lựa chọn trong trình duyệt (`localStorage`, có `try`);
  - cây Tập đoàn (ORG-00) → HQ → campus → department, mỗi ô ghi tên, số department, số người, có nút (+) / (−), đường nối vuông góc;
  - thẻ người có chữ cái đầu, họ tên, mã, chức danh; thẻ đang chọn có viền Cobalt;
  - đường dẫn bấm được từng cấp; Filter department / category (category chỉ ở chế độ theo quan hệ báo cáo); ô tìm theo tên / mã;
  - cụm zoom ở góc dưới phải; kéo để di chuyển, kéo xong không bị tính là bấm thẻ.
- **Không đổi rule:**
  - BR-30.1: nội dung ô "Vị trí trống · Backup đang làm thay: …" do backend gửi; số người chỉ đếm người Active.
  - BR-45.1: `PersonPanel` không đổi, chỉ xem.
  - DR-01: "Show details" mở chart của department (E2E kiểm).
  - DR-38: 7.2 không đổi.
  - PM-01: tổng quan dành cho mọi người; tài khoản chưa có role chỉ thấy tổng quan.
  - PM-02: mọi nút mở chart đều theo `allowed_actions` (thẻ đơn vị, thẻ department, đường dẫn, chart mở đầu tiên, ô chọn department); ô tìm dùng `/employees` của 7.2 (phạm vi PM-02, mặc định chỉ người Active).
  - Không file backend, API hay `schema.d.ts` nào đổi. Không thấy logic nghiệp vụ ở frontend (ngoài finding 1).
- **Phân loại CR:** xác nhận CR-002 và CR-005 là CR giao diện, CR-003 là CR nghiệp vụ nhỏ (phần tài liệu đã làm ở v9.5).
- **7.2:** `Pick` tách ra giữ nguyên hành vi (chỉ thêm `disabled`, 7.2 không dùng).
- **Quy tắc code:** mọi file ≤ 119 dòng, đúng chỗ (`pages` / `components/org` / `lib`); `OrgTree.tsx` cũ đã bỏ, không còn chỗ nào gọi.
- **CR-003:** `menu.ts` không còn MN-1.2. Thanh menu vẫn lấy từ `/api/auth/me`. `test_p3_auth_menu.py` so khớp chính xác menu theo role với spec; E2E kiểm thanh menu thật (thẻ `nav` đầu tiên là thanh menu trái). Ghi chú: dòng sửa `menu.ts` vào trước snapshot `before-CR-002-005`, nên `snapdiff` của CR này không hiện dòng đó.
- **CR-005:**
  - 3 màu nằm ở một chỗ (`index.css` `:root`). Các sắc độ khác đều suy ra từ 3 màu, không có màu chủ đạo thứ tư.
  - `AppShell.tsx` và `Login.tsx` chỉ dùng biến màu; số tài khoản ở trang đăng nhập lấy từ API (62).
  - `src/lib/status.ts` không đổi.
  - Đã tính lại cả 7 tỉ lệ tương phản ghi trong CR-005: đều khớp.
- **E2E so với TS (owner INC-1):**
  - TS-16.1: Corporate HR phụ trách C02 (EMP-007) mở chart C04, thấy EMP-055. Người không có tài khoản đăng nhập bằng email công việc (username là email) thì bị từ chối.
  - TS-33.1: các bước chính có đủ. EMP-037 cùng department với EMP-038 (DEP-ACA), nên kiểm "không còn thẻ EMP-037" là có nghĩa. EMP-073 chỉ xuất hiện sau khi HRMS đổi L1.
  - Tài khoản đúng như TS. Điểm yếu xem finding 2 và 6.
- **BUG reset-demo:** `app.data.seed.reset.reset_demo` có tồn tại, không còn chỗ nào gọi `app.seed`. Đã chạy `scripts/reset-demo.ps1` với `PMS_DB=review`: nạp 7 org unit, 9 department, 24 designation, 78 hồ sơ, 62 tài khoản, ngày 01/01/2026.
- `pms_review` đã được reset về dữ liệu gốc sau khi soát.

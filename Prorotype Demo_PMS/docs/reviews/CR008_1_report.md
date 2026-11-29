# CR-008 (lượt 1 - 6): soát chuẩn UI/UX toàn hệ thống

- Người soát: reviewer PMS (session riêng, Opus), 18/11/2026. Chỉ đọc code. Mọi lệnh và server của tui chạy trên `pms_review` (8011 / 5181), không đụng `pms_proto` và server demo của bro.
- Phạm vi: snapshot `before-CR-008` → bản hiện tại (= `after-CR-008-r6`), 107 file (69 thêm, 38 sửa). Bỏ qua ảnh `docs/demo/`, `package-lock.json`, văn bản skill GSAP của bên thứ ba.
- Cách đo:
  - Script Playwright (Edge) đọc chữ, cây trợ năng, `getComputedStyle` và khung phần tử; không chụp ảnh.
  - 4 tài khoản: EMP-003 (Corporate HR), EMP-027 (Campus HR C01), EMP-020 (L1 C01), EMP-022 (Employee C01).
  - 3 khổ: 1440 x 900, 1280 x 800, 375 x 812.

## 1. Kết luận

**PASS có điều kiện.**
- Không đổi hành vi:
  - backend, spec, E2E không đổi;
  - menu, nút, bộ lọc trạng thái và tham số API giữ như trước;
  - mọi chữ đạt 4.5 : 1.
- Điều kiện: sửa 1 Major. Tài liệu INC-1 còn tả bộ lọc "có tài khoản" và email ở 7.2, trái decision 0009 P3.
- Nên sửa finding 4 và 5 trước khi INC-2 bắt đầu, vì chuẩn sai sẽ bị chép vào 8 increment.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| 1 | **Major** | Brief INC-01 dòng 16, 24, 25, 35; `03_Screens_API.md` dòng 28; `docs/demo/INC-1/demo_script.md` dòng 16 và ảnh `02_directory_campus_hr_ca_nguoi_da_nghi.jpg`; CR-008 dòng 76 - 91 và 211; CR-005 mục "Gộp vào CR-008" | Brief dòng 35: "Danh sách có bộ lọc: … trạng thái, có tài khoản". Brief dòng 16 và 03 dòng 28: "email, functional manager, … tài khoản chỉ có ở 7.2" | Code đã bỏ đúng theo P3, nhưng tài liệu INC-1 vẫn tả. Ai đọc brief (thầy, session INC-9, reviewer) sẽ đi tìm ô lọc "Có tài khoản" và email ở 7.2, không thấy thì tưởng thiếu chức năng. Chỗ cũ khác: brief dòng 24 còn ghi "màu theo CR-005", dòng 25 còn ghi nút "Filter". CR-008 dòng 211 nói bộ lọc "không có gốc ở spec, CR hay decision": câu này đúng, nhưng không nói brief dòng 35 có ghi. Mục "Tác động" vẫn là bản lượt 1 ("Không đổi: chữ trên giao diện") và không kể brief, 03, kịch bản demo. Ảnh INC-1 hứa "chụp lại khi bro duyệt" vẫn chưa chụp. CR-005 vẫn ghi "thanh menu đổi sang Terracotta đậm". | Brief dòng 35 → "Ô tìm (tên / mã, không cần dấu) và nút Bộ lọc: đơn vị, department, designation, category, trạng thái (chỉ Corporate HR / Campus HR, DR-37). Không có cột, bộ lọc tài khoản: tài khoản xem ở 8.3 (decision 0009 P3)". Brief dòng 16 và 03 dòng 28 → "Functional manager chỉ có ở 7.2; email và trạng thái tài khoản không hiện ở 7.1, 7.2 (tài khoản ở 8.3)". Brief dòng 24 → "giao diện theo CR-008 (`06_UI_Standard.md`)"; dòng 25 đổi "Filter" thành "Bộ lọc". Kịch bản demo dòng 16 bỏ "email … (chỉ ở 7.2)"; chụp lại ảnh 02. CR-008 dòng 211 thêm "(brief INC-01 dòng 35 có ghi, do session INC-1 tự thêm)"; viết lại mục "Tác động" theo lượt 5 - 6. CR-005 thêm "(đã thay bằng CR-008, decision 0009 P1)". |
| 2 | Minor | `ui/button.tsx`, `ui/input.tsx`, `ui/select.tsx` (`ring-ring/50`); `Pick.tsx:9` (`ring-ring/30`); `ds/FilterBar.tsx:72, 78`; `org/OrgToolbar.tsx:56`; `NavMenu.tsx:17` | Đo màu đã trộn với nền: vòng focus của ô tìm, nút "Bộ lọc", "Demo tools" đạt 2.4 - 2.5 : 1; ô chọn trong bảng Bộ lọc 1.7 : 1; chip "Trạng thái: Inactive" và "Xóa bộ lọc" (dùng viền mặc định) 2.4 : 1. Nhóm "7. Organization" đang tô Rose: Tab vào thì vòng Rose nằm sát nền Rose (1 : 1), nhìn không đổi | Vòng focus dưới 3 : 1. Người dùng bàn phím khó biết mình đang đứng ở đâu. Nặng nhất là nút chính nền Rose (ví dụ "Tạo tài khoản", cùng lớp CSS): chỉ còn quầng mờ 2.4 : 1. CR-008 chỉ đo chữ, không đo vòng focus. Chuẩn mục 2 ghi vòng focus màu Rose nhưng không ghi độ đậm. | Đổi `ring-ring/50` và `ring-ring/30` thành vòng đặc có khe trắng: `focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2` (6.0 : 1, thấy rõ cả trên nút và menu nền Rose). Thêm lớp này cho chip, "Xóa bộ lọc", nút chọn cách xem ở 7.1 và đường dẫn. Chuẩn mục 2 thêm dòng `--ring`: "vòng focus đặc, 6.0 : 1". Checklist mục 10 thêm "vòng focus ≥ 3 : 1". |
| 3 | Minor | `pages/AccessManagement.tsx`, `access/AccountTable.tsx` | 1280 x 800, menu mở rộng: khung bảng 950 px, bảng 1056 px. Nút "Sửa role" (mép phải ở 1275 px) và "Khóa" (1341 px) nằm ngoài khung. 1440 x 900: dòng đầu bảng ở 325 px. Không có `Skeleton` khi đang tải, không báo lỗi khi tải danh sách tài khoản lỗi | 8.3 là màn hình mẫu của khuôn L nhưng chưa đạt checklist của chính chuẩn. Dòng đầu bảng thấp hơn mốc 270 px; thiếu 2 trong 4 trạng thái (đang tải, lỗi). Ở laptop 1280 px, Corporate HR phải cuộn ngang trong bảng mới bấm được "Khóa". | Bỏ `min-w-28` / `min-w-36` ở 2 cột role cho chữ xuống dòng, rồi đo lại ở 1280 x 800. Nếu vẫn tràn thì gom thao tác của dòng vào nút "⋯" (`ui/dropdown-menu`). Thêm `Skeleton` và dòng lỗi `errorText` như ở 7.2. Chuẩn mục 6 ghi mốc dòng đầu bảng cho khuôn L nằm trong tab (8.3, sau này 8.1). Xem thêm Q3. |
| 4 | Minor | `06_UI_Standard.md` mục 6, 7, 9; `pages/DesignSystem.tsx` | Phần "Form" ở mục 9 chỉ có 4 dòng. Chuẩn chưa có mẫu hộp thoại, công tắc, ô ngày, trường chỉ đọc. Trang Design system không có form, hộp thoại, tab, công tắc | INC-2 làm đúng những thứ chuẩn còn thiếu: 8.1 (danh sách kèm toggle), 8.2 (mốc ngày, "tham số policy chỉ đọc"), 8.4 (mẫu thông báo, lịch nhắc). Không có mẫu thì mỗi INC tự nghĩ một kiểu, đúng lỗi "không consistent" bro chê ở lượt 4. | Trước INC-2, thêm vào chuẩn: (a) tạo / sửa ngắn dùng `Dialog` (tiêu đề, một câu mô tả; chân hộp: "Hủy" bên trái, nút chính ghi đúng việc bên phải); xem nhanh một dòng dùng `Sheet` bên phải (như panel 7.1); việc có nhiều tab thì làm trang riêng theo khuôn T. (b) Công tắc trong bảng dùng `ui/switch`, có nhãn, chỉ bấm được khi backend cho (`allowed_actions`); đổi xong báo `toast`, lỗi thì công tắc về vị trí cũ. (c) Ô ngày hiện dd/mm/yyyy (`fmt`); ngày mặc định là ngày hệ thống (`me.today`), không lấy đồng hồ máy. (d) Trường chỉ đọc là cặp nhãn – giá trị, không dùng ô nhập bị khóa. (e) Dòng bảng có trên 2 thao tác thì dùng nút "⋯". Thêm các mẫu này vào trang Design system. |
| 5 | Minor | `06_UI_Standard.md` | (a) Tiêu đề ghi "bản lượt 5" nhưng đã có nội dung lượt 6. (b) Mục 2 gọi Emerald là "Secondary", trong khi `bg-secondary` / `variant="secondary"` của shadcn là nền xám nhạt `#EFEEF6`; Emerald thật là `bg-brand`. (c) Checklist mục 10 đòi "cao ≥ 32 px", nhưng mục 4 cho chip lọc 28 px, và nút "Xóa bộ lọc" cũng cao 28 px. (d) Mục 4 ghi bảng Bộ lọc bo góc 11 px; code dùng `PopoverContent` bo 8 px. (e) Mục 7 ghi thứ tự "ô tìm → Bộ lọc → cách xem → hành động"; ở 7.1, nút chọn cách xem nằm bên phải. (f) Số đếm cạnh tiêu đề: 7.2 đếm số dòng sau lọc ("21 người"), 8.3 luôn đếm tổng ("62 tài khoản") | Chuẩn và code nói hai kiểu, nên reviewer không biết chấm theo bên nào. Ví dụ: người làm INC-2 đọc "Secondary = Emerald" rồi dùng `variant="secondary"` sẽ ra nút xám. | (a) Đổi thành "bản lượt 6". (b) Thêm câu: "Không nhầm: `secondary` của shadcn là nền xám nhạt; Emerald dùng `bg-brand` / `text-brand`; Indigo dùng `text-tertiary`". (c) Checklist: "≥ 32 px; riêng chip và nút chữ trong thanh lọc 28 px; không gì nhỏ hơn 24 x 24 px". (d) Sửa thành 8 px, hoặc cho popover dùng `rounded-xl`. (e) Ghi theo đúng 7.1, hoặc dời nút trong code. (f) Chốt một nghĩa ("số dòng đang hiện sau lọc") rồi sửa 8.3 theo. |
| 6 | Minor | `org/OrgToolbar.tsx:36 - 38` | EMP-027 và EMP-022: ở chế độ "Theo quan hệ báo cáo", chọn Category = Academic (thẻ Non-Academic mờ đi). Bấm "Theo tổ chức" thì chip "Category: Academic" vẫn còn, nút ghi "Bộ lọc 1", ô Category trong bảng bị khóa, cây tổ chức không lọc gì | Màn hình báo đang lọc nhưng thật ra không lọc. Trái mục 7 của chuẩn: chip là lọc đang có tác dụng. | Ở chế độ "Theo tổ chức", truyền `value: ''` cho trường Category (vẫn giữ giá trị, quay lại chế độ báo cáo thì còn). Hoặc xóa Category khi đổi chế độ. Thêm 1 dòng E2E. |
| 7 | Minor | `backend/app/services/org/directory.py:59` (`GET /api/employees`) | Đăng nhập EMP-022 (Employee C01) rồi gọi API của 7.2: dòng nào trong 21 đồng nghiệp cũng có `has_account` và `account_status` (ví dụ EMP-017: `Active`) | Sau P3, tài khoản chỉ xem ở 8.3 (PM-03: chỉ Corporate HR). Giao diện đã ẩn, nhưng API vẫn gửi trạng thái tài khoản cho L1 và Employee. Đây là dữ liệu ngoài PM-02 (hồ sơ HRMS). CR-008 hứa không đổi backend, nên không sửa trong CR này. | Mở một BUG riêng sau CR-008: chỉ trả 2 trường này, và chỉ nhận lọc `has_account`, khi người gọi là Corporate HR; `AccountDialog` (8.3) vẫn chạy. Thêm test API: Employee gọi thì không có `account_status`. |
| 8 | Minor | `e2e/` | Cả 4 bài E2E đều ở 7.1 (từ CR-002). Không bài nào chạm `FilterBar` (7.2, 8.3) hay menu thu gọn | Chuẩn bắt mọi danh sách dùng `FilterBar`. Component này vỡ thì 8 increment vỡ theo mà không bài test nào báo. | Thêm 2 bài. (1) 7.2, EMP-027: Bộ lọc có 5 trường; chọn Trạng thái = Tất cả thì ra chip; "Xóa bộ lọc" về 21 người. EMP-020: Bộ lọc 4 trường, không có Trạng thái. (2) Thu gọn menu, tải lại trang vẫn rộng 72 px; Enter ở "8. Configuration" mở bảng 4 màn hình; Esc đóng bảng và focus về biểu tượng. |
| 9 | Nit | `NavMenu.tsx:68, 73`; `AppShell.tsx:30`; `ds/PersonCell.tsx:9`; `Login.tsx:78`; `Breadcrumb.tsx:6` | | (a) Khi menu thu gọn, nhóm hiện tại chỉ báo bằng màu, không có `aria-current`. (b) Khung app đổi `grid-template-columns` bằng CSS 200 ms. Đây là động thuộc tính bố cục, trong khi chuẩn mục 9 chỉ cho x, y, scale, autoAlpha (có tắt khi bật giảm chuyển động). (c) Vòng chữ cái đầu tự vẽ ở 2 chỗ, trong khi `AppShell`, `PersonCard` dùng `ui/avatar`. (d) Chú thích "Links are Cobalt (CR-005)" đã cũ. | (a) Thêm `aria-current="true"` cho nhóm hiện tại. (b) Ghi ngoại lệ vào chuẩn mục 9, hoặc bỏ transition. (c) `PersonCell` dùng `Avatar`; trang đăng nhập dùng lại `PersonCell`. (d) Sửa chú thích. |
| 10 | Nit | `AppShell.tsx:33 - 49` | 375 x 812: thanh trên cùng tràn 117 px, cả trang cuộn ngang | Chuẩn mục 5 đã nói không làm cho màn hình hẹp, nên chỉ ghi lại. | Cho cụm bên phải xuống dòng (`flex-wrap`), hoặc ẩn tên người dưới 768 px. |

## 3. Câu hỏi cho BA lead

- **Q1 (email ở 7.2).**
  - Đề xuất lượt 4 bro chốt ghi "cột Nhân viên: tên kèm email". Lượt 5 làm thành tên kèm mã và bỏ email (lý do: bảng tràn 21 px; spec 7.2 không có email). Bro đã xem bản này ở lượt 6.
  - Giờ 7.1 và 7.2 không còn chỗ nào hiện email công việc. Chỉ còn username ở 8.3, và chỉ Corporate HR thấy.
  - **Đề xuất:** giữ như hiện tại, ghi thêm một câu vào decision 0009 P3 cho rõ.
- **Q2 (màu xanh của trạng thái).**
  - Emerald thương hiệu `#047857` chính là màu `emerald-700` của Tailwind. Trạng thái "xong" (Active, Approved) cũng dùng `emerald-600` / `emerald-800`.
  - Ví dụ ở 7.2: chip "78 người" và chấm Active cùng một tông xanh. Trong khi CR-008 hứa "Emerald không xuất hiện trong ô trạng thái".
  - **Đề xuất:** đổi tông "xong" sang `green` (sửa 1 dòng ở `lib/status.ts`) rồi đo lại tương phản. Nghĩa của màu không đổi.
- **Q3 (khổ màn hình demo).**
  - Chuẩn chỉ đo 1440 x 900.
  - **Đề xuất:** thêm 1280 x 800 vào checklist, vì laptop dùng để demo có thể nhỏ hơn; finding 3 sửa theo khổ đó.

## 4. Đã kiểm tra mà không thấy lỗi

- **Máy kiểm:** `PMS_DB=review scripts/check_all.py --gate INC-1` → **CHECK_ALL: OK**. Gồm: file size, doctor, drift (332 ref, 0 chờ duyệt), briefs, test backend, lint, E2E 4 / 4, typecheck, api client, ERD, RTM INC-1 23 / 23, changelog.
- **Không đổi hành vi:**
  - Diff không có file nào ở `backend/`, `spec/`, `e2e/`.
  - Menu lấy từ `/api/auth/me`:
    - EMP-003 có nhóm 1, 2, 3, 4, 7, 8;
    - EMP-027 có nhóm 1, 2, 3, 6, 7, 8;
    - EMP-020 có nhóm 1, 3, 5, 6, 7;
    - EMP-022 có nhóm 1, 3, 6, 7.
  - Mở thẳng `/config/access` bằng EMP-027, EMP-020, EMP-022 thì bị đưa về `/dashboard`.
  - Nút ở 8.3 theo `allowed_actions`.
- **7.2:**
  - Ô lọc Trạng thái chỉ có với EMP-003 và EMP-027, mặc định Active, không hiện chip. EMP-020 và EMP-022 không có ô lọc lẫn cột Trạng thái.
  - Cả 4 tài khoản gửi đúng `GET /api/employees?status=Active`, như trước CR.
  - Chạy kịch bản "EMP-037 nghỉ việc":
    - EMP-003 thấy dòng EMP-038 ghi "EMP-037 Hoàng Gia Huy (đã nghỉ) · Backup đang làm thay: Phạm Văn Toàn (EMP-036)" (DR-38). Chọn "Tất cả" thì thấy EMP-037 Inactive.
    - EMP-036 (L1) thấy "Vị trí trống · …".
- **Tìm không dấu chỉ lọc trên dữ liệu backend đã trả về:** EMP-027 và EMP-022 tìm "EMP-055" hay "ta bao" ở 7.1 đều ra "Không tìm thấy trong phạm vi của bạn".
- **`AccountDialog` gọi `has_account=false&status=Active`:** đúng, không phải lỗi.
  - Chỉ có ở 8.3 (Corporate HR). Backend vẫn hỗ trợ tham số này và có test (`test_inc1_directory.py:48 - 49`).
  - Hộp thoại liệt kê 16 người chưa có tài khoản.
- **Chữ:**
  - 0 chữ dưới mức tương phản (đo màu thật, đã trộn với nền) ở các trang: đăng nhập, 1.1, 7.1, 7.2 (menu mở rộng và thu gọn), 8.3, Demo tools, Design system, 4 khuôn trang, HRMS giả lập, và bảng nhỏ của menu thu gọn.
  - 0 chữ dưới 12 px; font Be Vietnam Pro tải đúng.
- **Khổ màn hình:**
  - Ở 1440 x 900 không cuộn ngang, kể cả trong khung bảng 7.2 và 8.3; dòng đầu bảng 7.2 ở 253 px.
  - Dưới 768 px không có nút thu gọn, kể cả khi trình duyệt đã lưu lựa chọn "thu gọn".
- **Bàn phím ở menu thu gọn:**
  - Biểu tượng có `aria-label`; nhóm nhiều màn hình có `aria-expanded` và `aria-haspopup="dialog"`.
  - Enter mở bảng nhỏ; Tab đi qua các màn hình (vòng focus 6.0 : 1); Esc đóng bảng và trả focus về biểu tượng.
  - Enter ở "Access Management" thì chuyển trang, bảng tự đóng, nhóm 8 được tô.
  - Nút "Bộ lọc": Enter mở, focus vào ô đầu; Esc trả focus về nút.
- **GSAP:**
  - Chỉ chạy qua `lib/motion.ts`; `useGSAP` có `scope`.
  - Chỉ đổi opacity, visibility, transform; chạy xong thì xóa style tạm.
  - Bật giảm chuyển động thì không có style GSAP nào, còn CSS chạy trong 0.01 ms.
- **Luật code:**
  - Trong `src/` không có mã hex, không có `text-[..px]` hay `bg-[#`; màu trạng thái chỉ ở `lib/status.ts`.
  - Không file nào quá 300 dòng.
  - Không thêm logic nghiệp vụ ở frontend: lọc theo Role / Status ở 8.3 và ô tìm chỉ lọc trên dữ liệu đã trả về.
- **Vệ sinh:**
  - CR-008 và chuẩn 06 không có mật khẩu, tên khách hàng thật hay tên môn học khác.
  - `ref_ui` chỉ được nhắc như chỗ để ảnh, nằm ngoài thư mục dự án (trong CR-002, HANDOVER, PROGRESS, đều có từ trước CR này), không ghi ảnh lấy từ đâu.
  - Tên ảnh trong `docs/demo/CR-008/` không lộ gì.
  - `.claude/skills/SOURCES.md` ghi đủ repo, commit và giấy phép MIT.
- **Taste skill không cài:** đã ghi lý do ở CR-008, không tính là lỗi.

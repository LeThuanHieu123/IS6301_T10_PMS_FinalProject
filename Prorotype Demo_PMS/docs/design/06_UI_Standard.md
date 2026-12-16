# 06 - Chuẩn UI/UX của PMS (CR-008, bản lượt 6 + sửa theo reviewer CR008_1, 18/11/2026; CR-013, CR-014 19/11/2026; CR-015 20/11/2026)

> Mọi màn hình từ INC-2 trở đi làm theo file này. Reviewer đánh giá giao diện theo mục 10.
> CR-013 (decision 0013, 19/11/2026): khuôn danh sách theo UI mẫu bro gửi, status là badge, nút ⋮ cuối dòng, mọi form là drawer, từ ngữ thao tác (mục 6, 7, 9, 11).
> CR-014 (decision 0014, 19/11/2026 tối): nhãn và giá trị nhìn ra ngay, ô form 40 px có dấu * và bộ đếm, form template theo UI mẫu, khung xám cho nhóm hàng lặp (mục 2, 3, 4, 9, 10).
> CR-015 (decision 0015, 20/11/2026): cột và bộ lọc Tạo / Cập nhật, ô form người / thời gian tạo, cập nhật như ô mã, Mô tả / Ghi chú có định dạng, nút ← ở trang chi tiết, trang KRA, popup lớn "Thêm KRA & KPI" (mục 6, 7, 9, 10).
> CR-016 (decision 0016, 20/11/2026): cột "Thao tác" thay cột "Bật", thứ tự cột cuối Tạo → Cập nhật → Status → Thao tác, giá trị ngắn không xuống dòng, bảng nhiều cột cuộn ngang trong khung với cột đầu và cột Thao tác khóa (mục 6, 10, 11).
> Nguồn: bộ màu bro chốt (decision 0009 P1 - P5, thay C8; Q1 - Q3 sau reviewer CR008_1); luật rút từ ui-ux-pro-max, Taste skill, frontend-design, gsap-skills (CR-008, mục Nguồn tham khảo và mục Lượt 5); plan mục 3.7.
> Giá trị màu chỉ nằm ở `frontend/src/index.css`. Màu trạng thái chỉ nằm ở `frontend/src/lib/status.ts`. Không viết mã màu trong component.
> Xem tận mắt: Demo tools → **Design system** (`/demo/design-system`). Trang đó dùng đúng các component ở mục 7.

## 0. Skill dùng khi làm giao diện

- `frontend-design` (plugin Anthropic): dùng khi dựng hoặc sửa màn hình, để tránh giao diện "AI slop".
- `design-critique` (trong plugin `Design` của Anthropic): tự soi màn hình trước khi giao reviewer.
- `gsap-react`, `gsap-core`, `gsap-timeline`, `gsap-performance` (`.claude/skills/` của dự án): dùng khi thêm chuyển động.
- Taste skill không cài, vì nó dành cho website giới thiệu và có hook tự chạy script. Phần dùng được đã chép vào mục 1 và 10 (lý do ở CR-008 mục "Lượt 5").

## 1. Nguyên tắc

- **Dữ liệu trước, trang trí sau.** Người dùng mở PMS để đánh giá, duyệt và xem số liệu. Mỗi màn hình có một vùng chính rõ ràng.
  - Ví dụ: ở Employee Directory, vùng chính là bảng người. Ở 1440 x 900, dòng đầu của bảng không thấp hơn 330 px (CR-013: thêm khung, tab status).
- **Một hệ thống** (Taste skill): một kiểu nút chính, một kiểu thẻ, một thang bo góc, một kiểu đường dẫn, một khối tiêu đề trang, một kiểu bộ lọc. Tối đa 2 lớp hộp lồng nhau.
- **Màu theo vai.**
  - Rose cho thứ bấm được và thứ đang chọn.
  - Emerald cho dấu thương hiệu.
  - Indigo cho số liệu và biểu đồ.
  - Mực (sắc đậm nhất của Indigo) cho chữ và khối trái trang đăng nhập.
  - Màu trạng thái chỉ dùng cho trạng thái. Ngoại lệ có cùng nghĩa: thanh thông báo `NoticeBanner` (mục 7) dùng xanh dương / hổ phách / đỏ như màu status (thông tin / cảnh báo / lỗi; CR-026, decision 0028 B7); nhãn "Đạt mốc giữa năm" (xanh lá) / "Chưa đạt mốc giữa năm" (hổ phách), lấy từ `TONE_CLASS` (CR-028).
- **Đọc được.** Chữ thường đạt 4.5 : 1, không có chữ nhỏ hơn 12 px. Con số trong bảng thẳng cột.
- **Chuyển động chỉ để trả lời một thao tác** (mở, đóng, rê chuột, bấm). Không có gì tự chạy hay chạy theo cuộn.
- **Không bịa:** không có số liệu, tên khách hàng hay lời nhận xét giả. Dữ liệu mẫu ghi rõ là mẫu.

## 2. Màu (biến ở `index.css`)

| Vai trò | Biến | Giá trị | Dùng cho | Tương phản |
|---|---|---|---|---|
| Primary | `--primary` (`--brand-rose`) | Rose `#BE185D` | Nút chính, đường dẫn, menu cha đang chọn, chip lọc, tab đang chọn, vòng focus, số thông báo | chữ trắng 6.0 : 1; chữ Rose trên thẻ 6.0 : 1, trên nền Rose nhạt 10% 5.1 : 1 |
| Secondary (thương hiệu) | `--color-brand` (`--brand-emerald`) | Emerald `#047857` | Ô logo, chip số đếm cạnh tiêu đề trang, biểu tượng màn hình trống, điểm nhấn thương hiệu | chữ trắng 5.5 : 1 |
| Tertiary | `--color-tertiary` (`--brand-indigo`) | Indigo `#3730A3` | Số to trong thẻ số liệu, biểu đồ (`--chart-1`); khung + chip "Có thay đổi" + chấm trên tab ở trang yêu cầu sửa đổi (CR-018, `components/campus/ChangeNote.tsx`); tag loại KPI ở đầu khung KPI của drawer đánh giá (Cộng dồn trong năm, Automation, Manual; CR-028 vòng 2, `components/midyear/KpiTypeTags.tsx`); viền 2 px, nền tint 10 %, tiêu đề, mức to và ghi chú của khối mức tổng (`LevelResultCard`, chip tên mức viền Indigo nền trắng; CR-029 vòng 3) | chữ trắng 9.9 : 1; chữ Indigo trên thẻ 9.9 : 1, trên nền tint 10 % 7.7 : 1 |
| Mực | `--brand-ink` | `#1B1934` | Chữ chính, `h1`, khối trái trang đăng nhập | 17 : 1 trên thẻ |
| Nền trang | `--background` | `#F6F5FA` | Nền sau mọi vùng | chữ Mực 15.7 : 1 |
| Vùng nội dung | `--card`, `--popover` | `#FFFFFF` | Thẻ, bảng, thanh trên cùng, hộp thoại | |
| Nền phụ | `--muted` | `#F3F2F8` | Dòng tiêu đề bảng, ô nền nhạt | |
| Chữ phụ | `--muted-foreground` | `#6B6785` | Nhãn (tiêu đề của field: tiêu đề cột, nhãn ô form, nhãn ở trang chi tiết và thẻ), mô tả, mã | 5.4 : 1 trên thẻ, 4.8 : 1 trên nền phụ (CR-014: nhạt hơn để khác hẳn giá trị) |
| Rê chuột | `--accent` | `#F1F0F7` | Dòng bảng, nút viền khi rê chuột | |
| Lỗi / xóa | `--destructive` | `#B91C1C` | Chữ báo lỗi; nút xóa / khóa / reset / revoke / từ chối / withdraw dùng nền đỏ nhạt + chữ đỏ (`variant="destructive"`, CR-019) | 6.5 : 1 trên thẻ |
| Viền vùng | `--border` | `#E3E1EC` | Viền thẻ, đường kẻ bảng | (trang trí) |
| Viền ô nhập | `--input` | `#8A86A3` | Viền ô nhập, ô chọn | 3.5 : 1 (WCAG 1.4.11) |
| Vòng focus | `--ring` (= Rose) | `#BE185D` | Vòng đặc 2 px, cách phần tử một khe trắng 2 px, khi đi bằng phím Tab (`lib/focus.ts`, `FOCUS_RING`; `components/ui/*` cùng lớp) | 6.0 : 1; thấy rõ cả trên nút và dòng menu nền Rose |
| Menu trái | `--sidebar*` | nền trắng, viền phải `#E3E1EC` (lượt 6); chữ menu cha `#2A2747`; chữ menu con `#5C5878`; rê chuột `#F3F2F8`; menu cha đang chọn nền Rose; menu con đang chọn chữ + vạch Rose | Menu trái | 14.2 : 1; 6.7 : 1; chữ trắng trên Rose 6.0 : 1; Rose trên trắng 6.0 : 1 |

- **Không nhầm tên:** `secondary` của shadcn (`bg-secondary`, `variant="secondary"`) là nền xám nhạt `#EFEEF6`, không phải Emerald.
  - Emerald dùng `bg-brand` / `text-brand`; Indigo dùng `text-tertiary` / `bg-tertiary`; Rose dùng `primary`.
  - Ví dụ: muốn chip Emerald thì viết `bg-brand text-white`, không viết `bg-secondary`.
- **Không dùng lẫn:**
  - Rose không dùng để báo lỗi.
  - Nút xóa / khóa không bao giờ tô đặc như nút chính.
  - Nút thao tác nghiệp vụ ở đầu trang không để nút viền trắng (CR-019, decision 0019 B1): thao tác chính tô Rose (Đề xuất thay đổi, Duyệt, Publish, Apply); Revoke, Từ chối, Withdraw dùng `destructive`. Nút viền chỉ cho thao tác phụ (Hủy, Bộ lọc, Sửa rubric, Thêm KRA & KPI).
  - Emerald không dùng trong ô trạng thái.
- **Trạng thái** (`lib/status.ts`): xám, xanh dương, xanh lá, vàng, tím, đỏ.
  - Xám (trung tính) cố định `zinc`: Draft, Inactive, Closed, Withdrawn (yêu cầu đã rút là việc đã xong, không phải đang chờ; CR018_1 m3).
  - Xanh dương (thông tin): New, Assigned.
  - Xanh lá (xong / đạt): Active, Approved. Dùng `green` của Tailwind, khác Emerald thương hiệu, để chấm trạng thái không trùng màu chip số đếm (CR008_1 Q2).
  - Vàng (chờ / cảnh báo): Waiting Approval, MY Self-Rated (chờ L1).
  - Tím (CR-025, decision 0027 B2): MY Manager-Rated (L1 đã đánh giá, chờ đóng Mid-Year): `bg-violet-100 text-violet-800`, tối `bg-violet-950 text-violet-200`, chấm `bg-violet-600`; tương phản chữ 7,7 : 1 (tối 10,9 : 1), chấm 4,9 : 1, đạt AA. Chỉ dùng cho status này và nền khối "L1 đánh giá" ở drawer đánh giá (`violet-50`).
  - Đỏ (lỗi / bị chặn): Locked, Rejected.
- **Chữ hiển thị của status** (CR-025, `lib/status.ts` `statusLabel`): dữ liệu, API và `statuses.yaml` giữ tên gốc; màn hình ghi MY Self-Rated → "Self Rated", MY Manager-Rated → "Manager Rated", MY Completed → "Mid-Year Completed" (giữ Mid-Year để không bị hiểu là xong cả năm). `StatusBadge`, bộ lọc status, tab status đều dùng chữ hiển thị. Không còn chữ "MY" viết tắt trong nhãn người dùng thấy. Year-End cũng không viết tắt "YE" (INC-7a): YE Self-Rated → "Year-End Self Rated", YE Self-Missing → "Year-End Self Missing", YE Manager-Rated → "Year-End Manager Rated", YE Manager-Missing → "Year-End Manager Missing".
- **Thanh thông báo** (CR-026, `NoticeBanner`): ba màu cùng nghĩa với màu status. Xanh dương = thông tin / nhắc hạn; hổ phách = cảnh báo; đỏ = lỗi / bị chặn. Giá trị màu khai báo một chỗ (`NOTICE_CLASS` ở `lib/status.ts`), không viết mã màu trong component. Chữ ≥ 4,5 : 1, đo trên server đang chạy (13,5 / 14,5 / 14,8 : 1; icon 6,3 / 4,9 / 5,9 : 1).
- **Không:** gradient, màu tím / violet (trừ status Manager Rated và nền khối L1 ở drawer đánh giá), màu thứ tư ngoài 3 màu + Mực + màu trạng thái, viết mã hex trong component.

## 3. Chữ

- **Font:** Be Vietnam Pro (gói `@fontsource/be-vietnam-pro`, các độ đậm 400 / 500 / 600 / 700). Font thiết kế cho tiếng Việt, có bộ dấu riêng.

| Cấp | Cỡ / dòng | Đậm | Dùng cho |
|---|---|---|---|
| Tiêu đề trang | 24 / 32 px | 700, chữ khít nhẹ | `PageHeader` |
| Số to | 30 / 36 px | 700 | `StatCard` |
| Tiêu đề khối | 16 / 24 px | 600 | `CardTitle`, tiêu đề hộp thoại, tiêu đề mục |
| Chữ menu | 15 / 22 px (`text-nav`) | 500; đang chọn 600 | Chỉ menu trái (lượt 6) |
| Giá trị dữ liệu | 15 / 22 px (`text-value`) | 400 | Chữ trong ô form, giá trị ở trang chi tiết (`FieldList`) và thẻ KPI (CR-014) |
| Chữ thường | 14 / 20 px | 400; tên người 500 | Ô bảng, nhãn ô form và nhãn ở trang chi tiết, mô tả, nút |
| Chữ nhỏ | 12 / 16 px | 400 - 600 | Nhãn ô lọc, dòng phụ trong ô bảng, chip, tiêu đề cột |

- Chỉ dùng các cỡ trên. Không dùng cỡ lẻ (`text-[0.8rem]`, `text-[11px]`).
- **Nhãn khác giá trị (CR-014 mục 4, như UI mẫu):** nhãn của một field (tiêu đề cột, nhãn ô form, nhãn ở trang chi tiết, nhãn trong thẻ) là chữ phụ, đậm 400; giá trị là màu chữ chính và (ngoài bảng) lớn hơn nhãn một cỡ. Ví dụ thẻ ACA-01: "Target" xám 14 px, "80 điểm / 100" đen 15 px. Tiêu đề cột: xám 14 px trên nền phụ; ô: đen 14 px.
- Con số và mã trong bảng dùng chữ số đều nhau (`tabular-nums`). Mã nhân viên dùng `font-mono` cỡ 12 px.
- Câu viết thường đầu câu. Không viết HOA cả nhãn.
- Thuật ngữ giữ như docx (Goal Sheet, Reports To, Backup...), theo `spec/glossary.yaml`.

## 4. Khoảng cách, bo góc, bóng

- **Nhịp 4 / 8 px.**
  - Trong một khối: 8 - 12 px.
  - Giữa các khối: 16 - 24 px.
  - Lề vùng nội dung: 24 px (32 px khi màn hình rộng từ 1280 px).
- **Chiều cao điều khiển:**
  - ô nhập, ô chọn và nút thường đều 40 px (CR-014, như UI mẫu); nút nhỏ 32 px;
  - chip lọc 28 px;
  - **nút chọn dạng segmented** (một cỡ cho cả hệ thống, CR-028 vòng 3, decision 0031 F2): khung 44 px (viền, nền trắng, bo 11 px, đệm 4 px); mỗi phần chữ 16 px, đệm ngang 16 px; phần đang chọn chữ Rose đậm 600, nền Rose nhạt 10%, viền Rose mảnh (5,1 : 1); phần khác chữ phụ, rê chuột nền `accent`. Áp cho: Mid-Year / Year-End (menu 5, 6), tab của mọi trang chi tiết (Mục tiêu / Mid-Year / Thông tin / History…, `components/ui/tabs.tsx` kiểu mặc định), hai nhóm nút xem của 7.1 (`lib/segmented.ts`). Nút chỉ có icon đứng cạnh nó cũng 44 x 44 px. Màn hẹp (375 px): không rộng quá hàng; chữ của nhóm nút bấm chọn xuống dòng (khung cao lên), hàng tab nhiều mục cuộn trong khung của nó; trang không cuộn ngang;
  - không có thứ bấm được nào nhỏ hơn 24 x 24 px.
- **Bo góc:** một thang theo `--radius: 0.5rem`.
  - Điều khiển: 8 px (`rounded-lg`).
  - Thẻ, bảng, hộp thoại: 11 px (`rounded-xl`).
  - Popover, menu xổ xuống, bảng Bộ lọc: 8 px (`rounded-lg`, mặc định của `PopoverContent`).
  - Chip, badge, avatar: tròn (`rounded-full`).
- **Bóng.**
  - Thẻ: `shadow-xs` kèm viền.
  - Popover, menu xổ xuống: `shadow-md`.
  - Không dùng bóng to.
- **Hộp lồng hộp:** tối đa 2 lớp, ví dụ thẻ chứa bảng.
- **Bố cục thoáng trong drawer, thẻ, trang chi tiết** (CR-026, decision 0028 B1):
  - Một dòng một nhóm thông tin: tên một dòng; mã và trọng số một dòng (có nhãn); chip một dòng; mô tả một dòng; từng con số tiến độ một dòng. Không nối thông tin khác loại bằng "·" (ví dụ "60% trong KRA · hiệu lực 36%"). "·" chỉ dùng trong một nhóm duy nhất, như mã và tên mức ("3B · Meets Expectations").
  - Nhãn ở trên, giá trị ở dưới: nhãn chữ phụ 14 px, giá trị chữ chính 15 px (mục 3, "Nhãn khác giá trị").
  - Mỗi khối một khung: viền `border`, bo `rounded-xl`, đệm trong 20 - 24 px. Giữa các khối 24 px, giữa các dòng trong khối 8 - 12 px.
  - Luật "không xuống dòng khi còn chỗ" (CR-016) chỉ áp cho ô bảng, không áp cho drawer / thẻ.

## 5. Khung app (`AppShell.tsx`)

- **Menu trái** (`NavMenu.tsx`):
  - Rộng 264 px, nền trắng, viền phải mảnh, đứng yên, tự cuộn nếu dài (lượt 6).
  - Trên cùng là ô logo "P" Emerald, kèm "PMS", "VietGrowth Group" và nút thu gọn.
  - Chữ menu 15 px, biểu tượng 18 px. Dòng menu cha cao 42 px, cách nhau 6 px; dòng menu con cao 38 px.
  - **Thu gọn / mở rộng** (bro góp ý 18/11, CR-008 lượt 6):
    - Nút "Thu gọn menu" / "Mở rộng menu" ở đầu menu.
    - Thu gọn: menu còn 72 px, chỉ hiện biểu tượng; rê chuột hiện tên nhóm.
    - Khi thu gọn, bấm nhóm nhiều màn hình thì mở bảng nhỏ bên phải liệt kê màn hình con; nhóm một màn hình thì bấm thẳng.
    - Nhóm của màn hình hiện tại vẫn tô Rose khi thu gọn và có `aria-current` (máy đọc màn hình biết đang ở nhóm nào).
    - Bàn phím: Tab tới biểu tượng, Enter mở bảng nhỏ, Esc đóng bảng và trả focus về biểu tượng.
    - Lựa chọn được nhớ trong trình duyệt (`localStorage`, khóa `pms.nav.collapsed`).
    - Màn hình hẹp hơn 768 px: không có nút này.
  - **Menu cha / menu con** (bro góp ý 18/11, CR-008 lượt 2):
    - Menu cha là nhóm menu, đánh số như docx ("7. Organization"), có biểu tượng và mũi tên.
    - Bấm menu cha thì mở danh sách menu con bên dưới (hiện dần bằng GSAP). Mỗi lúc mở một nhóm; mở nhóm khác thì nhóm cũ thu lại.
    - Nhóm chỉ có một menu con (1. Dashboard, 3, 4, 5, 6) hiện thành một dòng bấm thẳng, không có mũi tên.
    - Đang ở màn hình nào thì nhóm đó tự mở khi vào trang.
  - **Tô sáng cả cha lẫn con:**
    - Menu cha đang chứa màn hình hiện tại: nền Rose, chữ trắng đậm. Vẫn tô khi đã thu nhóm lại.
    - Menu con đang chọn: chữ Rose đậm, vạch Rose bên trái.
    - Menu con khác: chữ `#5C5878`, rê chuột thì đậm lên thành màu mực.
    - Menu cha khác: rê chuột thì nền `#F3F2F8`.
- **Thanh trên cùng:**
  - Cao 56 px, nền trắng, viền dưới mảnh, đứng yên.
  - Bên trái là ngày hệ thống.
  - Bên phải là Demo tools, chuông (`Bellbox.tsx`, số chưa đọc nền Rose) và người đang đăng nhập.
  - Hẹp hơn 768 px: ẩn tên người (giữ avatar), cụm bên phải được xuống dòng, không tràn ngang.
- **Vùng nội dung:** chỉ vùng này cuộn.
- **Màn hình hẹp hơn 768 px:** menu nằm trên cùng thành một khối (prototype demo trên laptop; không làm menu gập).

## 6. Bốn khuôn trang

- **Mọi trang bắt đầu bằng `PageHeader`:**
  - tiêu đề (tên menu), chip số đếm Emerald nếu là danh sách: **số dòng đang hiện sau lọc và tìm** (7.2 lọc C01 thì "21 người"; 8.3 tìm "c02" thì đếm số tài khoản khớp);
  - một câu mô tả nguồn dữ liệu / phạm vi;
  - nút hành động chính bên phải. Tiêu đề giữ tối thiểu 18rem: màn hẹp (375 px) thì nhóm nút xuống dòng dưới tiêu đề và tự xuống dòng trong bề ngang, không ép tiêu đề, không cuộn ngang (CR-028 vòng 3).
- **L - Danh sách** (7.2, 8.1 - 8.4, 2.1, 2.2; CR-013 mục 1):
  - `PageHeader` (mô tả tối đa một câu ngắn) → **một khung trắng** `ListPanel` chứa, từ trên xuống:
    1. tab status kèm số đếm (`StatusTabs`; số là `CountBadge`, decision 0019 B4: mọi số đếm cạnh tên tab hoặc tiêu đề mục là badge, không viết "(5)" trong chữ, ví dụ tab Campus của template, KPI của KRA, Tóm tắt thay đổi), chỉ khi bản ghi có vòng đời status: 2.2, 8.1, 8.2, tài khoản 8.3. Tab "Tất cả" đứng đầu;
    2. thanh công cụ `FilterBar`: ô tìm, nút "Bộ lọc" bên trái; nút tạo bên phải;
    3. bảng `DataTable`;
    4. chân bảng: "Hiển thị 1 - 10 / 70", số trang, "10 / trang" (10, 20, 50).
  - **Bảng** (`DataTable`, mọi danh sách dùng chung):
    - cột đầu `#` (số thứ tự theo cả danh sách, không theo trang);
    - **thứ tự cột** (CR-016 mục 2, decision 0016 B2): `#` → cột tên → các cột dữ liệu → Tạo → Cập nhật → **Status** → **Thao tác**. Không có Thao tác thì Status cuối; không có Status thì Thao tác cuối. Bảng con trong tab cũng vậy (tab Campus: Campus → Version nền → Status);
    - **không xuống dòng khi còn chỗ** (CR-016 mục 3): cột có `width` là độ rộng tối thiểu, giá trị ngắn (chip, tỉ lệ "30 : 70", ngày, mã, số, status, Tạo / Cập nhật) và tiêu đề cột luôn một dòng; cột tên (không đặt `width`) lấy phần còn lại và được xuống dòng; cột chữ dài khác đặt `wrap` ("Khi nào gửi" của 8.4);
    - tiêu đề và nội dung cùng cỡ 14 px, cùng lề, cùng khoảng đệm (`px-4`), dòng cao khoảng 56 px;
    - chữ căn trái; cột đếm (số KRA, số KPI, số người) căn giữa; ngày dạng dd/mm/yyyy, chữ số đều;
    - mỗi ô một thông tin; chỉ cột đầu có thêm dòng mã nhỏ dưới tên; nhiều giá trị là chip (`ChipList`), quá 2 thì "+N";
    - chữ dài tối đa 2 dòng rồi "…", rê chuột thấy đủ;
    - **Tạo và Cập nhật đứng ngay trước Status** (CR-015 mục 3, `stampColumns`): ngày, dưới là giờ · tên người, chữ xám nhỏ; rộng 8rem. Bộ lọc thêm Người tạo, Tháng tạo, Người cập nhật, Tháng cập nhật (`useStampFilter`). 8.4 chỉ có Cập nhật;
    - thông tin phụ gộp vào dòng mã dưới tên (năm của policy, campus của chu kỳ, số KRA · KPI của template, đơn vị của tài khoản; CR-015). Cột tên tối thiểu 9rem;
    - **cột không vừa khung thì khung bảng cuộn ngang** (CR-016 mục 4, decision 0016 B4), trang không cuộn ngang. Khóa bên trái `#` và cột tên (`lock`; 2.1 và tab KRA & KPI khóa đến Tên KRA, `lock={2}`); khóa bên phải cột Thao tác. Đang cuộn thì mép cột khóa có đường kẻ mảnh, và cột tên tối thiểu 14rem (tên dài gọn 2 dòng). Phần mở dưới dòng (thẻ KPI ở 2.1) đứng yên, rộng bằng khung. Cột `#` và Thao tác lề 8 px; chip trong bảng dài quá 10rem thì cắt "…".
  - **Bộ chọn đầu trang** (decision 0024 B1; `HeaderSelect`, `CycleSelect`): bộ lọc chủ đạo của trang (chu kỳ; campus của Corporate HR ở menu 3) nằm bên phải tiêu đề, **không có nhãn bên ngoài**; ô chọn hiện chính giá trị đang chọn ("Appraisal Year 2026", "Tất cả campus"); tên cho trình đọc màn hình là nhãn ("Chu kỳ", "Campus"). Corporate HR ở 2.2 không có bộ chọn chu kỳ (bản gốc không gắn chu kỳ, 0024 B2).
  - **Thẻ số bấm để lọc** (decision 0024 B3; `FilterCards` trên `StatCard`): một hàng thẻ trên khung danh sách; thẻ đầu là "Tất cả …"; bấm thẻ thì bảng chỉ còn dòng của thẻ đó, thẻ đang chọn viền Rose + nền Rose nhạt (`aria-pressed`), bấm lại thì bỏ lọc. Thẻ ca hiếm (ví dụ "Không được giao") số và icon màu đỏ như badge của nó, **chỉ hiện khi có**. Mỗi trang chỉ **một hàng tab** trong khung: 2.2 là tab status, menu 3 là tab Tất cả / Academic / Non-Academic (status vào Bộ lọc). Không dùng tab nhanh dạng viên thuốc phía trên khung.
  - **Thanh cuộn ngang dính đáy màn hình** (0024 B5, `StickyScrollbar` trong `DataTable`): bảng rộng hơn khung thì thanh cuộn ngang luôn thấy ở đáy màn hình (không phải kéo trang xuống cuối bảng mới thấy); thanh riêng của khung ẩn đi; `ListPanel` dùng `overflow-clip` để thanh dính được.
  - **Dòng của chính mình** (menu 3, 0024 B5): chip "Của tôi" sau tên, dòng đứng đầu; không có cột "Quan hệ" (bộ lọc Quan hệ vẫn ở Bộ lọc).
  - **Status là `StatusBadge`** ở mọi nơi (bảng, thẻ, đầu trang chi tiết). Decision 0009 P3 (chấm không nền) bỏ theo decision 0013 B3.
  - **Cột Thao tác** (cột cuối, tiêu đề ghi "Thao tác", CR-016 mục 1): công tắc Bật / Tắt nếu bản ghi có và người xem được bật / tắt (8.1, 8.4: chỉ Corporate HR; người chỉ xem thấy cột Status thay cho công tắc, CR-024) rồi một nút ⋮ (`RowActions`, 3 đánh giá dọc) mở menu chữ có icon:
    - "Xem chi tiết" đứng đầu nếu bản ghi có trang chi tiết;
    - **mở chi tiết bằng 3 cách** (CR-025, decision 0027 B4): ⋮ → Xem chi tiết, bấm tên (link), **double-click vào dòng**. `DataTable` có `onOpen`: truyền đúng đích của "Xem chi tiết" (trang chi tiết hoặc drawer). Bỏ qua nếu bấm trên link, nút, ô nhập, ⋮, công tắc. Danh sách thẻ (`KpiCards`, `TemplateKpiCards`, `GoalKpiCards`) làm giống: `openOnDouble` (`lib/openRow.ts`); thẻ chưa có trang riêng thì mở cái "Xem" của nó (rubric);
    - các thao tác backend cho (`allowed_actions`), theo từ ngữ mục 11;
    - "Xóa" màu đỏ ở cuối, tách bằng vạch.
  - Bảng con trong tab của trang chi tiết (History, Template dùng KPI…) dùng cùng `DataTable`, không có khung tab status.
  - Không có dòng nào: `EmptyState` trong khung. Đang tải: `Skeleton`. Tải lỗi: một dòng chữ đỏ (`errorText`).
- **T - Chi tiết theo tab** (8.1, 8.2, Goal Sheet...):
  - `PageHeader` có nút **←** trước tiêu đề (`back`, CR-015 mục 5: về trang vừa mở trước đó, mở thẳng thì về danh sách) và `StatusBadge` cạnh tiêu đề; dưới là một dòng `meta` "mã | Version 1 | Cập nhật lần cuối 03/01/2026 09:15 · Phạm Đức Long"; bên phải là nút đổi status chính (Publish, Kích hoạt…) và nút ⋮ (Sửa, Clone, Xóa) → `Tabs` → từng tab là thẻ. Trang chi tiết không có breadcrumb (7.1 giữ breadcrumb đi theo cấp đơn vị).
  - Tab Thông tin có dòng **Tạo** và **Cập nhật lần cuối** (ngày giờ · người), và Mô tả hiện đúng định dạng (`RichText`).
  - Tab có danh sách con lồng (tab KRA & KPI của template, tab KPI của KRA): giống danh sách 2.1, thẻ số `StatCard` ở trên (CR-015 mục 6).
  - Phần chỉ đọc của trang chi tiết (thông tin chung, tham số policy) là `FieldList` (cặp nhãn – giá trị). Bấm "Sửa" thì mở drawer form (mục 9), cùng drawer với form tạo.
  - Tab History là bảng: ai, lúc nào (ngày hệ thống), New / Old.
- **B - Board** (Calibration Board, INC-8): cột là thẻ nền phụ, thẻ người là thẻ trắng có viền.
- **D - Dashboard** (INC-9):
  - Hàng `StatCard` (số to Indigo).
  - Biểu đồ dùng `--chart-1..5`. Mỗi biểu đồ có bảng số liệu đi kèm.
- **Nút theo `allowed_actions` của backend.** Không hiện nút rồi báo lỗi.

## 7. Thành phần dùng chung (dùng lại, không viết mới)

| Cần | Dùng |
|---|---|
| Tiêu đề trang | `components/PageHeader.tsx` (`title`, `count`, `description`, `badge`, `actions`) |
| Bộ lọc của mọi danh sách | `components/ds/FilterBar.tsx` + `components/ds/SearchBox.tsx` |
| Người trong bảng | `components/ds/PersonCell.tsx` |
| Status ở mọi nơi (bảng, thẻ, đầu trang) | `components/StatusBadge.tsx` |
| Khung danh sách (tab status, thanh công cụ, bảng, chân bảng) | `components/ds/ListPanel.tsx`, `components/ds/StatusTabs.tsx` |
| Hàng tab phụ: chữ, số trong badge (`count`, không bắt buộc), dấu báo (`mark`), gạch chân Rose ở tab đang chọn, kẻ ngang dưới cả hàng (tab status, Tất cả / Academic / Non-Academic của menu 3, KPI / Tổng kết của khối Mid-Year; decision 0031 F1) | `components/ds/StatusTabs.tsx` (`className="px-0"` khi đứng ngoài khung danh sách) |
| Nút chọn dạng segmented, một cỡ chung (mục 4; decision 0031 F2) | tab: `components/ui/tabs.tsx` (kiểu mặc định); nhóm nút bấm chọn: `lib/segmented.ts` (`SEGMENT_TRACK`, `segmentItem`). Đổi cỡ thì sửa cả hai |
| Nút chỉ có icon: chữ hiện khi rê chuột và khi focus bàn phím (tooltip), cũng là `aria-label` (decision 0031 F4) | `components/ds/IconHintButton.tsx` (dựng trên `components/ui/tooltip.tsx`) |
| Bảng có cột đặt sẵn, `#`, phân trang | `components/ds/DataTable.tsx`, `components/ds/Pager.tsx` |
| Nhiều giá trị trong một ô (chip, +N) | `components/ds/ChipList.tsx` |
| Form trong drawer bên phải (tiêu đề, thân cuộn, chân dính đáy) | `components/ds/FormDrawer.tsx` |
| Danh sách trống | `components/ds/EmptyState.tsx` |
| Thẻ số liệu | `components/ds/StatCard.tsx` |
| Thẻ số bấm để lọc (decision 0024 B3) | `components/ds/FilterCards.tsx` |
| Bộ chọn đầu trang (chu kỳ, campus; decision 0024 B1) | `components/ds/HeaderSelect.tsx`, `components/ds/CycleSelect.tsx` |
| Cột, ô form, dòng chi tiết người / thời gian tạo, cập nhật (CR-015) | `components/ds/Stamps.tsx` (`stampColumns`, `StampCell`, `StampFields`), `lib/stamps.ts` (`stampText`, `fmtAt`), `lib/useStampFilter.ts` |
| Mô tả / Ghi chú có định dạng: soạn / đọc (CR-015) | `components/ds/RichTextEditor.tsx` (Tiptap), `components/ds/RichText.tsx`, `lib/richText.ts` (`plainText`) |
| Nút ← của trang chi tiết | `components/BackButton.tsx` (qua `PageHeader back`) |
| Ô chọn có nhãn trong bảng Bộ lọc (dựng trên `Select`, '' = "Tất cả") | `components/Pick.tsx` |
| Form: một ô có nhãn, lỗi, ghi chú | `components/ds/FormField.tsx` |
| Form: chọn một (danh sách ngắn) | `components/ui/select.tsx` (`Select`) |
| Form: chọn một trong danh sách dài, có ô tìm (chọn nhân viên) | `components/ds/Combobox.tsx` |
| Form: chọn nhiều (campus, role, chức danh), chip có × và "+N" | `components/ds/MultiSelect.tsx` |
| Form: ô nhiều dòng có bộ đếm ký tự (chữ thường, như mẫu nội dung thông báo) | `components/ds/CountedTextarea.tsx` |
| Form: kiểu ô bị khóa, placeholder của mã | `lib/field.ts` (`FIELD_DISABLED`, `CODE_PLACEHOLDER`) |
| Nút ⋮ cuối dòng bảng, thẻ, đầu trang chi tiết | `components/ds/RowActions.tsx` |
| Trường chỉ đọc của trang chi tiết (nhãn – giá trị) | `components/ds/FieldList.tsx` |
| Kết quả theo mức (CR-029, decision 0032): bảng KRA · Trọng số · Tự đánh giá · L1 đánh giá · Kết quả (mỗi ô một chip mức) và khối mức tổng: **nền sáng, viền và chữ Indigo đậm** (CR-029 vòng 3, decision 0032 F: BA lead chê khối đổ đặc của vòng 2, giữ kiểu bản 22 nhưng đậm hơn; ý của ảnh mẫu "Final Rating", không chép chữ / hình): viền 2 px Indigo đặc (`border-2 border-tertiary`), nền tint Indigo 10 % (`bg-tertiary/10`, gấp đôi bản 22, vẫn là nền sáng), không đổ đặc, không bóng; tiêu đề `text-base` đậm Indigo; mức to 36 px đậm Indigo + chip tên tiếng Việt của thang mức (viền 1,5 px Indigo, nền trắng, chữ Indigo); dòng hai bên + tỷ lệ chữ thường (`text-foreground`, mức hai bên đậm Indigo); ghi chú và icon Indigo. Đo trên server (1440 / 375 px): chữ Indigo 7,7 : 1, chip 9,9 : 1, dòng hai bên 13,2 : 1; chữ xám `muted-foreground` trên nền tint này chỉ còn khoảng 4,5 : 1 nên không dùng trong khối. Mọi mức do backend tính. Mid-Year dùng ở tab Tổng kết; Year-End dùng lại cho final rating (decision 0032 B3) | `components/rating/LevelResultTable.tsx`, `components/rating/LevelResultCard.tsx` (kiểu dữ liệu `data/levelResult.ts`) |
| Thanh thông báo: icon, tiêu đề đậm, nội dung nhiều dòng, nút X (`tone` info / warning / danger; CR-026) | `components/NoticeBanner.tsx` (màu ở `NOTICE_CLASS`, `lib/status.ts`) |
| Khung đóng / mở có chevron và `aria-expanded` (khung KRA, KPI ở drawer đánh giá; CR-026); `aside` = chữ / tag ở bên phải dòng tiêu đề, sát chevron (CR-028 vòng 2) | `components/ds/CollapseFrame.tsx` |
| Cặp nhãn ở trên, giá trị ở dưới (CR-026) | `components/ds/Labeled.tsx` |
| Chữ cắt sau 3 dòng, "Xem thêm / Thu gọn" chỉ khi chữ thật sự bị cắt (CR-026) | `components/ClampText.tsx` |
| Vòng focus của nút tự làm | `lib/focus.ts` (`FOCUS_RING`) |
| Đường dẫn | `components/Breadcrumb.tsx` |
| Chuyển động | `lib/motion.ts` (`useEnter`) |
| Bảng, nút, ô nhập, tab, hộp thoại (`dialog`), panel bên phải (`sheet`), công tắc (`switch`), menu xổ xuống, thông báo (`sonner`) | `components/ui/*` (shadcn) |
| Ngày, tên viết tắt, tìm không dấu | `lib/format.ts` (`fmt`, `initials`, `fold`) |

- **Thanh thông báo (`NoticeBanner`, CR-026, decision 0028 B7):**
  - Màu theo nghĩa, như màu status: xanh dương = thông tin / nhắc hạn (thanh "Hạn đánh giá Mid-Year"); hổ phách = cảnh báo; đỏ = lỗi / bị chặn. Màu không là dấu hiệu duy nhất: luôn có icon và chữ.
  - Có nút X (`aria-label="Đóng"`). Cách nhớ việc đã ẩn do màn hình quyết; ở Mid-Year và Year-End nhớ theo người + goal sheet + đợt trong `localStorage` (bọc try / catch) và đầu màn có nút "Xem hạn …" để hiện lại. Thanh hạn có ở mọi trường hợp (chu kỳ đang chạy, chu kỳ cũ, tab Mid-Year khi chu kỳ đã sang Year-End), **mỗi ý một dòng** (CR-030, decision 0033 B1, B2).
  - Mới áp ở màn Mid-Year (menu 3, 5, 6). Các dải ghi chú ở màn khác chưa đổi, chờ mục "Dọn giao diện cuối" ở `docs/PROGRESS.md`.
- **Bộ lọc, một kiểu cho cả hệ thống** (decision 0009 P2):
  - Thứ tự: bên trái là ô tìm → nút "Bộ lọc"; bên phải là nút chuyển cách xem (nếu có, như 7.1) → hành động chính (như "Tạo tài khoản" ở 8.3).
  - Mọi trường lọc nằm trong bảng của nút "Bộ lọc". Không bày ô chọn lọc ra ngoài.
  - Nút "Bộ lọc" hiện số lọc đang bật.
  - Mỗi lọc đang bật thành một chip "Tên: giá trị ×" dưới thanh, kèm "Xóa bộ lọc".
  - Chọn là lọc ngay, không có nút "Áp dụng".
  - Giá trị mặc định không tính là đang lọc. Ví dụ trạng thái mặc định Active ở 7.2 thì không hiện chip.
  - Trường lọc không dùng được ở cách xem hiện tại (Category ở 7.1 "Theo tổ chức") thì bị khóa, hiện "Tất cả" và không ra chip; lựa chọn cũ giữ lại cho lúc quay về cách xem kia.
  - Ô tìm không cần gõ dấu (`fold`); chữ mờ trong ô nói rõ tìm được theo gì.
  - Cách xem (7.1: "Theo tổ chức" / "Theo quan hệ báo cáo", xếp ngang / dọc) không phải bộ lọc; dùng nhóm nút bấm chọn, nằm ngoài nút "Bộ lọc".

## 8. Trạng thái của màn hình

- **Đang tải:** `Skeleton` đúng hình vùng sắp hiện. Không để trống trơn.
- **Không có dữ liệu:** `EmptyState`, một câu nói rõ vì sao và làm gì tiếp.
  - Ví dụ: "Không có người nào khớp. Thử bỏ bớt bộ lọc hoặc đổi từ khóa tìm."
- **Một ô không có giá trị** (ô bảng, giá trị ở trang chi tiết, thẻ): chỉ hiện "—" màu chữ phụ, không viết chữ gợi ý ("Chưa gắn", "Chưa có mô tả", "Chưa Apply"…) (decision 0018 B6). `FieldList`, `ChipList`, `RichText` tự hiện "—"; backend trả `null`, không trả câu.
- **Phần thay đổi cần duyệt** (trang yêu cầu, CR-018): hiện cả bản ghi, phần đổi đóng khung Indigo + chip "Có thay đổi", New ở trên, Old ở dưới đóng mở được; tab có phần đổi gắn chấm Indigo kèm chữ ẩn "(có thay đổi)". Không dùng Rose (nút, mục đang chọn), Emerald (thương hiệu) hay màu status (Amber = Waiting Approval) cho phần đổi.
- **Lỗi:** chữ đỏ ngay chỗ lỗi, nói chuyện gì xảy ra. Lấy câu chữ từ backend (`errorText`).
- **Xong:** thông báo nhỏ (`toast`) 3 - 5 giây, nói việc vừa làm.
  - Ví dụ: "Đã khóa tuan.lm.003@...".
- **Thao tác không quay lại được** (reset, xóa, khóa hàng loạt): hỏi lại bằng hộp thoại, nói rõ mất gì.

## 9. Form và chuyển động

- **Form** (mẫu sống: Design system → Hộp thoại, Công tắc và thao tác theo dòng, Trường chỉ đọc):
  - Nhãn nằm trên ô, không dùng chữ mờ trong ô thay cho nhãn. Nhãn xám, đậm 400; ô bắt buộc có dấu **\*** đỏ sau nhãn (`FormField required`). Chữ trong ô 15 px, đen (CR-014).
  - Ô nhiều dòng có bộ đếm ký tự ở góc dưới phải, giới hạn theo Data_Dictionary.
  - **Mô tả / Ghi chú** của mọi bản ghi (KRA, KPI, template, policy, chu kỳ, tài khoản) là `RichTextEditor` (CR-015 mục 4): thanh nút Đậm, Nghiêng, Gạch chân, Danh sách chấm, Danh sách số; bộ đếm đếm chữ người đọc thấy ("0 / 1000" ở KRA, "0 / 500" ở KPI). Không bắt buộc, trừ Mô tả KPI (Data_Dictionary).
  - **Người / thời gian tạo, cập nhật** (`StampFields`): 4 ô chỉ đọc cuối form, như ô mã; bản ghi mới ghi chữ mờ "Hệ thống tự ghi khi lưu" (`STAMP_PLACEHOLDER`).
  - Chọn nhiều: giá trị đã chọn hiện thành chip có dấu × trong ô, quá 2 chip thì "+N" (`MultiSelect`).
  - Thứ tự như UI mẫu: hàng các ô chỉ đọc (mã, version, status) chia đều; tên; các ô chọn; khung nhóm; mô tả; đáy drawer có "Hủy" và nút chính.
  - **Khung nhóm:** hàng lặp lại (KRA của template) và nhóm tham số (Year-End, cửa sổ điều chỉnh của policy; từng giai đoạn của chu kỳ) nằm trong khung nền phụ có viền (`rounded-xl border bg-muted/60 p-4`), tiêu đề khối 16 px. Mỗi hàng lặp cùng một lưới cột, nhãn trên ô ở mọi hàng; nút xóa hàng là nút icon thùng rác thẳng với ô; nút thêm hàng là nút viền "+ Thêm …" dưới các hàng; lời báo tổng (ví dụ "Tổng trọng số KRA phải đủ 100% để Publish, đang 80%") đỏ ngay trên nút thêm.
  - Ô mã hệ thống sinh chỉ có placeholder "Mã tự sinh sau khi lưu", không thêm dòng ghi chú quy ước mã (bớt chữ; quy ước ở tài liệu).
  - Lỗi nằm dưới ô, chữ đỏ, ô có `aria-invalid`.
  - Nút chính ở cuối form, ghi đúng hành động ("Lưu policy", "Gửi duyệt"), không ghi "Submit".
  - Nút xóa / reset dùng `variant="destructive"`, tách xa nút chính.
- **Mọi field của bản ghi đều là ô, kể cả field không ai nhập tay** (CR-010, BA lead 19/11/2026). Form tạo và form sửa của cùng bản ghi có cùng các ô, cùng thứ tự:
  - Mã do hệ thống sinh: ô bị khóa (`disabled`). Lúc tạo, placeholder "Mã tự sinh sau khi lưu" (`CODE_PLACEHOLDER`) và ghi chú quy ước mã; lúc sửa, hiện mã. Ví dụ "Mã policy" ở 8.1, "Mã chu kỳ" ở 8.2, "Username" ở 8.3.
  - Field hệ thống tính: ô bị khóa hiện số, ghi chú cách tính. Ví dụ "Tỷ lệ L1 (%)" = 100 - tỷ lệ self.
  - Field bị khóa theo giai đoạn hoặc cố định theo BR: ô bị khóa hiện giá trị, lý do ở dòng ghi chú dưới ô. Ví dụ "Năm đánh giá" khi sửa policy (BR-35.11); "Người nhận" ở 8.4.
  - Ô bị khóa: nền phụ, chữ phụ, viền nhạt, con trỏ "không được" (`FIELD_DISABLED`, áp cho `Input`, `Textarea`, `Select`, `MultiSelect`, `Combobox`). Không mờ cả ô (không dùng `opacity-50`), để vẫn đọc được giá trị.
- **Ô chọn trong form:** chọn một → `Select`; danh sách dài (hơn khoảng 10 dòng) → `Combobox` có ô tìm không dấu; chọn nhiều → `MultiSelect` (dropdown có checkbox trong danh sách). Không dùng `<select>` gốc của trình duyệt ở bất cứ đâu (form, bảng Bộ lọc, Demo tools) và không bày hàng checkbox ra form. Lựa chọn bị khóa ghi lý do ngay dưới tên lựa chọn.
- **Mọi form là drawer bên phải** (`FormDrawer`, decision 0013 A3, B4): tạo, sửa, clone của mọi bản ghi. Không form nào mở hộp giữa màn hình hay sang trang mới.
  - Trên: tiêu đề ghi đúng việc ("Tạo KPI", "Sửa TPL-DRAFT") và một câu mô tả. Giữa: các ô, cuộn được. Đáy (dính): "Hủy" rồi nút chính, căn phải.
  - Cỡ: `sm` khoảng 480 px (KRA, tài khoản, thông báo); `md` khoảng 720 px (KPI); `lg` khoảng 1040 px (template, rubric, policy, chu kỳ: nhiều ô ngày xếp 4 cột).
  - Form mở form con (template → "Tạo KPI mới") thì drawer con chồng lên drawer cha.
  - Xem nhanh một dòng mà không rời danh sách: cũng là drawer bên phải (`Sheet`). Ví dụ: panel người ở 7.1.
  - Hộp hỏi lại trước thao tác không quay lại được (Xóa, Publish, Revoke kèm lý do, Reset rubric) không phải form: vẫn là hộp xác nhận nhỏ giữa màn hình (`Dialog`).
  - **Ngoại lệ (decision 0015 B7):** luồng chọn nhiều bản ghi rồi nhập số ngay trên trang chi tiết là **popup lớn giữa màn hình** (`Dialog` `sm:max-w-6xl`, thân cuộn, chân dính đáy có tổng và nút). Hiện có: "Thêm KRA & KPI" của template, 2 bước (chọn KPI theo KRA có ô chọn → nhập trọng số, ← quay lại giữ lựa chọn). Xem rubric một KPI ("Xem") cũng là popup chỉ đọc.
- **Công tắc** (`ui/switch`): luôn có nhãn (`aria-label` nếu nằm trong bảng); chỉ bấm được khi backend cho (`allowed_actions`); đổi xong báo `toast`; backend từ chối thì công tắc về vị trí cũ (giá trị lấy lại từ backend). Ví dụ: PMS eligible ở tab Designation của 7.1.
- **Ô ngày:** `Input type="date"`. Ngày hiện ra ngoài ô (bảng, thông báo, trường chỉ đọc) luôn dạng dd/mm/yyyy (`fmt`). Ngày mặc định là ngày hệ thống (`me.today` của `useAuth`), không lấy đồng hồ máy.
- **Trường chỉ đọc:** trên trang chi tiết dùng `FieldList` (cặp nhãn – giá trị). Trong form dùng ô bị khóa (xem trên).
- **Chuyển động (GSAP, decision 0009 P5):**
  - Mọi chuyển động đi qua `lib/motion.ts`; không gọi `gsap` thẳng trong màn hình.
  - Cách dùng theo skill `gsap-react`:
    - `useGSAP(..., { scope: ref })`;
    - chỉ động `x`, `y`, `scale`, `autoAlpha`;
    - xong thì xóa style tạm (`clearProps`).
  - Đang dùng `useEnter`: hiện dần menu con, chip lọc. Dài 0.18 s, `power2.out`.
  - Rê chuột đổi màu / bóng bằng CSS 150 ms. Nút có phản hồi khi rê và khi bấm (dịch 1 px).
  - Ngoại lệ duy nhất về bố cục: khung app đổi độ rộng menu (264 ↔ 72 px) bằng CSS 200 ms, chỉ khi bấm nút thu gọn; tắt khi máy bật "giảm chuyển động". Không màn hình nào khác động thuộc tính bố cục.
  - Mở hộp thoại, popover, menu xổ xuống dùng hiệu ứng có sẵn của shadcn, khoảng 150 - 200 ms.
  - Máy bật "giảm chuyển động" thì không chạy gì: CSS ở `index.css`, GSAP ở `prefersReducedMotion()`.
  - Không: thẻ / dòng hiện dần khi cuộn, hiệu ứng tự lặp, parallax, nghiêng thẻ.
  - Chuyển động nối tiếp nhiều bước (ví dụ kéo thả thẻ ở Calibration Board, INC-8): dùng `gsap.timeline()`, ghi lý do vào CR.
- **Hiệu năng (CR-028, decision 0031 B6; số đo ở CR-028 mục 6):**
  - Demo chạy bản build (`Chạy Demo PMS.bat` build rồi `vite preview`); bản dev chậm hơn khoảng 6 lần khi gõ, chỉ dùng khi sửa code.
  - Mỗi màn hình mới thêm vào `main.tsx` bằng `lazy(() => import(...))`, không import thẳng.
  - Không dùng `backdrop-blur` hay `filter` trên lớp phủ toàn màn hình; thanh tiến độ chạy bằng `transform`, không đổi `width`.
  - Ô nhập trong drawer giữ state ở trang cha thì các phần nặng phía sau (bảng, drawer khác) dùng `memo` và hàm gọi lại `useCallback`; HTML có định dạng phân tích một lần (`useMemo`).

## 10. Checklist trước khi giao (người làm tự kiểm, reviewer đánh giá lại)

- [ ] Trang dùng `PageHeader` và một trong 4 khuôn ở mục 6; danh sách dùng `FilterBar`.
- [ ] Không có mã màu, cỡ chữ lẻ, bóng hay bo góc ngoài thang trong component mới.
- [ ] Status ở mọi nơi là `StatusBadge`; màu lấy từ `lib/status.ts`. Một dòng một trạng thái.
- [ ] Danh sách nằm trong `ListPanel` (tab status nếu có vòng đời, thanh công cụ, `DataTable` có `#` và độ rộng cột đặt sẵn, chân bảng phân trang); nút trong dòng chỉ là ⋮ (`RowActions`).
- [ ] Mọi form tạo / sửa / clone là `FormDrawer`; không còn trang `/new`, `/edit`; chữ trên nút theo mục 11.
- [ ] Chữ thường ≥ 4.5 : 1; viền ô nhập ≥ 3 : 1; vòng focus ≥ 3 : 1 (đo cả trên nút nền Rose). Kiểm bằng giá trị màu thật, đọc qua `getComputedStyle` trên server đang chạy.
- [ ] Mọi thứ bấm được có con trỏ tay và vòng focus khi dùng phím Tab; cao 40 px (ô, nút thường) hoặc 32 px (nút nhỏ); riêng chip lọc và nút chữ trong thanh lọc 28 px; không gì nhỏ hơn 24 x 24 px.
- [ ] Có đủ 4 trạng thái: đang tải, trống, lỗi, xong.
- [ ] Nhãn và giá trị nhìn ra ngay: nhãn xám đậm 400, giá trị đen (mục 3); ô bắt buộc có \*; ô nhiều dòng có bộ đếm; hàng lặp cùng lưới (mục 9, CR-014).
- [ ] Drawer, thẻ, trang chi tiết: một dòng một nhóm thông tin, nhãn trên giá trị, mỗi khối một khung `rounded-xl border` đệm 20 - 24 px, không nối thông tin khác loại bằng "·" (mục 4, CR-026).
- [ ] Thanh thông báo dùng `NoticeBanner`, màu theo nghĩa (mục 7), không viết mã màu trong component.
- [ ] Form: mọi field của bản ghi là ô (mã, field hệ thống tính, field bị khóa là ô `disabled` có ghi chú); chọn một là `Select` / `Combobox`, chọn nhiều là `MultiSelect`; không còn `<select>` gốc hay hàng checkbox (mục 9, CR-010).
- [ ] Bảng: mỗi ô một thông tin; cột đếm căn giữa; mã `font-mono`; mô tả trang tối đa một câu ngắn.
- [ ] Ở khổ 1440 x 900: dòng đầu của bảng chính không thấp hơn 330 px (380 px nếu danh sách nằm trong tab của trang).
- [ ] Ở cả 1440 x 900 và 1280 x 800 (laptop demo, menu mở rộng): trang không có thanh cuộn ngang (trừ org chart); khung bảng chỉ cuộn ngang khi cột không vừa, khi đó `#`, cột tên và cột Thao tác đứng yên, nút cuối dòng bấm được không cần cuộn (CR008_1 Q3, CR-016).
- [ ] Bảng: thứ tự cột kết thúc bằng Tạo, Cập nhật, Status, Thao tác; giá trị ngắn và tiêu đề cột không xuống dòng khi còn chỗ (CR-016).
- [ ] Không màu tím (trừ Manager Rated), không gradient, không hiện dần khi cuộn, không số liệu bịa.
- [ ] Đã chạy `design-critique` trên màn hình mới và sửa các điểm nó nêu, hoặc ghi lý do giữ.
- [ ] Danh sách có cột và bộ lọc Tạo / Cập nhật; form có 4 ô người / thời gian chỉ đọc; trang chi tiết có ←, dòng meta, dòng Tạo / Cập nhật lần cuối; Mô tả / Ghi chú là `RichTextEditor` (CR-015).
- [ ] Không thêm thư viện giao diện mới nếu chưa ghi lý do trong CR (Tiptap: CR-015 mục 4).

## 11. Từ ngữ thao tác (CR-013 mục 5, decision 0013 A7)

| Việc | Chữ trên nút / menu | Không dùng |
|---|---|---|
| Mở trang chi tiết | Xem chi tiết | |
| Tạo bản ghi | Tạo + tên bản ghi: Tạo KRA, Tạo KPI, Tạo template, Tạo policy, Tạo chu kỳ, Tạo tài khoản | |
| Sửa bất kỳ field nào (kể cả tên KRA, role của tài khoản) | Sửa; nút lưu trong drawer: Lưu + tên bản ghi | Đổi tên, Sửa role |
| Sao chép | Clone | |
| Xóa hẳn | Xóa | |
| Sang Active (KPI, chu kỳ) | Kích hoạt | |
| KPI sang Inactive | Hủy kích hoạt | Ngưng dùng |
| Template | Publish, Revoke | |
| Tài khoản (docx 8.3) | Khóa, Mở khóa | |
| Công tắc | Bật / Tắt | |
| Tiêu đề cột cuối của bảng (công tắc, ⋮) | Thao tác | Bật (CR-016) |

- Tên status giữ đúng docx (Draft, Active, Inactive, Published…). Lời báo lỗi của backend dùng cùng chữ.

## 12. Màn đánh giá Mid-Year (CR-025, decision 0027)

Áp cho menu 6, chi tiết menu 5 và tab Mid-Year của menu 3. Luật nghiệp vụ ở BR-16.5, 16.6, BR-47; làm theo mục 6 - 9 ở trên, thêm:

- **Đầu khối:** trên cùng là thanh hạn của tab đang xem (**"Hạn đánh giá Mid-Year"**, ở tab Year-End "Hạn tự đánh giá Year-End" / "Hạn đánh giá Year-End" của L1) khi đang mở (`NoticeBanner`, decision 0032 E2: đây là thông báo, đóng / mở lại tùy ý nên đứng trên mọi khung; chi tiết ở dưới). Có ở mọi trường hợp: chu kỳ đang chạy hay chu kỳ cũ (hạn đã qua chỉ ghi ngày), kể cả tab Mid-Year khi chu kỳ đã sang Year-End; mỗi ý một dòng; thanh Year-End có thêm dòng "Tỷ lệ tính điểm Year-End: Tự đánh giá 30% · L1 70% (Appraisal Policy của chu kỳ)", số đọc từ policy của chu kỳ (CR-030, decision 0033 B1, B2, C1). Đóng thanh thì khung đầu tiên là **"Tiến trình Mid-Year"** (`ReviewStepper`, CR-028 vòng 2, decision 0031 E6): khung `rounded-xl border` rộng hết khối, nhìn vào là biết đang ở bước nào. Ba bước "Tự đánh giá → L1 đánh giá → Hoàn tất" chia đều chiều ngang; mỗi bước một dấu tròn 36 px, dưới là tên bước 15 px đậm và một dòng ngày. Bốn kiểu bước: **xong** = dấu xanh lá có ✓, dòng "Đã Submit dd/mm/yyyy" (bước cuối "Đã đóng dd/mm/yyyy"); **đang chờ** = dấu Rose đặc có quầng Rose nhạt, chip Rose nhạt "Đang chờ", dòng hạn nhắc chữ đậm; **chưa tới** = dấu rỗng viền xám có số, tên chữ phụ; **đã đóng mà chưa Submit** (TS-31.1) = dấu xám viền đứt có "–", chip xám "Chưa Submit". Mid-Year đã đóng thì không bước nào "đang chờ". Đường nối giữa hai dấu dày 4 px, tô xanh lá khi bước trước đã xong (chạy bằng `transform` khi vừa Submit, tắt khi "giảm chuyển động"). Màu không là dấu hiệu duy nhất (luôn có chữ, dấu và chữ cho trình đọc màn hình). Thanh hạn `NoticeBanner` đứng trên khung bước (xanh dương, ba dòng hạn, nút X; đã ẩn thì có nút chỉ có icon lịch **"Xem hạn Mid-Year"** 44 x 44 px ngay bên phải nút chọn Mid-Year / Year-End, chữ chỉ hiện khi rê chuột / focus, `IconHintButton`, decision 0031 F4; các dòng chưa mở / đã khóa / cần làm nằm cuối thanh hạn, xem mục "Khung các bước và thanh hạn (CR-031)" dưới đây). Thứ tự này giống nhau ở menu 6, menu 5 và tab Mid-Year của menu 3. Dưới đó khối **"Tiến độ đánh giá"** của bên đang sửa, **rộng hết khối** (`RatingProgressCard`, CR-028, decision 0031 B1, F3; người chỉ xem không có): hai thẻ số `StatCard` cạnh nhau như thẻ ở menu 2.2, 3, 4 (CR-032 B1; hai thẻ cao bằng nhau, màn hẹp xếp dọc), mỗi thẻ nhãn, số to Indigo kèm chữ đơn vị nhỏ màu phụ ("3 / 11 KPI", "2 / 5 nhận xét"; thẻ hai tên "Nhận xét tổng kết"), một dòng gợi ý ("Còn 8 KPI chưa đánh giá", "Còn 3 nhận xét bắt buộc chưa điền", đủ thì "Đã đánh giá đủ KPI" / "Đã điền đủ Nhận xét tổng kết"; CR-030 B4: phần Tổng kết đếm bằng "nhận xét", không bằng "ô"). Không có thanh tiến độ, để khối này không giống khung các bước (CR-032). Nút **Comment** kèm `CountBadge` và nút **Submit** (Rose, `ConfirmBox`) nằm ở **hàng tiêu đề trang**, bên phải tiêu đề ("Đánh giá: …" của L1; menu 6 sau ô chọn chu kỳ), cùng dòng với tiêu đề (decision 0031 F3); tab Year-End đặt "Trao đổi với HR" (thay Comment) và Submit của nó vào đúng chỗ đó, nút "Xem hạn Year-End" cạnh nút chuyển (CR-030); màn hẹp thì xuống dòng dưới tiêu đề. Khối đặt hai nút này và nút "Xem hạn" vào chỗ trang chừa sẵn (`ReviewPhases`, `HeaderSlots` của `ReviewHeader`); tab Mid-Year của menu 3 (chỉ xem, tiêu đề là goal sheet) giữ nút Comment trong khối, bên phải. Submit bị từ chối: lỗi KPI tô đỏ dòng KPI; chỉ thiếu nhận xét tổng kết thì chuyển sang tab Tổng kết, lỗi đỏ dưới từng ô, tab có chấm đỏ.
- **Chọn giai đoạn và hai tab:** trên cùng (menu 5, 6) là nút chọn **Mid-Year / Year-End** (segmented, cỡ chung mục 4; `ReviewPhases`). Trong khối Mid-Year, tab "KPI" (số KPI trong badge) và "Tổng kết" là **hàng tab phụ như menu 3** (`StatusTabs`: chữ, badge, gạch chân Rose ở tab đang chọn, kẻ ngang dưới cả hàng; tab Tổng kết có chấm đỏ khi còn ô bắt buộc trống; decision 0031 F1).
- **Tab KPI:** `DataTable` dòng KRA (KRA + mã dưới tên · Trọng số · Số KPI · Tự đánh giá x / y · L1 đánh giá x / y · Comment), mở ra bảng KPI (`paged={false}`): KPI (tên, mã · trọng số) · Target · Achievement (Emp.) · Achievement (Manager) · Tự đánh giá · L1 đánh giá (chip mức) · Comment (`CountBadge` bấm mở tab Comment) · Thao tác (⋮: Đánh giá hoặc Xem chi tiết, Comment). Tên KPI, double-click dòng và ⋮ mở drawer. Từ 3 KRA trở xuống mở sẵn hết. Không có cột Tiến độ hay thanh progress ở hai bảng (CR-026). Submit bị chặn (BR-19.1, DR-18): dòng KPI tô đỏ nhạt (`DataTable rowClass`) kèm chữ "Thiếu mức" / "Cần nhận xét".
- **Drawer KPI** (`KpiDrawer`, rộng `sm:max-w-4xl` = 896 px, đệm thân `px-8 py-6`, trượt từ phải; CR-026): đầu = tên KPI + chip mã; hai tab "Đánh giá" (✓ xanh khi bên đang sửa đã đủ achievement, mức và nhận xét cần thiết) và "Comment" (kèm số). Thân tab Đánh giá, mỗi nhóm thông tin một dòng, nhãn trên giá trị:
  - **Khung KRA** (`CollapseFrame`, mặc định đóng): đóng ghi "KRA" và tên KRA chữ phụ; mở ra: tên KRA; mã (`font-mono`) và "Trọng số KRA" dạng pill; "Mô tả KRA" luôn có, nhãn trên giá trị (`RichText` trong `ClampText`, trống thì "—"; decision 0031 B7); "Số KPI".
  - **Khung KPI** (mặc định mở): dòng tiêu đề "KPI" có **tag loại KPI** bên phải, sát nút mở / thu gọn, thấy cả khi khung đóng (CR-028 vòng 2, decision 0031 E5; `KpiTypeTags` qua `CollapseFrame aside`): "Cộng dồn trong năm" (icon Σ, chỉ khi KPI cộng dồn) rồi "Automation" (icon tia sét) hoặc "Manual" (icon bút); tag cao 28 px, nền Indigo nhạt, viền Indigo nhạt, chữ Indigo 12 px đậm (≈ 8,4 : 1). Thân khung: tên 17 px đậm; mã │ "Trọng số trong KRA" (pill) │ "Trọng số hiệu lực"; mô tả KPI (`ClampText`, 3 dòng, "Xem thêm" chỉ khi bị cắt); vạch ngăn; khung **"Kết quả"** nền nhạt (`rounded-xl border bg-muted/40 p-5`, CR-028) gồm lưới Target | Achievement (Emp.) | Achievement (Manager) (ô của bên đang sửa là ô nhập), vạch ngăn, rồi khối **tiến độ** (`KpiProgress`, `progressView`; decision 0031 B8): một khuôn cho mọi loại KPI; chữ duy nhất là "Tiến độ" (KPI cộng dồn ở Mid-Year: "Tiến độ giữa năm", BR-17.6), không dùng "Progress" trong drawer; dòng đầu là chữ đó và con số 24 px Indigo bên phải (KPI Number: kết quả kèm đơn vị "4,2 điểm / 5", không có %, BR-17.1; KPI càng thấp càng tốt mà achievement 0: "Vượt mức"); thanh 12 px bố cục cố định theo phương án **A1 + A2** (CR-035 vòng 3): đoạn `0..75%` chiều ngang là thang `0..100%` (nền Indigo nhạt `bg-tertiary/10`, thanh Indigo `bg-tertiary`), vùng `75..100%` là vùng vượt `100..150%+` (viền nét đứt 1,5 px Emerald mờ ~45%, nền Emerald ~5%, thanh Emerald `--chart-2`; trên `150%` và ca `Lower`/achievement 0 `fill = 200` tô đầy vùng vượt, giữ số thật / "Vượt mức"), nhãn trục nhỏ `"0"`, `"100%"` (căn giữa dưới vạch `75%`, đổi sang Emerald đậm `text-chart-2 font-medium` khi đạt mốc) và `"150%+"` (11 px `text-muted-foreground`, ẩn ở biến thể `thin`); chính giữa vạch `75%` là nút tròn mốc mục tiêu 22 px (`TargetKnob`, A2: nền trắng + viền Mực 2,5 px khi `< 100%`, tô đặc Emerald + dấu ✓ trắng khi `>= 100%`; biến thể `thin` thu gọn thành vạch đứng 3 px); rê chuột hoặc focus bàn phím (`tabIndex=0`, `FOCUS_RING`) hiện cờ mục tiêu phía trên nút (A1: nền Mực / Emerald khi đạt, chữ trắng 11 px `"Mục tiêu · …"` hoặc `"Mốc giữa năm · …"` cho KPI cộng dồn ở Mid-Year, mũi nhọn chỉ xuống nút); nhãn **"Vượt mục tiêu"** nền Emerald nhạt `bg-brand/10`, chữ Emerald chỉ hiện khi `> 100%`; chuỗi chuyển động GSAP timeline (`lib/progressMotion.ts` qua `lib/motion.ts`: chạy Indigo → chạm mốc nảy + một vòng sóng → chạy vùng vượt → đếm số & hiện badge; chỉ dùng `transform`/`opacity`, tắt hẳn khi `prefers-reduced-motion: reduce`); ARIA `aria-valuemin="0"`, `aria-valuemax="200"`, `aria-valuenow=round(fill)`, giữ `aria-valuetext`; lưới nhãn trên giá trị cùng cột với lưới trên: "Tính theo", "So với target" (cộng dồn: "So với target cả năm"), "Mốc giữa năm (50% target)" kèm nhãn "Đạt mốc giữa năm" (xanh lá) / "Chưa đạt mốc giữa năm" (hổ phách), luôn có icon và chữ; dòng "Rubric đánh giá" Default / Customized (như màn template) kèm nút "Xem" mở rubric; vạch ngăn; rồi hai khối nền nhạt trong khung KPI, mỗi khối bo `rounded-xl`, đệm 20 px: **Tự đánh giá** (nền `muted`) và **L1 đánh giá** (nền `violet-50`).
  - **Mỗi khối đánh giá:** cột trái ~30% là tên khối và tình trạng ("Nháp" / "Đã Submit dd/mm/yyyy"); cột phải là pill mã mức + tên mức 16 px, mô tả mức ở dòng dưới, rồi "Tự nhận xét" (khối Tự đánh giá, decision 0031 B9) hoặc "Nhận xét" (khối L1) và "Tài liệu" (nhãn trên giá trị, trống thì "—"). Bên đang sửa: cột phải là ô chọn mức (chỉ các mức đang bật); ngay dưới ô là "Mức gợi ý: 3B · Meets Expectations" (DR-18; dòng này được dùng "·" vì là một nhóm), rồi nhận xét `CountedTextarea` 1.000 và tài liệu. Màn nhỏ: hai cột xếp thành một cột. Nhân viên chưa thấy phần L1 thì khối L1 ghi "L1 chưa đánh giá" (Mid-Year, BR-36.7); Year-End ghi "Hiện sau khi công bố".
  - Trạng thái đóng / mở của hai khung giữ nguyên khi bấm Trước / Sau; mở drawer lại thì về mặc định (KRA đóng, KPI mở).
  - Chân drawer: **‹ Trước · KPI 2 / 10 · Sau ›** theo thứ tự bảng, Hủy và Lưu (chỉ Đóng khi không sửa được). Lưu gửi đúng một dòng KPI, toast "Đã lưu nháp {mã}"; **Lưu không bao giờ mờ**, lưu nháp dở như cũ (ô bắt buộc chỉ kiểm khi Submit); không có gì để lưu thì không làm gì (CR-030, decision 0033 B3, C4). Ô Mức luôn hiện đúng bản nháp của KPI đang mở (select luôn controlled, `''` = "Chọn mức"); KPI chưa có mức mà có mức gợi ý thì ô hiện sẵn mức gợi ý, chỉ Lưu mới lưu mức đó (decision 0033 D1). Trước / Sau khi có thay đổi chưa lưu: tự lưu đúng cái đang hiện rồi mới chuyển; lưu lỗi thì đứng lại; chỉ có mức gợi ý hiện sẵn thì không lưu. Đóng hoặc Hủy khi có thay đổi: `ConfirmBox` "Bỏ thay đổi chưa lưu?". Không có tag Individual KPI.
- **Tab Tổng kết** (CR-028, decision 0031 B2 - B4): hai khung xếp dọc "Tự đánh giá" và "L1 đánh giá" (`SummarySideCard`). Đầu khung: thanh màu dọc (Tự đánh giá Indigo, L1 tím như khối L1), avatar, tên khối, dưới là tên người (kèm "làm thay cho …"), bên phải tình trạng ("Nháp" / "Đã Submit dd/mm/yyyy") và "Đã điền n / 5 nhận xét" (đỏ khi bên đang sửa còn thiếu; CR-030 B4). Thân: 5 ô (`SummaryField`), **mỗi ô một dòng**, ô vuông nhỏ có icon Indigo bên trái, nhãn trên giá trị; bên sửa được là `CountedTextarea` 1.000 có dấu \* (bắt buộc khi Submit; lưu nháp vẫn được khi còn trống); bên chỉ xem là chữ trên nền nhạt ("—" khi trống); rồi Tài liệu; chân khung "Lưu lần cuối … bởi …" và nút Lưu (không mờ, CR-030). Bên chưa được thấy là một dòng lý do. Year-End dùng lại tab: ô 5 là "Kế hoạch năm tới", cả 5 bắt buộc khi Submit (BR-47.5, CR-030). Dưới đó **"Kết quả Mid-Year"** (CR-029, decision 0032; BR-47.4, chỉ tham khảo, BR-33.2): bảng `#` · KRA · Trọng số · Tự đánh giá · L1 đánh giá · Kết quả, mỗi ô một chip mức KRA (`LevelResultTable`, khóa `#` + KRA khi màn hẹp cuộn khung); dưới bảng khối "Mức tổng Mid-Year" (`LevelResultCard`, nền tint Indigo nhạt, viền 2 px Indigo đặc, giữa; CR-029 vòng 3): tiêu đề Indigo đậm, mức to 36 px chữ Indigo kèm chip tên tiếng Việt của thang mức viền Indigo nền trắng (Rating_Scale "Nhãn (VN)", vd "Đạt kỳ vọng"), dòng "Tự đánh giá 3A · L1 đánh giá 3A · Tỷ lệ 30 : 70" (chỉ phần người xem được thấy), ghi chú "Chỉ để tham khảo, không tính vào final rating"; chưa đủ hai bên thì "Có kết quả khi cả hai bên đã Submit". Không hiện số lẻ. Year-End có khối riêng "Kết quả Year-End" đọc theo thứ tự tính (CR-031, decision 0034 B4; thay khuôn của CR-030 / 0033 C3), xem mục "Khung các bước và thanh hạn (CR-031)".
- **Khung các bước và thanh hạn (CR-031, decision 0034 B0 - B5):** mỗi loại thông tin một chỗ: thanh hạn = mốc ngày và cái gì đã khóa; khung các bước = goal sheet đang ở bước nào (gồm cờ thiếu / chưa hoàn tất); tab Tổng kết = điểm và kết quả. Không còn dải chữ xám dưới khung bước, không còn chip cờ riêng.
  - **Khung các bước** (`ReviewStepper`) vẽ đúng `steps` backend gửi (`services/rating/steps.py`: key, title, state, warn, chip, note, link), không tự tính. Mid-Year 3 bước (… → Hoàn tất: xong khi Mid-Year đã đóng, "Đã đóng 31/07/2026"; cờ BR-43.4 thành "Đã đóng 31/07/2026 · chưa hoàn tất" chữ đỏ có icon cảnh báo), Year-End 4 bước: Tự đánh giá → L1 đánh giá → Chuẩn hóa ("Corporate HR đang chuẩn hóa" / "Đã chuẩn hóa") → Công bố ("Đã công bố 12/12/2025" + nút chữ "Xem kết quả" mở tab Tổng kết và đưa tới khối "Kết quả Year-End"). Thêm hai kiểu bước: **thiếu** (missed + warn: dấu tròn hổ phách có "!", chip hổ phách "Quá hạn" / "Thiếu L1 rating", dòng đỏ có icon: "Quá hạn 06/11/2026 · tính 5B mọi KPI", "Quá hạn tối đa 15/12/2026") và **bỏ qua** (skipped: dấu tròn nét đứt nhạt, không số, chữ phụ "Không vào chuẩn hóa"). Màu lấy từ bảng màu trạng thái (hổ phách = cảnh báo), không màu mới.
  - **Thanh hạn**: các dòng ngày (`deadlineLines`) rồi `notice_lines` của backend (`services/rating/notice_lines.py`): dòng **lock** có icon ổ khóa (`Lock`, aria-hidden, chữ vẫn đủ nghĩa) như "Mid-Year đã đóng ngày 31/07/2026: đánh giá đã khóa", "Comment đã khóa từ 01/10/2026 (mở Year-End): chỉ xem", "Tự đánh giá Year-End đã đóng ngày 31/10/2026", "Đánh giá Year-End của L1 đã đóng sau 15/12/2026"; dòng **open** ("Mid-Year mở từ 01/06/2026", "Comment mở tới hết 30/09/2026"); dòng **action** (nộp mục tiêu trước, goal sheet Exception) làm thanh đổi sang hổ phách (`notice_tone` = warning). Tiêu đề thanh và nút "Xem hạn …" giữ như cũ (0034 C2).
  - **Kết quả Year-End** (`components/yearend/YearEndResult.tsx`): (1) bảng theo KRA gộp điểm và mức (`YearEndKraTable`: # · KRA · Trọng số · Tự đánh giá · L1 đánh giá · Kết quả; L1 / HR: điểm 4 số lẻ + chip mức; nhân viên: chỉ chip; bên chưa được thấy ghi như bảng KPI); (2) thẻ điểm tổng nối mũi tên (`ScoreTotals`: Tự đánh giá tổng → L1 đánh giá tổng → "Trước chuẩn hóa (20 : 80)" nổi hơn; nhân viên sau publish chỉ 2 thẻ đầu; màn hẹp xếp dọc, mũi tên quay xuống) và dòng "Điểm tổng cộng từ số lẻ …" (chỉ khi có điểm); (3) thẻ Final rating ở cuối (`FinalRatingCard`, dùng lại `LevelResultCard` với `sides={false}` và slot con): "Sau chuẩn hóa, công bố …"; L1 / HR có nút "Xem chi tiết chuẩn hóa" (aria-expanded, aria-controls) mở ngay trong thẻ: mức của pool, chỉnh riêng + lý do (nếu có), "Điểm sau chuẩn hóa: 6.3720 × (1 − 5%) = 6.0534 → 3A"; nhân viên không nút, không %, chỉ câu "Đã điều chỉnh khi chuẩn hóa" khi có. Trước publish: thẻ khung nét đứt "Có sau khi chuẩn hóa và công bố" (nhân viên "Hiện sau khi công bố"); thiếu L1 rating của pool đã publish: thanh cảnh báo "Chưa có kết quả: thiếu L1 rating". Thẻ "Kết quả cuối cùng" ở đầu khối đã bỏ.
- **Comment kiểu mạng xã hội** (`CommentItem`, `CommentList`, `CommentThread`, `CommentComposer`, `CommentFiles`, `PickedFiles`, `ReactionBar`): avatar tròn 2 chữ cái, tên đậm, vai trò (+ "Làm thay cho …"), bong bóng xám (của mình `primary/5`), mọi thứ canh trái. Dưới bong bóng: "Cảm xúc" (mở 5 biểu tượng 👍 ❤️ 👏 😮 😢, có `aria-label`), "Trả lời", giờ. Góc bong bóng: tối đa 3 biểu tượng nhiều nhất + tổng, bấm xem ai thả gì. Cây tối đa 4 tầng (gốc + 3 tầng trả lời, CR-026): mỗi tầng thụt 40 px, avatar mọi tầng cùng cỡ 32 px; đường kẻ dọc 2 px màu `border` đi từ avatar câu cha xuống avatar câu con cuối, mỗi câu con có một nét cong nối vào avatar; câu trả lời một câu ở tầng 3 nằm ở tầng 3 và có dòng chữ phụ "trả lời {tên}" phía trên nội dung (không phải gắn tên); từ 4 câu trả lời thì thu gọn "Xem n câu trả lời", áp ở từng tầng; ô trả lời mở ngay dưới câu được trả lời, có dòng "Đang trả lời {tên} ×". Bong bóng đệm 12 - 16 px, giữa các comment cách 20 px; dòng 1 là tên (đậm) và vai trò, giờ ở mép phải; file ở dưới nội dung: ảnh thành lưới ảnh nhỏ cao tối đa 160 px (bấm mở ảnh to trong dialog), file khác là chip tải về. Ô viết dính đáy khung (CR-028, decision 0031 B5): avatar; một khung `rounded-2xl` nền nhạt bao ô chữ tự giãn, file đã chọn và hàng công cụ (nút icon "Ảnh" (JPG / PNG), "Tệp", số file, số chữ "0 / 1000"); nút **Gửi** nằm ngoài khung bên phải, màu Rose; Ctrl / Cmd + Enter cũng gửi; file đã chọn hiện thành chip hoặc ảnh nhỏ có nút ×, kèm số đếm "2/5 file"; số file, dung lượng, loại file kiểm ngay ở giao diện, báo lý do như backend (BR-16.7). Cũ trên, mới dưới, mở ra cuộn xuống cuối. Comment đóng (BR-16.4): không có ô viết, nút Trả lời, nút Cảm xúc; ghi lý do của backend.
- **Drawer "Comment"** (nút đầu trang, rộng `sm:max-w-3xl` = 768 px, CR-026): tiêu đề + tổng; bộ lọc `Select` Tất cả / Comment chung / từng KPI (mã · tên · số); mỗi comment gốc của KPI có chip mã KPI, bấm thì đóng drawer này và mở drawer KPI ở tab Comment; ô viết gửi vào KPI đang lọc, hoặc Comment chung (ghi "Gửi vào Comment chung") khi lọc Tất cả hoặc Chung.
- **Từ ngữ:** "đánh giá", không "chấm" (decision 0027 B3); cột "Tự đánh giá", "L1 đánh giá", không "MY".

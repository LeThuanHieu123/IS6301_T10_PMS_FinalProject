# 0019 - Màu nút thao tác quan trọng; số đếm là badge; version chỉ có khi publish; "Global Version áp dụng"; Cơ sở áp dụng để trống | 24/11/2026 | Đã chốt

Bối cảnh: BA lead xem CR-018 sau review CR018_1 / CR018_2 (24/11/2026), góp thêm 5 ý và trả lời câu Q1 của reviewer. Ý A3 khác xlsx bản 18 (Template.version bắt buộc, TPL-DRAFT Version = 1), nên mình hỏi lại trước khi làm; BA lead chốt cùng ngày (A6, A7).

## A. Lời gốc của BA lead (24/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Màu nút | > ""revoke" hoặc "đề xuất thay đổi" là critical action -> bro nên đổi màu các nút này accordingly, đừng để thuần trắng như hiện tại" | B1 |
| A2 | Cơ sở áp dụng mặc định (Q1 của CR018_1) | > "ý #2 -> chốt để trống campus mà ko chọn sẵn -> để hr tự select" | B2 |
| A3 | Version | > "về template version -> chỉ ghi nhận & hiển thị khi đã publish -> bro lưu ý update cái này" | B3 |
| A4 | Số đếm | > "nav tab như attached image khi view số lượng applicable campuses của 1 template vẫn phải dùng tag / badge -> phải consistent across entire system nha bro, tui nhắc nhiều lần gòi" (ảnh: tab "Campus (5)" ở trang TPL-TCH) | B4 |
| A5 | Version nền | > "giải thích cho tui giữa "version" vs "version nền" mà bro đang use có ý nghĩa gì vậy do tui hơi confused" | B5 |
| A6 | Trả lời câu hỏi version | > "Sửa cả xlsx (Recommended)" (Draft chưa publish thì version trống; publish lần đầu v1; publish lại sau Revoke cộng 1; sửa Data_Dictionary Template.version, Template_Library TPL-DRAFT) | B3 |
| A7 | Trả lời câu hỏi Version nền | > "chốt như option 1 but đổi term thành "Global Version áp dụng" dễ hiểu hơn và bổ sung giải thích này vào trong file docx / xlsx nhé" | B5 |
| A8 | Stamp | > "còn lại đã ổn -> sau khi bro explain & sửa theo những feedback của tui thì stamp đi nhé" · "phát hiện conflict or unclear thì consult tui ngay" | C |

## B. Quyết định

### B1. Màu nút thao tác quan trọng (A1) - giao diện
- Nút ở đầu trang cho thao tác nghiệp vụ không để nút viền trắng.
- Thao tác chính tô Rose (nút chính): **Đề xuất thay đổi** (Campus HR).
- Thao tác rút / hủy / từ chối dùng kiểu `destructive` (nền đỏ nhạt, chữ đỏ, như nút xóa / khóa ở chuẩn UI mục 2): **Revoke** (Corporate HR), **Từ chối** yêu cầu (Corporate HR), **Withdraw** yêu cầu (Campus HR). Màu này khớp nút xác nhận trong hộp Revoke và drawer Từ chối.
- Nút viền chỉ còn cho thao tác phụ: Hủy, Bộ lọc, Sửa rubric, Thêm KRA & KPI.

### B2. Cơ sở áp dụng để trống khi tạo template (A2) - giao diện
- Drawer "Tạo template" để trống ô Cơ sở áp dụng; Corporate HR tự chọn. Quên chọn thì Publish bị chặn: "Chọn ít nhất một campus ở Cơ sở áp dụng" (BR-38.6). Khớp decision 0018 B1.1 ("Draft để trống được").

### B3. Version chỉ có khi publish (A3, A6) - đổi xlsx
- Template Draft chưa publish lần nào: version **trống**, giao diện hiện "—" (dòng Version ở tab Thông tin) hoặc không hiện (dòng dưới tiêu đề, dòng dưới tên ở danh sách).
- Publish lần đầu: v1. Publish lại sau Revoke: cộng 1. Template Revoked đang sửa vẫn hiện version đã publish gần nhất (đã là rule BR-38.6).
- Ví dụ: Corporate HR tạo TPL-01 (Draft): chưa có version; publish ngày 05/01: v1. TPL-TCH revoke rồi publish lại: v2.
- xlsx: Data_Dictionary `Template.version` không bắt buộc ("có khi publish lần đầu = 1; tăng 1 mỗi lần publish lại sau Revoke; Draft chưa publish thì trống"); Template_Library TPL-DRAFT cột Version để trống.

### B4. Số đếm luôn là badge (A4) - giao diện
- Mọi số đếm cạnh tên tab hoặc tiêu đề mục là badge tròn nhỏ (như số ở tab status của danh sách), không viết "(5)" trong chữ.
  - Ví dụ: tab "Campus" + badge 5 ở trang template; "KPI" ở trang KRA; "Template dùng KPI" ở trang KPI; "Chu kỳ đã chốt" ở trang policy; "Tóm tắt thay đổi" ở trang yêu cầu; "Thay đổi" ở drawer version mới.
- Một component chung (`CountBadge`) cho mọi chỗ.
- Màu badge: xám khi thường; Rose nhạt ở tab đang chọn; vàng khi có việc chờ (tab Yêu cầu sửa đổi).

### B5. "Global Version áp dụng" (A5, A7) - đổi nhãn + giải thích ở docx / xlsx
- **Version** = số lần bản gốc (global) được Corporate HR publish: TPL-TCH v1; revoke rồi publish lại là v2.
- **Global Version áp dụng** (trước gọi "Version nền") = version bản gốc mà bản của một campus, hoặc một yêu cầu, đang dựa vào.
  - Ví dụ: TPL-TCH đã lên v2 nhưng C02 chưa xử lý, nên C02 vẫn dùng v1 + phần riêng; Global Version áp dụng của C02 là v1.
  - Ví dụ: REQ-005 gửi lúc bản gốc còn v1, nên Global Version áp dụng của REQ-005 là v1.
- Giao diện: mọi nhãn "Version nền" đổi thành "Global Version áp dụng".
- docx: thêm 2 dòng thuật ngữ (Version, Global Version áp dụng).
- xlsx: Data_Dictionary `Template.version`, `Campus Template.base_version`, `Campus Request.base_version` ghi giải thích này.

## C. Stamp drift
- BA lead cho stamp sau khi sửa xong các ý trên (A8). Stamp từng mục (`--stamp <ref> --reason`), không `--stamp-all`.

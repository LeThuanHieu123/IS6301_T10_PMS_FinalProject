# 0022 - Một nút Apply ở campus, template ở campus theo chu kỳ, duyệt xong vẫn bấm Apply, nhắc nộp mục tiêu | 27/11/2026 | Đã chốt

Bối cảnh: BA lead đọc lại 6 câu hỏi của INC-5 và chỉ ra 2 chỗ tui hiểu lệch:
- INC-5 có nút Apply riêng ở menu 3;
- template ở campus chưa theo chu kỳ.

Chi tiết lời gốc, 2 màn mẫu và tác động ở `docs/change_requests/CR-020.md`, `CR-021.md`. Quyết định này thay decision 0020 B3, 0021 B3, và một phần 0020 B2, 0021 B1 (mục B6).

## A. Lời gốc của BA lead (27/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Luồng Apply | > "campus hr click apply template là system phải tự auto match & assign goal sheet gòi (ko hề có chuyện 2 luồng apply riêng biệt bro ơi là bro) --> cái menu 3 về employee goal setting chỉ để cho campus hr review và manual re assign những trường hợp trùng thôi bro (ai thiếu thì campus hr có thể nhìn thấy và system auto notify ngược về cho cả corp hr và campus hr)" | B1, B4 |
| A2 | Câu 6 (nhắc nộp mục tiêu) | > "câu 6 tui theo đề xuất của bro là bổ sung thêm nhé (nó là CR do sai sót của tui ha ha)" | B5 |
| A3 | Template của campus còn New (ví dụ 2 thủ thư TPL-009 ở C03) | > "Chỉ là chưa giao (Recommended)" | B1 |
| A4 | Template ở campus theo chu kỳ | > "library ko hề bị ràng buộc bởi cycle ở tầng global -> nên đối với case này thì khi campus hr apply thì vẫn phải cảnh báo nhiều template trùng cho goal sheet của 1 employee và cần manual re assign lại (tức campus hr khi apply lại là apply within current cycle) -> đây là lý do tại sao nên đưa bộ lọc chu kỳ ra làm bộ lọc chủ đạo" · "khi activate appraisal policy và next appraisal cycle -> những library nào còn hoạt động thì tự về new at next cycle in campus level" | B2, B3 |
| A5 | Duyệt yêu cầu | > "corp hr duyệt yêu cầu thì là approved thôi bro -> campus hr vẫn phải click apply trên approved template chứ" | B2 |
| A6 | Màn hình | > "đừng nhét chung version và status với nhau -> phải consistent với các UI còn lại như tui hay remind chứ --> đưa sample UI cho bro tham khảo để hiểu thêm, làm tương tự or đề xuất cách hiển thị phù hợp hơn chứ ko phải replicate blindly nhé bro" | B3 |
| A7 | Chu kỳ mới bắt đầu từ bản nào | > Chọn "(2) mang bản của campus năm trước sang": "bro nên nhớ bản global và campus vẫn có thể tách biệt nhau khi campus hr có thể make local edit (then submit for approval) OR có thể ko lựa chọn update theo latest ver từ global --> nên chọn theo cách (2) thuận tiện hơn đối với campus hr (bắt đầu từ bản local đã được duyệt và dùng ở previous cycle as long as bản global vẫn đang là published)" | B2 |
| A8 | Thẻ số menu 3 (bỏ Rejected / Accepted của ảnh mẫu) | > "về câu 2 tui đồng ý nhé" | B3 |
| A9 | Status sau khi Apply bản đã duyệt | > "Applied (Recommended)" | B2 |
| A10 | Báo Campus HR khi yêu cầu được duyệt | > "Thêm thông báo" | B5 |
| A11 | Cách hiểu ở CR-020 mục A (một nút Apply, rà cả campus, menu 3 theo nhân viên, template ở campus theo chu kỳ) | > "còn lại okay" | B1 - B3 |

## B. Quyết định

### B1. Một nút Apply ở 2.2; hệ thống tự giao (SP2 → SP3)
- Nút Apply của Campus HR ở menu 2.2 (template ở campus, trong chu kỳ đang chọn) là "Apply Template Library to Employee" của SP2. Quyền: PM-13 (Campus HR X, campus mình).
- **Bấm Apply** thì bản đang dùng của template ở campus trong chu kỳ đó đổi, status thành **Applied**, và hệ thống giao ngay (SP3, Automatically Assign Goal):
  - người chưa có goal sheet của chu kỳ, hoặc đang Exception: khớp đúng một template có bản đang dùng thì sang **Assigned**, báo nhân viên (GOAL_ASSIGNED);
  - goal sheet đã giao của template đó: áp lại khi mục tiêu đổi, trong cửa sổ điều chỉnh (BR-39.4, decision 0021 B2 giữ nguyên).
- Mỗi lần Apply, hệ thống **rà cả campus trong chu kỳ** (người đủ điều kiện BR-13.1, tới hết ngày đóng Mid-Year):
  - **Khớp từ 2 template trở lên** (Published, có chức danh, có campus trong Cơ sở áp dụng, template ở campus không Revoked; kể cả template campus chưa Apply): Exception **"trùng template"**. Campus HR giao lại thủ công ở menu 3 (BR-14.1).
  - **Chức danh không nằm trong template nào ở campus:** Exception **"chưa có template"**, báo **Corporate HR và Campus HR của campus** (NO_TEMPLATE, BR-14.2).
  - **Khớp đúng một template mà template đó ở campus chưa có bản đang dùng** (New, Waiting Approval, Approved, Rejected, chưa Apply lần nào trong chu kỳ): **chưa giao**. Không goal sheet, không Exception, không thông báo. Menu 3 vẫn hiện dòng người đó với template "—". Campus Apply template đó thì người đó được giao ngay.
    - Ví dụ: 14/01 C03 Apply TPL-TCH: giáo viên C03 Assigned. 2 thủ thư thuộc TPL-009 (ở C03 còn New) chưa giao. Ngày C03 Apply TPL-009 thì 2 thủ thư Assigned.
- **Hộp xác nhận Apply** báo trước:
  - số người sẽ được giao;
  - số người trùng template (vào Exception, giao lại ở menu 3);
  - số goal sheet phải Submit lại và hạn Submit lại (BR-39.5).
- **Menu 3 không có nút Apply.** Hệ thống tự giao người vào giữa chu kỳ (BR-13.2, gồm người đủ điều kiện sau lần giao đầu, ví dụ tài khoản được mở khóa) như cũ.

### B2. Template ở campus theo chu kỳ; duyệt xong vẫn bấm Apply
- **Bản gốc (Corporate HR) không gắn chu kỳ** (BR-40.6): nội dung, version, publish, revoke, xóa như cũ.
- **Template ở campus là bản ghi theo chu kỳ** (template + campus + chu kỳ). Mỗi chu kỳ có status, bản đang dùng và yêu cầu sửa đổi riêng. Chu kỳ Closed chỉ xem.
- **Kích hoạt chu kỳ (chốt policy):** mọi template đang **Published** có campus trong Cơ sở áp dụng tự có bản ghi **New** trong chu kỳ đó.
  - Bản ghi New **mang sang bản đang dùng của chu kỳ trước** của campus (bản campus đã duyệt và đã dùng: version bản gốc làm nền + phần riêng đã duyệt) làm điểm bắt đầu. Bản mang sang chưa phải bản đang dùng của chu kỳ mới; Campus HR bấm Apply mới dùng.
  - Chu kỳ trước chưa có bản đang dùng thì bắt đầu từ bản gốc mới nhất.
  - Bản gốc mới hơn bản mang sang thì item khác có icon. Campus chọn Theo / Giữ như khi có version mới (BR-40.3 - BR-40.5).
  - **Ví dụ:** C02 năm 2026 Apply TPL-TCH v1 + rubric COM-01 riêng (REQ-001). Ngày C02 kích hoạt CYC-2027, TPL-TCH ở C02 là New và mang sẵn v1 + rubric COM-01.
    - Bấm Apply là dùng lại, không cần duyệt.
    - Nếu Corporate HR đã publish v2 sửa COM-01 thì C02 thấy icon ở COM-01: Theo thì Apply ngay, Giữ thì gửi duyệt.
- **Corporate HR publish (lần đầu hoặc version mới) lúc campus có chu kỳ đang chạy:** template ở campus về New trong chu kỳ mới nhất đang chạy của campus. Bản đang dùng giữ hiệu lực tới khi campus xử lý (BR-40.3), như cũ.
- **Corporate HR revoke:** template ở mọi campus thành Revoked trong các chu kỳ đang chạy. Chu kỳ Closed giữ lịch sử.
- **Corporate HR duyệt yêu cầu:** template ở campus thành **Approved** (= đã duyệt, chờ Campus HR bấm Apply). Bản đang dùng chưa đổi, hệ thống báo Campus HR (B5).
  - **Campus HR bấm Apply trên template Approved:** bản đang dùng = bản đã duyệt, status thành **Applied**, hệ thống giao / áp lại (B1).
- **Status template ở campus:**
  - **Applied** = campus đang dùng bản đã Apply, nguyên bản gốc hoặc có phần riêng đã duyệt.
  - **Approved** = đã duyệt, chờ Apply.
  - Bỏ đường New → Approved ("theo hết version mới mà còn phần đã duyệt": nay là Apply, thành Applied).
- **Ngày khóa** (BR-39.6, BR-39.7) tính theo chu kỳ, như cũ.
  - Template Approved mà tới ngày khóa chưa Apply thì giữ Approved, không Apply được nữa trong chu kỳ đó, không mang sang chu kỳ sau (chu kỳ sau mang bản đang dùng).
  - Corporate HR publish version mới khi template ở campus đang Approved (chưa Apply): về New. Yêu cầu đã duyệt giữ ở lịch sử. Campus xử lý version mới như thường.
- **Dữ liệu mẫu (Local_Config_CR):**
  - REQ-001 (duyệt 10/01) và REQ-003 (duyệt 14/01): Campus HR C02, C04 bấm Apply ngày 14/01, cùng ngày các campus Apply template khác. TPL-TCH ở C02 và TPL-AST ở C04 là **Applied** (có phần riêng).
  - Goal sheet 2026 giao ngày 14/01 lúc Apply.

### B3. Màn hình (tham khảo 2 màn mẫu, theo chuẩn UI của prototype)
- **Bộ chọn chu kỳ** ở đầu trang là bộ lọc chủ đạo của 2.2 (phần template ở campus, tab Yêu cầu sửa đổi) và menu 3:
  - Campus HR thấy các chu kỳ của campus mình, mặc định chu kỳ mới nhất đang chạy.
  - Corporate HR chọn theo năm (chu kỳ năm đó của mọi campus).
  - Employee, L1 thấy các năm có goal sheet.
- **Nhóm chức danh Academic / Non-Academic:** tab có badge số (theo Employee Category của chức danh) ở 2.2 và menu 3.
- **2.2, cột riêng:** Status là badge, "Global Version áp dụng" là một cột. **Không gộp version vào status** (A6).
- **Menu 3:**
  - Danh sách theo **nhân viên** của chu kỳ: người đủ điều kiện (kể cả người chưa giao), cộng người đã có goal sheet.
  - Thẻ số: **Tất cả nhân viên / Chưa giao - Trùng / Assigned / Đã nộp mục tiêu** (A8). Không có Rejected / Accepted, vì quy trình không có bước nhân viên chấp nhận hay từ chối mục tiêu.
  - Cột template đang giao: "—" khi chưa giao, có dấu cảnh báo khi trùng.
  - Ô chọn ở các dòng trùng mà người xem được giao lại, nút **"Giao lại template"**.
  - Employee, L1 chỉ thấy phạm vi của mình.
- **Không chép** tên người, tên trường hay dữ liệu của ảnh mẫu.

### B4. Báo "chưa có template" (BR-14.2, BR-32.2)
- NO_TEMPLATE gửi Corporate HR (campus phụ trách; không ai phụ trách thì mọi Corporate HR) **và Campus HR của campus**.
- Goal sheet của Campus HR thì không gửi chính người đó.

### B5. Danh mục thông báo 8.4: 18 → 20 loại
- **GOAL_SUBMIT_REMINDER "Nhắc nộp mục tiêu"** (CR-021):
  - loại nhắc, tính từ hạn nộp mục tiêu của từng goal sheet;
  - gửi nhân viên còn Assigned chưa nộp;
  - lịch mặc định −3, 0, +7, +14; không gửi sau ngày đóng Mid-Year;
  - goal sheet đang bị áp lại (có hạn Submit lại) dùng RESUBMIT_OVERDUE, không nhắc trùng;
  - ví dụ: EMP-022 (hạn 28/02) nhận chuông 25/02, 28/02, 07/03, 14/03.
- **REQUEST_APPROVED "Yêu cầu được duyệt"** (A10):
  - sự kiện, gửi Campus HR của campus khi Corporate HR duyệt;
  - nội dung nhắc bấm Apply ở 2.2. Ví dụ ngày 10/01: "Yêu cầu REQ-001 (TPL-TCH) đã được duyệt. Bấm Apply ở menu 2.2 để dùng bản đã duyệt".
- Thay decision 0021 B3. DR-33 "18 loại" thành "20 loại".

### B6. Thay các chỗ đã chốt trước
- **Decision 0020 B2:** goal sheet 2026 giao lúc campus Apply ngày 14/01 (S-CAMPUS2026), không còn bước menu 3 ngày 15/01. 46 người nộp từ 02/02 tới 27/02; EMP-022, EMP-031, EMP-032 chưa nộp tới 28/02, giữ nguyên.
- **Decision 0020 B3:** thay bằng B1 "chưa giao".
- **Decision 0021 B1:** goal sheet về Exception "chưa có template" sau khi xóa template. Nó hết Exception khi campus Apply một template khớp ở 2.2 (không còn "bấm Apply ở menu 3").
- **Decision 0021 B3:** thay bằng B5.

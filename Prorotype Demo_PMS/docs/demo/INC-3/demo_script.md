# Kịch bản demo INC-3 KRA - KPI Library và template bản gốc (5 - 10 phút)

Cho BA lead xem sau increment INC-3. Menu 2.1, 2.2 (phía Corporate HR; phần của campus là INC-4).

## Chuẩn bị (1 phút)
- Double-click `Chạy Demo PMS.bat`: cửa sổ đen hiện log backend `[BE]` (mỗi lần gọi API một dòng) và frontend `[FE]`; trình duyệt tự mở http://localhost:5173. Xem từ xa: bản xem web (artifact, chỉ xem).
- Demo tools → **Reset demo**: ngày hệ thống 01/01/2026; có sẵn 9 KRA, 24 KPI, 8 template **ở Draft** (7 template của Template_Library + TPL-DRAFT; docs v20 bỏ TPL-LDR vì Principal, Vice Principal không được đánh giá), rubric như sheet Rubric_Custom.
  - Vì sao Draft: Template_Library ghi ngày publish **05/01/2026**, sau ngày bắt đầu demo. Muốn thấy 7 template Published như sheet thì chạy scenario **`S-TPL2026`** (mục 4).
- Đăng nhập Corporate HR **Phạm Đức Long (EMP-004)**, người publish 7 template trong sheet.

## 1. 2.1 KRA - KPI Library (2 phút)
- **2. Appraisal Parameter Library → KRA - KPI Library** (bố trí theo UI mẫu, CR-013): bảng **9 KRA · 24 KPI**, KRA-01 mở sẵn, các KPI hiện thành thẻ 2 cột ngay dưới KRA; bấm mũi tên đầu dòng để mở / thu. Không có trọng số (BR-03.1). Mở KRA-07: thẻ OPS-02 ghi Chiều tốt **↓ Lower** (càng thấp càng tốt). Mọi thao tác nằm ở nút **⋮** của dòng / thẻ; status là badge.
- **Tạo / Cập nhật (CR-015):** bảng KRA có 2 cột **Tạo**, **Cập nhật** (ngày, dưới là giờ · người: 15/12/2025 · 08:00 · Bùi Thị Thảo); **Bộ lọc** có Người tạo, Tháng tạo, Người cập nhật, Tháng cập nhật.
- **TS-29.2:** nút viền **Tạo KPI** trên thanh công cụ (bên trái Tạo KRA, CR-015): ô KRA để trống "Chọn KRA" → KRA-03, tên bất kỳ, cách đo **Number**, Cộng dồn trong năm **Y**, target 4 → **Tạo KPI**: báo dưới ô "Chỉ KPI cách đo Percentage được cộng dồn" (BR-42.3). Đổi về N → tạo được, mã **COM-05** (tiền tố của KRA-03 + số tiếp theo, DR-44), status Draft.
- **TS-29.3:** **Tạo KPI** → KRA-07, cách đo **Number**, chiều tốt **Lower**, target 2 → **Tạo KPI**: báo dưới ô "Chiều tốt" "KPI cách đo Number chỉ có chiều tốt Higher" (BR-42.4). Đổi cách đo sang Percentage → tạo được, mã **OPS-04**.
- **Tạo KRA** (nút trên thanh công cụ, drawer): nhập tên và **Mô tả** có định dạng (thử Đậm, Danh sách chấm; đếm "n / 1000"); 4 ô người / thời gian ghi "Hệ thống tự ghi khi lưu" → mã **KRA-10**, status Active, cột Tạo / Cập nhật ghi ngày hệ thống · Phạm Đức Long. Bấm tên KRA-10: trang KRA mới (←, tab Thông tin có mô tả đúng định dạng, tab KPI); bấm **←** về danh sách.
- **Bật / tắt KRA, KPI (CR-014 mục 1):** mở **ACA-06** (Inactive, target 80) → **Kích hoạt**: ACA-06 thành Active, có nút **Hủy kích hoạt**. Ở danh sách, **⋮** của dòng **KRA-08** → **Hủy kích hoạt** → badge Inactive → **⋮ → Kích hoạt** lại. Sau `S-TPL2026`, ⋮ của KRA-01 ghi lý do không hủy kích hoạt được (ACA-01 nằm trong 4 template Published).

## 2. Tạo template (2 phút)
- **Designation Based Template Library**: tab status kèm số đếm (Tất cả, Draft, Published, Revoked), bảng có chip chức danh, badge status, nút ⋮ → **Tạo template** (drawer rộng):
  - Form theo UI mẫu (CR-014): hàng Mã / Version / Status, **Tên template \***, chức danh hiện chip có × (vd DES-FAC), khung xám KRA - KPI, **Mô tả** đếm "0 / 1500". Nút viền **+ Thêm KRA** → KRA-07 (hàng KRA | Trọng số KRA | thùng rác) → **+ Thêm KPI** chỉ liệt kê KPI Active của KRA-07 (BR-01.1) → chọn OPS-03.
  - **TS-19.1:** bấm **Tạo template** khi chưa nhập trọng số: báo "Bắt buộc nhập trọng số (được nhập 0%)" dưới ô (BR-02.1).
  - Nhập KRA-07 = 100, OPS-03 = 0; **Tạo KPI mới** (drawer thứ hai chồng lên drawer template, cùng các ô của form KPI) → trọng số 100: ô "Hiệu lực" tự tính 100 (BR-03.2).
  - **Tạo template** → mở trang **TPL-01**, Draft. Tab **KRA & KPI**: 2 thẻ số, bảng KRA như 2.1; thẻ KPI mới (OPS-04) ở Draft, nút ⋮ của thẻ có **Kích hoạt**; nút Publish tắt kèm lý do "KPI chưa Active" cho tới khi kích hoạt.
- **TS-03.1:** tab **Rubric**: mỗi KPI có 10 mức Default; KPI Number (OPS-03, target 4.2) có range = % × target, 1A "Từ 5.46 điểm / 5 trở lên" (BR-05.1). KRA không có rubric.

## 3. Rubric và trọng số của template mẫu (2 phút)
- **TS-04.1:** mở **TPL-TCH** (đang Draft) → Rubric → **ACA-01** (Customized: description theo chuẩn giảng dạy) → **Sửa rubric** → đổi description mức 2A → **Lưu rubric**: vẫn Customized, có description mới. **Reset To Default → Chỉ achievement range**: vẫn Customized, giữ description vừa sửa. **Reset To Default → Cả range và description**: về Default (BR-07.1).
  - Ví dụ phụ: **ACA-02** đang Default → sửa from 1A thành 125 → **Lưu rubric**: thành Customized, to của 1B tự thành 125 (BR-06.1, BR-08.1).
- **TS-05.1 (CR-011, rubric chung):** mở **TPL-AST** → Rubric → **Rubric chung** (Customized: nới range, 1A tắt). Dòng ghi: KPI còn Default đổi theo "ACA-02, COM-02, COM-03, VB-04"; KPI đã sửa riêng "ACA-01, COM-01, VB-01, VB-02, VB-03".
  - **Sửa rubric chung** → đổi from 1B thành 112 → **Lưu rubric**: bấm ACA-02, COM-02, COM-03, VB-04: 1A "Đã tắt · range gộp vào 1B", 1B "Gồm cả range của 1A: Từ 112% trở lên", vẫn Default · theo rubric chung (BR-06.1, BR-09.1).
  - Bấm **ACA-01**: giữ nguyên rubric riêng (1A "Từ 130% trở lên"), vì đã sửa description theo chuẩn giảng dạy từ trước. **Reset To Default → Chỉ achievement range** trên ACA-01: range về rubric chung (1A tắt, 1B từ 112%), description riêng giữ nguyên (BR-07.1).
  - **Rubric chung → Reset To Default → Cả range và description**: rubric chung về thang 10 mức; 4 KPI còn Default về lại 1A từ 130%.
  - Thử from của 2B lớn hơn 2A: báo dưới ô "From phải nhỏ hơn hoặc bằng from của 2A…" (BR-08.1).
- **Thêm KRA & KPI (CR-015 mục 7):** mở **TPL-DRAFT** → tab KRA & KPI: thẻ "Số KPI (tổng trọng số KRA)" ghi **3 (80%)** màu đỏ. Thẻ OPS-01 → **Xem**: popup rubric 10 mức. **Thêm KRA & KPI** → popup lớn → mở **KRA-08 Financial Discipline** → chọn **FIN-02** → **Tiếp: nhập trọng số** → KRA-08 = 20, FIN-02 = 100 (tổng KRA thành 100%) → **Xác nhận thêm**: thẻ thành **4 (100%)**. (Bỏ bước này nếu muốn chạy TS-06.1, TS-25.1 ngay sau: reset demo.)
- **TS-06.1:** mở **TPL-DRAFT** → **⋮ → Sửa** (drawer): dòng "Tổng trọng số KRA: 80% (cần 100% để Publish)" tô đỏ → **Lưu template** lưu được (DR-03); nút **Publish** tắt, dòng đỏ "Chưa publish được: Tổng trọng số KRA 80%, cần 100%".
- Lưu ý khi đổi target KPI Number ở 2.1 lúc template còn Draft / Revoked: rubric còn mặc định cả 10 mức thì tính lại theo target mới; rubric đã sửa range giữ nguyên số (vd COM-01 target 4.2 → 3: TPL-TCH vẫn ghi 3A "đúng 4.2"), Corporate HR tự sửa nếu muốn (review G4.3).
- **TS-25.1:** **⋮ → Sửa** TPL-DRAFT, KRA-07 = 90 → Lưu → **Publish** (hỏi lại) → Published v1, tab Campus có 5 campus **New** → **Revoke** (bắt buộc lý do) → Revoked, 5 campus Revoked → **⋮ → Xóa** → mất khỏi danh sách (BR-38.7).

## 4. Template Published, khóa KPI, Campus HR (2 phút)
- Demo tools → **Scenario `S-TPL2026`**: 02/01 mở 5 chu kỳ 2026, 05/01 EMP-004 publish 7 template v1 (đúng Template_Library). Đăng nhập lại EMP-004.
- 2.2: không có bộ chọn chu kỳ (bản gốc không gắn chu kỳ, decision 0024 B2); thẻ số **Tất cả template / Academic / Non-Academic** bấm để lọc; 7 template Published v1, ngày 05/01/2026, người publish Phạm Đức Long; TPL-DRAFT vẫn Draft. Template Published chỉ còn nút **Revoke** (BR-38.2).
- **TS-29.1:** 2.1 → **ACA-01**: nút **Hủy kích hoạt** tắt kèm lý do; **⋮ → Sửa** (drawer): target, cách đo, chiều tốt, cộng dồn, Auto Rating là ô khóa, ghi "KPI đang nằm trong template Published: TPL-AST, TPL-COOR, TPL-SRT, TPL-TCH" (BR-42.2); tên, mô tả vẫn sửa được.
- Revoke **TPL-TCH** (lý do) → sửa trọng số KRA-01 / KRA-02 → **Publish** thành **v2**: mọi campus về New, version nền vẫn v1 (BR-38.6, BR-40.3); tab **History** có v1, dòng Revoke kèm lý do, v2 với Old → New.
- Đổi người dùng → Campus HR C01 **Quách Thị Phương (EMP-027)**: 2.1 chỉ thấy 22 KPI Active, không có nút tạo, thẻ KPI chỉ có ⋮ → Xem chi tiết; 2.2 chỉ thấy template Published / Revoked với **status của C01**, không thấy TPL-DRAFT (DR-04).

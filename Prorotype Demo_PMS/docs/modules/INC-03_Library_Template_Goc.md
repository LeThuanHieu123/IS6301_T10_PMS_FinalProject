# INC-03 Appraisal Parameter Library: KRA - KPI và template bản gốc (menu 2.1, 2.2 phía Corporate HR)

- **Nguồn:** docx 4.3 (SP1), 5.2 A - B, 6.2 - 6.4 (thang, rubric, trọng số), 7.1 (quy ước mã); xlsx KRA, KPI_Library, Rating_Scale, Template_Library, Template_KRA, Template_KPI, Rubric_Custom, Menu_Structure (2.1, 2.2); BR-01 - BR-09, BR-38, BR-42; DR-03, DR-04, DR-05, DR-20, DR-44.
- **Phụ thuộc:** INC-1 (Corporate HR, Campus HR, designation, campus); INC-2 (scenario `S-CYC2026`, mã do hệ thống sinh `core/codes.py`).
- **Trạng thái brief:** sẵn sàng (DoR) ngày 19/11/2026. Giao diện theo `docs/design/06_UI_Standard.md` (khuôn L cho danh sách, khuôn T cho chi tiết; form theo mục 9).
- **Tài khoản dùng trong TS:** Corporate HR EMP-004 `long.pd.004` (Template_Library: người publish 8 template ngày 05/01/2026; TS-03 - TS-06, TS-19, TS-25, TS-29); Campus HR C01 EMP-027 `phuong.qt.027` (TS-29.1 "Campus HR mở ACA-01").

## Màn hình
1. **2.1 KRA - KPI Library** (Corporate HR tạo, sửa; Campus HR chỉ xem KPI Active, Menu_Structure 2.1; PM-04)
   - Trang danh sách (khuôn L của CR-013, bố trí theo UI mẫu; decision 0012 A2, 0013 A1; không tách tab KRA / KPI):
     - **Bảng KRA** trong khung trắng: nút mở / thu | # | Mã KRA | Tên KRA (mở trang KRA) | Số KPI | Status (badge) | **Tạo** | **Cập nhật** (CR-015 mục 3) | ⋮ (Xem chi tiết, Sửa, Kích hoạt / Hủy kích hoạt theo `allowed_actions`; bị chặn thì lý do nằm trong menu). Mặc định mở KRA đầu tiên.
     - **Mở một KRA** thì ngay dưới dòng đó hiện các **thẻ KPI, 2 thẻ mỗi hàng**: tên KPI (mở trang chi tiết), badge status, ⋮ (Xem chi tiết, Sửa, Kích hoạt / Hủy kích hoạt theo `allowed_actions`); mô tả 2 dòng; 6 ô: Mã KPI, Target (kèm đơn vị), Cách đo, Chiều tốt (Higher / Lower kèm mũi tên), Cộng dồn, Auto Rating; dòng cuối "Tạo … · Cập nhật …". Cuối phần mở: nút **"Tạo KPI"** cho KRA đó (KRA điền sẵn, vẫn đổi được). KRA chưa có KPI: "Chưa có KPI nào trong KRA này".
     - Thanh công cụ: tìm mã / tên KRA hoặc KPI (khớp KRA thì hiện cả KRA đó); "Bộ lọc" có Status KPI, Cách đo, Auto Rating, Người tạo, Tháng tạo, Người cập nhật, Tháng cập nhật; đang tìm / lọc thì KRA không có KPI khớp bị ẩn, KRA còn lại tự mở. Bên phải: nút viền **"Tạo KPI"** (ô KRA để trống, người dùng chọn KRA Active; CR-015 mục 2) rồi nút **"Tạo KRA"**.
   - **Tạo KRA / Sửa KRA** (drawer vừa): mã khóa "Mã tự sinh sau khi lưu", status khóa (KRA mới ở Active; đổi bằng Kích hoạt / Hủy kích hoạt), tên \*, **Mô tả** có định dạng (đếm "0 / 1000", không bắt buộc), 4 ô khóa người / thời gian tạo, cập nhật (CR-015).
   - **Chi tiết KRA** (khuôn T, CR-015 mục 5): ←, tên, badge, nút Kích hoạt / Hủy kích hoạt, ⋮ Sửa; tab **Thông tin** (mã, tên, mô tả, status, tạo, cập nhật lần cuối) và tab **KPI** (thẻ KPI như 2.1).
   - **Tạo KPI / Sửa KPI** (drawer vừa, form mục 9): Mã KPI (khóa), KRA (Select; khi sửa thì khóa), Tên, Mô tả (có định dạng, bắt buộc, đếm "0 / 500"), Đơn vị, Cách đo, Chiều tốt, Cộng dồn trong năm, Target, Auto Rating, Nguồn dữ liệu, Status (khóa: Draft khi tạo), người / thời gian tạo, cập nhật (khóa). Tạo xong thì đóng drawer, thẻ KPI mới hiện dưới KRA của nó.
   - **Chi tiết KPI** (khuôn T): ← (CR-015), dòng "mã | KRA (mở trang KRA) | Cập nhật lần cuối"; đầu trang có nút đổi status hợp với status hiện tại (Draft / Inactive: "Kích hoạt"; Active: "Hủy kích hoạt"; bị chặn thì nút tắt kèm lý do) và ⋮ (Sửa → drawer); tab **Thông tin** (`FieldList`), tab **Template dùng KPI**. KPI đang nằm trong template Published: 5 ô target, cách đo, chiều tốt, cộng dồn, Auto Rating bị khóa trong drawer, dưới ô ghi các template đó (BR-42.2).
2. **2.2 Designation Based Template Library** (bản gốc; Corporate HR làm; Campus HR chỉ xem; PM-05, PM-06, PM-08)
   - **Danh sách** (khuôn L của CR-013, bố trí theo UI mẫu): tab status kèm số đếm (Tất cả, Draft, Published, Revoked); thanh công cụ: tìm mã / tên, "Bộ lọc" (Chức danh), nút "Tạo template"; bảng # | Template (tên, dưới là mã · version · số KRA · số KPI) | Chức danh áp dụng (chip, +N) | Ngày publish | Status (badge) | Tạo | Cập nhật | ⋮ (Xem chi tiết, Sửa, Xóa theo `allowed_actions`); chân bảng phân trang.
     - Corporate HR thấy mọi template; Campus HR chỉ thấy template Published và Revoked (DR-04), cột Status là status của campus mình (Menu_Structure, bảng phạm vi theo role). Tab "Chờ duyệt" của Corporate HR làm ở INC-4.
   - **Tạo template / Sửa template** (drawer rộng, cùng một form, bố trí theo UI mẫu, CR-014 mục 3; tạo xong mở trang chi tiết):
     - một hàng 3 ô khóa chia đều: Mã ("Mã tự sinh sau khi lưu"), Version, Status; Tên template \*; Chức danh áp dụng (`MultiSelect` chip có ×, chức danh PMS eligible);
     - **khung KRA - KPI** (nền phụ, viền): mỗi KRA một hàng cùng lưới: KRA \* (Select; khóa khi đã có KPI) | Trọng số KRA (%) \* | nút thùng rác;
     - dưới mỗi KRA: bảng KPI cùng cột cho mọi KRA (KPI: tên, mã, badge status; Cách đo; Target kèm đơn vị; Trọng số trong KRA (%) \*; ô khóa "Hiệu lực (%)" hệ thống tính; nút thùng rác); "+ Thêm KPI" (chỉ KPI Active của KRA đó, BR-01.1); "Tạo KPI mới" (drawer thứ hai chồng lên, KRA khóa theo hàng); tổng KPI trong KRA (đỏ khi khác 100% và KRA > 0%);
     - cuối khung: lời báo đỏ "Tổng trọng số KRA phải đủ 100% để Publish (đang …)" (DR-03) và nút viền "+ Thêm KRA" (chỉ KRA Active chưa có trong template);
     - **Mô tả** (có định dạng, đếm "0 / 1500"; field prototype thêm, decision 0014 B4, 0015 B4); 4 ô khóa người / thời gian tạo, cập nhật;
     - nút "Lưu template" (lưu được khi tổng chưa đủ, DR-03). Hai người cùng sửa: người lưu sau bị chặn, được báo tải lại (DR-05).
   - **Chi tiết template** (khuôn T), đầu trang: ←, tên + badge status, dòng "mã | Version | Publish ngày bởi người | Cập nhật lần cuối"; nút theo `allowed_actions`: Publish (tắt kèm lý do khi chưa đủ điều kiện) hoặc Revoke (hộp xác nhận bắt buộc lý do), rồi ⋮ (Sửa → drawer, Xóa). 5 tab:
     - **Thông tin:** `FieldList` như UI mẫu (nhãn xám bên trái, giá trị bên phải): mã, tên, chức danh áp dụng (chip), mô tả, version, status (badge), publish bởi / ngày, revoke bởi / lúc / lý do, đã có goal sheet được Submit.
     - **KRA & KPI** (CR-015 mục 6, 7): 2 thẻ số "Số KRA" và "Số KPI (tổng trọng số KRA)" (đỏ khi khác 100%, DR-03); ô tìm; bảng KRA giống 2.1 (Mã, Tên, Số KPI, Trọng số KRA dạng viên tròn); mở KRA ra tổng KPI của KRA (đỏ khi khác 100%, trừ KRA 0%) và thẻ KPI 2 cột: Mã, Trọng số trong KRA, Target, Trọng số hiệu lực, Cách đo, Auto Rating, dòng Rubric (theo rubric chung / đã sửa riêng) với nút **Xem** (popup 10 mức, chỉ đọc); ⋮ của thẻ: Xem chi tiết, Kích hoạt (KPI Draft). Nút viền **Thêm KRA & KPI** (Corporate HR, Draft / Revoked) mở popup lớn 2 bước: chọn KPI Active theo KRA Active (KPI đã có: chọn sẵn, tắt) → nhập trọng số KRA và KPI (target chỉ đọc) → Xác nhận thêm (lưu như Sửa).
     - **Rubric:** bên trái "Rubric chung" (của template, CR-011) rồi từng KPI; bảng 10 mức bên phải (mức, điểm, nhãn, Enable Rating, achievement range, description; mức tắt ghi "gộp vào <mức>"; status Default / Customized). Template Draft / Revoked: "Sửa rubric" (drawer rộng 10 mức: bật / tắt, from, to tự lấy theo from của mức kế trên, description), "Sửa rubric chung" (cùng drawer, range theo %; lưu thì KPI còn Default đổi theo), "Reset To Default" (chỉ range / chỉ description / cả hai, hỏi lại trước khi làm).
     - **Campus:** status của từng campus và Global Version áp dụng (Campus HR chỉ thấy campus mình); chưa publish thì ghi chưa có campus nào nhận.
     - **History:** mỗi version đã publish một dòng (ngày, người, phần đổi so với version trước, New / Old) và các sự kiện tạo, revoke (lý do).

## API
- `GET /api/kras`, `POST /api/kras`, `PUT /api/kras/{code}`.
- `GET /api/kpis`, `GET /api/kpis/{code}`, `POST /api/kpis`, `POST /api/kpis/check` (chỉ kiểm, không lưu: drawer "Tạo KPI mới" trong template), `PUT /api/kpis/{code}`, `POST /api/kpis/{code}/activate`, `POST /api/kpis/{code}/inactivate`.
- `GET /api/templates`, `GET /api/templates/{code}`, `GET /api/templates/{code}/history`, `POST /api/templates` (thông tin + KRA - KPI + KPI mới), `PUT /api/templates/{code}` (cùng thân, kèm `revision`), `DELETE /api/templates/{code}?revision=`.
- `PUT /api/templates/{code}/rubrics/{kpi}`, `PUT /api/templates/{code}/rubric`, `POST /api/templates/{code}/rubric/reset` (rubric chung, CR-011), `POST /api/templates/{code}/rubrics/{kpi}/reset`, `POST /api/templates/{code}/publish`, `POST /api/templates/{code}/revoke`: mọi lệnh ghi kèm `revision` (DR-05).
- Mọi chi tiết và mỗi dòng danh sách trả `allowed_actions`; chặn theo BR thì trả thêm `blocked` {hành động: lý do}. Lỗi khi lưu trả `fields` để form báo dưới từng ô.

## Dữ liệu
- Bảng mới (migration INC-3): `kra`, `kpi`, `rating_scale`, `template`, `template_designation` (bảng nối của `designation_codes`), `template_kra_line`, `template_kpi_line`, `rubric_line`, `template_version`, `campus_template` (không có `current_snapshot_id`, INC-4 thêm cùng `campus_snapshot`).
- Trọng số lưu theo % (30 = 30%); trọng số hiệu lực = trọng số KRA × trọng số KPI ÷ 100 (ACA-03 trong TPL-TCH: 35 × 60 ÷ 100 = 21).
- Mỗi version publish chụp `template_version.content` (KRA, KPI, trọng số 2 tầng, thuộc tính KPI lúc publish: target, đơn vị, cách đo, chiều tốt, cộng dồn, Auto Rating, rubric 10 mức), không bao giờ sửa (design 02 mục 3). Campus HR xem bản gốc theo version đã publish mới nhất, không thấy phần Corporate HR đang sửa lúc Revoked.

## Acceptance criteria
- **AC-1 Dữ liệu mẫu (CR-001 dòng 1, lớp L2):** reset-demo (01/01/2026) nạp từ xlsx:
  - 9 KRA; 24 KPI đúng thuộc tính KPI_Library (22 Active, COM-04 Draft, ACA-06 Inactive; 5 KPI cộng dồn Y: ACA-05, COM-03, ADM-01, FIN-01, OPS-02); thang 10 mức của Rating_Scale;
  - 9 template (8 template của Template_Library + TPL-DRAFT) ở **Draft**, version 1, đúng chức danh áp dụng; 40 dòng KRA, 80 dòng KPI, trọng số của Template_KRA / Template_KPI (8 template đủ 2 tầng 100%, TPL-DRAFT tổng KRA 80%);
  - rubric chung của 9 template (90 dòng, CR-011): Rating_Scale, riêng TPL-AST theo dòng "Rubric chung TPL-AST" của Rubric_Custom (nới range, 1A tắt), Customized;
  - rubric 10 mức cho mỗi dòng KPI (800 dòng): mặc định lấy từ rubric chung của template (KPI Number: % × target), trừ 41 dòng KPI của Rubric_Custom phạm vi Global (ACA-01 ở 4 template, ACA-03 ở 4, COM-01 ở 6, OPS-03 ở 3, VB-01, VB-02, VB-03 ở 8) là Customized; ACA-02, COM-02, COM-03, VB-04 của TPL-AST là Default, theo rubric chung (1A tắt); đúng cột Rubric của Template_KPI.
  - Template chưa Published ở ngày reset, vì Template_Library ghi ngày publish 05/01/2026 (sau ngày bắt đầu demo). Scenario **`S-TPL2026`** (05/01/2026): chạy `S-CYC2026` rồi Corporate HR EMP-004 publish 8 template qua lớp nghiệp vụ, ra đúng Template_Library: 8 Published v1, người publish EMP-004, ngày 05/01/2026; mỗi template có 5 dòng campus status New; TPL-DRAFT vẫn Draft. INC-4, INC-5 bắt đầu từ scenario này. Bản campus của sheet Local_Config_CR (REQ-001 - REQ-005) nạp ở INC-4.
- **AC-2 Quyền (PM-04 - PM-08, DR-04):** Corporate HR làm mọi thao tác; Campus HR chỉ xem: 2.1 chỉ KPI Active (22 KPI; mở COM-04 thì 403), 2.2 chỉ template Published / Revoked (mở TPL-DRAFT thì 403 `DR-04`), không có nút sửa, gọi API ghi thì 403; L1, Employee không thấy menu 2 và gọi API thì 403.
- **AC-3 KPI (BR-42, DR-44, TS-29):**
  - tạo KPI: status Draft; mã theo tiền tố của KPI có mã nhỏ nhất trong cùng KRA + số lớn nhất của tiền tố đó + 1 (KPI mới trong KRA-04 → COM-05; KRA mới chưa có KPI → KPI-01); KRA mới → KRA-10;
  - kiểm khi lưu, báo dưới từng ô: tên, mô tả, target bắt buộc; target > 0; Automation thì bắt buộc nguồn dữ liệu; Cộng dồn trong năm = Y với KPI Number thì bị chặn (BR-42.3, TS-29.2); chiều tốt Lower với KPI Number thì bị chặn, đổi sang Percentage thì lưu được (BR-42.4, TS-29.3);
  - KPI nằm trong template Published (sau `S-TPL2026`): sửa target ACA-01 80 → 85 bị chặn, Hủy kích hoạt bị chặn, câu báo liệt kê TPL-AST, TPL-COOR, TPL-SRT, TPL-TCH; vẫn sửa được tên, mô tả, đơn vị, nguồn dữ liệu (BR-42.2, TS-29.1);
  - Kích hoạt: Draft → Active và Inactive → Active (bật / tắt thường, decision 0014 B2); Hủy kích hoạt: Active → Inactive khi không nằm trong template Published nào. KRA: Kích hoạt / Hủy kích hoạt như vậy (CR-014 mục 1).
- **AC-4 Tạo và sửa template (BR-01 - BR-04, DR-03, DR-20, TS-03.1, TS-19.1, TS-06.1):**
  - tạo template: mã TPL-01 (TPL-<số tiếp theo, 2 chữ số>), status Draft, version 1; mỗi dòng KPI có rubric 10 mức Default, KRA không có rubric;
  - danh sách "Thêm KPI" chỉ có KPI Active của KRA đó; lưu dòng KPI Draft / Inactive mới thêm thì bị chặn (BR-01.1);
  - trọng số bắt buộc nhập, lớn hơn 0 tới 100%, tối đa 2 chữ số lẻ, nhập 0% cho KRA hay KPI bị chặn khi lưu, cả lưu Draft (BR-02.1, DR-10, tài liệu v26); tổng chưa đủ vẫn lưu được (DR-03), màn hình tô đỏ tổng chưa đủ; mọi KRA kiểm tổng KPI bên trong (BR-02.4);
  - KPI tạo ngay trong template vào library ở status Draft, không có trọng số trong library (BR-03.3), có rubric Default trong template; trọng số hiệu lực hệ thống tự tính (BR-03.2);
  - chức danh áp dụng lưu ở template, Corporate HR sửa (DR-20).
- **AC-5 Rubric (BR-04 - BR-09, TS-04.1, TS-05.1):**
  - tạo template thì hệ thống sinh rubric chung (Rating_Scale, theo %) rồi rubric từng KPI lấy từ rubric chung; KPI Number: % × target (COM-01 target 4.2 → 1A từ 5.46, BR-04.1, BR-05.1);
  - sửa rubric chung (CR-011, DR-47): mọi KPI còn Default đổi theo, vẫn Default; KPI đã sửa riêng giữ nguyên (TS-05.1: TPL-AST, ACA-02, COM-02, COM-03, VB-04 đổi theo, ACA-01 giữ);
  - sửa riêng một KPI rồi lưu thì rubric KPI đó thành Customized, không theo rubric chung nữa (BR-06.1); chỉ sửa trên template Draft / Revoked;
  - Reset To Default: chỉ range, chỉ description hoặc cả hai; cả hai thì về Default (BR-07.1); KPI về rubric chung, rubric chung về Rating_Scale. TS-04.1 trên ACA-01 của TPL-TCH: sửa description → Customized; reset chỉ range → vẫn Customized, giữ description vừa sửa; reset cả hai → Default;
  - quy tắc range: chỉ nhập from, to tự lấy theo from của mức kế trên; from phải giảm dần từ 1A xuống 5A, bằng nhau chỉ ở một mức "đúng giá trị" (from = to); 5B không có from (BR-08.1); sai thì bị chặn khi lưu, báo dưới ô;
  - tắt Enable Rating một mức thì range gộp vào mức bật kế dưới (TS-05.1: TPL-AST tắt 1A, từ 110% trở lên là 1B; BR-09.1).
- **AC-6 Publish, Revoke, Xóa, version (BR-38, TS-25.1, TS-06.1):**
  - Publish chỉ khi 2 tầng trọng số đúng 100% (mọi KRA kiểm KPI bên trong, BR-02.4 v26), mọi KPI Active, rubric đúng quy tắc range; không đủ thì nút Publish tắt kèm lý do, API trả 409 nêu đúng chỗ chưa đủ (TPL-DRAFT: "Tổng trọng số KRA 80%, cần 100%");
  - publish lần đầu: version 1 (Draft chưa publish thì chưa có version, hiện "—"; decision 0019 B3), ghi người và ngày publish, chụp version, tạo 5 dòng campus status New (Global Version áp dụng = 1); template Published không sửa được (BR-38.2);
  - Revoke (bắt buộc lý do): Published → Revoked, ghi người / lúc / lý do; campus đang New / Applied / Approved / Rejected thành Revoked; sửa trong lúc vẫn Revoked (BR-38.3); publish lại thì version + 1 và mọi campus về New, Global Version áp dụng giữ nguyên (BR-38.6, BR-40.3);
  - Xóa: Draft xóa được; Revoked xóa được khi chưa có nhân viên nào Submit goal giao từ template (INC-3 chưa có goal sheet nên luôn xóa được); mã đã xóa không cấp lại (TS-25.1).
- **AC-7 Hai người cùng sửa (DR-05):** mỗi lần lưu (template, rubric, publish, revoke) tăng `revision`; lệnh ghi mang `revision` cũ thì bị chặn 409 `DR-05`, màn hình báo bản đã được người khác lưu, mời tải lại.
- **AC-8 Giao diện:** theo checklist mục 10 của chuẩn UI; người / thời gian tạo, cập nhật, Mô tả có định dạng, nút ←, trang KRA, Tạo KPI ở thanh công cụ, tab KRA & KPI và popup Thêm KRA & KPI (CR-015, `e2e/test_cr015_ui.py`, `backend/tests/test_cr015_stamps_text.py`); E2E Playwright cho đường chính của TS-03.1, TS-04.1, TS-05.1, TS-06.1, TS-19.1, TS-25.1, TS-29.1, TS-29.2, TS-29.3 với đúng tài khoản trong TS; bảng KRA + thẻ KPI của 2.1 (CR-012, CR-013); tab status và menu ⋮ của 2.2 (CR-013); bật / tắt KRA, KPI và Mô tả template (CR-014).

### Chỗ tự diễn giải ở INC-3 (BA lead có thể CR)
- **Template mẫu chưa Published ở ngày reset (01/01/2026):** Template_Library ghi ngày publish 05/01/2026; để không có bản ghi publish ở tương lai, 9 template nạp ở Draft (Corporate HR đã soạn xong tháng 12/2025), scenario `S-TPL2026` publish 8 template ngày 05/01/2026. Cùng cách INC-2 làm với CYC-2026 (`S-CYC2026`). TS-04.1, TS-05.1 ("trước ngày publish v1, TPL-TCH / TPL-AST còn Draft") chạy ngay trên dữ liệu reset.
- **KRA bật / tắt như KPI (decision 0014 B2, CR-014 mục 1):** Status_Catalog không có KRA, nhưng Entity_Overview và Data_Dictionary ghi KRA Active / Inactive; Corporate HR Kích hoạt / Hủy kích hoạt KRA như KPI. Hủy kích hoạt bị chặn khi có KPI của KRA nằm trong template Published (như BR-42.2). KRA Inactive: không thêm được vào template, không tạo KPI mới trong đó, template có KRA đó chưa Publish được. Không xóa KRA, KPI (PM-04 chỉ có C R U).
- **KRA của KPI chọn một lần lúc tạo:** mã KPI theo tiền tố của KRA (docx 7.1) và dòng KPI trong template nằm dưới KRA của nó (Data_Dictionary Template KPI line). Ví dụ COM-05 tạo trong KRA-04 thì luôn thuộc KRA-04.
- **Target luôn có giá trị** (Data_Dictionary: required = Y; decision 0014 B3), phải > 0 (progress = achievement ÷ target, range mặc định = % × target). KPI_Library để trống target của COM-04 (Draft) và ACA-06 (Inactive): dữ liệu demo điền COM-04 = 4, ACA-06 = 80 (CR-014 mục 2); cột `kpi.target` bắt buộc ở database.
- **Campus HR xem 2.1:** chỉ KPI Active (Menu_Structure 2.1 "Campus HR (xem KPI Active)"); KRA xem hết.
- **KPI Number chỉ chiều Higher (CR-012 phần A, decision 0012 A1, BR-42.4):** chặn ngay lúc lưu như BR-42.3, báo dưới ô "Chiều tốt"; không tự đổi Lower thành Higher. Đổi cách đo của KPI đang Lower sang Number cũng bị chặn.
- **Người / thời gian tạo, cập nhật (decision 0015 B3, CR-015 mục 3):** lưu lần đầu ghi cả 4; người dùng lưu hoặc đổi status ghi lại "cập nhật"; scenario của Demo tools ghi người nó đóng vai (decision 0017 B1, CR-017); reset, job, đồng bộ HRMS, đẩy ngày là việc của hệ thống: không đổi "cập nhật", bản ghi hệ thống tạo ghi "Hệ thống". Dữ liệu nạp từ xlsx: EMP-011, 15/12/2025 08:00. Ví dụ: sau `S-TPL2026`, 8 template Published ghi Cập nhật 05/01/2026 · Phạm Đức Long, khớp dòng Publish ở History.
- **Thêm KRA & KPI ngay ở tab (decision 0015 B7):** chỉ khi template Draft / Revoked (như Sửa); lưu cả template như nút Lưu của form Sửa, cùng các bước kiểm (BR-01.1, BR-02, DR-05); tổng chưa đủ 100% vẫn lưu được.
- **Danh sách 2.1 (CR-012 phần B, CR-013 mục 2):** KRA chưa có KPI vẫn hiện ("Chưa có KPI nào trong KRA này"); đang lọc / tìm thì KRA không có KPI khớp bị ẩn, các KRA còn lại tự mở; mặc định mở KRA đầu tiên (như UI mẫu).
- **KPI bật / tắt (decision 0014 B2, thay CR-013 mục 6):** Kích hoạt: Draft → Active và Inactive → Active (thao tác thường, không phải luật mới; KRA của KPI phải Active); Hủy kích hoạt: Active → Inactive. Chi tiết KPI chỉ hiện nút hợp với status hiện tại.
- **Enable Rating thuộc phần "range":** Reset chỉ range thì mức đã tắt bật lại; cờ "range còn mặc định" của một mức = bật + from / to đúng mặc định. 5B không tắt được vì không có mức kế dưới để gộp range (range sẽ bị hở, BR-08.1).
- **Cờ "còn mặc định" so đúng giá trị với rubric mặc định.** Ví dụ VB-02 (Rubric_Custom ghi "Sửa range") có description "Vượt trội: từ 5 điểm / 5 trở lên", khác description mặc định của Rating_Scale, nên cả range lẫn description tính là đã sửa; Reset chỉ description thì về câu của Rating_Scale.
- **Reset một phần mà phần kia vốn mặc định** thì rubric về Default (ghi như reset cả hai). Sửa tay về đúng mặc định cũng về Default.
- **KPI đổi target hoặc cách đo khi template còn Draft / Revoked (sửa theo review G4.3, F1):** chỉ rubric mà **cả 10 mức** range còn mặc định mới tính lại theo KPI mới (range mặc định = % × target), description giữ nguyên. Rubric đã sửa range, dù chỉ một mức, giữ nguyên cả 10 mức để range luôn liên tục (BR-08.1). Ví dụ OPS-03 target 4.2 → 4: TPL-01 vừa tạo (Default) có 1A từ 5.46 thành 5.2, 3A đúng 4.2 thành đúng 4; TPL-NAS (Rubric_Custom đã sửa range) giữ 1A từ 4.8, 3A đúng 4.2. Template bị đổi tăng số lần lưu (DR-05): ai đang mở phải tải lại. Lúc Publish, quy tắc range kiểm cả to của mỗi mức = from của mức kế trên.
- **Rubric chung (CR-011, decision 0011 A1), các chỗ tự diễn giải (CR-011 mục 2):** KPI Number còn Default theo rubric chung bằng % × target; KPI chỉ sửa một phần (ACA-01 chỉ sửa description) cũng tính là đã sửa riêng, không theo rubric chung; KPI đang theo hiện status Default kèm "theo rubric chung"; KPI đã sửa riêng giữ số cũ nhưng cờ "còn mặc định" so lại với rubric chung mới (ACA-01 ở TPL-AST: range 1A từ 130% giờ tính là đã sửa; Reset range thì 1A tắt, 1B từ 110%). Rubric chung có status riêng (Default / Customized so với Rating_Scale) theo cùng các bước của entity Rubric; History của version mới có dòng "Rubric chung".
- **Rubric sai quy tắc range bị chặn ngay khi lưu** (BR-08.1 "range luôn liên tục"), Publish vẫn kiểm lại (BR-38.6).
- **Template không có chức danh áp dụng vẫn Publish được** (TS-25.1 publish TPL-DRAFT "(chưa gắn)" chỉ sau khi sửa trọng số); chức danh trùng ở hai template Published là ngoại lệ ở INC-5 (BR-14).
- **Revoke bắt buộc ghi lý do** (Data_Dictionary: revoked_by / revoked_at / revoke_reason ghi khi bấm Revoke). Publish lại thì xóa thông tin revoke cũ ở tab Thông tin; tab History vẫn giữ dòng revoke kèm lý do.
- **Revoke và publish lại chạy luôn bước chuyển của bản campus** (BR-41.4, BR-41.5, owner INC-4) vì đó là hệ quả trực tiếp: campus New / Applied / Approved / Rejected → Revoked, Revoked / Withdrawn → New. INC-4 viết test gắn mã và làm phần Waiting Approval → Withdrawn (rút yêu cầu, báo Campus HR).
- **DR-05 áp cho template bản gốc** (lưu thông tin và KRA - KPI, rubric, publish, revoke, xóa). Form KPI không có khóa này (DR-05 nói về "một bản").

## Không làm
- Phần của campus: Apply, đề xuất, gửi duyệt, tab Chờ duyệt, rubric scope campus (INC-4).
- `has_submitted_goal` thật: INC-3 chưa có goal sheet nên luôn "Chưa"; INC-5 tính từ goal sheet đã Submit (BR-38.8).
- Tra mức theo progress (BR-08.3), chặn chọn mức đã tắt khi đánh giá (BR-09.2): INC-7.
- Thông báo khi publish: catalog 18 loại (design 05) không có loại này.

## Đã chốt (10/11/2026, decision 0007)
- Q-13: template lưu danh sách chức danh áp dụng (designation_codes), Corporate HR sửa ở 2.2; trùng = hai template Published cùng liệt kê một chức danh (DR-20).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-3 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 64 mục. Gate G4 của INC-3 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-3`).

**Vế BR**

- `BR-01.1` Chỉ KPI status Active hiện trong danh sách chọn khi thêm KPI vào template (KPI Draft, Inactive không chọn được).
- `BR-02.1` Mỗi trọng số KRA và KPI trong template lớn hơn 0 tới 100% (không KRA / KPI nào 0%, nhập 0% bị chặn khi lưu, cả template của Corporate HR và bản campus của Campus HR); bắt buộc nhập khi thêm KRA - KPI vào template. _(v26 (decision 0032 F1).)_
- `BR-02.2` Template Draft hoặc Revoked lưu được khi tổng chưa đủ; Publish chỉ được khi tổng KRA = 100% và tổng KPI trong từng KRA = 100%.
- `BR-02.4` Mọi KRA của template đều kiểm tổng KPI bên trong = 100% (không còn KRA 0% được miễn). _(v26 (decision 0032 F1); trước v26: KRA 0% thì không kiểm.)_
- `BR-03.1` KRA và KPI trong library không có trọng số; KRA không có rubric.
- `BR-03.2` Trọng số hiệu lực của KPI = trọng số KRA × trọng số KPI trong KRA, hệ thống tự tính, chỉ để xem (ACA-03 trong TPL-TCH = 21%).
- `BR-03.3` KPI tạo mới ngay trong template được lưu vào library, không kèm trọng số.
- `BR-04.1` Tạo designation based template thì hệ thống sinh rubric chung của template (10 mức, từ thang cố định Rating_Scale) và default rubric 10 mức cho từng KPI line lấy từ rubric chung (KPI Number: % × target); KPI thêm vào template sau đó nhận rubric chung hiện tại; tạo KRA / KPI thì không sinh rubric.
- `BR-05.1` KPI Number: target, achievement, range ghi theo đơn vị của KPI; default range = % của rubric chung × target; Corporate HR customize range cho phù hợp (COM-01: default 1A từ 5.46 không thực tế nên đã customize).
- `BR-06.1` Sửa rubric rồi lưu thì rubric thành Customized. Sửa rubric chung của template: mọi KPI line còn Default đổi theo và vẫn Default; KPI đã sửa riêng (dù chỉ một phần) giữ nguyên. Sửa từng KPI: rubric của KPI đó thành Customized, không theo rubric chung nữa. Corporate HR sửa trên template Draft hoặc Revoked.
- `BR-07.1` Reset To Default chọn phần reset: chỉ range, chỉ description, hoặc cả hai; reset cả hai thì rubric về Default. Rubric của KPI reset về rubric chung của template; rubric chung reset về thang 10 mức (KPI còn Default đổi theo).
- `BR-08.1` Range tính cả from, không tính to; from = to là đúng giá trị đó và được ưu tiên; chỉ sửa from, to tự lấy theo from của mức kế trên, range luôn liên tục, không chồng lấn.
- `BR-09.1` Tắt Enable Rating một mức thì range của mức đó gộp vào mức kế dưới đang bật (TPL-AST tắt 1A: từ 110% là 1B).
- `BR-38.1` Template bản gốc: Draft / Published / Revoked. Draft: sửa, xóa, Publish.
- `BR-38.2` Published: không sửa trực tiếp; muốn sửa thì Revoke trước.
- `BR-38.3` Revoked: Corporate HR sửa trong lúc vẫn giữ Revoked (không về Draft).
- `BR-38.6` Publish (lần đầu hoặc lại) kiểm Cơ sở áp dụng có ít nhất một campus, 2 tầng trọng số 100%, mọi KPI Active, rubric đúng quy tắc range; publish lại thì version + 1; mọi campus trong Cơ sở áp dụng nhận status New.
- `BR-38.7` Xóa: Draft xóa được; Revoked xóa được khi chưa có nhân viên nào Submit goal giao từ template.
- `BR-38.9` Cơ sở áp dụng (các campus dùng template) chọn ở bản gốc, sửa khi Draft hoặc Revoked; Campus HR chỉ thấy template áp cho campus mình; Corporate HR thấy mọi template. _(v18 (CR-018, decision 0018 B1.1, B1.2).)_
- `BR-42.1` Danh mục KRA - KPI và mọi thuộc tính KPI (đơn vị, cách đo, chiều tốt, cộng dồn trong năm, target, Auto Rating, nguồn dữ liệu) chỉ Corporate HR tạo / sửa; campus chỉ xem.
- `BR-42.2` KPI nằm trong template Published thì không Inactive được, không sửa target, cách đo, chiều tốt, cộng dồn trong năm, Auto Rating; hệ thống liệt kê template đang dùng KPI đó.
- `BR-42.3` Cộng dồn trong năm = Y chỉ đặt được với KPI cách đo Percentage; KPI Number luôn là N, lưu Y thì bị chặn. _(Decision 0009 O2 (CR004_2 Q2): mốc giữa năm = 50% target (BR-17.5) chỉ có nghĩa khi so theo %. Ví dụ KPI mới cách đo Number như ACA-03 (target 0.5 điểm). TS-29.2.)_
- `BR-42.4` Chiều tốt Lower (càng thấp càng tốt) chỉ đặt được với KPI cách đo Percentage (progress = target ÷ achievement × 100); KPI Number luôn là Higher, lưu Number + Lower thì bị chặn, kể cả khi đổi cách đo của KPI đang Lower sang Number. _(Decision 0012 A1 (G4.3 Q2, CR-012 v16): rubric để 1A ở khoảng số cao nhất (BR-08.1), KPI Number chiều Lower sẽ gợi ý ngược mức. OPS-02, FIN-01 là Lower và Percentage. TS-29.3.)_

**Rule chỉ có trong docx**

- `DR-03` Cho lưu khi tổng trọng số khác 100%, nhưng khóa nút Publish; hiện tổng KRA của template và tổng KPI của từng KRA, tô đỏ chỗ chưa đủ.
- `DR-04` Campus không thấy template Draft.
- `DR-05` Hai người cùng sửa một bản: mỗi lần lưu tăng số version của bản ghi; người lưu sau được báo và phải tải lại.
- `DR-10` KRA và KPI không được trọng số 0%: nhập 0% bị chặn khi lưu (vd C01 sửa VB-02 trong TPL-TCH về 0%, hoặc KRA Teaching Quality về 0%, thì báo lỗi), nên mọi KRA - KPI của template đều được giao. _(v26 (decision 0032 F1); trước v26: KRA / KPI 0% không giao.)_
- `DR-20` Danh sách chức danh áp dụng và Cơ sở áp dụng lưu ở template bản gốc (Corporate HR sửa ở 2.2); cùng chức danh và cùng campus ở hai template Published là ngoại lệ trùng template: publish không chặn, Campus HR chọn một template ở menu 3 (BR-14). _(v18 (decision 0018 B1.4).)_
- `DR-44@INC-3` Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (POL-<năm>, CYC-<năm> theo campus, KRA-<số>, KPI <tiền tố>-<số>, TPL-<số>, REQ-<số>, GS-<năm>-<số nhân viên>; số tiếp theo = số lớn nhất + 1); không ai nhập hay sửa; mã đã cấp không đổi; năm của policy và chu kỳ đặt một lần lúc tạo. _(INC-2: policy, chu kỳ; INC-3: KRA, KPI, template; INC-4: yêu cầu duyệt; INC-5: goal sheet.)_
- `DR-47` Template có rubric chung do hệ thống sinh lúc tạo template (thang 10 mức); rubric từng KPI lấy từ rubric chung (KPI Number: % × target). Corporate HR sửa rubric chung (template Draft / Revoked) thì mọi KPI còn Default đổi theo; KPI đã sửa riêng, dù chỉ một phần, giữ nguyên. Reset rubric của KPI về rubric chung; reset rubric chung về thang 10 mức. _(CR-011 (v15), thay bulk chọn KPI của v14. Ví dụ TPL-AST: ACA-02, COM-02, COM-03, VB-04 theo rubric chung; ACA-01 giữ. INC-4: campus vẫn đề xuất rubric từng KPI.)_
- `DR-48` Chiều tốt của KPI: Higher (càng cao càng tốt) hoặc Lower (càng thấp càng tốt). Lower chỉ đặt được với KPI cách đo Percentage; KPI Number luôn là Higher, lưu Number + Lower thì bị chặn. _(Cùng luật với BR-42.4 (G4.3 Q2). Ví dụ OPS-02 số lỗi, target 3: 2 lỗi = 150%, ra 1A.)_

**Bước TS**

- `TS-03.1` Tạo template mới với 3 KPI, lưu. → Template có rubric chung Default; mỗi KPI line có rubric 10 mức Default lấy từ rubric chung; KRA không có rubric.
- `TS-04.1` TPL-TCH, ACA-01: sửa description, lưu; Reset chỉ range; Reset cả hai. → Customized; reset range giữ description đã sửa; reset cả hai về Default. _(Điều kiện đầu: Scenario trước ngày publish v1 (05/01/2026): TPL-TCH còn Draft.)_
- `TS-05.1` TPL-AST: sửa rubric chung (nới range, tắt 1A), lưu. → ACA-02, COM-02, COM-03, VB-04 (còn Default) đổi theo, vẫn Default; ACA-01, COM-01, VB-01, VB-02, VB-03 (đã sửa riêng) giữ nguyên; 1A tắt, range gộp xuống 1B. _(Điều kiện đầu: Scenario trước ngày publish v1 (05/01/2026): TPL-AST còn Draft.)_
- `TS-06.1` Corporate HR lưu TPL-DRAFT (tổng KRA 80%) rồi bấm Publish. → Lưu Draft được; Publish bị chặn, báo tổng KRA chưa đủ.
- `TS-19.1` Template mới: thêm KRA-07 không nhập trọng số; thêm OPS-03 vào KRA-07 không nhập trọng số; tạo KPI mới ngay trong template. → Bắt buộc nhập trọng số lớn hơn 0% (nhập 0% cho KRA hay KPI bị chặn); trọng số hiệu lực tự tính; KPI mới có trong library, không kèm trọng số.
- `TS-25.1` TPL-DRAFT sửa trọng số KRA đủ 100%; Publish; Revoke ngay khi chưa giao cho ai; Xóa. → Publish được; xóa được.
- `TS-29.1` Corporate HR sửa target ACA-01 (trong 4 template Published) từ 80 lên 85; thử Inactive ACA-01; Campus HR mở ACA-01. → Sửa target và Inactive bị chặn, liệt kê template đang dùng; Campus HR chỉ xem.
- `TS-29.2` Corporate HR tạo KPI mới cách đo Number, chọn Cộng dồn trong năm = Y rồi lưu. → Bị chặn khi lưu: chỉ KPI Percentage được cộng dồn (BR-42.3).
- `TS-29.3` Corporate HR tạo KPI mới cách đo Number, chiều tốt Lower rồi lưu; đổi sang Percentage rồi lưu lại. → Lần đầu bị chặn: chỉ KPI Percentage được chiều Lower (BR-42.4); chọn Percentage thì lưu được.
- `TS-38.1` Corporate HR EMP-004 bỏ trống Cơ sở áp dụng rồi bấm Publish; chọn lại C01, C03 rồi Publish. → Bỏ trống thì Publish bị chặn; Publish được với C01, C03: chỉ C01, C03 nhận status New. _(Điều kiện đầu: TPL-DRAFT (Cơ sở áp dụng C01, C03) sau khi sửa trọng số KRA đủ 100%.)_

**Chuyển status**

- `TR-kpi.create_kpi>draft` KPI: - → Draft (create_kpi, CHR)
- `TR-kpi.activate_kpi>active` KPI: Draft/Inactive → Active (activate_kpi, CHR) _(Inactive → Active: bật / tắt KPI là thao tác thường của Corporate HR khi quản lý library (decision 0014 B2, CR-014 mục 1). Status_Catalog ghi Status kế tiếp của Inactive là '-'; BA lead chốt vẫn bật lại được, không đổi docx / xlsx. Ví dụ ACA-06.)_
- `TR-kpi.inactivate_kpi>inactive` KPI: Active → Inactive (inactivate_kpi, CHR)
- `TR-kra.create_kra>active` KRA: - → Active (create_kra, CHR) _(KRA mới luôn Active (Data_Dictionary KRA.status, ví dụ Active).)_
- `TR-kra.inactivate_kra>inactive` KRA: Active → Inactive (inactivate_kra, CHR) _(Bật / tắt KRA là thao tác thường (decision 0014 B2). Tự diễn giải (CR-014 mục 1): chặn như KPI (BR-42.2); KRA Inactive không thêm được vào template, không tạo KPI mới trong đó, template có KRA Inactive chưa Publish được.)_
- `TR-kra.activate_kra>active` KRA: Inactive → Active (activate_kra, CHR) _(Decision 0014 B2.)_
- `TR-template.create_template>draft` Template: - → Draft (create_template, CHR)
- `TR-template.publish_template>published` Template: Draft → Published (publish_template, CHR)
- `TR-template.revoke_template>revoked` Template: Published → Revoked (revoke_template, CHR)
- `TR-template.publish_template>published<revoked` Template: Revoked → Published (publish_template, CHR)
- `TR-template.delete_template>x_a` Template: Draft → (xóa) (delete_template, CHR) _(Chỉ gặp ở dữ liệu seed: trước S-TPL2026, 7 template Draft đã có goal sheet 2025 giao từ đó (decision 0009 F3), nên không xóa được để giữ lịch sử (G4.5).)_
- `TR-template.delete_template>x_a<revoked` Template: Revoked → (xóa) (delete_template, CHR) _(Goal sheet Assigned giao từ template về Exception chưa có template (Goal Sheet delete_template; decision 0021 B1).)_
- `TR-rubric.create_template_line>default` Rubric: - → Default (create_template_line, SYS)
- `TR-rubric.create_template>default` Rubric: - → Default (create_template, SYS) _(Rubric chung của template, sinh cùng template (CR-011, DR-47). Sửa / reset rubric chung dùng các bước dưới như rubric của KPI.)_
- `TR-rubric.save_rubric_edit>customized` Rubric: Default → Customized (save_rubric_edit, CHR)
- `TR-rubric.reset_partial>customized` Rubric: Customized → Customized (reset_partial, CHR)
- `TR-rubric.reset_both>default` Rubric: Customized → Default (reset_both, CHR)
- `TR-campus_template.publish_template>new` Campus Template: - → New (publish_template, SYS) _(Publish lần đầu tạo bản ghi campus status New cho mọi campus trong Cơ sở áp dụng (v18), trong chu kỳ mới nhất đang chạy của campus (v19). Campus được thêm vào Cơ sở áp dụng lúc Revoked cũng đi đường này ở lần publish sau.)_

**Quyền (Role_Permission)**

- `PM-04` Quản lý KRA - KPI library (kèm target, cách đo, Auto Rating) | SP1 | CHR: CRU/all, CAHR: R/all
- `PM-05` Tạo template, trọng số KRA và KPI trong KRA; lưu Draft; publish | SP1 | CHR: CRUA/all, CAHR: R/all
- `PM-06` Revoke template, sửa khi Revoked, publish lại (version mới), xóa khi chưa có dữ liệu | SP1 | CHR: X/all, CAHR: R/all, SYS: X
- `PM-07` Sinh rubric chung của template và default rubric cho KPI line | SP1 | SYS: X
- `PM-08` Sửa rubric (rubric chung của template hoặc từng KPI), Reset To Default | SP1 | CHR: U/all

**Ai thấy gì (docx Bảng 3)**

- (không có)

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

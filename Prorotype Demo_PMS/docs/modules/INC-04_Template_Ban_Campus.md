# INC-04 Template bản campus (menu 2.2 phía Campus HR, tab Yêu cầu sửa đổi)

> **CR-018 (23/11/2026, decision 0018, docs v18)** đổi brief này: Cơ sở áp dụng của template; tab "Chờ duyệt" thành "Yêu cầu sửa đổi" cho cả 2 role (danh sách lồng); Withdrawn chỉ là status của yêu cầu; trang yêu cầu hiện cả template; History theo role; ô trống "—". Chi tiết ở mục "CR-018" cuối phần viết tay.
>
> **CR-020 (27/11/2026, decision 0022, docs v19)** đổi tiếp: template ở campus theo chu kỳ (bộ chọn chu kỳ, kích hoạt chu kỳ mang bản của chu kỳ trước sang); một nút Apply giao luôn mục tiêu; duyệt yêu cầu chỉ thành Approved, chờ Campus HR bấm Apply bản đã duyệt. Chi tiết ở mục "CR-020" cuối file.

- **Nguồn:** docx 4.4 (SP2), 5.2 A, C - F, 7.1 (mã REQ); xlsx Local_Config_CR, Data_Dictionary (Campus Template, Campus Request), Status_Catalog; BR-02.3, BR-06.2, BR-07.2, BR-08.2, BR-10, BR-11, BR-38.4, BR-39.2, BR-39.6, BR-39.7, BR-40, BR-41; DR-04 - DR-07, DR-44, DR-47.
- **Phụ thuộc:** INC-3 (template Published, campus status New, `S-TPL2026`); INC-2 (ngày khóa điều chỉnh của chu kỳ, `S-CYC2026`, 2 loại thông báo `REQUEST_AUTO_REJECTED`, `REQUEST_WITHDRAWN_BY_REVOKE`).
- **Trạng thái brief:** sẵn sàng (DoR) ngày 20/11/2026. Giao diện theo `docs/design/06_UI_Standard.md` (khuôn L, khuôn T, form mục 9, bảng CR-016, người / thời gian tạo - cập nhật và Ghi chú CR-015).
- **Tài khoản dùng trong TS (Local_Config_CR):** Campus HR C02 EMP-041 `thao.vp.041` (REQ-001), C04 EMP-060 `han.tn.060` (REQ-002, REQ-003, TS-06.2), C03 EMP-050 `nhung.th.050` (REQ-005), C05 EMP-069 `anh.htm.069` (REQ-004; xlsx v18 đã sửa theo DR-44), C01 EMP-027 `phuong.qt.027` (TS-24.1, TS-26.1); Corporate HR EMP-007 `nam.pv.007` (duyệt REQ-001), EMP-011 `thao.bt.011` (từ chối REQ-002, revoke TS-24.1), EMP-012 `huong.dt.012` (duyệt REQ-003), EMP-004 `long.pd.004` (publish).

## Khái niệm dùng trong increment (docx 5.2)
- **Bản gốc version n:** nội dung template Corporate HR đã publish (`template_version`, INC-3).
- **Bản đang dùng của campus:** version bản gốc campus đã nhận + phần riêng đã duyệt (BR-40.2). Lưu đủ nội dung ở `campus_snapshot`; `campus_template.current_snapshot_id` trỏ bản mới nhất. Menu 3 (INC-5) giao mục tiêu từ đây.
- **Phần riêng của campus** (BR-40.1): chỉ phần khác bản gốc, theo từng item: KRA (có / không, trọng số), KPI (có / không, KRA, trọng số), rubric của KPI. `campus_template.override_lines` ghi danh sách item; rubric riêng lưu ở `rubric_line` scope = mã campus (design 02 §3).
- **Item thay đổi của version mới:** item bản gốc version mới khác version campus đang làm nền (cùng cách so của tab History INC-3), kể cả thuộc tính KPI (target, đơn vị, cách đo, chiều tốt, cộng dồn, Auto Rating: chỉ có Theo).

## Màn hình
1. **2.2 danh sách** (khuôn L)
   - Corporate HR: 2 tab của trang **Template** | **Chờ duyệt (N)** (docx 5.2 C). Tab Template giữ như INC-3.
   - Tab Chờ duyệt: `ListPanel` + ô tìm (mã yêu cầu, template, campus) + `DataTable`: `#` | Yêu cầu (REQ-…, dòng dưới: tên template) | Campus | Global Version áp dụng | Số thay đổi | Tạo (người gửi, ngày gửi) | Cập nhật | Status | Thao tác (⋮: Xem chi tiết, Duyệt, Từ chối theo `allowed_actions`). Không có dòng: "Không có yêu cầu nào chờ duyệt".
   - Campus HR: một danh sách như INC-3, cột Status là status của campus mình (BR-41.1).
2. **2.2 chi tiết template, phía Campus HR** (khuôn T)
   - Đầu trang: ←, tên, badge **status của campus mình**; meta "TPL-TCH | Version 1 | Bản đang dùng: v1 + phần riêng | Cập nhật lần cuối …". Nút theo `allowed_actions`: **Apply** (chính), **Đề xuất thay đổi**, ⋮ (Apply nguyên bản gốc, Withdraw, Xem yêu cầu đang chờ).
   - Version mới (status New, bản gốc mới hơn Global Version áp dụng): dải báo "Bản gốc v2 có N thay đổi so với bản đang dùng" + nút **Xem thay đổi** (drawer Version mới).
   - Tab KRA & KPI, Rubric: nội dung **bản đang dùng** của campus (chưa có thì bản gốc mới nhất kèm dòng "Chưa Apply"); item thuộc phần riêng có chip "Riêng C02"; item đổi ở version mới có icon thay đổi.
   - Tab Thông tin thêm: Status của campus, Global Version áp dụng, Bản đang dùng, Yêu cầu đang chờ. Tab Campus: dòng của campus mình. Tab History: version bản gốc (INC-3) + bảng **Yêu cầu** của campus mình (REQ, kết quả, người duyệt, lý do; bấm mở trang yêu cầu). Corporate HR thấy yêu cầu của mọi campus.
3. **Drawer "Đề xuất thay đổi"** (`FormDrawer` lg; Campus HR không có bản nháp: gửi duyệt hoặc hủy, BR-41.2)
   - Hàng ô khóa: Mã yêu cầu ("Mã tự sinh sau khi lưu") | Template | Campus | Global Version áp dụng.
   - Khung KRA - KPI (dùng `KraBlock`): bỏ / thêm KRA (KRA Active), bỏ / thêm KPI (chỉ KPI Active của library, BR-10.1), trọng số 2 tầng; target, cách đo chỉ đọc (BR-10.2); không có "Tạo KPI mới".
   - Khung Rubric: từng KPI của bản đề xuất, cột "Theo bản gốc" / "Đề xuất riêng", nút **Sửa rubric** mở drawer con (`RubricLevels`, có Reset To Default: chỉ range / chỉ description / cả hai, BR-07.2).
   - Ghi chú (`RichTextEditor`, 1.000), 4 ô người / thời gian tạo - cập nhật chỉ đọc.
   - Đáy: Hủy, **Gửi duyệt** → hộp xác nhận nhỏ liệt kê các dòng thay đổi do backend tính (chạy thử, chưa lưu) → Gửi duyệt. Lỗi trọng số (BR-02.3), range (BR-08.2) hiện dưới ô.
4. **Drawer "Version mới v2"** (`FormDrawer` lg): bảng các item thay đổi: Thay đổi | Đang dùng | Bản gốc v2 | Lựa chọn (`Select` Theo / Giữ; thuộc tính KPI: ô khóa "Theo" kèm ghi chú BR-40.3); Ghi chú; đáy: Hủy, **Tiếp tục** → hộp xác nhận từ backend: "Áp dụng ngay, không cần duyệt (→ Applied / Approved)" hoặc "Gửi duyệt REQ mới".
5. **Trang yêu cầu** `/library/requests/REQ-001` (khuôn T): ←, "REQ-001 · TPL-TCH", badge status yêu cầu (Waiting Approval khi đang chờ, hoặc kết quả), meta "C02 | Global Version áp dụng 1 | Cập nhật lần cuối …".
   - Corporate HR: **Duyệt** (hộp xác nhận nhỏ) và **Từ chối** (drawer: Lý do bắt buộc + lý do từng dòng, BR-11.1). Campus HR: ⋮ Withdraw khi đang chờ (hộp xác nhận, lý do không bắt buộc).
   - Tab **Thay đổi**: `DataTable` `#` | Thay đổi | Bản gốc v1 | Đề xuất của C02 | Ghi nhận (Mới đề xuất / Giữ giá trị đang dùng / Đã duyệt trước) | Lý do từ chối. Tab **Thông tin**: `FieldList` (template, campus, Global Version áp dụng, người gửi, ngày gửi, kết quả, người duyệt, lý do, Ghi chú, Tạo, Cập nhật lần cuối).

## API (prefix `/api`)
- `GET /templates/{code}` thêm khối `campus` cho Campus HR (status, Global Version áp dụng, có bản đang dùng chưa, item phần riêng, item thay đổi của version mới, yêu cầu đang chờ, `allowed_actions`, `blocked`, `revision`); `kras` là bản đang dùng.
- `POST /templates/{code}/campus/{org}/apply` `{mode: follow | original, revision}`.
- `POST /templates/{code}/campus/{org}/proposal` `{kras, rubrics, note, revision, check}`: check = chạy thử (trả các dòng, cần duyệt hay không, không lưu); không check = gửi duyệt (tạo REQ).
- `POST /templates/{code}/campus/{org}/version` `{keep: [item], note, revision, check}`: Theo / Giữ version mới; không Giữ = Apply ngay (BR-40.4), có Giữ = gửi duyệt (BR-40.5).
- `GET /campus-requests?pending=true` (Corporate HR: mọi campus; Campus HR: campus mình), `GET /campus-requests/{req}`; `POST /campus-requests/{req}/approve`, `/reject {reason, line_reasons}`, `/withdraw {reason}`; `GET /campus-requests?template={code}` (tab History); `POST /templates/{code}/campus/{org}/rubric-reset` (Reset To Default khi soạn rubric, BR-07.2, không lưu).
- Gửi thêm field lạ (target, cách đo…) thì 422: campus không sửa thuộc tính KPI (BR-10.2). Không có API sửa yêu cầu của campus (BR-11.2).

## Dữ liệu
- Bảng mới `campus_snapshot`, `campus_request` (Data_Dictionary + cột kỹ thuật `proposal`, `note`, `reviewed_at`, `status_before`; người / thời gian tạo - cập nhật); `campus_template` thêm `current_snapshot_id`, `revision`, người / thời gian tạo - cập nhật. Ghi ở `spec/physical_overrides.yaml`.
- **Scenario `S-CAMPUS2026` (14/01/2026)**, sau `S-TPL2026`: 06/01 Campus HR đầu tiên của mỗi campus Apply nguyên bản gốc mọi template (trừ TPL-TCH C02, TPL-AST C04); 10/01 C02 gửi REQ-001 (rubric COM-01), EMP-007 duyệt; 12/01 C04 gửi REQ-002 (KRA-03 40%, KRA-01 40%), EMP-011 từ chối kèm lý do của xlsx; 14/01 C04 gửi REQ-003 (COM-02 60%, COM-01 40%), EMP-012 duyệt.
- **Scenario `S-REQ2026` (25/04/2026)**, sau `S-CAMPUS2026`: 20/03 C05 gửi REQ-004 (bỏ OPS-02: OPS-01 60%, OPS-03 40%), 25/03 tự rút; 20/04 C03 gửi REQ-005 (thêm ACA-05: ACA-01 50%, ACA-02 20%, ACA-05 30%), còn chờ. Đẩy ngày tới 02/05/2026 thì job tự từ chối REQ-004 → đúng bảng A và B của Local_Config_CR.
- reset-demo không đổi (01/01/2026, template Draft).

## Acceptance criteria
- **AC-1 Dữ liệu mẫu:** sau `S-REQ2026` + đẩy ngày 02/05/2026: TPL-TCH C01 Applied, C02 Approved (rubric COM-01 riêng), C03 Rejected (REQ-005 hệ thống từ chối), C04, C05 Applied; TPL-AST C04 Approved (KRA-03: COM-02 60%, COM-01 40%); TPL-NAS C05 Applied; mọi cặp khác Applied; REQ-001 - REQ-005 đúng người gửi, ngày, kết quả, người duyệt, lý do của bảng B.
- **AC-2 Quyền (PM-11, PM-12, BR-10.1):** Campus HR chỉ xem và thao tác bản campus của campus mình (campus khác 403); Corporate HR xem mọi campus, duyệt / từ chối, không đề xuất; L1, Employee 403.
- **AC-3 Đề xuất (BR-10, BR-02.3, BR-06.2, BR-07.2, BR-08.2, BR-41.2, TS-06.2):** gửi được khi mọi KRA và KPI lớn hơn 0% (BR-02.1, DR-10, tài liệu v26), 2 tầng 100% (mọi KRA kiểm KPI) và rubric đúng quy tắc range; sai thì chặn, không tạo yêu cầu, không lưu gì; đề xuất trùng bản gốc hoặc không có gì cần duyệt thì báo, không tạo yêu cầu.
- **AC-4 Duyệt / từ chối / Withdraw (BR-11, BR-41.3, DR-06, BR-10.3, TS-07.1):** duyệt cả yêu cầu, bản campus có hiệu lực ngay (bản đang dùng mới, Approved, rubric riêng Customized); từ chối bắt buộc lý do, ghi được từng dòng; Withdraw về status trước khi gửi; Corporate HR thứ hai thấy "đã được xử lý bởi …".
- **AC-5 Apply (BR-39.2, BR-40.4, BR-40.6, DR-07):** Apply ở New theo hết bản gốc mới (Applied, hoặc Approved nếu còn phần riêng version mới không đụng); Apply nguyên bản gốc bỏ phần riêng (Applied), lịch sử giữ.
- **AC-6 Version mới (BR-40.3 - 40.5, BR-41.5, TS-24.3, TS-26.1):** publish lại thì mọi campus New, bản đang dùng giữ; chỉ item đổi có icon; Theo hết thì áp ngay; Giữ thì gửi duyệt, bản đang dùng vẫn hiệu lực tới khi duyệt.
- **AC-7 Revoke (BR-41.4 v18, BR-38.4, TS-24.1):** mọi campus áp dụng thành Revoked (kể cả campus đang chờ); yêu cầu đang chờ thành Withdrawn lý do "Corporate HR đã revoke template", báo Campus HR; template Revoked thì campus không đề xuất, không Apply.
- **AC-8 Ngày khóa (BR-39.6, BR-39.7, TS-27.2, TS-27.3):** từ ngày khóa của chu kỳ campus (02/05/2026) tới khi chu kỳ Closed: Campus HR không Apply, không gửi duyệt, Corporate HR không duyệt; job ngày khóa tự từ chối yêu cầu còn chờ, lý do tự điền, báo Campus HR.
- **AC-9 DR-05, DR-44:** mỗi thay đổi của bản campus tăng `revision`, lệnh mang revision cũ bị chặn 409 `DR-05`; mã yêu cầu REQ-<số> 3 chữ số, số lớn nhất + 1, không ai nhập.
- **AC-10 Giao diện:** checklist mục 10 của chuẩn UI; E2E Playwright cho TS-06.2, TS-07.1, TS-24.1, TS-26.1, TS-38, TS-39 với đúng tài khoản.

### Chỗ tự diễn giải ở INC-4 (BA lead có thể CR)
- **Campus mới nhận template lần đầu (New) chưa có bản đang dùng** cho tới khi Campus HR Apply hoặc được duyệt (BR-39.2: bản đang dùng chỉ đổi khi Apply / duyệt). Ví dụ trước 06/01/2026, TPL-TCH ở C01 New: menu 3 (INC-5) chưa giao được TPL-TCH ở C01.
- **Ngày Apply của dữ liệu mẫu:** xlsx ghi các cặp không liệt kê "đều Applied" nhưng không ghi ngày; scenario cho Campus HR đầu tiên của campus Apply ngày 06/01/2026 (ngày làm việc sau ngày publish 05/01).
- **REQ-001:** xlsx chỉ ghi "1A từ 4.6, 3A = 4.0"; các mức còn lại hạ đều 0.2 (1B 4.4, 2A 4.2, 2B 4.0, 3B 3.8, 4A 3.6, 4B 3.3, 5A 3.0), description viết theo cùng mẫu.
- **Dòng thay đổi của yêu cầu (New / Old):** Old = bản gốc của Global Version áp dụng, New = đề xuất của campus, cho mọi item campus khác bản gốc; mỗi dòng ghi thêm "Mới đề xuất", "Giữ giá trị đang dùng" (Giữ ở version mới) hoặc "Đã duyệt trước" (phần riêng đang hiệu lực, không đổi). Ví dụ C02 Giữ COM-01 ở TPL-TCH v2: dòng "Rubric COM-01 · Giữ giá trị đang dùng".
- **Reset To Default khi soạn đề xuất** = rubric bản gốc của KPI đó ở Global Version áp dụng; KPI campus thêm thì rubric mặc định từ rubric chung của version đó (KPI Number: % × target).
- **Campus thêm KRA - KPI:** chỉ KRA, KPI Active; thuộc tính KPI campus thêm lấy từ library lúc gửi và giữ nguyên trong bản đang dùng.
- **Gửi duyệt bị chặn khi** đề xuất trùng nguyên bản gốc (dùng Apply nguyên bản gốc, không cần duyệt) hoặc không khác những gì campus nhận được khi không cần duyệt (không có gì để duyệt).
- **Theo hết version mới mà tổng trọng số lệch 100%** (phần riêng cũ không bị đụng cộng với số mới) thì không Apply được; campus dùng Đề xuất thay đổi (BR-02.3).
- **Withdraw:** lý do không bắt buộc; lịch sử ghi "Campus HR tự rút ngày …".
- **Ngày khóa:** theo chu kỳ của campus đang chạy (không Draft, không Closed) có ngày khóa ≤ hôm nay. Chưa kích hoạt chu kỳ thì không khóa. Lý do tự từ chối: "Tự từ chối ngày 02/05/2026: đã tới ngày khóa điều chỉnh mục tiêu của CYC-2026 (C03); gửi lại được khi chu kỳ Closed".
- **Thông báo:** chỉ 2 loại có sẵn ở 8.4 (DR-33): `REQUEST_AUTO_REJECTED`, `REQUEST_WITHDRAWN_BY_REVOKE`, gửi mọi Campus HR Active của campus đó. Gửi, duyệt, từ chối không có loại thông báo riêng: Corporate HR và Campus HR thấy tab Yêu cầu sửa đổi kèm số, Campus HR thấy status.
- **Người / thời gian cập nhật của bản campus:** Campus HR (Apply, gửi, rút) và Corporate HR (duyệt, từ chối); publish lại, revoke ghi "Cập nhật" = Corporate HR bấm (decision 0015 B3); job tự từ chối không đổi "Cập nhật". Yêu cầu có Ghi chú (không bắt buộc, 1.000, CR-015).

### CR-018 (23/11/2026, decision 0018, docs v18): thay các mục trên khi khác
- **Cơ sở áp dụng (BR-38.9, BR-38.10, DR-20, TS-38):** template có danh sách campus (MultiSelect ở drawer, cột ở danh sách, dòng ở tab Thông tin); Publish phải có ít nhất 1 campus; chỉ campus áp dụng nhận New; Campus HR chỉ thấy template có campus mình trong bản đã publish gần nhất (campus khác: 403 `BR-38.9`). Bỏ campus khỏi template Revoked: lần publish sau campus đó giữ Revoked, không thấy template, yêu cầu cũ vẫn xem ở tab Yêu cầu sửa đổi; thêm lại thì nhận New, bản đang dùng cũ giữ. Cùng chức danh + cùng campus ở 2 template: publish không chặn (ngoại lệ ở menu 3, INC-5). Dữ liệu mẫu: 8 template Published áp C01 - C05; TPL-DRAFT áp C01, C03.
- **Status (BR-41.1, statuses.yaml Campus Request):** template ở campus New / Applied / Waiting Approval / Approved / Rejected / Revoked; yêu cầu Waiting Approval / Approved / Rejected / Withdrawn (cột `campus_request.status`, thay `result`). Withdraw: yêu cầu Withdrawn, campus về status trước khi gửi. Revoke: campus Revoked, yêu cầu chờ Withdrawn.
- **Tab Yêu cầu sửa đổi (DR-50, TS-39.1)** ở 2.2 cho cả 2 role (`?tab=requests`): status tab theo status yêu cầu; bảng template (Template | Version | Số yêu cầu | Chờ duyệt | Gửi gần nhất | Status bản gốc) mở ra bảng yêu cầu (header riêng); template có yêu cầu chờ mở sẵn (không có thì mở template đầu); số trên tab là pill = số template có yêu cầu chờ. API `GET /campus-requests` trả `{waiting_templates, groups}`.
- **Trang yêu cầu (decision 0018 B4):** tiêu đề "Yêu cầu sửa đổi: <tên template>", badge status yêu cầu; tab Thông tin (yêu cầu + template + Tóm tắt thay đổi), KRA & KPI, Rubric của **cả template đề xuất**; phần đổi đóng khung indigo (màu thứ ba của bộ màu) với chip "Có thay đổi", New ở trên, Old (bản gốc) đóng mở được; KPI / KRA bị bỏ hiện thẻ viền gạch "Bỏ"; tab có thay đổi gắn chấm.
- **History (DR-51, TS-39.2):** Corporate HR: thay đổi bản gốc (có dòng "Cơ sở áp dụng" khi đổi); Campus HR: "Nhận version vN" + các lần bản đang dùng của campus mình đổi (Old → New). Yêu cầu không còn ở tab History.
- **Ô trống "—" (decision 0018 B6):** bỏ chữ gợi ý ("Chưa gắn", "Chưa có mô tả", "Chưa Apply", "Chưa publish", "Không có", "Chưa có role") ở mọi bảng và ô chi tiết; `ChipList`, `RichText` không còn tham số chữ trống.

## Không làm
- Áp lại goal sheet (INC-5).

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-4 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 68 mục. Gate G4 của INC-4 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-4`).

**Vế BR**

- `BR-02.3` Campus HR gửi duyệt bản campus mà 2 tầng chưa đúng 100% thì bị chặn: không tạo yêu cầu, không lưu nháp, báo tổng nào chưa đủ.
- `BR-06.2` Campus HR chỉ đề xuất sửa rubric qua bản campus.
- `BR-07.2` Reset To Default dùng được khi Campus HR soạn đề xuất rubric của bản campus.
- `BR-08.2` Cùng quy tắc range khi Campus HR soạn đề xuất rubric.
- `BR-10.1` Campus HR chỉ xem và đề xuất bản campus của campus mình, ở template áp cho campus mình (Cơ sở áp dụng, v18): chọn / bỏ / thêm KRA - KPI (KPI Active từ library), trọng số KRA / KPI, rubric.
- `BR-10.2` Campus HR không sửa target, cách đo, chiều tốt, Auto Rating.
- `BR-10.3` Mọi thay đổi của campus chỉ có hiệu lực khi Corporate HR duyệt.
- `BR-11.1` Từ chối yêu cầu bắt buộc có lý do (ghi được ở từng dòng); campus sửa rồi gửi lại.
- `BR-11.2` Không duyệt từng phần; Corporate HR không sửa trực tiếp yêu cầu của campus.
- `BR-38.4` Template Revoked: campus không sửa, không gửi duyệt.
- `BR-38.9@INC-4` Cơ sở áp dụng (các campus dùng template) chọn ở bản gốc, sửa khi Draft hoặc Revoked; Campus HR chỉ thấy template áp cho campus mình; Corporate HR thấy mọi template. _(v18 (CR-018, decision 0018 B1.1, B1.2).)_
- `BR-38.10` Bỏ một campus khỏi template Revoked thì lần publish sau campus đó không nhận New, không thấy template; yêu cầu và bản campus cũ giữ làm lịch sử; goal sheet đã giao giữ nguyên. _(v18 (decision 0018 B1.3, BA lead chốt 23/11/2026). Tự diễn giải: campus đã bị bỏ vẫn xem được yêu cầu cũ ở tab Yêu cầu sửa đổi (chỉ xem); thêm lại thì lần publish sau nhận New, bản đang dùng cũ giữ hiệu lực (BR-40.3).)_
- `BR-39.2` Bản đang dùng (của template ở campus trong chu kỳ) chỉ đổi khi Campus HR bấm Apply ở 2.2: theo hết version mới, Apply nguyên bản gốc hoặc bản mang sang từ chu kỳ trước (không cần duyệt), hoặc bản Corporate HR đã duyệt (Approved rồi mới Apply). _(v19 (decision 0022 B2): duyệt xong không tự đổi bản đang dùng.)_
- `BR-39.6` Từ ngày khóa: Campus HR không Apply, không gửi duyệt; Corporate HR không duyệt (trừ lần Apply đầu, BR-39.11).
- `BR-39.11` Riêng lần Apply đầu của template ở campus trong chu kỳ (chưa có bản đang dùng) vẫn bấm được tới hết ngày đóng Mid-Year, vì không đổi goal sheet nào đã giao; người chờ được giao ngay, hạn = ngày giao + goal_resubmit_days. _(v19 sau review CR020_1 (decision 0023 B1). Ví dụ: C03 quên Apply TPL-NAS, 10/05 vẫn Apply được, 2 nhân viên được giao, hạn 17/05.)_
- `BR-39.7` Yêu cầu còn Waiting Approval tới ngày khóa thì hệ thống tự Rejected, lý do tự điền, báo Campus HR.
- `BR-40.1` Bản campus chỉ lưu phần khác bản gốc (KRA - KPI bỏ / thêm, trọng số KRA, trọng số KPI, rubric); có hiệu lực khi được duyệt và Campus HR bấm Apply.
- `BR-40.2` Bản đang dùng = version bản gốc campus đã nhận + phần đã duyệt.
- `BR-40.3` Version mới của bản gốc: bản đang dùng giữ hiệu lực tới khi campus xử lý; item khác bản đang dùng có icon; campus chọn Theo / Giữ từng item (thuộc tính KPI chỉ có Theo).
- `BR-40.4` Theo hết, không sửa thêm: Apply ngay, không cần duyệt (Applied; phần đã duyệt mà version mới không đụng tới giữ nguyên).
- `BR-40.5` Giữ giá trị cũ ở item vừa đổi hoặc sửa thêm: phải gửi duyệt.
- `BR-40.6` Apply nguyên bản gốc không cần duyệt; bản gốc không gắn với chu kỳ.
- `BR-40.7` Template ở campus theo chu kỳ: kích hoạt chu kỳ thì mọi template Published áp cho campus về New trong chu kỳ đó, mang sẵn bản đang dùng của chu kỳ trước; Apply bản mang sang không cần duyệt. _(v19 (decision 0022 B2, BA lead chọn cách (2)). Chu kỳ trước chưa có bản đang dùng thì bắt đầu từ bản gốc mới nhất; Approved chưa Apply không mang sang.)_
- `BR-41.1` Mỗi template ở mỗi campus trong mỗi chu kỳ có một status: New, Applied (đang dùng bản đã Apply), Waiting Approval, Approved (đã duyệt, chờ Apply), Rejected, Revoked. Mỗi yêu cầu có status riêng: Waiting Approval, Approved, Rejected, Withdrawn.
- `BR-41.2` Campus HR không có bản nháp: sửa xong thì gửi duyệt hoặc hủy.
- `BR-41.3` Campus HR Withdraw yêu cầu đang chờ thì yêu cầu thành Withdrawn, template ở campus về status ngay trước khi gửi.
- `BR-41.4` Corporate HR revoke template: mọi campus áp dụng thành Revoked; yêu cầu đang chờ thành Withdrawn với lý do 'Corporate HR đã revoke template', báo Campus HR.
- `BR-41.5` Publish lại thì mọi campus áp dụng về New.
- `BR-41.6` Mỗi template ở mỗi campus chỉ có một yêu cầu đang chờ; campus khác vẫn gửi được cho cùng template. _(v18 (decision 0018 B3): đã đúng từ INC-4 (đang Waiting Approval thì không gửi thêm), nay ghi thành câu riêng.)_
- `BR-41.7` Campus HR gửi yêu cầu sửa đổi (Send for Approval) thì hệ thống báo Corporate HR có campus đó trong campus phụ trách, không ai phụ trách thì mọi Corporate HR (thông báo Có yêu cầu sửa đổi mới). _(v29 (BA lead 06/12/2026: common logic). Người nhận theo cách của DR-43. Prototype chưa có: giao cho anh Hưng Tăng bổ sung.)_
- `BR-41.8` Corporate HR từ chối yêu cầu thì hệ thống báo Campus HR của campus, kèm lý do (thông báo Yêu cầu bị từ chối). _(v29 (06/12/2026): cùng cặp với Yêu cầu được duyệt. Prototype chưa có: giao cho anh Hưng Tăng bổ sung.)_

**Rule chỉ có trong docx**

- `DR-04@INC-4` Campus không thấy template Draft.
- `DR-05@INC-4` Hai người cùng sửa một bản: mỗi lần lưu tăng số version của bản ghi; người lưu sau được báo và phải tải lại.
- `DR-06` Hai Corporate HR cùng duyệt một yêu cầu: người bấm trước được ghi nhận; người sau thấy 'đã được xử lý bởi …'. Campus phụ trách chỉ để ưu tiên hiển thị.
- `DR-07` Apply nguyên bản gốc: phần riêng cũ của campus (nếu có) thôi hiệu lực, lịch sử vẫn giữ.
- `DR-44@INC-4` Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (POL-<năm>, CYC-<năm> theo campus, KRA-<số>, KPI <tiền tố>-<số>, TPL-<số>, REQ-<số>, GS-<năm>-<số nhân viên>; số tiếp theo = số lớn nhất + 1); không ai nhập hay sửa; mã đã cấp không đổi; năm của policy và chu kỳ đặt một lần lúc tạo. _(INC-2: policy, chu kỳ; INC-3: KRA, KPI, template; INC-4: yêu cầu duyệt; INC-5: goal sheet.)_
- `DR-47@INC-4` Template có rubric chung do hệ thống sinh lúc tạo template (thang 10 mức); rubric từng KPI lấy từ rubric chung (KPI Number: % × target). Corporate HR sửa rubric chung (template Draft / Revoked) thì mọi KPI còn Default đổi theo; KPI đã sửa riêng, dù chỉ một phần, giữ nguyên. Reset rubric của KPI về rubric chung; reset rubric chung về thang 10 mức. _(CR-011 (v15), thay bulk chọn KPI của v14. Ví dụ TPL-AST: ACA-02, COM-02, COM-03, VB-04 theo rubric chung; ACA-01 giữ. INC-4: campus vẫn đề xuất rubric từng KPI.)_
- `DR-50` Danh sách 2.2 có tab Template và Yêu cầu sửa đổi cho Corporate HR (mọi campus) và Campus HR (campus mình). Tab Yêu cầu sửa đổi là danh sách lồng: template rồi các yêu cầu của template đó (mọi status); số trên tab = số template đang có yêu cầu chờ duyệt. Mở yêu cầu thì thấy cả template (bản campus đề xuất), phần đổi có New / Old. _(Số DR-49 không dùng lại (đã hủy ở CR-014).)_
- `DR-51` Tab History của template: Corporate HR thấy thay đổi của bản gốc (version, publish, revoke); Campus HR thấy các lần bản đang dùng của campus mình đổi (Apply, theo version mới, được duyệt). Yêu cầu chỉ xem ở tab Yêu cầu sửa đổi. _(Tự diễn giải (decision 0018 B5.4): History của Campus HR có thêm dòng 'nhận version vN' (ngày publish), không có log sửa của Corporate HR; yêu cầu bị từ chối / rút không đổi bản đang dùng nên không có dòng.)_

**Bước TS**

- `TS-06.2` Campus HR C04 sửa TPL-AST: tổng KPI trong KRA-03 = 110%, bấm gửi duyệt. → Bị chặn; không tạo yêu cầu, không lưu nháp; báo tổng KPI của KRA-03 chưa đúng.
- `TS-07.1` REQ-002 (C04, TPL-AST) bị từ chối kèm lý do; Campus HR sửa, gửi lại REQ-003; Corporate HR duyệt; Campus HR C04 bấm Apply. → REQ-002 Rejected có lý do; REQ-003 Approved, TPL-AST tại C04 = Approved, Campus HR C04 nhận thông báo Yêu cầu được duyệt; bấm Apply thì Applied, bản campus có hiệu lực và hệ thống giao mục tiêu (v19).
- `TS-24.1` Dựng trạng thái 25/04/2026, REQ-005 của C03 đang chờ; Corporate HR EMP-011 revoke TPL-TCH; Campus HR C01 thử gửi duyệt. → REQ-005 Withdrawn, lý do 'Corporate HR đã revoke template', Campus HR C03 có thông báo; C01 - C05 đều Revoked; gửi duyệt bị chặn.
- `TS-24.3` Corporate HR sửa rubric ACA-02 rồi Publish TPL-TCH. → Thành v2; mọi campus về New.
- `TS-26.1` TPL-TCH v2 (đổi rubric ACA-02): C01 (Applied) chọn Theo; C02 (Applied, rubric COM-01 riêng) chọn Theo ở ACA-02; biến thể v2 cũng đổi COM-01 và C02 chọn Giữ. → Chỉ ACA-02 có icon; C01, C02 bấm Apply thành Applied (C02 giữ rubric COM-01 riêng), không cần duyệt (v19); biến thể: C02 phải gửi duyệt (Waiting Approval), bản đang dùng vẫn hiệu lực.
- `TS-27.2` C02 gửi yêu cầu giữ rubric OPS-01 cũ ngày 25/04, để chờ tới 02/05/2026. → Hệ thống tự Rejected ngày 02/05/2026, lý do tự điền, báo Campus HR.
- `TS-27.3` C03 thử Apply và thử gửi duyệt ngày 02/05/2026. → Bị chặn; bản đang dùng giữ v1 tới khi CYC-2026 Closed.
- `TS-38.2` Campus HR C01 EMP-027 và Campus HR C02 EMP-041 mở menu 2.2; Corporate HR mở menu 2.2. → Campus HR C01 thấy TPL-DRAFT, Campus HR C02 không thấy; Corporate HR thấy cả 8 template.
- `TS-39.1` Corporate HR EMP-011 mở tab Yêu cầu sửa đổi rồi mở REQ-005; Campus HR C04 EMP-060 mở tab Yêu cầu sửa đổi. → Corporate HR: số trên tab là 1; 3 dòng template TPL-TCH (REQ-001, REQ-005), TPL-AST (REQ-002, REQ-003), TPL-NAS (REQ-004); REQ-005 hiện cả TPL-TCH, phần đổi ở KRA-01 (thêm ACA-05, trọng số ACA-01, ACA-02) có New / Old. Campus HR C04: chỉ TPL-AST với REQ-002, REQ-003; số trên tab là 0. _(Điều kiện đầu: Ngày 25/04/2026 (S-REQ2026): REQ-001 (C02, TPL-TCH, Approved), REQ-002 (C04, TPL-AST, Rejected), REQ-003 (C04, TPL-AST, Approved), REQ-004 (C05, TPL-NAS, Withdrawn), REQ-005 (C03, TPL-TCH, Waiting Approval).)_
- `TS-39.2` Corporate HR và Campus HR C02 EMP-041 mở tab History của TPL-TCH. → Corporate HR thấy dòng publish v1, không có yêu cầu; Campus HR C02 thấy dòng nhận v1, dòng REQ-001 được duyệt (10/01/2026) và dòng Apply bản đã duyệt (14/01/2026) (v19).
- `TS-40.1` Campus HR C02 kích hoạt CYC-2027; mở 2.2, chọn chu kỳ 2027, mở TPL-TCH, bấm Apply; chọn lại chu kỳ 2026. → Kích hoạt xong mọi template Published áp cho C02 là New trong CYC-2027; TPL-TCH mang sẵn v1 + rubric COM-01; Apply không cần duyệt, thành Applied, hệ thống giao goal sheet 2027 cho giáo viên C02; chu kỳ 2026 vẫn thấy TPL-TCH Applied (chỉ xem). _(Điều kiện đầu: POL-2027 Active cho C02; năm 2026 TPL-TCH ở C02 Applied (v1 + rubric COM-01 riêng, REQ-001).)_

**Chuyển status**

- `TR-rubric.apply_campus_version>customized` Rubric: Default → Customized (apply_campus_version, CAHR) _(Rubric của bản campus thành Customized khi Campus HR Apply bản đã được duyệt (v19, decision 0022 B2; v18: lúc duyệt).)_
- `TR-campus_template.activate_cycle>new` Campus Template: - → New (activate_cycle, SYS) _(v19 (decision 0022 B2): kích hoạt chu kỳ (chốt policy) thì mọi template Published áp cho campus có bản ghi New trong chu kỳ đó, mang sẵn bản đang dùng của chu kỳ trước (chưa có thì bắt đầu từ bản gốc mới nhất).)_
- `TR-campus_template.publish_template>new<revoked` Campus Template: Revoked → New (publish_template, SYS) _(Publish lại chỉ làm được khi template đang Revoked (BR-38.2), lúc đó mọi campus đang Revoked. Status_Catalog còn ghi Applied / Approved / Rejected → New: đó là đi qua Revoked rồi về New.)_
- `TR-campus_template.apply_campus_version>applied` Campus Template: New/Applied/Approved/Rejected → Applied (apply_campus_version, CAHR) _(v19 (decision 0022 B1, B2): nút Apply ở menu 2.2 chính là Apply Template Library to Employee (SP2); bản đó thành bản đang dùng và hệ thống tự giao mục tiêu (Goal Sheet auto_assign_goal, reapply_template). Bỏ đường New → Approved của v18.)_
- `TR-campus_template.send_for_approval>waiting_approval` Campus Template: New/Applied/Approved/Rejected → Waiting Approval (send_for_approval, CAHR)
- `TR-campus_template.approve_request>approved` Campus Template: Waiting Approval → Approved (approve_request, CHR) _(v19 (decision 0022 B2, B5): bản đang dùng chưa đổi; hệ thống báo Campus HR (REQUEST_APPROVED); Campus HR bấm Apply mới dùng.)_
- `TR-campus_template.reject_request>rejected` Campus Template: Waiting Approval → Rejected (reject_request, CHR)
- `TR-campus_template.lock_date_reached>rejected` Campus Template: Waiting Approval → Rejected (lock_date_reached, SYS) _(Lý do tự điền, báo Campus HR.)_
- `TR-campus_template.withdraw_request>status_tr_c_khi_g_i` Campus Template: Waiting Approval → (status trước khi gửi) (withdraw_request, CAHR)
- `TR-campus_template.revoke_template>revoked` Campus Template: New/Applied/Waiting Approval/Approved/Rejected → Revoked (revoke_template, SYS) _(v18: mọi campus thành Revoked, kể cả campus đang chờ (yêu cầu đang chờ thành Withdrawn, xem Campus Request).)_
- `TR-campus_request.send_for_approval>waiting_approval` Campus Request: - → Waiting Approval (send_for_approval, CAHR)
- `TR-campus_request.approve_request>approved` Campus Request: Waiting Approval → Approved (approve_request, CHR)
- `TR-campus_request.reject_request>rejected` Campus Request: Waiting Approval → Rejected (reject_request, CHR)
- `TR-campus_request.lock_date_reached>rejected` Campus Request: Waiting Approval → Rejected (lock_date_reached, SYS) _(Lý do tự điền 'Đã tới ngày khóa điều chỉnh mục tiêu'.)_
- `TR-campus_request.withdraw_request>withdrawn` Campus Request: Waiting Approval → Withdrawn (withdraw_request, CAHR)
- `TR-campus_request.revoke_template>withdrawn` Campus Request: Waiting Approval → Withdrawn (revoke_template, SYS) _(Lý do tự điền 'Corporate HR đã revoke template', báo Campus HR.)_

**Quyền (Role_Permission)**

- `PM-11` Đề xuất chọn / bỏ / thêm KRA - KPI, trọng số, rubric cho campus; gửi duyệt; Withdraw | SP2 | CHR: R/all, CAHR: CRU/campus
- `PM-12` Duyệt / từ chối yêu cầu của campus | SP2 | CHR: A/all, CAHR: R/campus

**Ai thấy gì (docx Bảng 3)**

- (không có)

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

## CR-019 (24/11/2026, decision 0019)
- Nút: Đề xuất thay đổi tô Rose; Revoke, Từ chối, Withdraw dùng `destructive` (nền đỏ nhạt, chữ đỏ).
- Mọi số đếm cạnh tab hoặc tiêu đề mục là badge (`CountBadge`). Ví dụ tab Campus của template, "Tóm tắt thay đổi" ở trang yêu cầu.
- Drawer Tạo template: ô Cơ sở áp dụng để trống, Corporate HR tự chọn.
- Version của template chỉ có khi publish: Draft chưa publish thì trống.
- "Version nền" đổi tên thành **Global Version áp dụng**: version bản gốc mà bản campus hoặc yêu cầu dựa vào.
  - Ví dụ: TPL-TCH đã lên v2 mà C02 chưa xử lý thì Global Version áp dụng của C02 là v1.

## CR-020 (27/11/2026, decision 0022, docs v19): thay các mục trên khi khác
- **Template ở campus theo chu kỳ (BR-40.6, BR-40.7):**
  - Một bản ghi mỗi template + campus + chu kỳ (`campus_template.cycle_id`, khóa `uq_campus_template_cycle`). Status, bản đang dùng, yêu cầu sửa đổi và ngày khóa đều tính theo chu kỳ đó.
  - Chu kỳ Closed, hoặc chu kỳ cũ hơn chu kỳ campus đang làm: chỉ xem.
  - Bản gốc (Corporate HR) không gắn chu kỳ, như cũ.
- **Kích hoạt chu kỳ (TS-40.1, event `activate_cycle`):**
  - Mọi template Published có campus trong Cơ sở áp dụng có bản ghi **New** trong chu kỳ mới.
  - Bản ghi New mang sẵn bản đang dùng của chu kỳ trước (`carried_snapshot_id`); chu kỳ trước chưa có thì bắt đầu từ bản gốc mới nhất.
  - Ví dụ: C02 kích hoạt CYC-2027, TPL-TCH ở C02 là New, mang "v1 + phần riêng (1)". Bấm Apply là dùng lại, không cần duyệt.
- **Một nút Apply (BR-39.2, BR-39.10):**
  - Apply = Apply Template Library to Employee: bản đang dùng đổi, status thành **Applied**, hệ thống giao mục tiêu cho cả campus trong chu kỳ (INC-5).
  - 3 cách bấm:
    - **Apply**: theo hết bản gốc, hoặc dùng bản mang sang;
    - **Apply bản đã duyệt**: khi template ở campus đang Approved;
    - ⋮ **Apply nguyên bản gốc**: bỏ phần riêng, kể cả khi đang Applied có phần riêng.
  - Hộp xác nhận thêm khối giao mục tiêu do backend tính: số người theo template, trùng template, chưa có template, số người chờ template khác, hạn nộp.
- **Duyệt (TS-07.1):**
  - Yêu cầu Approved. Template ở campus thành **Approved** = đã duyệt, chờ Campus HR bấm **Apply bản đã duyệt**. Bản đang dùng chưa đổi.
  - Hệ thống báo Campus HR của campus bằng loại thông báo mới `REQUEST_APPROVED`, có link tới template.
  - Bỏ đường New → Approved ("theo hết version mới mà còn phần riêng"): nay là Apply, thành Applied.
- **Status:** **Applied** = campus đang dùng bản đã Apply (nguyên bản gốc hoặc có phần riêng đã duyệt); **Approved** = đã duyệt, chờ Apply. Rubric riêng thành Customized lúc Apply (event `apply_campus_version`), không còn lúc duyệt.
- **Màn hình (decision 0022 B3):**
  - Bộ chọn **Chu kỳ** ở góc phải đầu trang: bộ lọc chủ đạo, giữ trên URL (`?cycle=`). Campus HR mặc định chu kỳ đang chạy của campus mình.
  - Tab **Academic / Non-Academic** có badge số (theo Employee Category của chức danh).
  - Status là badge, Global Version áp dụng là một cột riêng: không gộp version vào status.
  - Tab Yêu cầu sửa đổi lọc theo chu kỳ đang chọn.
- **Dữ liệu mẫu (Local_Config_CR v19):**
  - REQ-001 duyệt 10/01, REQ-003 duyệt 14/01.
  - Ngày 14/01 mọi campus Apply mọi template; C02 với TPL-TCH và C04 với TPL-AST bấm Apply bản đã duyệt. Goal sheet 2026 được giao lúc đó. Không còn bước Apply ngày 06/01.
  - Sau `S-REQ2026` + đẩy ngày 02/05/2026: TPL-TCH C02 và TPL-AST C04 là **Applied** (có phần riêng), thay AC-1 ở trên.
- **Thông báo:** thêm `REQUEST_APPROVED`; 8.4 có 21 loại (DR-33).
- **Sau review CR020_1 (decision 0023):**
  - **Lần Apply đầu sau ngày khóa (BR-39.11):** template ở campus chưa có bản đang dùng trong chu kỳ thì vẫn bấm Apply được (cả 3 cách) tới hết ngày đóng Mid-Year; Apply lại (đã có bản đang dùng) vẫn bị chặn từ ngày khóa (BR-39.6). Trang template có dòng báo "lần Apply đầu vẫn bấm được tới hết ngày đóng Mid-Year". Ví dụ C03 quên TPL-NAS, 10/05 vẫn Apply được.
  - **Dải báo ở danh sách 2.2 (Campus HR):** "Còn N nhân viên chưa được giao mục tiêu … vì template chưa Apply: TPL-NAS (2)" (API `GET /templates` thêm `waiting`).
  - **Nâng DB bản 18:** dòng Approved (đã có bản đang dùng) thành Applied, nhãn goal sheet "(C02, Applied)".
  - **History:** mỗi dòng yêu cầu được duyệt và mỗi lần Apply ghi mã chu kỳ, ví dụ "REQ-001 được duyệt (CYC-2026)".

## CR-022 / CR-023 (28/11/2026, decision 0024, docs v20)
- **Corporate HR không có bộ chọn chu kỳ ở 2.2** (bản gốc không gắn chu kỳ, BR-40.6): status từng campus ở trang chi tiết và tab Yêu cầu sửa đổi lấy theo chu kỳ mỗi campus đang làm. Campus HR giữ bộ chọn chu kỳ, ô chọn hiện tên chu kỳ, không nhãn ngoài. API `GET /templates`: `cycles` = [{code, name}]; Corporate HR `cycles` = [], `cycle` = null.
- **Thẻ số bấm để lọc** Tất cả template / Academic / Non-Academic thay tab nhanh Academic / Non-Academic; thẻ Tất cả ghi số template chưa có chức danh (TPL-DRAFT). Hàng tab status giữ.
- **Dữ liệu mẫu v20:** TPL-LDR bỏ (Principal, Vice Principal có PMS eligible = N, DR-52): 7 template Published + TPL-DRAFT, 35 dòng template ở campus mỗi chu kỳ; 16 chức danh mới nằm trong TPL-COOR, TPL-TCH, TPL-NAS, TPL-ADM, TPL-NAM.

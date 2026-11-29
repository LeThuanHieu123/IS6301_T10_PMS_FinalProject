# CR018_1: review CR-018 sau code (23/11/2026, reviewer Opus, session mới)

Phạm vi: decision 0018 (B1 - B7), CR-018, brief INC-04 mục CR-018, chuẩn UI mục 2 (Tertiary) và mục 8, diff `before-CR-018` → hiện tại (15 file mới, 2 bỏ, 87 sửa; hiện tại = snapshot `after-CR-018`), docx / xlsx bản 18 (dump, so với `out_v16` / `out_v161`).

Máy chạy lại trên `pms_review` (23/11, khoảng 23:45): `check_all --gate INC-4` xanh hết trừ drift. Backend test, lint, typecheck, api client, ERD, file ≤ 300 dòng, changelog đều OK. **E2E 40/40** (chạy một lượt, không hỏng lần nào). RTM INC-3 63/63, INC-4 63/63. Drift FAIL 44 mục, đúng như dự kiến. Thêm 3 thăm dò API (để ở scratchpad của reviewer, không ghi vào dự án).

## 1. Kết luận

**PASS có điều kiện.** Không có Blocker; nghiệp vụ B1 - B7 trong code, spec, docx, xlsx khớp nhau và test xanh. Điều kiện: sửa **M1** (kịch bản demo INC-4 còn mô tả luồng cũ) trước buổi demo tới; các mục Minor / Nit sửa khi tiện.

**Drift: cho stamp ngay** (chi tiết mục 5). Spec đã khớp bản 18; M1 không dính spec nên không phải chờ.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| M1 | Major | `docs/demo/INC-4/demo_script.md`: dòng 3, 11, 16, 22, 25 - 26, 29 | Dòng 3, 25: "tab **Chờ duyệt** của Corporate HR", "Template \| Chờ duyệt (1)". Dòng 29: "C03 **Withdrawn**". Dòng 16: tab History có "bảng **Yêu cầu của campus**". Dòng 11: "(xlsx ghi ngược: câu hỏi Q1 cho BA lead)". Dòng 26: "tab **Thay đổi**" | Đây là kịch bản BA lead cầm khi demo. Nó nói ngược app hiện tại: ở TS-24.1 app cho C03 thành **Revoked** (REQ-005 thành Withdrawn), còn kịch bản bảo C03 Withdrawn. Tab "Chờ duyệt" không còn. History không còn yêu cầu. Q1 đã chốt ở B7. CR-018 không ghi file này trong phần "Tác động" | Viết lại các dòng trên theo decision 0018: tab **Yêu cầu sửa đổi (1)** cho cả 2 role; TS-24.1 thì C01 - C05 Revoked, REQ-005 Withdrawn; History theo role (C02 thấy "Nhận version v1" và "Duyệt REQ-001"); trang yêu cầu 3 tab, khung Indigo; bỏ ghi chú Q1. Thêm 1 đoạn TS-38 (TPL-DRAFT: C01 thấy, C02 không thấy) và TS-39 |
| m2 | Minor | `backend/app/services/campus/items.py:147`, `:150` | Thăm dò: dòng ACA-05 của REQ-005 có Old = `'Không có'`; dòng OPS-02 của REQ-004 có New = `'Không có'`. Docstring `request_view.py:7` lại ghi "(New 30%, Old —)" | B6 và brief mục CR-018 liệt kê "Không có" trong các chữ gợi ý phải bỏ. Chuẩn UI mục 8 viết: "backend trả `null`, không trả câu". Chữ này hiện ở khung New / Old (`ChangeNote`) và ở bảng "Tóm tắt thay đổi" | `value()` trả `None` khi item không có ở bên đó; `ChangeNote` đã có sẵn `?? '—'`, `RequestLines` thêm `?? '—'`. Chip "Bỏ" / "Có thay đổi" vẫn cho biết là thêm hay bỏ. Sửa thêm test REQ-005 để kiểm Old là `None` |
| m3 | Minor | `frontend/src/lib/status.ts:8` (`Withdrawn: 'warning'`) | Tab Yêu cầu sửa đổi ngày 25/04: REQ-005 Waiting Approval và REQ-004 Withdrawn cùng tô vàng | Chuẩn UI mục 2 dành màu vàng cho "chờ / cảnh báo (Waiting Approval)". Withdrawn là status đã xong, nhưng giờ đứng ngay cạnh Waiting Approval trong một bảng, nên nhìn vào tưởng REQ-004 cũng đang chờ | Cho Withdrawn màu xám trung tính (như Closed), rồi ghi Withdrawn vào dòng "Xám" ở chuẩn UI mục 2. Không phải đổi nghiệp vụ |
| m4 | Minor | `frontend/src/pages/RequestDetail.tsx:65` so với decision 0018 B4 | B4: "nút Từ chối / Duyệt (Corporate HR) hoặc **Rút yêu cầu** (Campus HR)". Code: ⋮ → "Withdraw" | Decision và giao diện ghi khác nhau. Campus HR C03 mở REQ-005 không thấy nút nào ở đầu trang, phải mở ⋮ mới thấy | Chọn một trong hai: (a) thêm nút viền "Withdraw" ở đầu trang cho Campus HR (chữ theo docx 5.2 C "Withdraw (rút lại)"); (b) sửa câu B4 thành "⋮ Withdraw". Đề xuất (a), vì chỉ còn một thao tác này nên không cần ⋮ |
| m5 | Minor | `backend/tests/test_inc4_cr018_requests.py:66 - 89` (`BR-41.6`); decision B5.3 | Test gắn BR-41.6 nhưng C05 rút REQ-006 xong thì C02 mới gửi, nên không lúc nào có hai campus cùng chờ một template | Vế "campus khác vẫn gửi được cho cùng template" và ví dụ B5.3 "TPL-TCH có 2 campus cùng chờ vẫn tính 1" chưa có test nào. Code đúng, thăm dò đã xác nhận: C03 đang chờ REQ-005, C01 gửi được REQ-006, số trên tab vẫn là 1 (TPL-TCH có 2 yêu cầu chờ); revoke thì cả REQ-005 lẫn REQ-006 thành Withdrawn. Nhưng chưa có test giữ lại hành vi này | Thêm 1 test theo đúng các bước thăm dò trên, gắn `BR-41.6`, `DR-50`, `BR-41.4` |
| m6 | Minor | docx bảng "Menu theo role và phạm vi dữ liệu", dòng "2. Appraisal Parameter Library"; xlsx Menu_Structure ô **C22** | "Template đã publish (kể cả Revoked) với status của campus mình" | Bản 18 sửa bảng menu 2.2 và mục 5.2 nhưng bỏ sót ô phạm vi này. Ô này chưa nói Campus HR chỉ thấy template **áp cho campus mình** (B1.2). Không sai hẳn, chỉ thiếu, nhưng đọc riêng thì C02 tưởng sẽ thấy TPL-DRAFT sau khi publish | Lần build tài liệu sau (khi BA lead đồng ý): "Template đã publish (kể cả Revoked) áp cho campus mình (Cơ sở áp dụng), với status của campus mình". Sửa xong thì `menu_access.yaml` chỉ cần stamp lại, không phải đổi nội dung |
| m7 | Minor | `scripts/launch/processes.py:37 - 59` | `db_ready(10)` đợi 10 giây; quá hạn thì `pg_ctl stop -m immediate`, không xem kết quả; sau đó `start ... check=True` | (1) `pg_isready` trả mã 1 cả khi server **đang khởi động hoặc phục hồi** (tức là không kẹt). Lần phục hồi nào lâu hơn 10 giây sẽ bị tắt cứng giữa chừng, rồi lại phải phục hồi từ đầu. (2) Nếu `stop` thất bại (process treo thật) thì `start` báo lỗi và cửa sổ `.bat` hiện traceback, BA lead không biết phải làm gì | Chỉ tắt cứng khi `pg_isready` trả mã 2 (không trả lời); mã 1 thì đợi thêm (khoảng 60 giây). Bọc phần bật lại bằng `try`, lỗi thì in một câu tiếng Việt kèm đường dẫn log `D:\DevTools\pglog\postgres.log` |
| n1 | Nit | `frontend/src/components/campus/RequestLines.tsx:9`, `:11` | `'Mới đề xuất': 'text-primary'`; docstring còn ghi "Tab 'Thay đổi'" | Chuẩn UI mục 8: phần đổi không dùng Rose. Tab "Thay đổi" không còn (nay là mục "Tóm tắt thay đổi" ở tab Thông tin) | Dùng `text-tertiary` hoặc chữ thường; sửa docstring |
| n2 | Nit | `RequestGroups.tsx:70`, `RequestDetail.tsx:78` | Thăm dò BR-38.10: C05 bị bỏ khỏi TPL-NAS rồi publish lại; C05 mở REQ-004 được 200, nhưng mở TPL-NAS bị 403 `BR-38.9` | Ở tab Yêu cầu sửa đổi và trang REQ-004, Campus HR C05 vẫn thấy link tới TPL-NAS; bấm vào thì gặp trang lỗi | Backend trả cờ "xem được template" cho từng nhóm; không xem được thì chỉ hiện tên, không có link |
| n3 | Nit | `docs/design/01_Architecture.md:48` | "25/04/2026: REQ-004 của C03 đang chờ" | Còn mã cũ, chưa theo B7 | Đổi thành REQ-005 |
| n4 | Nit | `spec/docx_rules.yaml:78` | `"70": {maps_to: [DR-50]}` | Dòng 70 của mục 8 có cả câu về tab History (DR-51) | `maps_to: [DR-50, DR-51]`; sửa trước khi stamp thì một lần là xong |
| n5 | Nit | `e2e/test_inc4_cr018.py:2` | "backend/tests/test_cr018_*.py" | Tên file thật là `test_inc3_cr018_*`, `test_inc4_cr018_*` | Sửa docstring |
| n6 | Nit (có từ trước) | docx 5.2 C, bảng status, dòng New, cột "Chuyển sang" | "Applied, Approved (mục D), Waiting Approval" | Thiếu Revoked. Status_Catalog (xlsx) có ghi "New → … / Revoked", và revoke lúc campus đang New thì campus vẫn thành Revoked | Thêm "Revoked" vào lần build tài liệu sau |

## 3. Câu hỏi cho BA lead

**Q1. Tạo template mới: ô Cơ sở áp dụng để trống hay chọn sẵn cả 5 campus?**
- Hiện tại drawer "Tạo template" chọn sẵn C01 - C05 (`TemplateDrawer.tsx:45`), còn API tạo template mà không gửi ô này thì để trống. Decision B1.1 chỉ ghi "Draft để trống được", không nói mặc định là gì, và brief chưa ghi đây là chỗ tự diễn giải.
- Ví dụ: Corporate HR tạo "Library Staff Template" chỉ dùng ở C01 nhưng quên bỏ chọn 4 campus kia. Bấm Publish thì C02 - C05 cũng nhận New và thấy template. Muốn sửa phải Revoke rồi publish lại.
- **Đề xuất: để trống.** Quên chọn thì Publish bị chặn với câu "Chọn ít nhất một campus ở Cơ sở áp dụng" (đúng bước đầu của TS-38), không lọt template sang campus khác. Nếu BA lead muốn giữ chọn sẵn cả 5 (vì 8/9 template mẫu áp cả 5) thì ghi điều đó vào brief INC-04 mục "Chỗ tự diễn giải".

## 4. Đã kiểm tra mà không thấy lỗi

- **B1 Cơ sở áp dụng:**
  - Publish thiếu campus bị chặn: `BR-38.6`, có cả `publish_problems` và 409.
  - Chỉ campus áp dụng nhận New; campus mới thêm đi bước "- → New"; campus cũ đi "Revoked → New" và giữ bản đang dùng (TPL-NAS C05 vẫn `base_version` 1).
  - Campus HR chỉ thấy template mà bản publish gần nhất có campus mình; campus khác bị 403 `BR-38.9`.
  - Template Published không sửa được Cơ sở áp dụng (thăm dò: 409 `BR-38.2`).
  - BR-38.10: bỏ C05 thì C05 vẫn Revoked và không thấy template, nhưng vẫn đọc được REQ-004; thêm lại thì C05 về New.
  - Trùng chức danh + campus không chặn publish (test DR-20).
  - Seed: 8 template áp C01 - C05; TPL-DRAFT áp C01, C03.
- **B2 status:**
  - Mọi lần đổi status của bản campus và yêu cầu đều đi qua `state_machine.transition` (send, approve, reject, withdraw, revoke, lock job); không chỗ nào gán thẳng `campus_request.status`.
  - `statuses.yaml` có máy `Campus Request` 6 bước, khớp Status_Catalog.
  - Không còn Campus Template Withdrawn ở code, spec, `status.generated.ts`, docx, xlsx. Thăm dò sau revoke: không bản campus nào ở Withdrawn.
  - TS-24.1: C01 - C05 Revoked, REQ-005 Withdrawn với lý do "Corporate HR đã revoke template", thông báo tới EMP-050 và EMP-077.
  - Migration `b0180a1b2c3d`: tạo bảng nối, ghi Cơ sở áp dụng vào nội dung các version đã publish, đổi `result` thành `status`, đổi Withdrawn của bản campus thành Revoked; chạy được từ đầu trên `pms_review`.
- **B3, B5 tab Yêu cầu sửa đổi:**
  - Số trên tab = số template có yêu cầu chờ (Corporate HR 1, C04 0).
  - Nhóm đúng như TS-39.1; thứ tự ưu tiên campus phụ trách (DR-06, test `test_pending_tab_puts_the_campus_in_charge_first`).
  - Campus HR chỉ thấy yêu cầu của campus mình.
  - History theo role: Corporate HR chỉ "Publish v1" (có dòng "Cơ sở áp dụng" khi đổi); C02 thấy "Nhận version v1" và "Duyệt REQ-001".
- **B4 trang yêu cầu:**
  - Hiện đủ 5 KRA của TPL-TCH; chỉ ACA-01, ACA-02, ACA-05 được đánh dấu; OPS-02 thành thẻ "Bỏ"; rubric COM-01 có New 4.6 và Old 4.8.
  - Màu chỉ dùng `tertiary` (#3730A3): khung, chip, chấm trên tab kèm chữ ẩn "(có thay đổi)".
- **B6:** `ChipList` và `RichText` không còn tham số chữ trống. Grep cả frontend lẫn backend không còn "Chưa gắn", "Chưa có mô tả", "Chưa có role", "Chưa publish", "Chưa Apply" ở ô giá trị; chỉ còn sót "Không có" (m2). Câu ở trang trống vẫn giữ, đúng như B6 cho phép.
- **B7:** REQ-004 = C05 (TPL-NAS, gửi 20/03, Withdrawn), REQ-005 = C03 (TPL-TCH, gửi 20/04) khớp ở xlsx (Local_Config_CR, BR-10, BR-39, BR-41, TS-24, TS-39), docx (4.4, bảng thực thể, mục 8 dòng 70), spec, scenario `S-REQ2026`, test seed và test E2E. Chỉ còn sót n3 và M1.
- **Tài liệu bản 18:**
  - docx: không còn "Chờ duyệt", "mọi campus nhận New", "tab History lưu yêu cầu", hay Withdrawn là status của campus.
  - xlsx: README, Entity_Overview, Data_Flow 6 / 25, Status_Catalog, Data_Dictionary, Template_Library, BR-10 / 14 / 38 / 39 / 41, TS-24 / 38 / 39 khớp decision 0018.
  - File trong `Buiness Docs` trùng byte với `out_v18`.

## 5. Drift: từng nhóm, đã khớp bản 18 chưa, có được stamp không

| Nhóm drift | Khớp bản 18? | Stamp? |
|---|---|---|
| BR-10, BR-14, BR-38, BR-39, BR-41 | Có. BR-10.1, 14.1, 38.6, 38.9, 38.10, 41.1, 41.3 - 41.6 đúng theo câu xlsx. BR-39 ở xlsx chỉ đổi ví dụ (REQ-004 thành REQ-005), các vế trong spec không phải sửa | Được |
| Status_Catalog: Campus Template (6 status), Campus Request (4 status mới), Template \| Revoked | Có. `statuses.yaml` khớp, kể cả guard "nếu campus còn trong Cơ sở áp dụng" | Được; khi stamp thì bỏ luôn stamp mồ côi "Campus Template \| Withdrawn" (đang là WARN) |
| TS-24, TS-38, TS-39 | Có. TS-24 chia thành .1 / .2 (INC-5) / .3; TS-38.1 thuộc INC-3, TS-38.2 thuộc INC-4 | Được |
| DR-20, DR-50, DR-51, section8 (dòng 22, 24, 32, 69, 70) | Có | Được (nên sửa n4 trước) |
| docx: đầu tài liệu, 4.3, 4.4, 5.2, bảng 01, 08, 17, 23, 24, 25, 42, 44 | Có. Đã so dump bản 16 với bản 18: mọi chỗ đổi đều thuộc B1, B2, B5, B7 | Được |
| xlsx: Data_Dictionary, Data_Flow, Entity_Overview, Local_Config_CR, Menu_Structure, README, Template_Library | Có (Menu_Structure còn thiếu ô C22, xem m6; không ảnh hưởng spec) | Được |
| `menu_access.yaml` | Có. Menu_Structure đổi mô tả 2.2 nhưng role thấy menu không đổi, nên yaml đúng là không phải sửa | Được |
| `physical_overrides.yaml` | Có. Đã thêm `template.applicable_campus_codes` (bảng nối `template_applicable_campus`); `campus_request.status` theo Data_Dictionary mới | Được |

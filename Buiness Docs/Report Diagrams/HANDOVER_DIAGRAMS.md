# HANDOVER: vẽ bộ diagram đầy đủ cho báo cáo PMS

Người nhận: anh Hưng Tăng (hoặc một Claude Opus khác chưa biết cuộc trò chuyện trước). Đọc hết file này trước khi vẽ.
Người quyết định nghiệp vụ: BA lead (Lê Thuận Hiếu). Nguồn mâu thuẫn hoặc chưa rõ: ghi lại và hỏi BA lead, không tự chọn.

## 1. Mục đích

Báo cáo docx chính thức cần đủ: use case, activity, sequence, state, DFD, sơ đồ giao diện, ERD. Bộ slide đã có một phần (mục 4).
Việc của bạn: vẽ phần còn thiếu theo danh sách mục 6, cùng style, cùng luật.

## 2. Nguồn sự thật (cao xuống thấp)

1. `Prorotype Demo_PMS/docs/decisions/` (quyết định của BA lead).
2. Docx định hướng `Buiness Docs/PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx` và xlsx `Buiness Docs/Master Data_đồ án/PMS_Master_Data_Mau.xlsx`.
3. `Prorotype Demo_PMS/spec/*.yaml`:
   - `business_rules.yaml`: mọi BR-xx.y (gốc cho từng bước, nhánh, hạn).
   - `statuses.yaml`: state machine của 11 entity (gốc cho state diagram).
   - `menu.yaml`, `menu_access.yaml`, `permissions.yaml`: 8 menu, ai thấy gì (gốc cho use case, giao diện).
   - `milestones.yaml`: mốc ngày của chu kỳ 2026.
   - `data_dictionary.yaml`, `field_map.yaml`, `glossary.yaml`: dữ liệu, tên trường, thuật ngữ.
4. Code thật: API `Prorotype Demo_PMS/backend/app/api/*.py`, service `backend/app/services/*/`, bảng `backend/app/data/*_tables.py` (gốc cho sequence, ERD).
5. Hình BA lead đã vẽ: BPMN tổng `PMS_Đồ án cuối kỳ_Final_Ver.bpmn`, sub-process `Buiness Docs/drawio/SP1..SP8.drawio` (PNG ở `Buiness Docs/images/`).

Đọc spec / docx theo phần cần (grep theo mã BR, tên entity), không đọc nguyên file lớn.
Không sửa gì trong `Prorotype Demo_PMS/`, `Buiness Docs/drawio/`, `Buiness Docs/images/`, docx, xlsx, BPMN.

## 3. Luật chung (bắt buộc)

### 3.1 Hai luật mới của BA lead
1. **Activity diagram vẽ DỌC**: swimlane là các cột đứng cạnh nhau, tên lane ở đầu cột, luồng chạy từ trên xuống, như `Buiness Docs/drawio/SP*.drawio`. Không vẽ lane ngang.
2. **Không ghi chú trên hình** (mọi loại: use case, activity, sequence, state, DFD, giao diện, ERD): không note, không khung chú thích, không `Note over` trong Mermaid, không câu giải thích dài. Bắt buộc lắm thì một nhãn cực ngắn vài chữ (vd câu hỏi gateway "Hài lòng?", nhãn nhánh "Yes" / "No" / "Trùng"). Giải thích, quy tắc, mã BR / SP: ghi vào `README.md`, không đặt lên hình.

### 3.2 Chữ trên hình
- Tiếng Việt + thuật ngữ Anh như docx định hướng: "Tự đánh giá Year-End", "Publish template", "Apply template", "Calibration Board".
- Tên actor giữ tiếng Anh: Corporate HR, Campus HR, L1 Manager, Employee, System; HRMS khi là hệ thống ngoài.
- Văn phong: "nhân viên" không "người"; "campus" không "pool"; "đánh giá" không bao giờ "chấm"; không viết "MY" (dùng Mid-Year, Self Rated / Manager Rated).
- Bell curve 3 đường: Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm).
- Không dữ liệu thật, không tên khách hàng, không nhắc môn học khác. Không bịa chức năng: bước nào cũng phải có gốc BR / SP / mục docx (ghi ở README).

### 3.3 Chất lượng hình
BA lead nhấn mạnh ba luật, soát lại ở mọi hình:
(1) Không đường nối nào chồng lên nhau (overlapping line).
(2) Không đường nào chạy trùng lên biên lane hay system boundary.
(3) Mũi tên vào hình phải rõ: đầu mũi tên chạm đúng cạnh hình, không đè lên chữ, không bị che, không lọt vào trong khung. Đường lặp đi vòng ngoài, vào cạnh trái hoặc cạnh trên ở chỗ trống, có đoạn thẳng ít nhất khoảng 20 px trước đầu mũi tên (bộ soát `dio.py` báo lỗi khi đoạn cuối ngắn hơn 22 px).

Các luật khác:
- Không đường nào chồng nhau, cắt qua hình, đè lên chữ, đè hay chạy dọc biên lane; không hai đường trùng nhau; nhãn đường không đè nhau, không đè biên lane.
- Căn lưới đều, khoảng cách rộng; chữ đọc được khi chiếu slide 16:9 (task 14 px, nhãn 12 px trở lên).
- Đường gấp khúc vuông góc trong activity / state / DFD; use case dùng đường thẳng.
- Mỗi hình render PNG rồi mở xem lại, sửa tới khi sạch (mục 8).

### 3.4 Style (đồng bộ với `Buiness Docs/drawio/SP*.drawio`)
- Font mặc định draw.io (Helvetica). Tiêu đề 22 px đậm, góc trái trên.
- User task: nền `#dae8fc`, viền `#6c8ebf`, bo góc. System task: nền `#e1d5e7`, viền `#9673a6`, chữ mở đầu bằng ⚙.
- Gateway: nền `#fff2cc`, viền `#d6b656`, chữ X (gộp nhánh để trống). Start `#d5e8d4` / `#82b366`; End `#f8cecc` / `#b85450`, viền dày.
- Đường thường `#444444`; đường lặp lại (loop back) cam `#d79b00`, dày hơn. Nhãn Yes xanh `#2D7600`, No đỏ `#B20000`.
- Header lane xám `#e6e6e6`; nền lane theo actor: Corporate HR `#f4f7fb`, Campus HR `#fbf8f1`, Employee `#f3f9f3`, L1 Manager `#fbf4f4`, System `#f7f3fa`.
- Chú giải (legend) ngắn ở chân hình như SP*: "Bắt đầu / kết thúc", "User task", "System task", "Rẽ / gộp nhánh", "Lặp lại".
- Use case: actor hình người, ellipse xanh như user task, system boundary viền xám; «include» / «extend» nét đứt, mũi tên mở; generalization tam giác rỗng. Mẫu: `Buiness Docs/Diagram Reference/21522072_LeThuanHieu_LAB1_EC312_O21.pdf` (trang 14), làm gọn hơn mẫu.

## 4. Đã có, không vẽ lại

- BPMN tổng: `PMS_Đồ án cuối kỳ_Final_Ver.bpmn` → `Buiness Docs/images/BPMN_Overall_Final.png`.
- Sub-process SP0 (bản đồ) và SP1 .. SP8: `Buiness Docs/drawio/SP*.drawio` → `Buiness Docs/images/SP*.png`.
- Sơ đồ tổ chức ORG1 .. ORG4, ma trận quyền ROLE1_Access, bell curve CAL1_BellCurve: `Buiness Docs/images/`.
- Bộ slide trong thư mục này (chi tiết, nguồn ở `README.md`):
  - Use case: UC-00 tổng quát, UC-01 thiết lập và giao mục tiêu, UC-02 đánh giá, UC-03 chuẩn hóa, công bố, dashboard.
  - Activity (dọc): AD-01 vòng đời chu kỳ, AD-02a template → Publish, AD-02b campus Apply → giao mục tiêu, AD-03 Year-End, AD-04 chuẩn hóa → Publish.
  - Sequence: SD-01 Apply → giao mục tiêu, SD-02 Year-End → tính điểm, SD-03 chuẩn hóa → Publish, SD-04 đề xuất sửa → duyệt.
  - ERD: `erd/PMS_full.dbml` (45 bảng), `erd/PMS_core.dbml` (15 bảng).
- Dùng lại được trong báo cáo; hình nào trùng nội dung với danh sách mục 6 thì ghi "đã có" và không vẽ lại.

## 5. Công cụ từng loại

| Loại | Công cụ | Cách làm |
|---|---|---|
| Use case | draw.io | Viết bằng bộ dựng `_build/dio.py` (như `_build/uc.py`) hoặc vẽ tay trong draw.io; lưu `.drawio` |
| Activity | draw.io | Như `_build/ad.py`: lớp `G` dựng lane cột đứng, hàng cách đều, tự đi đường vuông góc |
| State | draw.io | Dùng `dio.py`: trạng thái = hình bo góc (dùng `d.task`), chuyển = `d.flow` có nhãn sự kiện ngắn; start / end như activity |
| DFD | draw.io | Ký hiệu Gane-Sarson hoặc Yourdon (chọn một, dùng suốt): process tròn / bo góc, data store hai vạch, external entity chữ nhật |
| Sequence | Mermaid | Lưu `.mmd`; kiểm cú pháp bằng connector Mermaid (`validate_and_render_mermaid_diagram`, nạp qua ToolSearch); render PNG bằng `_build/render_mmd.py` |
| Sơ đồ giao diện | Whimsical | Connector Whimsical cần BA lead đăng nhập (`/mcp`) trước; chỉ tham khảo `Buiness Docs/Diagram Reference/BÁO CÁO WEB IS207_Nhóm 2.pdf`; lấy bố cục màn thật từ prototype (`Prorotype Demo_PMS/frontend`), không chép tên / thương hiệu của mẫu |
| ERD | dbdiagram.io | Đã có DBML; dán vào https://dbdiagram.io/d rồi Export PNG |

Render draw.io: `python _build/render_all.py <lọc> <scale>` (gọi `C:\Users\Admin\Downloads\Advanced BA course\_build_scripts\render.py`, Playwright + Edge, python hệ thống).
Bộ dựng `dio.py` tự soát lỗi hình khi `save()`; chỉ nhận hình in "0 lỗi soát".

PDF reference (chỉ đọc vài trang có hình, không đọc cả file):
- Use case: `Buiness Docs/Diagram Reference/21522072_LeThuanHieu_LAB1_EC312_O21.pdf`.
- Activity: mọi file trong `Buiness Docs/Diagram Reference/` đều được, nhưng mẫu cũ rối; bám style SP*.
- Sơ đồ giao diện: chỉ `Buiness Docs/Diagram Reference/BÁO CÁO WEB IS207_Nhóm 2.pdf`.
- `Buiness Docs/Diagram Reference/Nhóm-3_BaoCao_Framework.pdf`: tham khảo cách trình bày chung.
Đọc PDF: dùng `pymupdf` render đúng trang cần ra PNG trong thư mục tạm rồi mở xem.

## 6. Danh sách đầy đủ cần vẽ

### 6.1 Use case từng menu (`use-case/`)
| Mã | Menu | Nguồn |
|---|---|---|
| UC-M1 | 1. Dashboard: Overview theo role, mở D1 - D10, lọc, xuất Excel | `menu.yaml` menu 1; BR-36.6, BR-27.2; `api` dashboard |
| UC-M2.1 | 2.1 KRA - KPI Library: tạo / sửa / bật / tắt KRA, KPI | BR-42, BR-01, BR-03; statuses KPI, KRA |
| UC-M2.2 | 2.2 Template Library: template, rubric, publish / revoke, Apply, đề xuất, duyệt, withdraw, Version mới (Theo / Giữ) | BR-02, BR-04 .. BR-11, BR-38 .. BR-41 |
| UC-M3 | 3. Employee Goal Setting: danh sách, xem goal sheet, nộp mục tiêu, giao lại ngoại lệ | BR-13 .. BR-15, BR-39 |
| UC-M4 | 4. Normalization: board, áp mức, xem trước, publish, tab Cài đặt chuẩn hóa | BR-22 .. BR-28, BR-44.4, BR-44.5 |
| UC-M5 | 5. Team Appraisal Review: L1 / backup đánh giá Mid-Year, Year-End, comment, trao đổi với HR | BR-16, BR-17, BR-37, BR-43 .. BR-47 |
| UC-M6 | 6. My Appraisal Rating & Review: tự đánh giá, comment, xem kết quả | BR-16, BR-17, BR-34, BR-36, BR-46, BR-47 |
| UC-M7 | 7.1 Org Structure, 7.2 Employee Directory, bật / tắt pms_eligible | BR-29 .. BR-31, BR-45.1 |
| UC-M8 | 8.1 Policy, 8.2 Cycle, 8.3 Access Management, 8.4 Notification | BR-35, BR-30.2, BR-30.3, BR-32.1; statuses Policy, Cycle, User Account |
Thêm "Đăng nhập" nếu docx cần (BR-30.2; tài khoản chưa có role chỉ thấy 1.1 và 7.1, `menu_access.yaml` no_role).

### 6.2 Activity từng sub-process (`activity/`, dọc)
Một hình cho mỗi SP1 .. SP8 (AD-SP1 .. AD-SP8), bám đúng bước của `Buiness Docs/drawio/SP*.drawio`, thêm lane SYSTEM nếu cần, đủ nhánh theo BR:
- SP1: master data (policy, KRA - KPI, template, rubric, publish). Đã gần đủ ở AD-02a.
- SP2: chu kỳ và cấu hình cấp campus (đề xuất, duyệt, withdraw, Version mới Theo / Giữ, tự Rejected ở ngày khóa BR-39.7).
- SP3: giao mục tiêu và kiểm tra (đủ / trùng / chưa có template, nhân viên mới từ HRMS BR-13.2, nhắc Apply BR-39.12).
- SP4: xem và nộp mục tiêu, áp lại trong cửa sổ điều chỉnh, Submit lại, nhắc quá hạn (BR-15, BR-39.4, BR-39.8).
- SP5, SP6: Mid-Year tự đánh giá, L1 đánh giá, comment nhiều tầng, đóng 31/07, hệ thống nộp thay mục tiêu (BR-43.6).
- SP7: Year-End (đã có AD-03; thêm Auto Rating On / Off BR-18 nếu docx cần).
- SP8: tính điểm, chuẩn hóa, publish (đã có AD-04).

### 6.3 Sequence cho mọi luồng chính (`sequence/`)
Đặt tên bước dễ hiểu, không dán mã nguồn; mỗi file `.mmd` ghi nguồn ở dòng `%%` đầu file.
| Mã | Luồng | Code gốc |
|---|---|---|
| SD-05 | Corporate HR tạo, publish, revoke template | `api/templates.py`; `services/template/publish.py`, `revision.py` |
| SD-06 | Campus HR "Version mới": Theo hết (Apply ngay) / Giữ (gửi duyệt) | `api/campus.py` new_version; `services/campus/apply.py` version |
| SD-07 | Withdraw yêu cầu; tự Rejected khi tới ngày khóa | `services/campus/review.py` withdraw, auto_reject; `campus/lock_job.py` |
| SD-08 | Tạo, kích hoạt, sửa Appraisal Policy | `api/policies.py`; `services/policy/` |
| SD-09 | Tạo / clone, kích hoạt chu kỳ; job đổi giai đoạn theo ngày | `api/cycles.py`; `services/cycle/activate.py`, `stage_job.py` |
| SD-10 | Nhân viên xem rubric, nộp mục tiêu | `api/goal_sheets.py` rubric-viewed, submit; `services/goal/submit.py` |
| SD-11 | Giao lại goal sheet ngoại lệ | `services/goal/reassign.py` |
| SD-12 | Mid-Year: tự đánh giá, L1 đánh giá | `api/midyear.py`; `services/midyear/rating.py` |
| SD-13 | Mid-Year comment, trả lời, cảm xúc, file | `api/midyear.py` comments, reaction; `services/midyear/comments.py`, `reactions.py`, `comment_files.py` |
| SD-14 | Job đóng Mid-Year 31/07 (nộp thay, hoàn tất Mid-Year, gắn cờ) | `services/midyear/close_job.py` |
| SD-15 | Gia hạn tự đánh giá Year-End | `api/yearend.py` extend; `services/yearend/extend.py` |
| SD-16 | Job hết hạn self → 5B; L1 quá hạn tối đa | `services/yearend/due_job.py`, `l1_jobs.py` |
| SD-17 | Backup làm thay L1 nghỉ việc | `services/midyear/rater.py` |
| SD-18 | HRMS đổi Reports To / nhân viên mới / nghỉ việc | `api/demo_hrms.py`; `services/hrms_mock/apply.py`; `services/goal/l1.py`, `joiner.py` |
| SD-19 | Trao đổi L1 ↔ HR ở Year-End | `api/yearend.py` talk; `services/yearend/talk.py` |
| SD-20 | Tab Cài đặt chuẩn hóa | `api/normalization.py` settings; `services/normalization/settings.py` |
| SD-21 | Đóng chu kỳ | `services/cycle/close.py` |
| SD-22 | Dashboard: Overview, báo cáo, xuất Excel | `services/dashboard/` |
| SD-23 | Đăng nhập, quyền, `allowed_actions` | `api/auth.py`; `services/access/` |
| SD-24 | Tài khoản: tạo, khóa, mở khóa | `api/accounts.py`; `services/access/accounts.py`, `lock.py` |
| SD-25 | Cấu hình thông báo và gửi thông báo theo lịch | `api/notification_settings.py`; `services/notify/` |

### 6.4 State diagram cho mọi entity trong `spec/statuses.yaml` (`state/`)
KPI, KRA, Template, Rubric, Campus Template, Campus Request, Appraisal Cycle, Appraisal Policy, Goal Sheet, Normalization Record, User Account (11 hình, ST-01 .. ST-11).
Mỗi chuyển ghi tên sự kiện ngắn (vd "Publish", "Revoke", "Submit tự đánh giá"); guard, actor, BR ghi ở README. Goal Sheet có 3 cờ (Mid-Year chưa hoàn tất, Thiếu self-rating, Thiếu L1 rating): ghi ở README, không vẽ thành trạng thái.
Tên status giữ đúng `statuses.yaml`, riêng 3 status Mid-Year ghi đầy đủ trên hình và README: "Mid-Year Self Rated", "Mid-Year Manager Rated", "Mid-Year Completed" (BA lead đã chốt, mục 9).

### 6.5 DFD (`dfd/`)
- DFD-0 ngữ cảnh: PMS ở giữa; external entity Corporate HR, Campus HR, L1 Manager, Employee, HRMS (hồ sơ nhân viên), hệ thống nguồn achievement (Auto Rating, giả lập).
- DFD mức 0: 8 process theo SP1 .. SP8 (hoặc theo 8 menu, chọn một và ghi lý do ở README); data store theo nhóm bảng của ERD (D1 Tổ chức - tài khoản, D2 Thư viện - template, D3 Bản campus, D4 Policy - chu kỳ, D5 Goal sheet - đánh giá, D6 Chuẩn hóa, D7 Thông báo - nhật ký).
- DFD mức 1: tách từng process mức 0 (DFD-1.1 .. DFD-1.8). Luồng dữ liệu đặt tên bằng danh từ ngắn ("yêu cầu sửa template", "goal sheet", "điểm Year-End").

### 6.6 Sơ đồ giao diện (Whimsical, `ui/`)
Màn chính của 8 menu: 1.1 Overview (theo role), một trang D; 2.1 danh sách KRA - KPI và form KPI; 2.2 danh sách template, chi tiết template + rubric, drawer Đề xuất thay đổi, tab Yêu cầu sửa đổi; 3 danh sách goal sheet + chi tiết; 4 Calibration Board, popup Publish, tab Cài đặt; 5 danh sách direct report + tab Mid-Year / Year-End; 6 My Appraisal 2 tab; 7.1 org chart, 7.2 directory; 8.1 .. 8.4.
Lưu link Whimsical vào README và xuất PNG cùng tên vào `ui/`.

### 6.7 ERD
Đã có DBML (mục 4). Chỉ cần dán vào dbdiagram.io, sắp bảng theo nhóm màu, xuất `erd/PMS_full.png`, `erd/PMS_core.png`.

## 7. Đặt tên và thư mục

- Thư mục: `Buiness Docs/Report Diagrams/<loại>/` với loại = `use-case`, `activity`, `sequence`, `state`, `dfd`, `ui`, `erd`.
- Tên file: `<Mã>_<Ten_khong_dau>.<đuôi>`, vd `ST-09_Goal_Sheet.drawio` + `ST-09_Goal_Sheet.png`. Nguồn và PNG cùng tên.
- Mỗi hình thêm một mục trong `README.md` theo mẫu ở mục 7.1.

### 7.1 Mẫu README cho mỗi hình (dùng thẳng cho báo cáo docx và slide)

BA lead dùng phần diễn giải trong `README.md` để đưa thẳng vào báo cáo và slide, nên mỗi hình phải có đủ 4 phần:
1. **Chú thích hình** đầy đủ, làm tiêu đề mục: `### Hình <Mã>. <Tên đầy đủ>`, vd "Hình UC-00. Sơ đồ use case tổng quát của PMS", "Hình ST-09. Sơ đồ trạng thái Goal Sheet".
2. **Tóm tắt:** đúng 1 câu nói hình thể hiện gì, dùng được làm dòng trên slide.
3. **Diễn giải:** bullet ngắn, mỗi bullet một câu đầy đủ, văn báo cáo, tiếng Việt. Theo thứ tự:
   - actor / lane (hoặc entity, process) có trong hình;
   - các bước chính theo thứ tự;
   - rẽ nhánh và điều kiện (nêu tên gateway và từng nhánh Yes / No);
   - kết quả cuối.
   Mã BR / SP / mục docx / statuses đặt ở cuối mỗi ý, trong ngoặc, vd "(BR-34.1; SP7)".
4. **File:** đường dẫn file nguồn và PNG; với sequence thêm dòng "Nguồn code" (file API / service).
- Văn phong như mục 3.2: "nhân viên", "campus", "đánh giá", Self Rated / Manager Rated, Mid-Year, Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm).
- Hình gộp / tách so với kế hoạch: thêm một dòng "Ghi chú bộ hình" cuối nhóm, nói lý do.
- Xem `README.md` hiện có (UC-00 .. ERD-02) làm mẫu.

## 8. Checklist chất lượng và cách tự soát

Trước khi báo xong, mỗi hình:
- [ ] Bộ dựng in "0 lỗi soát" (đường cắt hình, đường cắt / chồng nhau, nhãn đè, chữ tràn, đè biên lane).
- [ ] Render PNG và mở xem (Read PNG): không còn đường chồng, đường trùng, chữ đè đường, mũi tên cụt hay đi ngược khó hiểu.
- [ ] Activity dọc, lane là cột, luồng từ trên xuống.
- [ ] Không note, không chú thích dài trên hình; nhãn chỉ vài chữ.
- [ ] Văn phong đúng mục 3.2 (grep file nguồn: không "chấm", không "pool", không "MY ", không "người" thay cho "nhân viên").
- [ ] Mỗi bước, nhánh, trạng thái có gốc trong README.
- [ ] Chữ đọc được khi thu hình vừa slide 16:9.

## 9. Nguồn mâu thuẫn đã chốt (BA lead, tài liệu bản 29, decision 0037)

Cả 6 điểm đã chốt, không còn điểm chờ:
1. Year-End trong BPMN tổng không có vòng phản hồi Employee ↔ L1. Các task "View Manager Rating", "Respond / Feedback ?", "Review Employee's Feedback / Respond" thuộc vòng Mid-Year (SP6), nối vào gateway "[Individual Rating] Merge to start the feedback process again" rồi mới sang "Conduct Self-rating" Year-End. Year-End ở BPMN: L1 "View Employee's Self Rating" → "Feedback ?" → (Yes) "Provide feedback on Employee's Self Rating" (một chiều, không vòng) → "Rate Employee Goal" → "Rating Data ?" (Automation Input / Manual Input → "Input Achievement"). AD-03, SD-02 vẽ đúng như vậy.
2. Báo Corporate HR bắt đầu chuẩn hóa: một lần ngày 01/12, báo thêm mỗi khi L1 Manager Submit trễ (tới hạn tối đa 15/12) (DR-26, BR-32.7). AD-01 và README ghi như vậy.
3. Ba status Mid-Year ghi đầy đủ trên hình và README: "Mid-Year Self Rated", "Mid-Year Manager Rated", "Mid-Year Completed"; không viết tắt.
4. Mọi hình, kể cả ERD, dùng "campus", không "pool". DBML hiển thị cột `calibration_campus`, `campus_or_emp`, `min_campus_size`; tên vật lý ghi ở Note của cột.
5. Luật mới BR-41.7: Campus HR Send for Approval thì hệ thống báo "Có yêu cầu sửa đổi mới" cho Corporate HR có campus đó trong campus phụ trách (không ai phụ trách thì mọi Corporate HR). BR-41.8: Corporate HR từ chối thì hệ thống báo Campus HR "Yêu cầu bị từ chối" kèm lý do. Danh mục thông báo nay có 23 loại (DR-33). AD-02b và SD-04 đã vẽ hai thông báo này cùng thông báo "Yêu cầu được duyệt".
6. Kích hoạt chu kỳ vẽ ở lane Campus HR; README ghi thêm "Corporate HR cũng kích hoạt được cho mọi campus (BR-12.1)", không vẽ thêm.

Nhắc anh Hưng:
- Mọi sequence / use case / activity / state / DFD có bước gửi duyệt hoặc từ chối yêu cầu của campus (SD-06 Version mới, SD-07 withdraw / tự Rejected, UC-M2.2, AD-SP2, ST-06 Campus Request, DFD process 2) phải có hai thông báo BR-41.7, BR-41.8.
- SD-25 (thông báo) dùng danh mục 23 loại theo DR-33.
- Prototype chưa có hai thông báo này (bổ sung code riêng); hình vẽ theo tài liệu, không theo code ở điểm này.

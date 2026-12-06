# Report Diagrams: hình cho slide và báo cáo PMS

Phần diễn giải dưới đây dùng thẳng cho báo cáo docx và slide. Trên hình không có ghi chú; mọi giải thích và gốc BR / SP nằm ở đây.
Mỗi hình có file nguồn và PNG cùng tên. Hướng dẫn vẽ nốt bộ đầy đủ: [HANDOVER_DIAGRAMS.md](HANDOVER_DIAGRAMS.md).

Mẫu cho mỗi hình: chú thích hình, một câu tóm tắt (dùng làm dòng trên slide), diễn giải từng ý, file.

---

## 1. Sơ đồ use case

### Hình UC-00. Sơ đồ use case tổng quát của PMS

**Tóm tắt:** PMS phục vụ bốn nhóm người dùng qua 8 menu, cùng hai tác nhân hệ thống là HRMS và System.

- Hệ thống có bốn actor người dùng: Corporate HR, Campus HR, L1 Manager và Employee (`menu_access.yaml`).
- Campus HR và L1 Manager kế thừa Employee, vì họ cũng là nhân viên được đánh giá nên dùng được mọi use case của Employee (`menu_access.yaml` MN-6).
- Corporate HR dùng nhiều chức năng nhất: Dashboard, thư viện KRA - KPI và template, cấu hình policy - chu kỳ - tài khoản, goal sheet, tổ chức, thông báo và chuẩn hóa - công bố kết quả (menu 1, 2, 3, 4, 7, 8).
- Campus HR quản lý thư viện và template ở cấp campus, cấu hình chu kỳ và tài khoản của campus mình (menu 2, 8.1 - 8.3; BR-10.1, BR-12.1).
- Employee xem Dashboard, goal sheet, tổ chức, thông báo, và tự đánh giá, xem kết quả ở menu 6 (menu 1, 3, 6, 7, 8.4).
- L1 Manager đánh giá nhân viên trực tiếp ở menu 5 (menu 5; BR-29.1).
- Chỉ Corporate HR sửa cấu hình thông báo; các role khác chỉ xem (MN-8.4).
- HRMS là hệ thống ngoài, đưa hồ sơ nhân viên mới, nhân viên nghỉ việc và thay đổi Reports To vào PMS (BR-13.2, BR-29.1, BR-30.3).
- System chạy các system task: giao mục tiêu, tính điểm, nhắc hạn, khóa theo hạn và gửi thông báo (BR-32.1).

File: `use-case/UC-00_Tong_quat.drawio`, `.png`.

### Hình UC-01. Sơ đồ use case thiết lập và giao mục tiêu

**Tóm tắt:** Corporate HR dựng policy, thư viện và template; Campus HR Apply template để hệ thống tự giao mục tiêu cho nhân viên.

- Corporate HR tạo và kích hoạt Appraisal Policy, là điều kiện để kích hoạt chu kỳ (BR-35.3, BR-35.5; SP1).
- Corporate HR quản lý KRA - KPI Library; chỉ Corporate HR được tạo, sửa KRA - KPI (BR-42.1; SP1).
- Corporate HR tạo, sửa Designation Based Template gồm chức danh, Cơ sở áp dụng, KRA - KPI và trọng số (BR-38.1, BR-38.9, BR-02.1; SP1).
- "Customize rubric" là «extend» của "Tạo / sửa template", vì rubric mặc định được sinh tự động và Corporate HR chỉ sửa khi cần (BR-04.1, BR-06.1).
- Corporate HR Publish hoặc Revoke template, và duyệt hoặc từ chối yêu cầu sửa template của campus (BR-38.2, BR-38.6, BR-10.3, BR-11.1; SP2).
- Corporate HR và Campus HR đều tạo, clone, kích hoạt Appraisal Cycle và giao lại goal sheet ngoại lệ (statuses Appraisal Cycle; BR-14.1).
- Campus HR đề xuất sửa template ở campus rồi gửi duyệt (BR-10.1, BR-40.5; SP2).
- "Apply template cho campus" «include» "Tự giao mục tiêu", vì khi Campus HR bấm Apply thì hệ thống giao mục tiêu ngay (BR-39.10; SP3).
- "Xem và Submit mục tiêu" của Employee «include» "Xem rubric từng KPI", vì nút Submit chỉ bật khi nhân viên đã mở rubric của mọi KPI (BR-15.1; SP4).

File: `use-case/UC-01_Thiet_lap_giao_muc_tieu.drawio`, `.png`.

### Hình UC-02. Sơ đồ use case đánh giá Mid-Year và Year-End

**Tóm tắt:** Nhân viên tự đánh giá, L1 Manager đánh giá, Campus HR gia hạn, hệ thống tính điểm và khóa theo hạn.

- Employee tự đánh giá Mid-Year và Year-End; L1 Manager đánh giá direct report ở cả hai đợt (SP5, SP6, SP7).
- Cả bốn use case đánh giá đều «include» "Nhập achievement, chọn mức theo rubric (có mức gợi ý), điền Tổng kết" (BR-17.2, BR-18.3, BR-47.1, BR-47.5).
- "Đánh giá Year-End của direct report" «include» "Tính điểm Year-End", vì hệ thống tính điểm ngay khi L1 Manager Submit (BR-32.3).
- Employee, L1 Manager và Campus HR comment, trả lời trên goal sheet trong Mid-Year (BR-16.1, BR-16.4).
- L1 Manager trao đổi với HR ở Year-End; trao đổi này là nội bộ, nhân viên không thấy (BR-37.2).
- Campus HR gia hạn tự đánh giá Year-End cho từng nhân viên, bắt buộc ghi lý do (BR-34.1).
- Employee xem kết quả cuối sau khi Corporate HR Publish (BR-36.5).
- System khóa theo hạn: đóng Mid-Year hết 31/07, tính 5B phần self khi nhân viên không Submit, khóa khi L1 Manager quá hạn tối đa (BR-43.3, BR-34.2, BR-44.3).
- L1 Manager gồm cả backup resource làm thay khi L1 nghỉ việc và L1 mới khi HRMS đổi Reports To (BR-45.2, BR-45.3, BR-29.3, BR-29.4).

File: `use-case/UC-02_Danh_gia.drawio`, `.png`.

### Hình UC-03. Sơ đồ use case chuẩn hóa, công bố kết quả và Dashboard

**Tóm tắt:** Corporate HR chuẩn hóa điểm theo từng campus, Publish kết quả và đóng chu kỳ; mọi role xem Dashboard.

- Chỉ Corporate HR được chuẩn hóa và công bố (BR-24.1; SP8).
- Corporate HR xem Calibration Board của từng campus với bell curve Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm) và mức gợi ý (BR-26.1, BR-28.1).
- Corporate HR cấu hình cài đặt chuẩn hóa: guideline distribution và số nhân viên tối thiểu (BR-27.1, BR-25.2).
- "Áp mức chuẩn hóa cho campus hoặc từng nhân viên" bắt buộc ghi lý do và «include» "Tính lại điểm (Re-Calculate Rating Score)" (BR-23.1, BR-23.2, BR-24.2, BR-32.4).
- "Xem trước Post Norm" là «extend» của việc áp mức, vì Corporate HR có thể xem trước hoặc không (BR-28.1).
- "Publish kết quả của campus" «include» "Lưu bản cài đặt chuẩn hóa của chu kỳ" và "Gửi thông báo kết quả" (BR-27.3; SP8).
- Corporate HR đóng chu kỳ khi mọi campus đã Publish (statuses Appraisal Cycle `close_cycle`).
- Employee xem kết quả cuối (final rating) sau khi Publish (BR-36.5).
- Corporate HR, Campus HR, L1 Manager và Employee xem Dashboard theo phạm vi dữ liệu của mình (BR-36.6; menu 1).

File: `use-case/UC-03_Chuan_hoa_cong_bo_dashboard.drawio`, `.png`.

---

## 2. Sơ đồ hoạt động (activity, swimlane dọc)

### Hình AD-01. Sơ đồ hoạt động vòng đời một chu kỳ đánh giá

**Tóm tắt:** Một chu kỳ đi từ tạo policy, giao mục tiêu, Mid-Year, Year-End tới chuẩn hóa, công bố và đóng chu kỳ.

- Sơ đồ có năm lane: Corporate HR, Campus HR, Employee, L1 Manager và System (BPMN tổng).
- Corporate HR tạo và kích hoạt Appraisal Policy, rồi tạo KRA - KPI Library và Publish template (BPMN tổng; SP1; BR-35, BR-38.6).
- Campus HR kích hoạt Appraisal Cycle; chu kỳ chỉ kích hoạt được khi đã có policy Active cho campus và năm đó (BR-35.5; SP2).
- Corporate HR cũng kích hoạt được chu kỳ cho mọi campus; hình chỉ vẽ ở lane Campus HR (BR-12.1; statuses Appraisal Cycle `activate_cycle`).
- Campus HR Apply template, hệ thống tự giao mục tiêu, nhân viên Submit mục tiêu trước 28/02 (BR-39.10, BR-15.1; SP3, SP4).
- Ở Mid-Year, nhân viên tự đánh giá (01/06 - 20/06), L1 Manager đánh giá (hạn 15/07), hệ thống đóng Mid-Year hết 31/07; Mid-Year không tính vào điểm (BR-43.1, BR-43.3, BR-33.2; SP5, SP6).
- Ở Year-End, nhân viên tự đánh giá (01/10 - 31/10), L1 Manager đánh giá (hạn 30/11), hệ thống tính điểm khi L1 Manager Submit (BR-34.1, BR-44.1, BR-32.3; SP7).
- Hệ thống báo Corporate HR bắt đầu chuẩn hóa một lần vào ngày 01/12, và báo thêm mỗi khi L1 Manager Submit trễ (tới hạn tối đa 15/12) (DR-26, BR-32.7).
- Corporate HR chuẩn hóa và Publish kết quả từng campus (BR-24.1; SP8).
- Sau Publish, luồng chia song song: hệ thống gửi thông báo để nhân viên xem kết quả cuối, còn Corporate HR làm tiếp campus khác (BR-36.5).
- Tại gateway "Đã Publish hết?", nếu còn campus chưa Publish thì quay lại bước chuẩn hóa; nếu đã hết thì Corporate HR đóng chu kỳ (statuses `close_cycle`).

File: `activity/AD-01_Vong_doi_chu_ky.drawio`, `.png`.

### Hình AD-02a. Sơ đồ hoạt động thiết lập policy, KRA - KPI, template và Publish

**Tóm tắt:** Corporate HR dựng policy, KRA - KPI, template và rubric; hệ thống chỉ cho Publish khi template hợp lệ.

- Sơ đồ có hai lane: Corporate HR và System (SP1).
- Corporate HR tạo và kích hoạt Appraisal Policy (BR-35.2, BR-35.3).
- Corporate HR tạo KRA - KPI trong library và chuyển KPI từ Draft sang Active; chỉ KPI Active mới đưa được vào template (BR-42.1, BR-01.1).
- Corporate HR tạo hoặc sửa template: chọn chức danh, Cơ sở áp dụng, KRA - KPI và trọng số từng tầng (BR-38.9, BR-02.1).
- Tại gateway "Customize rubric?", nếu Yes thì Corporate HR sửa range hoặc mô tả từng mức và rubric chuyển thành Customized; nếu No thì giữ rubric mặc định (BR-04.1, BR-06.1, BR-08.1).
- Corporate HR bấm Publish, hệ thống kiểm: trọng số hai tầng đủ 100%, mọi KPI Active, rubric đúng quy tắc range (BR-38.6, BR-02.2).
- Tại gateway "Đủ điều kiện?", nếu No thì hệ thống báo chỗ chưa đúng và Corporate HR quay lại sửa template; nếu Yes thì template chuyển sang Published và mọi campus trong Cơ sở áp dụng nhận status New (statuses Template, Campus Template).
- Khi AD-02b gặp nhánh "Chưa có template", Corporate HR quay về bước tạo hoặc sửa template ở hình này (BR-14.2).

File: `activity/AD-02a_Template_Publish.drawio`, `.png`.

### Hình AD-02b. Sơ đồ hoạt động campus Apply template và giao mục tiêu

**Tóm tắt:** Campus HR Apply template, có thể qua bước đề xuất và duyệt; hệ thống giao mục tiêu và xử lý trường hợp trùng hoặc chưa có template.

- Sơ đồ có bốn lane: Corporate HR, System, Campus HR và Employee; lane System nằm giữa để các thông báo đi thẳng giữa Corporate HR và Campus HR (SP2, SP3, SP4).
- Campus HR kích hoạt Appraisal Cycle; mọi template Published áp cho campus về status New trong chu kỳ (BR-35.5, BR-40.7).
- Corporate HR cũng kích hoạt được chu kỳ cho mọi campus; hình chỉ vẽ ở lane Campus HR (BR-12.1; statuses Appraisal Cycle `activate_cycle`).
- Campus HR xem template ở menu 2.2; tại gateway "Cần sửa?", nếu No thì đi thẳng tới bước Apply (BR-40.6).
- Nếu Yes, Campus HR đề xuất sửa KRA - KPI, trọng số, rubric rồi Send for Approval; mỗi template ở một campus chỉ có một yêu cầu đang chờ (BR-10.1, BR-40.5, BR-41.6).
- Khi Campus HR gửi yêu cầu, hệ thống báo "Có yêu cầu sửa đổi mới" cho Corporate HR có campus đó trong campus phụ trách; nếu không ai phụ trách thì báo mọi Corporate HR (BR-41.7).
- Tại gateway "Duyệt?", nếu Approve thì hệ thống báo Campus HR "Yêu cầu được duyệt" và Campus HR Apply bản đã duyệt (BR-10.3).
- Nếu Reject, Corporate HR bắt buộc ghi lý do; hệ thống báo Campus HR "Yêu cầu bị từ chối" kèm lý do, và Campus HR xem lại template (BR-11.1, BR-11.2, BR-41.8).
- Trước khi Apply, hệ thống báo số nhân viên được giao, số nhân viên trùng template và số nhân viên phải Submit lại; từ ngày khóa thì không Apply được, trừ lần Apply đầu (BR-39.5, BR-39.6, BR-39.11).
- Hệ thống tự giao mục tiêu cho nhân viên Active, có pms_eligible = Y và có tài khoản (BR-13.1, BR-39.10).
- Tại gateway kết quả giao: nhánh "Đủ" thì hệ thống báo nhân viên, nhân viên xem mục tiêu và rubric rồi Submit (BR-15.1); nhánh "Trùng" thì goal sheet vào Exception và Campus HR giao lại thủ công (BR-14.1); nhánh "Chưa có template" thì hệ thống báo Corporate HR và Campus HR, Corporate HR bổ sung template ở AD-02a (BR-14.2).

File: `activity/AD-02b_Campus_Apply_giao_muc_tieu.drawio`, `.png`.

### Hình AD-03. Sơ đồ hoạt động đánh giá Year-End

**Tóm tắt:** Nhân viên tự đánh giá có hạn và gia hạn; L1 Manager hoặc backup đánh giá có hạn tối đa; hệ thống tính điểm hoặc khóa.

- Sơ đồ có bốn lane: Employee, Campus HR, System và L1 Manager (SP7).
- Nhân viên tự đánh giá Year-End: nhập achievement, chọn mức, ghi nhận xét và điền Tổng kết 5 ô (BR-17.3, BR-47.5).
- Tại gateway "Submit đúng hạn?" (31/10 hoặc hạn đã gia hạn), nếu Yes thì nhân viên Submit và hệ thống báo L1 Manager (BR-19.1, BR-32.6).
- Nếu No, Campus HR quyết định "Gia hạn?": nếu gia hạn thì tối đa số ngày làm việc của policy (POL-2026: 5 ngày), bắt buộc lý do, và nhân viên tự đánh giá tiếp (BR-34.1).
- Nếu không gia hạn, hệ thống khóa, tính phần self là 5B ở mọi KPI, gắn cờ "Thiếu self-rating"; L1 Manager vẫn đánh giá bình thường (BR-34.2).
- Tại gateway "L1 đã nghỉ việc?" (chưa có nhân viên thay), nếu No thì L1 Manager xem tự đánh giá và làm các bước tiếp theo; nếu Yes thì backup resource làm thay, có nhãn "Làm thay cho …" (BR-45.3, BR-45.4).
- Khi HRMS đổi Reports To, L1 mới làm tiếp các bước còn lại (BR-29.3, BR-45.6).
- Tại gateway "Nhận xét?", nếu Yes thì L1 Manager nhận xét tự đánh giá của nhân viên trên từng KPI; đây là nhận xét một chiều, nhân viên không trả lời ở Year-End (BPMN tổng "Provide feedback on Employee's Self Rating"; SP7; BR-37.1).
- L1 Manager đánh giá Year-End từng KPI; tại gateway "Rating Data?", nhánh Automation Input lấy achievement đồng bộ từ hệ thống ngoài, nhánh Manual Input thì L1 Manager nhập Achievement (Manager) (BPMN tổng "Rating Data ?"; SP7; BR-18.1, BR-18.2).
- L1 Manager chọn mức theo rubric; mức gợi ý tính từ progress so với range (BPMN tổng "Rate score based on associated Rubric"; BR-17.2, BR-08.3).
- Tại gateway "Trước 15/12?": hạn 30/11 chỉ để nhắc, L1 Manager vẫn Submit được tới hạn tối đa của policy (BR-44.1, BR-44.2).
- Nếu Yes, L1 Manager Submit, rating khóa, hệ thống tính điểm Year-End theo tỷ lệ Self : L1 của policy (BR-37.3, BR-32.3, BR-20.2, BR-33.1).
- Nếu No, hệ thống khóa phần đánh giá, gắn cờ "Thiếu L1 rating"; nhân viên này không vào chuẩn hóa và không có final rating (BR-44.3).
- Year-End không có trao đổi giữa nhân viên và L1 Manager (BR-37.1).

File: `activity/AD-03_Danh_gia_Year-End.drawio`, `.png`.

### Hình AD-04. Sơ đồ hoạt động chuẩn hóa và Publish kết quả của campus

**Tóm tắt:** Corporate HR áp mức chuẩn hóa, xem lại tới khi hài lòng, rồi Publish; hệ thống khóa kết quả, lưu cài đặt và báo nhân viên.

- Sơ đồ có ba lane: Corporate HR, System và Employee (SP8).
- Corporate HR xem Calibration Board của campus với bell curve Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm) và mức gợi ý; mức gợi ý chỉ có khi campus đủ số nhân viên tối thiểu (BR-26.1, BR-25.2, BR-28.1).
- Tại gateway chọn phạm vi, Corporate HR chọn mức cho cả campus hoặc mức riêng cho từng nhân viên; mức riêng ghi đè mức campus và mỗi lần chọn đều bắt buộc lý do (BR-23.1, BR-23.2, BR-24.2).
- Corporate HR xem trước Post Norm rồi áp mức (BR-28.1).
- Hệ thống tính lại điểm: điểm sau chuẩn hóa = MIN(10, MAX(1, điểm Year-End × (1 + mức %))), luôn tính từ điểm trước chuẩn hóa, không cộng dồn (BR-22.1, BR-23.1, BR-32.4).
- Tại gateway "Hài lòng?", nếu No thì Corporate HR chuẩn hóa lại; nếu Yes thì Publish và xác nhận trong popup (BPMN SP8 "Satisfied?").
- Trong popup, nhân viên chưa có mức nhận No Change 0% với lý do Corporate HR nhập; chỉ Publish được khi mọi nhân viên đã có L1 rating hoặc đã qua hạn tối đa (BR-44.4, BR-44.5).
- Hệ thống khóa kết quả: goal sheet và chu kỳ của campus chuyển sang Published (statuses Goal Sheet, Appraisal Cycle).
- Hệ thống lưu bản cài đặt chuẩn hóa đang dùng của chu kỳ, để sửa cài đặt sau này không làm đổi kết quả đã Publish (BR-27.3).
- Hệ thống gửi thông báo kết quả; nhân viên xem final rating và nhận xét của L1 Manager (BR-36.5).

File: `activity/AD-04_Chuan_hoa_Publish.drawio`, `.png`.

Ghi chú bộ hình: AD-02 trong đề xuất ban đầu được tách thành AD-02a và AD-02b để mỗi hình vừa một slide.

---

## 3. Sơ đồ tuần tự (sequence)

Thành phần chung: giao diện (React), API (FastAPI), các dịch vụ nghiệp vụ ở backend, dịch vụ thông báo và CSDL (PostgreSQL). Chữ trên mũi tên vắt qua lifeline là cách Mermaid vẽ, không chỉnh được.

### Hình SD-01. Sơ đồ tuần tự campus Apply template và hệ thống giao mục tiêu

**Tóm tắt:** Campus HR xem trước rồi xác nhận Apply; hệ thống lưu bản đang dùng, áp lại goal sheet cũ và giao mục tiêu cho từng nhân viên.

- Campus HR bấm Apply và chọn cách Apply: theo version mới, bản đã duyệt hoặc nguyên bản gốc (BR-39.2, BR-40.4, BR-40.6).
- Lần gọi đầu chỉ xem trước: hệ thống kiểm quyền, revision và hạn, rồi đếm số nhân viên được giao, trùng template, chưa có template và phải Submit lại (BR-39.5, BR-39.6).
- Campus HR xác nhận; nếu theo version mới mà tổng trọng số khác 100% thì hệ thống chặn và báo tổng nào chưa đủ (BR-02.3).
- Nếu hợp lệ, hệ thống chuyển template ở campus sang Applied và lưu bản đang dùng (BR-39.2).
- Hệ thống áp lại goal sheet đã giao của template trong cửa sổ điều chỉnh; nhân viên có mục tiêu thay đổi phải Submit lại (BR-39.4).
- Hệ thống giao mục tiêu cho từng nhân viên đủ điều kiện: khớp đúng một template thì goal sheet sang Assigned và nhân viên được báo hạn nộp (BR-13.1, BR-39.1).
- Trùng template hoặc chưa có template thì goal sheet vào Exception; riêng trường hợp chưa có template, hệ thống báo Corporate HR và Campus HR (BR-14.1, BR-14.2).

Nguồn code: `api/campus.py` (apply_campus), `services/campus/apply.py`, `current.py`, `services/goal/assign.py`, `reapply.py`, `match.py`.
File: `sequence/SD-01_Campus_Apply_giao_muc_tieu.mmd`, `.png`.

### Hình SD-02. Sơ đồ tuần tự đánh giá Year-End và tính điểm

**Tóm tắt:** Nhân viên Submit tự đánh giá, L1 Manager đánh giá và Submit, hệ thống tính điểm Year-End.

- Nhân viên nhập Achievement (Emp.), chọn mức, ghi nhận xét và Tổng kết; hệ thống trả progress và mức gợi ý theo rubric (BR-17.1, BR-17.2).
- Khi nhân viên Submit, hệ thống kiểm quyền, revision, hạn và kiểm đủ mức ở mọi KPI cùng 5 ô Tổng kết; thiếu thì chặn (BR-19.1, BR-47.5).
- Nếu đủ, goal sheet sang YE Self-Rated; với KPI nhập tay, ô Achievement (Manager) được điền sẵn bằng số của nhân viên (BR-18.2).
- Hệ thống báo L1 Manager hoặc backup (BR-32.6, BR-45.3). Trước khi Publish, nhân viên không thấy mức và điểm của L1 Manager (BR-36.1).
- L1 Manager mở direct report ở menu 5 và xem tự đánh giá; nếu muốn, L1 Manager nhận xét tự đánh giá của nhân viên trên từng KPI, một chiều (SP7; BR-37.1).
- Với KPI Auto Rating On (Automation Input), Achievement (Manager) đã đồng bộ sẵn từ hệ thống ngoài và L1 Manager sửa được; với Manual Input, L1 Manager tự nhập (BR-18.1, BR-18.2).
- L1 Manager chọn mức theo rubric, điền Tổng kết, lưu nháp rồi Submit (BR-17.3, BR-18.3, BR-47.5).
- Hệ thống kiểm quyền (L1 hiện tại hoặc backup), đủ KPI và hạn tối đa 15/12, rồi chuyển goal sheet sang YE Manager-Rated và lưu ai đã Submit (BR-44.1, BR-45.3).
- Hệ thống tính điểm: điểm KPI = tỷ lệ self × điểm mức Self Rated + tỷ lệ L1 × điểm mức Manager Rated (POL-2026: 30 : 70), gộp theo trọng số KPI và KRA, rồi lưu và chuyển goal sheet sang Pre-Normalized (BR-20.1, BR-20.2, BR-21.1, BR-33.1, BR-32.3).
- Nếu L1 Manager Submit sau 01/12, hệ thống báo Corporate HR có nhân viên mới vào chuẩn hóa (BR-32.7, BR-44.4).
- Rating của L1 Manager khóa sau khi Submit (BR-37.3).

Nguồn code: `api/yearend.py`, `services/yearend/rating.py`, `l1_rating.py`, `scoring.py`, `services/rating/score.py`.
File: `sequence/SD-02_Danh_gia_Year-End_tinh_diem.mmd`, `.png`.

### Hình SD-03. Sơ đồ tuần tự chuẩn hóa và Publish kết quả

**Tóm tắt:** Corporate HR xem board, xem trước, áp mức chuẩn hóa, rồi Publish cả campus trong một giao dịch.

- Corporate HR chọn chu kỳ và campus; hệ thống lập Calibration Board từ goal sheet đã có L1 rating và cài đặt chuẩn hóa (BR-19.2, BR-28.1).
- Board gồm bảng điểm, bell curve Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm) và mức gợi ý (BR-26.1).
- Corporate HR chọn mức và xem trước; hệ thống tính thử Post Norm, không lưu (BR-28.1).
- Corporate HR áp mức cho cả campus hoặc cho một nhân viên, kèm lý do; hệ thống kiểm quyền, revision và lý do (BR-23.2, BR-24.2).
- Hệ thống ghi bản ghi chuẩn hóa ở Draft, tính lại điểm, chuyển goal sheet sang Normalized và bản ghi sang Applied (BR-22.1, BR-32.4; statuses Normalization Record).
- Corporate HR bấm Publish; popup báo số nhân viên, số nhân viên chưa có mức sẽ nhận No Change 0% và số nhân viên chờ L1 (BR-44.4, BR-44.5).
- Trong một giao dịch, hệ thống kiểm điều kiện, áp No Change 0% cho nhân viên chưa có mức, chuyển goal sheet sang Published, bản ghi sang Confirmed và chu kỳ của campus sang Published (statuses Goal Sheet, Appraisal Cycle).
- Hệ thống đóng trao đổi L1 với HR, gửi thông báo kết quả và lưu bản cài đặt chuẩn hóa của chu kỳ (BR-37.4, BR-27.3).

Nguồn code: `api/normalization.py`, `services/normalization/board.py`, `apply.py`, `publish.py`, `snapshot.py`.
File: `sequence/SD-03_Chuan_hoa_Publish.mmd`, `.png`.

### Hình SD-04. Sơ đồ tuần tự Campus HR đề xuất sửa template và Corporate HR duyệt

**Tóm tắt:** Campus HR gửi đề xuất sửa template; Corporate HR duyệt để campus Apply, hoặc từ chối có lý do để campus sửa lại.

- Campus HR mở drawer Đề xuất thay đổi: chọn, bỏ, thêm KRA - KPI, sửa trọng số và rubric trong phạm vi campus mình (BR-10.1, BR-10.2).
- Hệ thống kiểm quyền, hạn, trọng số hai tầng 100% và quy tắc range; sai thì chặn và báo chỗ chưa đúng (BR-02.3, BR-08.2, BR-39.6).
- Nếu hợp lệ, hệ thống hiện các dòng New / Old; Campus HR Send for Approval và hệ thống tạo yêu cầu REQ-xxx (BR-41.1).
- Hệ thống báo "Có yêu cầu sửa đổi mới" cho Corporate HR có campus đó trong campus phụ trách, không ai phụ trách thì báo mọi Corporate HR (BR-41.7; DR-33).
- Yêu cầu và template ở campus chuyển sang Waiting Approval; bản đang dùng vẫn giữ hiệu lực tới khi Apply bản mới (BR-40.3, BR-41.6).
- Corporate HR mở tab Yêu cầu sửa đổi và xem từng dòng New / Old; Corporate HR không sửa trực tiếp yêu cầu (BR-11.2).
- Nếu duyệt, yêu cầu và template ở campus sang Approved, hệ thống báo Campus HR "Yêu cầu được duyệt", rồi Campus HR Apply bản đã duyệt như SD-01 (BR-10.3, BR-39.2).
- Nếu từ chối, Corporate HR bắt buộc ghi lý do, có thể ghi ở từng dòng; yêu cầu và template ở campus sang Rejected, hệ thống báo Campus HR "Yêu cầu bị từ chối" kèm lý do, Campus HR sửa rồi gửi lại (BR-11.1, BR-41.8).
- Hai thông báo "Có yêu cầu sửa đổi mới" và "Yêu cầu bị từ chối" vẽ theo tài liệu bản 29 (decision 0037); prototype sẽ bổ sung sau (DR-33, danh mục 23 loại thông báo).

Nguồn code: `api/campus.py` (propose, approve, reject), `services/campus/send.py`, `proposal.py`, `review.py`.
File: `sequence/SD-04_De_xuat_sua_template_duyet.mmd`, `.png`.

Ghi chú bộ hình: SD-04 là hình thêm so với đề xuất, vì luồng duyệt yêu cầu của campus hay được hỏi khi demo menu 2.2.

---

## 4. Sơ đồ thực thể liên kết (ERD)

### Hình ERD-01. Sơ đồ ERD lõi của PMS

**Tóm tắt:** 15 bảng lõi nối tổ chức, thư viện tiêu chí, template, chu kỳ, goal sheet và chuẩn hóa.

- Nhóm tổ chức: org_unit (đơn vị, campus), designation (chức danh), employee (nhân viên, có reports_to là L1 Manager và backup_resource) (BR-29.1, BR-45.1).
- Nhóm thư viện: kra, kpi; một KRA có nhiều KPI (BR-03.1, BR-42.1).
- Nhóm template: template, template_kra_line, template_kpi_line (trọng số hai tầng) và rubric_line (10 mức, range) (BR-02, BR-03.2, BR-04.1).
- Nhóm bản campus: campus_template giữ status của mỗi template ở mỗi campus trong mỗi chu kỳ (BR-41.1).
- Nhóm policy - chu kỳ: appraisal_policy giữ tỷ lệ Self : L1 và các hạn; appraisal_cycle chốt policy khi kích hoạt (BR-35.1, BR-35.5).
- Nhóm đánh giá: goal_sheet (một nhân viên, một chu kỳ) và goal_line (mỗi KPI, mức Self Rated / Manager Rated, điểm KPI) (BR-39.1, BR-20.2).
- Nhóm chuẩn hóa: normalization_record giữ mức, lý do, vòng chuẩn hóa của campus hoặc từng nhân viên (BR-23, BR-24.2).

File: `erd/PMS_core.dbml` (dán vào dbdiagram.io để xuất PNG).

### Hình ERD-02. Sơ đồ ERD đầy đủ của PMS

**Tóm tắt:** Toàn bộ 45 bảng của prototype, chia 7 nhóm màu theo phân hệ.

- Bảy nhóm: Tổ chức và tài khoản; Thư viện KRA - KPI và template; Bản campus; Policy và chu kỳ; Goal sheet và đánh giá; Chuẩn hóa và công bố; Hệ thống (`backend/app/data/*_tables.py`).
- Ngoài bảng lõi, hình có thêm: tài khoản và role, version template và policy, yêu cầu sửa của campus, comment - cảm xúc - file, Tổng kết, cài đặt chuẩn hóa và bản lưu theo chu kỳ, thông báo, nhật ký, thay đổi từ HRMS (BR-16, BR-27.3, BR-30, BR-32.1, BR-35.9, BR-41, BR-46, BR-47).
- Note của cột lấy từ `spec/data_dictionary.yaml`; Note của bảng liệt kê status theo `spec/statuses.yaml`; Note chỉ hiện khi rê chuột, không in lên ảnh.

File: `erd/PMS_full.dbml`.

Quy ước ERD: tên bảng, tên cột giữ đúng tên vật lý trong code (tiếng Anh, snake_case). Riêng ba cột mà code đặt tên cũ được hiển thị bằng chữ "campus": `calibration_campus`, `campus_or_emp`, `min_campus_size`; tên vật lý ghi ở Note của cột. Trong Note, các status Mid-Year ghi đầy đủ: Mid-Year Self Rated, Mid-Year Manager Rated, Mid-Year Completed. Bản lõi bỏ các cột có chữ `my_` (Mid-Year).
Sinh lại khi model đổi (chạy trong `Prorotype Demo_PMS/backend`): `PYTHONPATH=. .venv/Scripts/python.exe "../../Buiness Docs/Report Diagrams/_build/gen_dbml.py" "../../Buiness Docs/Report Diagrams/erd"`.

---

## 5. Bộ dựng `_build/`

- `dio.py`: dựng draw.io bằng tọa độ tuyệt đối; tự soát đường cắt hình, hai đường cắt / chồng nhau, nhãn đè hình / đè nhau, chữ tràn, đường chạy dọc biên lane, chữ đè biên lane.
- `uc.py`, `ad.py`: nguồn của các hình use case, activity. Chạy `python uc.py ../use-case`, `python ad.py ../activity`; phải in "0 lỗi soát".
- `render_all.py [lọc] [scale]`: `.drawio` → PNG (dùng `_build_scripts/render.py`). `render_mmd.py [lọc] [scale]`: `.mmd` → PNG (Playwright + Edge + mermaid 10.9.1).
- `gen_dbml.py`: sinh DBML từ model SQLAlchemy.
- Sửa tay `.drawio` trong draw.io cũng được, nhưng chạy lại `uc.py` / `ad.py` sẽ ghi đè.

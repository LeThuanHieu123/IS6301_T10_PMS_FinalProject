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

### Hình UC-M1. Sơ đồ use case menu 1 Dashboard

**Tóm tắt:** Mọi role đăng nhập bằng tài khoản Active, xem Overview theo role và mở báo cáo D1 - D10 trong phạm vi dữ liệu của mình.

- Chỉ nhân viên có User Account Active mới đăng nhập được PMS (BR-30.2).
- Overview là trang mặc định của mọi role; tài khoản chưa có role chỉ thấy 1.1 (ghi "chưa có việc") và 7.1 (menu_access MN-1.1, DR-32).
- 10 trang D1 - D10 mở từ thẻ, biểu đồ và danh sách "Tất cả báo cáo" trong Overview nên "Mở báo cáo D1 - D10" là «extend» của "Xem Overview theo role" (menu_access MN-1.1, decision 0009).
- Lọc theo chu kỳ, campus, department, category, L1 và xem danh sách nhân viên, xuất Excel là «extend» của việc mở báo cáo (menu 1.1).
- Campus HR và L1 Manager kế thừa Employee nên dùng được mọi use case của Employee; số liệu mỗi role thấy theo quy tắc xem của BR-36 (BR-36.6).

File: `use-case/UC-M1_Dashboard.drawio`, `.png`.

### Hình UC-M2.1. Sơ đồ use case menu 2.1 KRA - KPI Library

**Tóm tắt:** Corporate HR quản lý danh mục KRA - KPI; Campus HR chỉ xem.

- Corporate HR tạo, sửa KRA và KPI cùng mọi thuộc tính của KPI: đơn vị, cách đo, chiều tốt, cộng dồn trong năm, target, Auto Rating (BR-42.1, BR-42.3, BR-42.4).
- KRA và KPI trong library không có trọng số; KRA không có rubric (BR-03.1).
- Sửa thuộc tính KPI và tắt KPI đều «include» bước kiểm KPI có đang nằm trong template Published: nếu có thì không Inactive được và không sửa target, cách đo, chiều tốt, cộng dồn, Auto Rating (BR-42.2).
- Chỉ KPI Active mới chọn được khi thêm vào template (BR-01.1).
- Campus HR thấy menu 2.1 để xem (menu_access MN-2.1).

File: `use-case/UC-M2.1_KRA_KPI_Library.drawio`, `.png`.

### Hình UC-M2.2. Sơ đồ use case menu 2.2 Designation Based Template Library

**Tóm tắt:** Corporate HR soạn và Publish template theo chức danh; Campus HR Apply template cho campus, đề xuất sửa và gửi duyệt; hệ thống giao mục tiêu và gửi thông báo của luồng duyệt.

- Corporate HR tạo, sửa template: chức danh, Cơ sở áp dụng, KRA - KPI, trọng số 2 tầng; "Customize rubric" là «extend» của việc soạn template (BR-02.1, BR-04.1, BR-06.1).
- Publish chỉ được khi Cơ sở áp dụng có ít nhất một campus, 2 tầng trọng số đủ 100% và mọi KPI Active; template Published muốn sửa thì Revoke trước (BR-02.2, BR-38.2, BR-38.6).
- Xóa được template Draft, và template Revoked khi chưa có nhân viên nào Submit goal giao từ template đó (BR-38.7, BR-38.8).
- Campus HR xem template áp cho campus mình theo chu kỳ, Apply bản gốc, bản mang sang hoặc bản đã duyệt; Apply «include» "Tự giao mục tiêu" cho nhân viên của campus (BR-10.1, BR-39.2, BR-39.10).
- Khi bản gốc có version mới, Campus HR chọn Theo hết (Apply ngay) hoặc Giữ giá trị cũ (phải gửi duyệt) (BR-40.3, BR-40.4, BR-40.5).
- Campus HR đề xuất sửa KRA - KPI, trọng số, rubric rồi gửi duyệt; việc gửi «include» thông báo "Có yêu cầu sửa đổi mới" tới Corporate HR có campus đó trong campus phụ trách (BR-10.3, BR-41.7).
- Corporate HR duyệt hoặc từ chối cả yêu cầu, từ chối bắt buộc có lý do; việc này «include» thông báo tới Campus HR: "Yêu cầu được duyệt" hoặc "Yêu cầu bị từ chối" kèm lý do (BR-11.1, BR-11.2, BR-41.8).
- Campus HR Withdraw được yêu cầu đang chờ; template ở campus về status ngay trước khi gửi (BR-41.3).
- Yêu cầu còn chờ tới ngày khóa thì hệ thống tự từ chối, lý do tự điền và báo Campus HR (BR-39.7).

File: `use-case/UC-M2.2_Template_Library.drawio`, `.png`.

### Hình UC-M3. Sơ đồ use case menu 3 Employee Goal Setting

**Tóm tắt:** HR theo dõi và xử lý ngoại lệ goal sheet; Employee xem rubric và Submit mục tiêu; hệ thống nhắc hạn.

- Corporate HR và Campus HR xem danh sách goal sheet và kết quả giao trong phạm vi của mình (menu 3, BR-12.1).
- Nhân viên khớp hơn một template vào danh sách trùng; HR giao lại thủ công (Manually Re-Assign Goal) (BR-14.1).
- Campus HR gia hạn tự đánh giá Year-End cho từng nhân viên của campus mình, tối đa số ngày làm việc của policy, bắt buộc lý do (BR-34.1).
- Corporate HR xem mọi campus; việc giao lại và gia hạn của Corporate HR là trên goal sheet của Campus HR, vì Campus HR không tự xử lý goal sheet của mình (phạm vi dữ liệu menu 3 trong spec/menu.yaml).
- HR comment ở Mid-Year và trao đổi nội bộ với L1 ở Year-End (BR-16.1, BR-37.2).
- Employee xem goal sheet của mình và Submit mục tiêu trước hạn 28/02; nút Submit chỉ bật khi đã mở rubric của mọi KPI nên Submit «include» "Xem rubric từng KPI" (BR-15.1).
- Goal sheet được áp lại trong cửa sổ điều chỉnh thì nhân viên Submit lại (BR-15.2).
- L1 Manager xem goal sheet của direct report (menu_access MN-3).
- Hệ thống nhắc nộp mục tiêu và nhắc Submit lại khi quá hạn (DR-33, BR-39.8).

File: `use-case/UC-M3_Employee_Goal_Setting.drawio`, `.png`.

### Hình UC-M4. Sơ đồ use case menu 4 Normalization

**Tóm tắt:** Corporate HR chuẩn hóa điểm của từng campus trên Calibration Board và Publish kết quả.

- Chỉ Corporate HR thấy menu 4 và được chuẩn hóa, công bố (menu_access MN-4, BR-24.1).
- Calibration Board hiện bell curve 3 đường và mức gợi ý; campus ít hơn số nhân viên tối thiểu thì không có mức gợi ý (BR-25.2, BR-26.1, BR-28.1).
- Tab Cài đặt chuẩn hóa: guideline distribution và số nhân viên tối thiểu (BR-27.1, BR-25.2).
- Chọn mức cho campus hoặc từng nhân viên bắt buộc lý do và «include» "Tính lại điểm (Re-Calculate Rating Score)"; mức theo nhân viên ghi đè mức theo campus (BR-23.1, BR-23.2, BR-24.2, BR-32.4).
- "Xem trước Post Norm" là «extend» của việc chọn mức (BR-28.1).
- Publish có popup xác nhận, «include» lưu bản cài đặt chuẩn hóa của chu kỳ và gửi thông báo kết quả (BR-27.3, BR-44.5).
- Tab Lịch sử chuẩn hóa để xem lại (menu 4).
- Hệ thống báo Corporate HR có campus trong campus phụ trách bắt đầu chuẩn hóa, một lần vào 01/12 (BR-32.7, DR-43).

File: `use-case/UC-M4_Normalization.drawio`, `.png`.

### Hình UC-M5. Sơ đồ use case menu 5 Team Appraisal Review

**Tóm tắt:** L1 Manager (hoặc backup resource làm thay) đánh giá direct report ở Mid-Year và Year-End; hệ thống nhắc và khóa theo hạn.

- Danh sách direct report có nhãn "Làm thay cho …" khi backup resource làm thay L1 đã nghỉ mà chưa có người thay (BR-45.2, BR-45.3).
- L1 đánh giá Mid-Year sau khi nhân viên đã Submit tự đánh giá, điền Tổng kết rồi Submit (BR-43.2, BR-47.1).
- Comment, trả lời, thả cảm xúc, đính kèm file trong Mid-Year (BR-16.1, BR-16.5, BR-16.6, BR-16.7).
- L1 đánh giá Year-End từng KPI và ghi nhận xét; không trao đổi với nhân viên ở Year-End (BR-37.1, BR-47.5).
- Đánh giá Mid-Year và Year-End đều «include» nhập Achievement (Manager), chọn mức theo rubric với mức gợi ý và tải tài liệu (BR-17.2, BR-18.2, BR-18.3).
- Đánh giá Year-End «include» "Tính điểm Year-End", chạy khi L1 Submit (BR-32.3, BR-20.2).
- L1 trao đổi nội bộ với Campus HR / Corporate HR trong Year-End tới khi publish (BR-37.2).
- L1 xem điểm L1 và điểm Year-End trước chuẩn hóa của team (BR-36.2).
- Hệ thống nhắc L1 theo lịch ở 8.4; quá hạn tối đa mà chưa Submit thì khóa, gắn cờ "Thiếu L1 rating" (BR-43.1, BR-44.2, BR-44.3).

File: `use-case/UC-M5_Team_Appraisal_Review.drawio`, `.png`.

### Hình UC-M6. Sơ đồ use case menu 6 My Appraisal Rating & Review

**Tóm tắt:** Employee tự đánh giá Mid-Year và Year-End, trao đổi ở Mid-Year và xem kết quả sau khi Publish.

- Campus HR và L1 cũng thấy menu 6 nhờ role Employee (menu_access MN-6).
- Tự đánh giá Mid-Year và Year-End đều «include» nhập Achievement (Emp.), chọn mức theo rubric với mức gợi ý, tải tài liệu (BR-17.2, BR-18.1, BR-18.2, BR-18.3).
- Nhân viên phải đánh giá đủ mọi KPI có trọng số hiệu lực > 0 và điền Tổng kết mới Submit (BR-19.1, BR-47.1, BR-47.5).
- Comment, trả lời, thả cảm xúc, đính kèm file trong Mid-Year (BR-16.1, BR-16.4).
- Xem đánh giá Mid-Year của L1 và bảng Kết quả Mid-Year (BR-47.4).
- Sau Publish, nhân viên xem final rating, điểm self và điểm L1 tổng, mức từng KPI và nhận xét của L1 (BR-36.5).
- Hệ thống nhắc tự đánh giá; hết hạn Year-End (kể cả gia hạn) mà chưa Submit thì khóa, phần self = 5B, cờ "Thiếu self-rating" (BR-43.1, BR-34.2).

File: `use-case/UC-M6_My_Appraisal.drawio`, `.png`.

### Hình UC-M7. Sơ đồ use case menu 7 Organization

**Tóm tắt:** Mọi role xem cơ cấu tổ chức và danh bạ nhân viên; Corporate HR bật / tắt PMS eligible của chức danh; HRMS đồng bộ hồ sơ.

- Org Structure hiện mọi nhân viên Active, org chart và backup resource của từng nhân viên (BR-30.1, BR-45.1).
- Employee Directory xem theo phạm vi: đơn vị mình, nhân viên làm ở HQ xem mọi campus, L1 thêm direct report (menu_access MN-7.2, decision 0008).
- Corporate HR bật / tắt cờ PMS eligible ở tab Designation; đổi cờ chỉ ảnh hưởng lần giao mục tiêu sau (menu 7.1, DR-19).
- HRMS đưa nhân viên mới, nghỉ việc, đổi Reports To, backup vào PMS; PMS chỉ đọc (BR-29.1, BR-45.1, BR-13.2).
- Campus HR và L1 Manager kế thừa Employee (menu_access MN-7.1, MN-7.2).

File: `use-case/UC-M7_Organization.drawio`, `.png`.

### Hình UC-M8. Sơ đồ use case menu 8 Configuration

**Tóm tắt:** Corporate HR cấu hình policy, chu kỳ, tài khoản và thông báo; Campus HR làm phần của campus mình; mọi role xem cấu hình thông báo.

- Corporate HR tạo, sửa, clone, bật / tắt Appraisal Policy; mỗi lần lưu ghi lý do; Campus HR chỉ xem (BR-35.2, BR-35.9, menu_access MN-8.1).
- Corporate HR tạo, clone, kích hoạt chu kỳ của mọi campus; Campus HR chỉ campus mình; chỉ Corporate HR đóng chu kỳ, khi mọi campus đã Publish (DR-45, BR-35.5).
- Corporate HR và Campus HR tạo, khóa, mở khóa tài khoản; Campus HR chỉ gán / bỏ role Campus HR cho nhân viên campus mình (DR-46).
- Chỉ Corporate HR gán role Corporate HR và campus phụ trách (DR-46, BR-12.1).
- Mọi role xem 8.4, chỉ Corporate HR bật / tắt, sửa mẫu và lịch nhắc (menu_access MN-8.4).
- Hệ thống gửi 23 loại thông báo theo sự kiện và lịch nhắc (BR-32.1, DR-33).
- HRMS chuyển nhân viên sang Inactive thì hệ thống tự khóa tài khoản (BR-30.3).

File: `use-case/UC-M8_Configuration.drawio`, `.png`.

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

### Hình AD-SP1. Sơ đồ hoạt động SP1: thiết lập master data và Publish template

**Tóm tắt:** Corporate HR tạo policy, KRA - KPI, template và rubric; hệ thống kiểm điều kiện rồi Publish template cho các campus.

- Bám đúng bước của `Buiness Docs/drawio/SP1.drawio`; lane SYSTEM thêm các bước hệ thống tự chạy (SP1).
- Luồng thứ hai bắt đầu khi hệ thống báo Corporate HR có nhân viên chưa có template (từ SP3) và nhập vào bước tạo KRA - KPI (BR-14.2; SP1, SP3).
- Tạo template thì hệ thống sinh rubric chung và default rubric 10 mức cho từng KPI (BR-04.1).
- Corporate HR chọn customize range / mô tả rubric từng KPI hoặc giữ default rubric (BR-05.1, BR-06.1).
- Bấm Publish thì hệ thống kiểm Cơ sở áp dụng, 2 tầng trọng số 100%, mọi KPI Active và rubric; chưa đủ thì quay lại sửa template (BR-02.2, BR-38.6).
- Publish xong, template thành Published và mọi campus áp dụng về New (BR-41.5, BR-40.7).
- AD-02a là bản rút gọn của cùng luồng; AD-SP1 thêm luồng từ SP3 và hai nhánh xem rubric.

File: `activity/AD-SP1_Master_data.drawio`, `.png`.

### Hình AD-SP2. Sơ đồ hoạt động SP2: mở chu kỳ, cấu hình template cấp campus, đề xuất và duyệt

**Tóm tắt:** Campus HR kích hoạt chu kỳ, xem template của campus, Apply ngay hoặc đề xuất sửa; mọi lối ra của yêu cầu sửa đổi đều có thông báo.

- Kích hoạt chu kỳ khi chưa có policy Active cho campus + năm thì bị chặn và hệ thống báo Corporate HR "Chưa có Appraisal Policy để kích hoạt chu kỳ" (BR-35.5, DR-43).
- Kích hoạt được thì chu kỳ chốt mã policy và mọi template Published áp cho campus về New (BR-35.5, BR-40.7).
- Theo bản gốc, theo hết version mới hoặc dùng bản đã duyệt thì Apply ngay, không cần duyệt; giữ giá trị cũ hoặc sửa thêm thì phải gửi duyệt (BR-40.3, BR-40.4, BR-40.5, BR-40.6).
- Send for Approval thì hệ thống báo Corporate HR "Có yêu cầu sửa đổi mới" (BR-41.7).
- Yêu cầu đang chờ kết thúc theo một trong ba lối: Corporate HR xử lý, Campus HR Withdraw, hoặc tới ngày khóa thì hệ thống tự Rejected và báo Campus HR (BR-41.3, BR-39.7).
- Corporate HR từ chối phải ghi lý do; hệ thống báo Campus HR "Yêu cầu bị từ chối" kèm lý do và Campus HR sửa rồi gửi lại (BR-11.1, BR-41.8).
- Corporate HR duyệt thì hệ thống báo Campus HR "Yêu cầu được duyệt"; bản đã duyệt chỉ dùng khi Campus HR bấm Apply (BR-10.3, DR-33).
- Withdraw đưa template ở campus về status ngay trước khi gửi (BR-41.3).
- Apply thì hệ thống tự giao mục tiêu ngay, sang SP3 (BR-39.10).

File: `activity/AD-SP2_Chu_ky_cau_hinh_campus.drawio`, `.png`.

### Hình AD-SP3. Sơ đồ hoạt động SP3: giao mục tiêu và kiểm tra kết quả giao

**Tóm tắt:** Hệ thống giao mục tiêu khi campus Apply template hoặc khi HRMS đưa nhân viên mới vào; kết quả giao rẽ ba nhánh.

- Bám đúng bước của `Buiness Docs/drawio/SP3.drawio`; lane SYSTEM chứa các task ⚙ của SP3 (BR-32.2).
- Còn nhân viên chưa được giao vì template chưa Apply thì hệ thống nhắc Campus HR Apply template theo lịch ở 8.4 (BR-39.12).
- Nhân viên mới HRMS đưa vào tới hết ngày đóng Mid-Year (31/07) được tự giao goal sheet; sau 31/07 thì không có goal sheet của chu kỳ (BR-13.2, BR-13.3).
- Hệ thống giao cho nhân viên Active có pms_eligible = Y và có tài khoản (BR-13.1).
- Nhân viên khớp hơn một template thì Campus HR giao lại thủ công (Manually Re-Assign Goal) (BR-14.1).
- Nhân viên chưa có template thì hệ thống báo Corporate HR và Campus HR, quay lại SP1 (BR-14.2).
- Giao xong thì báo nhân viên "Đã giao mục tiêu", sang SP4 (BR-32.2).

File: `activity/AD-SP3_Giao_muc_tieu.drawio`, `.png`.

### Hình AD-SP4. Sơ đồ hoạt động SP4: nhân viên xem và nộp mục tiêu

**Tóm tắt:** Nhân viên xem mục tiêu và rubric rồi Submit; goal sheet được áp lại trong cửa sổ điều chỉnh thì phải Submit lại.

- Bám đúng bước của `Buiness Docs/drawio/SP4.drawio`: chọn chu kỳ, xem mục tiêu, xem rubric từng KPI, Submit (SP4).
- Nút Submit chỉ bật khi đã mở rubric của mọi KPI; hạn nộp mục tiêu 28/02 (BR-15.1).
- Chưa Submit thì hệ thống nhắc nộp mục tiêu; quá hạn Submit lại thì nhắc cả nhân viên và Campus HR (DR-33, BR-39.8).
- Trong cửa sổ điều chỉnh, Campus HR Apply bản mới thì mọi goal sheet Assigned hoặc Goal Submitted của template đó được áp lại và hệ thống báo nhân viên, L1; nhân viên Submit lại theo hạn (BR-39.3, BR-39.4, BR-15.2).
- Goal sheet không bị áp lại thì sang SP5.

File: `activity/AD-SP4_Nop_muc_tieu.drawio`, `.png`.

### Hình AD-SP5. Sơ đồ hoạt động SP5: Mid-Year, nhân viên tự đánh giá và trao đổi comment với L1

**Tóm tắt:** Nhân viên tự đánh giá Mid-Year và Submit; L1 và nhân viên trao đổi comment nhiều lượt, mỗi lượt có thông báo.

- Bám đúng bước của `Buiness Docs/drawio/SP5.drawio`; vòng trao đổi lặp không giới hạn số lượt (SP5).
- Nhân viên tự đánh giá từng KPI và điền Tổng kết rồi mới Submit (BR-19.1, BR-47.1).
- Hạn tự đánh giá Mid-Year 20/06 là hạn để nhắc; nhân viên vẫn Submit trễ được tới khi đóng Mid-Year (BR-43.1).
- Submit thì hệ thống báo L1 (BR-32.5).
- Comment chung hoặc trên từng KPI, trả lời nhiều tầng, thả cảm xúc, đính kèm file; có comment mới thì hệ thống báo những người còn lại (BR-16.1, BR-16.3, BR-16.5, BR-16.6, BR-16.7).
- Comment không làm đổi status và không có nút chốt; mỗi bên dừng khi không comment thêm (BR-16.2).

File: `activity/AD-SP5_Mid-Year_tu_danh_gia.drawio`, `.png`.

### Hình AD-SP6. Sơ đồ hoạt động SP6: Mid-Year, L1 đánh giá, trao đổi comment và đóng Mid-Year

**Tóm tắt:** L1 đánh giá Mid-Year và Submit, hai bên trao đổi comment; hết 31/07 hệ thống đóng Mid-Year.

- Bám đúng bước của `Buiness Docs/drawio/SP6.drawio`; thêm luồng hệ thống đóng Mid-Year (SP6).
- L1 đánh giá sau khi nhân viên đã Submit tự đánh giá; hạn 15/07 là hạn để nhắc (BR-43.1, BR-43.2).
- L1 nhập Achievement, chọn mức theo rubric và điền Tổng kết rồi Submit; hệ thống báo nhân viên "L1 đã đánh giá Mid-Year" (BR-47.1, BR-32.5).
- Nhân viên xem đánh giá của L1 và bảng Kết quả Mid-Year (BR-47.4).
- Vòng comment giống SP5 (BR-16.1, BR-16.3).
- Hết 31/07 hệ thống đóng Mid-Year và khóa rating (BR-43.3).
- Goal sheet còn Assigned thì hệ thống nộp mục tiêu thay nhân viên bằng mục tiêu đang giao (BR-43.6).
- Thiếu self rating hoặc L1 rating thì gắn cờ "Mid-Year chưa hoàn tất"; cờ này không chặn Year-End (BR-43.4, BR-43.5).
- Goal sheet sang Mid-Year Completed, rồi sang SP7 (BR-43.3).

File: `activity/AD-SP6_Mid-Year_L1_dong.drawio`, `.png`.

### Hình AD-SP7, AD-SP8: đã có

- SP7 (Year-End) đã có ở AD-03, gồm cả nhánh Auto Rating On / Off qua gateway "Rating Data?" (Manual Input / Automation Input) (BR-18.1, BR-18.2).
- SP8 (tính điểm, chuẩn hóa, publish) đã có ở AD-04; bước tính điểm trước chuẩn hóa nằm cuối AD-03 và bước báo bắt đầu chuẩn hóa 01/12 nằm ở AD-01 (BR-32.3, BR-32.7).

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

## 4. Sơ đồ trạng thái (state)

Mỗi entity của `spec/statuses.yaml` có một hình. Trên hình chỉ có tên status và tên sự kiện ngắn; với chuyển có gửi thông báo, nhãn ghi theo dạng UML "sự kiện / thông báo". Guard, actor và BR ghi ở đây.
Khung nét đứt là trạng thái hợp thành (composite state): chỉ để gom các chuyển chung cho gọn, không phải status mới. Ký hiệu H (shallow history) là "quay về status ngay trước đó".

### Hình ST-01. Sơ đồ trạng thái KPI

**Tóm tắt:** KPI trong library đi từ Draft sang Active, rồi được tắt và bật lại giữa Active và Inactive.

- KPI có ba status: Draft, Active, Inactive; chỉ Corporate HR thao tác (statuses KPI; BR-42.1).
- Corporate HR tạo KPI, KPI mới ở Draft (BR-42.1).
- Corporate HR kích hoạt KPI sang Active; chỉ KPI Active mới chọn được khi thêm vào template (BR-42.1, BR-01.1).
- Corporate HR tắt KPI sang Inactive khi KPI không nằm trong template Published nào; nếu đang nằm trong template Published thì hệ thống chặn và liệt kê các template đó (BR-42.2).
- Corporate HR bật lại KPI Inactive về Active như thao tác thường khi quản lý library (decision 0014 B2).
- KPI không có bước xóa nên hình không có trạng thái kết thúc.

File: `state/ST-01_KPI.drawio`, `.png`.

### Hình ST-02. Sơ đồ trạng thái KRA

**Tóm tắt:** KRA mới luôn Active, được tắt khi không KPI nào của nó nằm trong template Published, và bật lại được.

- KRA có hai status: Active, Inactive; chỉ Corporate HR thao tác (statuses KRA; BR-42.1).
- Corporate HR tạo KRA, KRA mới luôn Active (Data_Dictionary KRA.status; BR-42.1).
- Corporate HR tắt KRA khi không KPI nào của KRA nằm trong template Published (BR-42.1, BR-42.2).
- KRA Inactive không thêm được vào template, không tạo được KPI mới bên trong, và template có KRA Inactive chưa Publish được (statuses KRA, tự diễn giải CR-014 mục 1).
- Corporate HR bật lại KRA Inactive về Active (decision 0014 B2).

File: `state/ST-02_KRA.drawio`, `.png`.

### Hình ST-03. Sơ đồ trạng thái Template (bản gốc)

**Tóm tắt:** Template bản gốc đi Draft → Published, muốn sửa thì Revoke rồi Publish lại; Draft và Revoked xóa được theo điều kiện.

- Template bản gốc có ba status: Draft, Published, Revoked; chỉ Corporate HR thao tác (BR-38.1).
- Corporate HR tạo template ở Draft; hệ thống sinh rubric chung và rubric mặc định cho từng KPI line (BR-38.1, BR-04.1).
- Publish chỉ được khi Cơ sở áp dụng có ít nhất một campus, trọng số hai tầng đủ 100%, mọi KPI Active và rubric đúng quy tắc range (BR-38.6, BR-02.2).
- Template Published không sửa trực tiếp; muốn sửa thì Revoke, khi đó mọi campus áp dụng sang Revoked và yêu cầu đang chờ thành Withdrawn (BR-38.2, BR-41.4).
- Template Revoked được sửa mà vẫn giữ Revoked; Publish lại thì version + 1 và mọi campus trong Cơ sở áp dụng về New (BR-38.3, BR-38.6, BR-41.5).
- Nhánh "Xóa": Draft xóa được; Revoked chỉ xóa được khi chưa nhân viên nào Submit goal giao từ template (BR-38.7, BR-38.8).

File: `state/ST-03_Template.drawio`, `.png`.

### Hình ST-04. Sơ đồ trạng thái Rubric

**Tóm tắt:** Rubric sinh ra ở Default, thành Customized khi được sửa và về Default khi reset cả range lẫn mô tả.

- Rubric có hai status: Default, Customized (statuses Rubric).
- Hệ thống sinh rubric Default khi tạo template (rubric chung) và khi thêm KPI vào template (rubric của KPI line) (BR-04.1).
- Corporate HR sửa rồi lưu rubric thì rubric thành Customized; sửa rubric chung thì mọi KPI line còn Default đổi theo và vẫn Default (BR-06.1).
- Reset To Default một phần (chỉ range hoặc chỉ mô tả) giữ Customized; reset cả hai thì về Default (BR-07.1).
- Rubric của bản campus thành Customized khi Campus HR Apply bản đã được duyệt có sửa rubric (BR-06.2, BR-10.3; decision 0022 B2).

File: `state/ST-04_Rubric.drawio`, `.png`.

### Hình ST-05. Sơ đồ trạng thái Campus Template

**Tóm tắt:** Template ở một campus trong một chu kỳ đi giữa New, Applied, Waiting Approval, Approved, Rejected và Revoked, kèm thông báo ở mỗi bước gửi duyệt, duyệt và từ chối.

- Mỗi template ở mỗi campus trong mỗi chu kỳ có một status: New, Applied, Waiting Approval, Approved, Rejected, Revoked (BR-41.1).
- Khung "Template đang Published" gom mọi status trừ Revoked; khung "Không có yêu cầu đang chờ" gom New, Applied, Approved, Rejected, là các status mà Campus HR còn Apply hoặc gửi duyệt được (BR-41.6).
- Publish template lần đầu tạo status New cho mọi campus trong Cơ sở áp dụng; kích hoạt chu kỳ cũng tạo New, mang sẵn bản đang dùng của chu kỳ trước (BR-38.6, BR-40.7).
- Campus HR bấm Apply từ New, Applied, Approved hoặc Rejected (theo hết version mới, nguyên bản gốc, bản mang sang hoặc bản đã duyệt) thì sang Applied và hệ thống giao mục tiêu ngay; từ ngày khóa thì không Apply được, trừ lần Apply đầu (BR-39.2, BR-39.10, BR-39.11, BR-40.4, BR-40.6).
- Campus HR gửi duyệt (hai tầng 100%, range đúng, trước ngày khóa) thì sang Waiting Approval, và hệ thống báo "Có yêu cầu sửa đổi mới" cho Corporate HR có campus đó trong campus phụ trách, không ai phụ trách thì mọi Corporate HR (BR-02.3, BR-40.5, BR-39.6, BR-41.6, BR-41.7).
- Corporate HR Approve thì sang Approved và hệ thống báo Campus HR "Yêu cầu được duyệt"; bản đang dùng chỉ đổi khi Campus HR bấm Apply (BR-10.3, BR-39.2; DR-33).
- Corporate HR Reject (bắt buộc lý do) thì sang Rejected và hệ thống báo Campus HR "Yêu cầu bị từ chối" kèm lý do (BR-11.1, BR-41.8).
- Tới ngày khóa mà còn Waiting Approval thì hệ thống tự chuyển Rejected, lý do tự điền, báo Campus HR "Yêu cầu bị hệ thống từ chối" (BR-39.7).
- Campus HR Withdraw thì template ở campus về status ngay trước khi gửi, vẽ bằng ký hiệu H (BR-41.3).
- Corporate HR revoke template thì mọi status thành Revoked; Publish lại thì về New nếu campus còn trong Cơ sở áp dụng, campus đã bị bỏ thì giữ Revoked (BR-41.4, BR-41.5, BR-38.10).

File: `state/ST-05_Campus_Template.drawio`, `.png`.

### Hình ST-06. Sơ đồ trạng thái yêu cầu sửa đổi của campus (Campus Request)

**Tóm tắt:** Yêu cầu của campus bắt đầu ở Waiting Approval và kết thúc ở Approved, Rejected hoặc Withdrawn, mỗi kết quả đều có thông báo cho bên liên quan.

- Yêu cầu có bốn status riêng: Waiting Approval, Approved, Rejected, Withdrawn (BR-41.1).
- Campus HR Send for Approval tạo yêu cầu ở Waiting Approval, mỗi template ở một campus chỉ có một yêu cầu đang chờ; hệ thống báo "Có yêu cầu sửa đổi mới" cho Corporate HR phụ trách campus, không ai phụ trách thì mọi Corporate HR (BR-41.1, BR-41.6, BR-41.7).
- Corporate HR Approve thì yêu cầu sang Approved và hệ thống báo Campus HR "Yêu cầu được duyệt" (BR-10.3; DR-33).
- Corporate HR Reject thì bắt buộc lý do, ghi được ở từng dòng; yêu cầu sang Rejected và hệ thống báo Campus HR "Yêu cầu bị từ chối" kèm lý do (BR-11.1, BR-41.8).
- Tới ngày khóa mà yêu cầu còn chờ thì hệ thống tự Rejected với lý do "Đã tới ngày khóa điều chỉnh mục tiêu" và báo Campus HR (BR-39.7).
- Campus HR Withdraw thì yêu cầu sang Withdrawn (BR-41.3).
- Corporate HR revoke template thì yêu cầu đang chờ sang Withdrawn với lý do "Corporate HR đã revoke template" và hệ thống báo Campus HR (BR-41.4).
- Approved, Rejected, Withdrawn là trạng thái cuối của một yêu cầu; muốn sửa tiếp thì Campus HR gửi yêu cầu mới (BR-11.1).

File: `state/ST-06_Campus_Request.drawio`, `.png`.

### Hình ST-07. Sơ đồ trạng thái Appraisal Cycle

**Tóm tắt:** Chu kỳ đi từ Draft, được kích hoạt, chuyển giai đoạn theo mốc ngày, rồi Publish và đóng.

- Corporate HR hoặc Campus HR tạo hoặc clone chu kỳ ở Draft; clone không chép policy (BR-35.5; DR-45).
- Kích hoạt chỉ được khi đã có policy Active cho campus và năm đó; chu kỳ chốt mã policy lúc kích hoạt, và campus chưa có chu kỳ khác đang chạy cùng năm (BR-35.5; DR-41). Corporate HR cũng kích hoạt được cho mọi campus (BR-12.1).
- Hệ thống chuyển giai đoạn theo mốc ngày: 01/06 sang Mid-Year, 01/10 sang Year-End và khóa comment Mid-Year, 01/12 sang Normalization và báo Corporate HR bắt đầu chuẩn hóa (BR-16.4, BR-32.7; DR-26; milestones.yaml).
- Corporate HR Publish kết quả của campus thì chu kỳ của campus sang Published; mỗi campus một chu kỳ (BR-24.1, BR-44.5).
- Corporate HR đóng chu kỳ ở menu 8.2 khi mọi campus đã Publish (BR-39.9; Q-06).

File: `state/ST-07_Appraisal_Cycle.drawio`, `.png`.

### Hình ST-08. Sơ đồ trạng thái Appraisal Policy

**Tóm tắt:** Policy tạo ra ở Inactive, được bật và tắt bằng toggle, và chỉ xóa được khi chưa chu kỳ nào chốt.

- Policy chỉ có hai status: Inactive, Active; chỉ Corporate HR thao tác (BR-35.1, BR-35.2).
- Tạo mới và clone luôn ở Inactive; mã policy do hệ thống sinh (BR-35.2, BR-35.11).
- Bật chỉ được khi không trùng campus với policy Active khác cùng năm; trùng thì hệ thống báo trùng campus nào với policy nào (BR-35.3).
- Tắt chỉ được khi không còn chu kỳ chưa Closed đã chốt policy (BR-35.8).
- Nhánh "Xóa" từ cả hai status chỉ làm được khi chưa chu kỳ nào chốt policy (BR-35.8).
- Bật / tắt không tạo version, chỉ ghi thành sự kiện (BR-35.9).

File: `state/ST-08_Appraisal_Policy.drawio`, `.png`.

### Hình ST-09. Sơ đồ trạng thái Goal Sheet

**Tóm tắt:** Goal sheet đi từ giao mục tiêu, qua Mid-Year, Year-End, tính điểm, chuẩn hóa tới Published, với nhánh ngoại lệ và nhánh thiếu rating.

- Goal sheet có 13 status; ba status Mid-Year ghi đầy đủ: Mid-Year Self Rated, Mid-Year Manager Rated, Mid-Year Completed (statuses Goal Sheet; decision 0037).
- Khung "Chưa đóng Mid-Year" gom Assigned, Goal Submitted, Mid-Year Self Rated, Mid-Year Manager Rated để vẽ một chuyển "Hết 31/07"; khung "Chờ L1 đánh giá Year-End" gom YE Self-Rated và YE Self-Missing.
- Hệ thống giao mục tiêu khi Campus HR Apply, khi HRMS đưa nhân viên mới vào, khi tạo tài khoản hoặc khi nhân viên trở nên đủ điều kiện (tới hết 31/07); khớp đúng một template thì goal sheet ở Assigned (BR-13.1, BR-13.2, BR-39.1, BR-39.10).
- Nhánh "Trùng / chưa có template": goal sheet vào Exception; chưa có template thì hệ thống báo Corporate HR và Campus HR (BR-14.1, BR-14.2).
- Nhánh "Giao lại": Campus HR giao lại thủ công (goal sheet của Campus HR thì Corporate HR giao) tới hết 31/07, hoặc hệ thống tự giao khi campus Apply template khớp (BR-14.1, BR-14.2; DR-24).
- Nhánh "Xóa template": Corporate HR xóa template Revoked thì goal sheet Assigned giao từ đó về Exception (BR-38.7, BR-14.2).
- Nhân viên Submit mục tiêu khi đã mở rubric của mọi KPI (BR-15.1).
- Trong cửa sổ điều chỉnh, bản đang dùng của campus đổi thì goal sheet Assigned hoặc Goal Submitted được áp lại về Assigned và nhân viên Submit lại (BR-39.4, BR-15.2).
- Ở Mid-Year, nhân viên Submit tự đánh giá thì sang Mid-Year Self Rated; L1 Manager Submit thì sang Mid-Year Manager Rated, tới hết 31/07 (BR-43.1, BR-43.2).
- Hết 31/07 hệ thống đóng Mid-Year: mọi goal sheet trong khung sang Mid-Year Completed; goal sheet còn Assigned thì hệ thống nộp mục tiêu thay; Exception giữ nguyên (BR-43.3, BR-43.6).
- Ở Year-End, nhân viên Submit tự đánh giá đúng hạn thì sang YE Self-Rated; hết hạn (kể cả gia hạn) thì sang YE Self-Missing và phần self tính 5B (BR-19.1, BR-34.1, BR-34.2).
- L1 Manager Submit Year-End thì sang YE Manager-Rated; quá hạn tối đa của policy thì sang YE Manager-Missing, không vào chuẩn hóa (BR-44.1, BR-44.3).
- Hệ thống tính điểm Year-End ngay khi L1 Manager Submit, goal sheet sang Pre-Normalized (BR-32.3, BR-20.2).
- Corporate HR chọn mức chuẩn hóa thì hệ thống tính lại điểm, goal sheet sang Normalized; chuẩn hóa lại thì vẫn Normalized (BR-32.4, BR-22.1, BR-23.1).
- Corporate HR Publish campus thì goal sheet sang Published (BR-24.1, BR-44.5).
- Ba cờ không vẽ thành status: "Mid-Year chưa hoàn tất" (BR-43.4), "Thiếu self-rating" (BR-34.2), "Thiếu L1 rating" (BR-44.3).

File: `state/ST-09_Goal_Sheet.drawio`, `.png`.

### Hình ST-10. Sơ đồ trạng thái Normalization Record

**Tóm tắt:** Bản ghi chuẩn hóa đi Draft → Applied khi hệ thống tính lại điểm, quay về Draft khi chuẩn hóa lại, và Confirmed khi Publish.

- Bản ghi chuẩn hóa có ba status: Draft, Applied, Confirmed (statuses Normalization Record).
- Corporate HR chọn mức cho campus hoặc từng nhân viên, bắt buộc lý do; bản ghi ở Draft (BR-23.1, BR-24.2).
- Hệ thống tính lại điểm (Re-Calculate Rating Score) thì bản ghi sang Applied (BR-32.4).
- Corporate HR chuẩn hóa lại thì bản ghi về Draft; lần tính sau luôn từ điểm trước chuẩn hóa (BR-23.1).
- Corporate HR Publish campus thì hệ thống đặt bản ghi sang Confirmed (Q-05; DR-23).

File: `state/ST-10_Normalization_Record.drawio`, `.png`.

### Hình ST-11. Sơ đồ trạng thái User Account

**Tóm tắt:** Tài khoản tạo ra ở Active, bị khóa bằng tay hoặc tự khóa khi HRMS chuyển nhân viên sang Inactive, và mở khóa được khi nhân viên còn Active.

- Tài khoản có hai status: Active, Locked; chỉ tài khoản Active mới đăng nhập được (BR-30.2).
- Corporate HR tạo tài khoản ở menu 8.3; Campus HR tạo cho nhân viên campus mình (BR-30.2; DR-46).
- Corporate HR khóa tài khoản; Campus HR khóa tài khoản campus mình, trừ Corporate HR và nhân sự cấp cao (BR-30.2; DR-46).
- HRMS chuyển nhân viên sang Inactive thì hệ thống tự khóa tài khoản (BR-30.3; Q-12).
- Corporate HR hoặc Campus HR (theo phạm vi như khi khóa) mở khóa khi nhân viên còn Active (BR-30.2; Q-12).

File: `state/ST-11_User_Account.drawio`, `.png`.

---

## 6. Sơ đồ thực thể liên kết (ERD)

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

## 7. Bộ dựng `_build/`

- `dio.py`: dựng draw.io bằng tọa độ tuyệt đối; tự soát đường cắt hình, hai đường cắt / chồng nhau, nhãn đè hình / đè nhau, chữ tràn, đường chạy dọc biên lane, chữ đè biên lane.
- `uc.py`, `ad.py`: nguồn của các hình use case, activity. Chạy `python uc.py ../use-case`, `python ad.py ../activity`; phải in "0 lỗi soát".
- `st.py`: nguồn của 11 hình state (`python st.py ../state`).
- `ad_sp.py`: nguồn của 6 hình activity AD-SP1 .. AD-SP6 (`python ad_sp.py ../activity`), dùng lại lớp `G` của `ad.py`.
- `ucm.py`: nguồn của 9 hình use case theo menu UC-M1 .. UC-M8 (`python ucm.py ../use-case`), dùng lại `incl`, `lab_mid`, `gen_route` của `uc.py`.
- `render_all.py [lọc] [scale]`: `.drawio` → PNG, gọi `_build/render.py` (Playwright + Edge + thư viện draw.io từ CDN, không cần draw.io desktop, không phụ thuộc đường dẫn máy cá nhân; cần `pip install playwright`). `render_mmd.py [lọc] [scale]`: `.mmd` → PNG (Playwright + Edge + mermaid 10.9.1).
- `gen_dbml.py`: sinh DBML từ model SQLAlchemy.
- Sửa tay `.drawio` trong draw.io cũng được, nhưng chạy lại `uc.py` / `ad.py` sẽ ghi đè.
- `montage.py out.png a.png b.png ...`: ghép nhiều PNG thành một ảnh để soát nhanh (không phải hình nộp).

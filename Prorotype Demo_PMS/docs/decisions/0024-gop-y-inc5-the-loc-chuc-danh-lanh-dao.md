# 0024 - Góp ý INC-5: thẻ số bấm để lọc, bộ chọn chu kỳ / campus, chức danh mới, cấp lãnh đạo không đánh giá | 28/11/2026 | Đã chốt

Bối cảnh: BA lead xem INC-5 (sau CR-020, CR-021) và gửi một loạt góp ý giao diện, kèm 2 yêu cầu dữ liệu. Tui hỏi lại 6 điểm bằng ví dụ dữ liệu mẫu; BA lead trả lời cùng ngày.

Chi tiết việc và tác động: `docs/change_requests/CR-022.md` (giao diện), `CR-023.md` (chức danh, PMS eligible).

## A. Lời gốc của BA lead (28/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Tab "Tất cả 49" ở menu 3 | > "tab như ảnh tui gửi bị dư thừa -> bỏ đi (đã có nav tab chủ đạo gòi mà)" | B3 |
| A2 | N1 (recheck CR020_1) | > "giải thích lại N1 cho tui -> ko được giao ở đây là ko có bất kỳ template nào chứa designation của eligible employee đúng ko? -> nếu đúng thì cái này vẫn tính (ko cần sửa) do sẽ notify corp hr or campus hr để bổ sung thêm (campus hr thêm designation thiếu gòi gửi duyệt chứ ko phải là thêm hẳn một cái template mới nhé -> rule đã chặn)" | B4 |
| A3 | Bộ chọn chu kỳ | > "cái khung chọn chu kỳ sao bro lại để cái title ở ngoài như vậy thế bro ơi --> nó bị lạc quẻ lắm lun -> coi lại cái sample UI tui đính kèm" | B1 |
| A4 | Menu 3, Corporate HR | > "employee goal setting ở view corp hr -> nên để campus selector là chủ đạo bên cạnh cycle selector lun nhé bro" | B1 |
| A5 | 2.2, Corporate HR | > "template library ở view corp hr -> ko nên để cycle selector bro ơi -> tui đã bảo là template ở global level ko bị ràng buộc bởi cycle" | B2 |
| A6 | Tab nhanh Academic / Non-Academic ở 2.2 | > "bro chèn thêm cái bộ lọc nhanh academic / non academic ở template library (như attached image) bị confused -> đề xuất của tui là sẽ có các key report card (thẻ số) như ở menu 3 nhưng khi click vào thẻ nào thì filter cái list accordingly -> bro thấy hợp lý thì triển nhé(nhớ check lại các skills liên quan ui/ux design mà tui và bro đã install)" | B3 |
| A7 | Cột "Quan hệ" ở menu 3 | > "cái cột "quan hệ" chỉ để distinguish giữa own goal sheet và other employee goal sheet in bi dư thừa -> bro có thể cho một cái cues cho own goal sheet ở cột tên nhân viên kèm xếp đó đứng đầu list là được mà" | B5 |
| A8 | Mọi người "Chưa giao" dù đã Apply | > "dù all template applied -> vẫn chưa có employee nào được giao (kết quả giao = chưa giao) & goal sheet NULL là sao dị bro -> cái này là critical bug or có vấn đề với DB -> bro check lại giúp nhé (issue này bị cả ở corp view)" | B8 |
| A9 | Cột tên, cuộn ngang | > "rút lại bớt chỗ trống cho cột tên nhân viên (đang chừa quá nhiều unused space)" · "list employee goal setting ko thể scroll ngang được" | B5 |
| A10 | Phạm vi sửa | > "những cái feedback của tui nếu bị ở nhiều view (global, campus, employee, manager thì fix & update lun)" · "remember to be consistent across system if possible & make no mistake" | Mọi mục |
| A11 | Chức danh | > "bổ sung thêm các designation đi (hiện tại quá ít)" | B6 |
| A12 | Cấp lãnh đạo | > "các designation liên quan tới high-level employee / executive như principal thì PMS eligible = N nha bro (tức ko đánh giá cấp lãnh đạo qua các individual rating)" | B7 |
| A13 | Trả lời câu Principal | > "Tui đồng ý đề xuất 1 của bro nhưng lưu ý là chỉ bỏ của principal, vice principal cho academic và director, vice director of all sort for non-academic." | B7 |
| A14 | Trả lời câu chức danh mới | > "16 chức danh, 0 nhân viên (Recommended)" | B6 |
| A15 | Trả lời câu bố cục thẻ số | > "A: thẻ lọc chính, 1 hàng tab (Recommended)" | B3 |
| A16 | Trả lời câu N1 | > "Tui okay đề xuất 1 của bro nhưng có cách nào hiển thị thêm số lượng emp ko được giao này bằng cách ẩn hiện card / cue khi cần ko? Vì đây là info quan trọng nhưng sẽ ko thường xuyên mang lại value khi nó thuộc exception case" | B4 |
| A17 | 5 chức danh HQ đang N theo DR-39 | > "Giữ N như DR-39 (Recommended)" | B7 |
| A18 | DB demo | > "Dựng lại S-REQ2026 (Recommended)" | B8 |

## B. Quyết định

### B1. Bộ chọn chu kỳ và bộ chọn campus (2.2 Campus HR, menu 3)
- Bộ chọn chu kỳ **không có nhãn bên ngoài**. Ô chọn hiện **tên chu kỳ** (ví dụ "Appraisal Year 2026"), giống ảnh mẫu; tên cho trình đọc màn hình là "Chu kỳ".
- **Menu 3, Corporate HR:** thêm **bộ chọn campus** cùng kiểu, đặt ngay trước bộ chọn chu kỳ, là bộ lọc chủ đạo. Mục đầu "Tất cả campus"; mỗi campus ghi mã và tên. Bộ lọc "Campus" trong Bộ lọc bỏ đi (đã có ở đầu trang).
- Campus HR, L1, Employee: chỉ có bộ chọn chu kỳ (như cũ).

### B2. 2.2 của Corporate HR không có bộ chọn chu kỳ
- Thay một phần decision 0022 B3 ("Corporate HR chọn theo năm" ở 2.2). Bản gốc không gắn chu kỳ (BR-40.6), nên Corporate HR xem 2.2 không chọn chu kỳ.
- Status của từng campus (trang chi tiết, Cơ sở áp dụng) và tab Yêu cầu sửa đổi của Corporate HR lấy theo **chu kỳ mỗi campus đang làm** (chu kỳ mới nhất đang chạy của campus đó).
  - Ví dụ ngày 25/04/2026: Corporate HR mở TPL-TCH thấy C02 Applied (CYC-2026 của C02), C03 Waiting Approval (REQ-005).
- Campus HR giữ bộ chọn chu kỳ (decision 0022 B3; menu ở docx đã ghi "Campus HR: chọn chu kỳ").

### B3. Thẻ số bấm để lọc, một hàng tab (2.2, menu 3)
- **Thẻ số bấm được:** bấm một thẻ thì danh sách lọc theo thẻ đó; thẻ đang chọn có viền và nền màu chính; bấm lại thẻ "Tất cả" để bỏ lọc. Mỗi trang chỉ còn **một hàng tab** trong khung danh sách.
- **2.2:** thẻ **Tất cả template / Academic / Non-Academic** thay tab nhanh Academic / Non-Academic (Employee Category của chức danh; một template có cả 2 nhóm thì đếm ở cả 2). Thẻ "Tất cả" ghi số template chưa có chức danh nếu có. Hàng tab status giữ nguyên.
- **Menu 3:** 4 thẻ **Tất cả nhân viên / Chưa giao - Trùng / Assigned / Đã nộp mục tiêu** (decision 0022 B3) bấm được. Hàng tab trong khung đổi thành **Tất cả / Academic / Non-Academic**; lọc theo status chuyển vào Bộ lọc. Hết cảnh 2 tab "Tất cả 49" trùng nhau (A1).
- Employee chỉ có goal sheet của mình: không có thẻ, không có hàng tab (như cũ).

### B4. N1: người "Không được giao" có thẻ riêng, chỉ hiện khi có
- "Không được giao" ≠ "chưa có template":
  - **Không được giao:** tới sau ngày đóng Mid-Year (31/07) vẫn chưa có goal sheet (vào hoặc đủ điều kiện sau 31/07, BR-13.3; hoặc template của họ ở campus chưa Apply tới 31/07). Không còn cách nào giao trong chu kỳ. Ví dụ EMP-081 (giáo viên C03, có tài khoản 06/08).
  - **Chưa có template:** goal sheet Exception, báo Corporate HR và Campus HR (BR-14.2). Chức danh của template nằm ở bản gốc, chỉ Corporate HR sửa (BR-38.2); Campus HR không thêm chức danh qua yêu cầu sửa đổi (BR-40.1 chỉ có KRA - KPI, trọng số, rubric). Giữ nguyên.
- Thẻ "Chưa giao - Trùng" chỉ đếm người còn giao được (chưa giao, trùng template, chưa có template).
- Thêm thẻ **"Không được giao"** (tông cảnh báo), **chỉ hiện khi có ít nhất một người**, bấm được như mọi thẻ. Ví dụ sau 31/07 ở C03: thẻ hiện "1" (EMP-081). Trước 31/07 không có thẻ này.
- Thẻ "Tất cả nhân viên" vẫn đếm mọi dòng; gợi ý ghi rõ "kể cả n người không được giao" khi có.

### B5. Menu 3: cột tên, dấu "Của tôi", cuộn ngang (mọi view: Corporate HR, Campus HR, L1, Employee)
- Bỏ cột "Quan hệ". Dòng goal sheet của chính người xem có **dấu "Của tôi"** ở cột Nhân viên và **luôn đứng đầu** danh sách. Bộ lọc "Quan hệ" trong Bộ lọc giữ (người có nhiều quan hệ vẫn lọc được, docx mục 8 dòng 51).
- Cột Nhân viên có độ rộng vừa đủ (tên không xuống dòng vô lý, không chừa khoảng trống); bảng rộng hơn khung thì **cuộn ngang** trong khung, # + Nhân viên và Thao tác khóa hai bên (CR-016).

### B6. 16 chức danh mới, 0 nhân viên mẫu
- 24 → **40 chức danh**. Không thêm nhân viên mẫu: org chart, số người, kịch bản test giữ nguyên.

| Mã | Tên (EN) | Tên (VN) | Phòng ban | Nhóm | PMS eligible | Template |
|---|---|---|---|---|---|---|
| DES-DOPS | Director, Operations | Giám đốc Vận hành | DEP-MGT | Non-Academic | N | - |
| DES-DMKT | Director, Marketing & Admissions | Giám đốc Marketing & Tuyển sinh | DEP-MGT | Non-Academic | N | - |
| DES-HOD | Head of Department | Trưởng bộ môn | DEP-ACA | Academic | Y | TPL-COOR |
| DES-ECA | Coordinator, Activities (ECA) | Điều phối hoạt động ngoại khóa | DEP-ACA | Academic | Y | TPL-COOR |
| DES-SEN | Learning Support Teacher | Giáo viên hỗ trợ học tập | DEP-ACA | Academic | Y | TPL-TCH |
| DES-LIB | Librarian | Thủ thư | DEP-SLA | Non-Academic | Y | TPL-NAS |
| DES-CSL | School Counsellor | Chuyên viên tâm lý học đường | DEP-SLA | Non-Academic | Y | TPL-NAS |
| DES-EXO | Examinations Officer | Chuyên viên khảo thí | DEP-ACA | Non-Academic | Y | TPL-NAS |
| DES-LAB | Lab Technician | Nhân viên phòng thí nghiệm | DEP-ACA | Non-Academic | Y | TPL-NAS |
| DES-REC | Receptionist | Lễ tân | DEP-OPS | Non-Academic | Y | TPL-NAS |
| DES-PUR | Executive, Procurement | Chuyên viên mua hàng | DEP-OPS | Non-Academic | Y | TPL-NAS |
| DES-TRN | Coordinator, Transport | Điều phối xe đưa đón | DEP-OPS | Non-Academic | Y | TPL-NAS |
| DES-SECM | Supervisor, Security | Giám sát an ninh | DEP-OPS | Non-Academic | Y | TPL-NAS |
| DES-PRE | Executive, Parent Relations | Chuyên viên chăm sóc phụ huynh | DEP-ADM | Non-Academic | Y | TPL-ADM |
| DES-ITM | Manager, IT (Campus) | Trưởng nhóm CNTT campus | DEP-IT | Non-Academic | Y | TPL-NAM |
| DES-FINM | Manager, Finance (Campus) | Trưởng bộ phận Kế toán campus | DEP-FIN | Non-Academic | Y | TPL-NAM |

### B7. Cấp lãnh đạo có PMS eligible = N
- **Luật mới (DR-52):** chức danh cấp lãnh đạo không được đánh giá bằng rating cá nhân, PMS eligible = N, không thuộc template nào:
  - Academic: **Principal, Vice Principal**;
  - Non-Academic: **Director, Vice Director mọi loại** (Director, Human Resources; Director, Operations; Director, Marketing & Admissions…).
- **Chỉ nhóm này** (A13). Không đổi chức danh quản lý khác (ví dụ Manager, Admin (Campus); Manager, IT (Campus) vẫn Y).
- **5 chức danh HQ đang N theo DR-39 giữ N** (A17): CEO; Manager và Executive, Corporate HR; Finance Controller; Sr Executive, Finance. Director, Academics vẫn N (vừa ở HQ, vừa là Director).
- **Hệ quả trên dữ liệu mẫu:**
  - 5 Principal (EMP-017, 036, 045, 055, 064) và 1 Vice Principal (EMP-018): không có goal sheet 2025, 2026; ra khỏi pool calibration. Người được đánh giá 49 → **43**.
  - Họ vẫn là L1 của người báo cáo cho mình (Principal là L1 của Coordinator, Campus HR…; Vice Principal là L1 của 2 Coordinator C01) và vẫn là backup resource (TS-33.1, 33.2 giữ nguyên).
  - **TPL-LDR** (School Leadership, chỉ có Principal, Vice Principal) không còn chức danh nào: **bỏ khỏi dữ liệu mẫu**. 2.2 còn 7 template Published + TPL-DRAFT. KPI LDR-03 vẫn ở library, không thuộc template nào.
  - Director, Academics (EMP-002) không còn ai để chấm trên PMS (5 Principal không được đánh giá): tài khoản giữ, không còn role L1 Manager.
  - **Mẫu calibration giữ kết quả:** bỏ 6 người làm điểm trung bình 3 pool đổi. Để mức gợi ý 5 pool giữ như cũ (C01 −15%, C02 0%, C03 −5%, C04 +15%, C05 +5%) và sau chuẩn hóa không mức nào lệch quá 5 điểm phần trăm, điểm giả lập của 3 người đổi: EMP-041 5.2 → 4.2, EMP-049 6.3 → 7.5, EMP-065 6.2 → 7.2.
  - **TS-33.3, 33.4 đổi ví dụ "không có backup dùng được":** EMP-002 nghỉ việc trước (tài khoản tự khóa), rồi Principal C02 EMP-036 nghỉ (L1 của EMP-037, EMP-041, EMP-076; backup là EMP-002): không ai làm thay 3 goal sheet đó; D1 hiện "chưa có người chấm".

### B8. DB demo
- Code đúng. DB demo `pms_proto` nạp S-REQ2026 từ trước CR-020 (lúc đó goal sheet chưa giao khi Apply); migration chỉ đổi status template sang Applied, nên có 39 template Applied mà không goal sheet nào.
- Làm xong CR-022, CR-023 thì dựng lại `pms_proto` về S-REQ2026 (25/04/2026, goal sheet giao 14/01).

## C. Tài liệu và code
- docx / xlsx bản 20 (`_build_scripts/patch_v20.py`): sheet Designation, Template_Library, Template_KRA, Template_KPI, Rubric_Custom, Calibration_Pool, User_Account, Test_Scenarios (TS-33), README; docx mục 1 - 3 (org, glossary), mục 5.2, mục 8 (dòng 51, 53, 69; dòng 71 mới = DR-52).
- Giao diện: `docs/design/06_UI_Standard.md` (thẻ lọc, bộ chọn đầu trang).

# 0010 - Q1 của reviewer G4.2, docx bản 12 và 13 | 18/11/2026 | Đã chốt (mục C: CR-009, docx / xlsx bản 13)

Bối cảnh: reviewer G4.2 (`docs/reviews/G4_2_report.md`) hỏi Q1: một campus có được chạy hai chu kỳ cùng năm không. Trước quyết định này prototype cho phép (C01 kích hoạt thêm CYC-2026B, cả hai chốt POL-2026, INC-5 sẽ giao hai goal sheet, pool C01 tách đôi). Cùng lúc BA lead thấy docx định hướng chưa ghi các điểm chốt gần đây (ô "Điểm mới" vẫn ghi phiên bản 9).

## A. Lời gốc của BA lead (18/11/2026)

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Q1: chốt đề xuất của reviewer. Campus đã có một chu kỳ đang chạy (từ Active tới Published, chưa Closed) thì chu kỳ khác cùng năm vẫn tạo được ở Draft nhưng không kích hoạt được. | > "chốt đề xuất của bro về Q1 của reviewer" | docx v12 mục 5.1.2, mục 8 dòng 61; DR-41; `services/cycle/stage.py`, `cycles.py` |
| A2 | Đưa các điểm đã chốt vào docx định hướng để cả nhóm cùng nắm. | > "check lại file docx định hướng ôn tập -> hình như bro quên update những gì tui và bro đã chốt in this key file để tui gửi cả nhóm cùng nắm & hiểu đồ án cuối kỳ này đấy (tui check thì thấy file vẫn đang ở v9)" | docx v12 |
| A3 | Server localhost chỉ mở khi cần kiểm, review, test; xong thì tắt ngay (hoặc báo BA lead tắt). Demo do BA lead mở bằng shortcut. | > "mở port khi bro cần check, review or test -> done gòi thì close lại ngay or báo tui close lại ngay để khi tui test demo thì mở bằng shortcut chạy cho mượt" | Luật làm việc (memory của AI) |

## B. Docx bản 12 ghi gì

- Ô đầu tài liệu đổi thành "Điểm mới từ phiên bản 9 tới phiên bản 12 (mới nhất ở trên)": mỗi bản một dòng, bản 9 giữ 4 điểm cũ. Trước đó ô này chỉ ghi phiên bản 9, nên nhìn như tài liệu chưa cập nhật (nội dung bản 11 thật ra đã đủ CR-004, 006, 007).
- **Dòng 61 (A1, DR-41):** một campus một chu kỳ đang chạy mỗi năm. Ví dụ CYC-2026 C01 Active thì CYC-2026B C01 giữ Draft; C02 vẫn kích hoạt CYC-2026 của mình.
- **Dòng 62 (DR-42), dòng 63 (DR-43), dòng 48 (DR-33):** các diễn giải của INC-2 mà prototype đã làm (brief INC-02, mục "Chỗ tự diễn giải"), ghi vào docx theo A2:
  - sửa chu kỳ sau khi tạo (Draft mọi field trừ mã; từ Active chỉ tên và ngày mở Mid-Year, chỉ dời về sau hôm nay; Closed chỉ xem; mốc theo thứ tự);
  - "đã bắt đầu giao mục tiêu" = đã có goal sheet được giao hoặc chu kỳ đã sang Mid-Year;
  - thông báo về chu kỳ gửi Corporate HR phụ trách campus, không ai phụ trách thì mọi Corporate HR;
  - menu 8.4 không sửa người nhận; lịch nhắc ít nhất 1 mốc, mỗi mốc trong -30 đến +30 ngày.
- **Không đưa vào docx:** lưu policy mà không đổi gì thì không lên version (hành vi màn hình, giữ ở brief).
- xlsx không đổi ở bản 12.

## C. Sau khi nhận bản 12 (lời gốc của BA lead, 18/11/2026) → CR-009, docx / xlsx bản 13

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| C1 | Mã (policy, chu kỳ…) không nhập, không sửa; backend tự sinh sau khi tạo thành công. Tui tự đặt quy ước, miễn ngắn và không trùng. Giải luôn dòng 62. | > "mấy field như "mã policy", "mã chu kỳ", etc ... -> mấy cái này ko allow manual input / edit được -> BE phải có rule tự sinh mấy cái này sau khi tạo thành công -> rule tự sinh mấy cái này thì bro có thể tự đưa ra quy ước chung về prefix sinh mã mà ko cần consult tui (miễn sao đáp ứng ko trùng và ngắn gọn là được) -> cái này resolve lun cho cái row 62" | docx 7.1, mục 8 dòng 62, 64; xlsx Data_Dictionary, BR-35; DR-44, BR-35.11 |
| C2 | Corporate HR cũng tạo chu kỳ. | > "chu kỳ vẫn allow corp hr tạo chứ bro -> đừng limit mỗi campus hr mới tạo được" | docx 4.4, 5.1.2, 7.1, mục 8 dòng 65; xlsx PM-09, Menu_Structure, Status_Catalog; DR-45 |
| C3 | Các dòng còn lại của bản 12 (48, 61, 63) chốt như đã ghi. | > "các row còn lại chốt" | — |

- Quy ước mã tui đặt (CR-009 mục 1): POL-<năm>(-02), CYC-<năm>(-02) theo campus, KRA-<số>, KPI <tiền tố của KRA>-<số>, TPL-<số>, REQ-<số>, GS-<năm>-<số nhân viên>. Vì mã có năm, năm của policy và chu kỳ đặt một lần lúc tạo.
- C2 tui hiểu là Corporate HR làm cả bộ (tạo, clone, sửa, kích hoạt) cho mọi campus.

## D. Sau khi nhận bản 13 (lời gốc của BA lead, 19/11/2026) → CR-010, docx / xlsx bản 14

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| D1 | Sửa bug giao diện ở hộp thoại Tạo tài khoản (ảnh bro gửi: ô chọn nhân viên). | > "có bug UI khi tạo tài khoản như attached image nè bro" | `AccountDialog.tsx` (dropdown có ô tìm) |
| D2 | Campus HR có đủ quyền ở 8.3, trừ khóa và sửa role của Corporate HR và nhân sự cấp cao. | > "access management campus HR cũng có full quyền except for việc khóa & sửa role corp hr và các high level member (e.g: director, principal, etc ...)" | docx 3.6, 5.1, mục 8 dòng 33, 66; xlsx PM-03, Menu_Structure, Status_Catalog, ROLE-CAHR; DR-46 |
| D3 | Form tạo / sửa thống nhất: mã vẫn là ô (bị khóa), placeholder "Mã tự sinh sau khi lưu". | > "bro cần cân nhắc & cải thiện UI/UX design của các form tạo / update & make it consistent across system -> các mã dù bây giờ chốt là BE tự sinh nhưng trên FE vẫn phải để thành field (disabled state) gòi để "Mã tự sinh sau khi lưu" thành placeholder cho nó consistent đi bro" | `06_UI_Standard.md` mục 9; mọi form |
| D4 | Campus áp dụng là dropdown chọn nhiều, không dùng checkbox. | > "chỗ selection campus áp dụng hãy để nó là multi select dropdown đi bro -> checkbox bro ko thấy bất tiện & non consistent à" | `MultiSelect.tsx`; PolicyForm, AccountDialog |
| D5 | Tỷ lệ L1 cũng phải là ô như các field khác. | > "gòi còn tỷ lệ L1 (cũng trong form tạo policy) -> ko có consistent" + "tính consistent nó rất quan trọng -> dù nó ko phải là manual creation / edit" | PolicyForm |

- D2 tui diễn giải 5 điểm (CR-010 mục A): trong campus mình; "khóa" gồm cả mở khóa; Campus HR không gán role Corporate HR và campus phụ trách; vẫn tạo tài khoản cho nhân sự cấp cao nhưng không gán role tay cho họ; không tự khóa, không tự bỏ role của mình.
- Nhân sự cấp cao = CEO, Director (Academics, Human Resources), Finance Controller, Principal, Vice Principal.

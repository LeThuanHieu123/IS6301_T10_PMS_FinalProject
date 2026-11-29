# 0013 - Khuôn danh sách theo UI mẫu, mọi form là drawer, status là badge, từ ngữ thao tác, KPI kích hoạt lại, cửa sổ demo | 19/11/2026 | Đã chốt

Bối cảnh: BA lead xem INC-3 (bản xem web và ảnh UI mẫu gửi kèm) và chê bố cục danh sách, nút, form, status và từ ngữ.

## A. Lời gốc của BA lead (19/11/2026)

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | 2.1 bố trí theo UI mẫu | > "list KRA - KPI quá tệ, quá xấu -> reference cách bài trí và bố cục của sample UI tui gửi giúp" | CR-013 mục 2; chuẩn UI mục 6 |
| A2 | Nút trong danh sách: icon ở cột thao tác, hoặc nút ⋮ mở danh sách lựa chọn bằng chữ | > "mọi button trong list để icon button ở cột "thao tác" hoặc là để icon 3 chấm dọc rồi khi click vào thì mở ra các nút lựa chọn bằng chữ" | CR-013 mục 1; chuẩn UI mục 6 |
| A3 | Mọi form là slide drawer, không popup, không sang trang mới | > "form tạo phải consistent -> chốt luôn là mọi thứ phải là slide drawer chứ ko phải có cài dùng popup, có cái thì sang hẳn trang mới --> vấn đề consistent này tui nhắc rất nhiều lần rồi" | CR-013 mục 4; chuẩn UI mục 9 |
| A4 | Bớt chữ; bảng đều, nhất quán | > "space thì còn nhiều mà cứ nhồi nhét chữ; còn table thì chia header / content ko đều tí nào cả và tính consistent cũng ko có" | CR-013 mục 1; chuẩn UI mục 6 |
| A5 | 2.2 bố trí theo UI mẫu | > "role based template library list cũng quá tệ đi -> reference cách bài trí bố cục của sample UI mà tui gửi giúp" | CR-013 mục 3 |
| A6 | Status bọc trong badge | > "rồi sao status lại ko bọc trong 1 cái tag / badge -> sao càng làm càng ngáo vậy" | CR-013 mục 1; thay decision 0009 P3 |
| A7 | Sửa lại từ ngữ thao tác | > "rồi thao tác dùng các term như "đổi tên" với "ngưng dùng" là cái gì hả? -> sao ngáo vậy sửa lại term hết coi" | CR-013 mục 5; chuẩn UI mục 9 |
| A8 | KPI Inactive phải kích hoạt lại được | > "ngưng dùng xong rồi thì ko thể kích hoạt lại được -> ngáo à" | Mục B1 dưới; CR-013 mục 6; docx / xlsx bản 17 |
| A9 | Cửa sổ demo phải theo dõi được | > "cái shortcut demo (file bat) đó -> sao giờ mở lên ko còn terminal để track nữa vậy hả?" | CR-013 mục 7 |

> Decision 0014 (19/11/2026 tối) hủy B1.

## B. Quyết định

- **B1 (A8) - ĐÃ HỦY bởi decision 0014 B1, B2 (19/11/2026 tối):** bật / tắt KPI là thao tác thường, không phải luật mới; docx / xlsx trả về bản 16. Nội dung cũ: KPI Inactive được Corporate HR kích hoạt lại thành Active. KPI giữ mã, thuộc tính và lịch sử. Đây là đổi nghiệp vụ: Status_Catalog (KPI Inactive → Active), BR-42.5, TS-29.4, docx mục 8 dòng 69 (DR-49). docx / xlsx lên bản 17.
- **B2 (A1 - A7):** cách hiện màn hình. docx mục 8 để phần này chốt qua prototype, nên không đổi docx / xlsx; ghi ở chuẩn UI `docs/design/06_UI_Standard.md`.
- **B3 (A6):** bỏ decision 0009 P3 ("trạng thái trong dòng bảng là chấm màu, không tô nền"). Từ nay status ở mọi nơi là badge.
- **B4 (A3):** "mọi thứ" hiểu là **mọi form nhập liệu**: tạo, sửa, clone. Hộp hỏi lại trước thao tác không quay lại được (xóa, publish, revoke) không phải form, vẫn là hộp xác nhận nhỏ giữa màn hình. Bro muốn cả hộp này thành drawer thì báo.
- Ảnh UI mẫu chỉ dùng để tham khảo bố cục; không chép ảnh vào dự án.
- Chi tiết từng mục ở `docs/change_requests/CR-013.md`.

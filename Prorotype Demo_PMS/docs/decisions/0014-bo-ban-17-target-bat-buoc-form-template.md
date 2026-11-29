# 0014 - Bỏ bản 17, KRA - KPI bật / tắt như thường, target bắt buộc, form template theo UI mẫu, nhãn khác giá trị, 4 mục bỏ khỏi bảng | 19/11/2026 | Đã chốt

Bối cảnh: BA lead xem lại CR-013 (bản xem web bản 4). Bro chê ý #8 (KPI kích hoạt lại thành luật mới, sửa cả docx / xlsx), chuyện "KPI trống target", form tạo template và việc không tìm thấy 4 thông tin đã bỏ khỏi bảng.

## A. Lời gốc của BA lead (19/11/2026, tối)

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | KRA, KPI bật / tắt kích hoạt là việc bình thường, không phải luật mới; không được sửa docx / xlsx vì chuyện này | > "đó giờ trong library thì đã chốt là vẫn bật/tắt kích hoạt KRA - KPI bình thường mà (làm gì có rule nào mà cũ hay mới ở đây thế)" ... "và bro còn sửa cả docx định hướng và file xlsx nữa chứ -> bro thật sự check kỹ lại đi chời ơi là chời" | B1, B2; CR-014 mục 1 |
| A2 | Target không thể trống | > "rồi "trống target" là sao? (ko thể nào trống target được khi cái field đó là mandatory?)" | B3; CR-014 mục 2 |
| A3 | File .bat | > "file .bat ổn" | Giữ như CR-013 mục 7 |
| A4 | Hướng giao diện | > "UI direction sau khi sửa lại chỉ tạm ổn" | CR-014 mục 3 - 5 |
| A5 | Form tạo template thiếu mô tả, các phần không đều; soi kỹ UI mẫu, phải nhất quán | > "form tạo template có vấn đề nhé (thiếu field mô tả/ghi chú; section thì ko đều) -> soi cho kỹ lại cái sample UI tui đính kèm & make it consistent (important)" | B4; CR-014 mục 3 |
| A6 | Không tìm thấy 4 thông tin đã bỏ khỏi bảng | > "các function "cập nhật", "Mở Mid-Year" và "Khóa điều chỉnh", "Role gán tay" là ở đâu vậy -> tui ko tìm thấy để review" | B5; CR-014 mục 5 |
| A8 | Không đưa 4 mục về bảng, chỉ nhắc lại | > "ko phải Bring back Cập nhật, Mid-Year, Khóa điều chỉnh, Role gán tay mà là remind lại cho tui những chắc năng đó là gì và placement ở đâu trong PMS (đã bỏ hay chưa?)" | B5; CR-014 mục 5 |
| A7 | Nhãn và nội dung phải nhìn ra ngay | > "những ảnh sample UI tui đã gửi nhìn vô thấy rất rõ giữa title data fields and its data content -> còn UI hiện tại của bro thì không dù đã cải thiện hơn" | CR-014 mục 4 |

## B. Quyết định

- **B1 (A1): hủy bản 17.** docx / xlsx trả về **bản 16** (file bản 16 chép lại vào `Buiness Docs`; nguồn build lấy lại từ `_build_scripts/v16bak/`). Bỏ BR-42.5, TS-29.4, DR-49 khỏi spec. Thay decision 0013 B1.
- **B2 (A1): KRA và KPI bật / tắt kích hoạt là thao tác thường của library** (Corporate HR quản lý danh mục, BR-42.1), không phải luật mới:
  - KPI: Draft → Active (Kích hoạt); Active → Inactive (Hủy kích hoạt; vẫn chặn khi KPI nằm trong template Published, BR-42.2); Inactive → Active (Kích hoạt).
  - KRA: Active → Inactive (Hủy kích hoạt); Inactive → Active (Kích hoạt). Trước đây prototype để KRA luôn Active, không có nút.
  - Ghi ở `spec/statuses.yaml` như cách prototype hiểu (có `note`), không đổi docx / xlsx.
- **B3 (A2): target luôn có giá trị.** Data_Dictionary ghi target bắt buộc; lưu KPI vốn đã chặn target trống. Chỗ trống là **dữ liệu mẫu** của xlsx (KPI_Library: ACA-06 và COM-04 để trống cột Target). Prototype điền khi nạp dữ liệu: ACA-06 = 80 (điểm / 100), COM-04 = 4 (sự kiện); cột `kpi.target` bắt buộc; bỏ lý do "Nhập target trước khi kích hoạt". Không sửa xlsx; bro muốn sửa 2 dòng mẫu đó thì báo.
- **B4 (A5): form template theo UI mẫu** và có thêm ô **Mô tả** (tối đa 1.500 ký tự). Data_Dictionary chưa có field này: prototype thêm cột `template.description` (ghi ở `physical_overrides.yaml`), không đổi xlsx.
- **B5 (A6, A8):** không đưa 4 thông tin về bảng; chỉ nhắc lại chúng là gì và nằm ở đâu (CR-014 mục 5). Cả 4 vẫn còn trong PMS (trang chi tiết, tab, drawer).
- Chi tiết từng mục ở `docs/change_requests/CR-014.md`.

# CR-004: bảng "trước / sau" của tài liệu v9.5 (so với v9.4b) | 17/11/2026

- File đã build: `Buiness Docs/PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx` và `Buiness Docs/Master Data_đồ án/PMS_Master_Data_Mau.xlsx`.
- Bản v9.4b còn giữ ở `_build_scripts/v94bbak/out/`.
- Gốc của từng thay đổi: `docs/decisions/0009-sau-audit-va-demo-inc1.md` (mục A - K).
- Chưa ghi vào v9.5: 2 điểm bro chưa chốt (0009 J3, J5).

## Con số tổng

| Mục | v9.4b | v9.5 |
|---|---|---|
| Business rule | 45 | 46 (thêm BR-46) |
| Test scenario | 33 | 35 (thêm TS-34, TS-35) |
| Dòng ở docx mục 8 "Các điểm đã chốt" | 52 | 57 (thêm dòng 53 - 57) |
| Entity | 25 | 26 (thêm KPI Attachment) |
| Luồng dữ liệu | 30 | 31 |
| Người được đánh giá | 43 | 43 (không đổi) |
| Công thức Excel | 985, 0 lỗi | 985, 0 lỗi |

## Từng thay đổi

| # | Chủ đề | Trước (v9.4b) | Sau (v9.5) | Chỗ sửa |
|---|---|---|---|---|
| 1 | 6 chức danh chỉ có ở HQ | PMS eligible = Y và có gắn template, dù người ở HQ không được đánh giá | PMS eligible = N, không thuộc template nào, giống CEO. Ví dụ: Director, Academics; Finance Controller | Sheet Designation, Template_Library; docx 1.2, mục 8 dòng 53 |
| 2 | Hai ô achievement trên mỗi KPI | Mỗi KPI một ô achievement, do L1 nhập hoặc hệ thống đồng bộ | Hai ô: Achievement (Emp.) nhân viên nhập ở menu 6, Achievement (Manager) L1 nhập ở menu 5; Mid-Year và Year-End lưu riêng. Ví dụ ACA-01 của Cao Minh Quân: nhân viên nhập 93 (gợi ý 1B), L1 sửa thành 86 (gợi ý 2A). Điểm vẫn tính từ mức hai bên chọn | BR-17, BR-18, BR-36; Data_Dictionary (Goal Line); Sample_Calculation cột T; TS-10; docx 4.7 - 4.9, 6.3, 6.5, mục 8 dòng 18, 36, 37, 50 |
| 3 | Tải tài liệu lên KPI | Không có | Nhân viên (khi tự đánh giá) và L1 (khi chấm) tải được file, không bắt buộc, không ảnh hưởng điểm. Mỗi bên tối đa 5 file mỗi KPI mỗi đợt, 5 MB mỗi file. Khóa khi bên đó Submit. Ai thấy rating của bên nào thì thấy file của bên đó | BR-46, TS-34; entity KPI Attachment; Role_Permission (3 dòng mới); docx 5.1.1 Bảng 3, 7.1, 7.3, mục 8 dòng 54 |
| 4 | Cảnh báo lệch guideline | "Cảnh báo khi lệch quá ±5%", không nói tính trên nhóm nào | Tính trên nhóm đang xem, kèm số người lệch: từng pool trên Calibration Board; cả chu kỳ ở Overview và D7. Dữ liệu mẫu, cả 43 người trước chuẩn hóa: 2B +18.23, 3A -6.72, 4A -5.02; sau khi áp mức gợi ý không còn mức nào lệch quá 5 | BR-27, TS-13; docx 6.6, 6.7, mục 8 dòng 7 |
| 5 | Điểm bị tính 5B và điểm trung bình pool | Chưa ghi | Người bị tính 5B phần self vẫn ở trong pool; điểm của họ vẫn tính vào điểm trung bình pool | BR-26, TS-18; docx mục 8 dòng 55 |
| 6 | Ghi chú sau publish | Không có | Khi final rating khác mức tự tính từ điểm self và điểm L1, màn hình của nhân viên ghi "đã điều chỉnh khi chuẩn hóa". Ví dụ Cao Minh Quân: tự tính ra 2A, final 2B | BR-36, TS-22; docx mục 8 dòng 37 |
| 7 | Khiếu nại sau publish | Chưa ghi | Không có quy trình khiếu nại; trao đổi chỉ có ở Mid-Year (comment) | docx 1.2, mục 8 dòng 11, 56 |
| 8 | Người vào hoặc nghỉ giữa chu kỳ | "Biến động nhân sự giữa kỳ" ghi chung là ngoài phạm vi | Vào tới hết ngày đóng Mid-Year (31/07): vẫn được giao goal sheet, Submit mục tiêu tới hết 31/07, đánh giá Year-End như mọi người. Vào sau 31/07: không có goal sheet và rating của chu kỳ. Nghỉ việc trước khi publish: không có final rating. Hai câu "nhân viên mới vào" ở mục 5.2 E giữ nguyên | BR-13, BR-45, TS-35; docx 1.2, 1.5, 3.6, mục 8 dòng 11, 57 |
| 9 | Menu 1 Dashboard | Có 1.1 Overview và 1.2 Báo cáo chi tiết | Chỉ còn Overview; 10 trang D1 - D10 mở từ thẻ, biểu đồ và danh sách "Tất cả báo cáo" trong Overview | Menu_Structure; TS-20; docx 5.1, mục 8 dòng 13 |
| 10 | Goal sheet của chính Campus HR | Chỉ có ở docx mục 8 dòng 44 | Ghi thêm vào rule và bảng quyền: Corporate HR giao lại mục tiêu và gia hạn tự đánh giá cho goal sheet của Campus HR | BR-14, BR-34; Role_Permission; TS-18 |
| 11 | Dữ liệu chu kỳ 2025 | "Chỉ có dữ liệu 2026, không dựng dữ liệu 2025" | Chu kỳ 2025 đã Closed (POL-2025, tỷ lệ 20 : 80), cùng 43 người; D7 so sánh được 2025 với 2026, D9 có final rating của 2025 | docx mục 8 dòng 49; Appraisal_Cycle; README; TS-20 |
| 12 | Chép điểm đã chốt vào business rule, sửa câu lệch | Một số điểm chỉ có ở docx mục 8 | Chép vào BR-14 (Exception giao được tới hết 31/07), BR-26 (làm tròn ra xa 0), BR-34 (điều kiện gia hạn), BR-44 (người được chấm trễ vào pool ở Pre-Normalized); sửa TS-08, TS-12, TS-32; Status_Catalog thêm New → Revoked; đường dẫn tài liệu thành `Buiness Docs` | Business_Rules, Test_Scenarios, Status_Catalog; docx Phụ lục B |

## Spec và test đã sửa theo

- `spec/*.yaml` đã khớp v9.5; bảng truy vết (RTM) có thêm Overview của 4 actor và 10 trang D1 - D10.
- Test backend: 91 test xanh (thêm 1 test cho 6 chức danh HQ; sửa 3 file test menu và số ô quyền).
- Reviewer đang soát ở session riêng; chưa stamp, chưa snapshot `after-CR-004`.

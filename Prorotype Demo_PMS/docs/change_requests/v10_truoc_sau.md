# Tài liệu v10: bảng "trước / sau" (so với v9.5) | 18/11/2026

- File đã build: `Buiness Docs/PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx` và `Buiness Docs/Master Data_đồ án/PMS_Master_Data_Mau.xlsx`. Bản v9.5 giữ ở `_build_scripts/v95bak/out/`.
- Gốc: decision 0009 mục L, N; CR-004 dòng 13 - 18; CR-006. File vá: `_build_scripts/patch_v10_xlsx.py`, `patch_v10_docx.py`, `patch_v10_org.py`; hình bell curve: `bellcurve.py`.

## Con số tổng

| Mục | v9.5 | v10 |
|---|---|---|
| Hồ sơ nhân viên / tài khoản demo / người được đánh giá | 72 / 56 / 43 | 78 / 62 / 49 |
| Campus HR | 1 mỗi campus | C01: 3, C02 - C05: 2 (EMP-074 - EMP-079; EMP-073 để dành cho kịch bản HRMS giả lập) |
| Pool C01 / C02 - C05 | 19 / 6 người | 21 / 7 người |
| Mức gợi ý 5 pool | C01 -15%, C02 0%, C03 -5%, C04 +15%, C05 +5% | Không đổi |
| Cao Minh Quân (EMP-022) | 7.758 (2A) → 6.594 (2B) | Không đổi |
| Lệch guideline cả chu kỳ, trước chuẩn hóa | 2B +18.23, 3A -6.72, 4A -5.02 | 2B +16.57, 3A -6.67, 4A -5.88 (1B vẫn đúng -5.00, không cảnh báo) |
| Sau khi áp mức gợi ý | Không mức nào quá 5 | Không mức nào quá 5 (lớn nhất 2B +4.33) |
| Business rule / test scenario | 46 / 35 | 46 / 36 (thêm TS-36) |
| Dòng ở docx mục 8 | 57 | 60 (thêm 58 - 60) |
| Công thức Excel | 985, 0 lỗi | 1.015, 0 lỗi |

## Điểm Year-End mẫu của 6 Campus HR mới (chọn để mức gợi ý từng pool không đổi)

| Người | Campus | Điểm trước chuẩn hóa | Sau chuẩn hóa |
|---|---|---|---|
| EMP-074 Tạ Thị Ngọc Ánh | C01 | 7.40 (2B) | 6.29 (3A) |
| EMP-075 Lưu Thị Thanh Tuyền | C01 | 8.10 (2A) | 6.885 (2B) |
| EMP-076 Châu Thị Mỹ Hạnh | C02 | 5.40 (3B) | 5.40 (3B) |
| EMP-077 Kiều Thị Bảo Ngân | C03 | 4.60 (3B) | 4.37 (4A) |
| EMP-078 La Thị Minh Thư | C04 | 4.60 (3B) | 5.29 (3B) |
| EMP-079 Từ Thị Thu Trang | C05 | 5.80 (3A) | 6.09 (3A) |

## Chỗ đã sửa

| Chủ đề | Trước (v9.5) | Sau (v10) | Ở đâu |
|---|---|---|---|
| Nộp mục tiêu khi đóng Mid-Year (J3) | Goal sheet còn Assigned sang MY Completed | Hệ thống nộp thay bằng đúng mục tiêu đang được giao, ghi "Hệ thống nộp thay", rồi sang MY Completed; 28/02 chỉ để nhắc | BR-43, TS-31, docx 1.5, 4.6, mục 8 dòng 58 |
| Target (J5) | Chưa ghi | Mỗi KPI một target cả năm; người vào giữa năm không chia target, L1 cân nhắc khi chọn mức | BR-13, BR-17, mục 8 dòng 59 |
| KPI cộng dồn (M1 - M3) | Mid-Year so với target cả năm | Thuộc tính "Cộng dồn trong năm" (Y: ACA-05, COM-03, ADM-01, FIN-01, OPS-02). Mid-Year so với mốc 50% target: COM-03 15 / 30 giờ → 100%, gợi ý 3A, "Đạt mốc giữa năm"; 12 giờ → 80%, 4B, "Chưa đạt mốc giữa năm" | KPI_Library, Data_Dictionary, BR-17, BR-42, TS-36, docx 2.2, 4.3, 4.4, 4.7, 4.8, 5.2, 6.3, mục 8 dòng 21, 59 |
| Goal sheet của Campus HR (Q1) | "goal sheet của chính Campus HR" | "goal sheet của Campus HR (kể cả Campus HR khác cùng campus)" do Corporate HR giao lại, gia hạn | PM-16, PM-23, BR-14, BR-34, Data_Flow 23, Menu_Structure, TS-18, docx 4.9, mục 8 dòng 44, 60 |
| Số ngày gia hạn (L4) | "tối đa 5 ngày làm việc" ở 4 câu | "tối đa số ngày làm việc của Appraisal Policy (POL-2026: 5 ngày)" | docx 1.5, menu 3, Overview Campus HR, mục 8 dòng 17; Appraisal_Cycle, Role_Permission |
| Campus HR (CR-006) | 1 mỗi campus | 2 - 3 mỗi campus; org chart C01, C02, sơ đồ tổ chức, sơ đồ phân quyền, bell curve vẽ lại | Employee, User_Account, Calibration_Pool, Org_Unit, Department, docx mục 3, Hình 1, 3, 4, 5, 16 |
| Lỗi nhỏ của reviewer | Dòng 57 thiếu "không quá 31/07"; Bảng 3 thiếu "Mid-Year: khi L1 Submit" | Đã thêm | docx mục 8 dòng 57, mục 5.1.1 Bảng 3 |

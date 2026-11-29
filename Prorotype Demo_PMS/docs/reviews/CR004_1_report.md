# CR004_1: soát CR-004 (tài liệu v9.5 + spec) | 17/11/2026 | Thẩm định viên PMS (Opus, session riêng)

## 1. Kết luận

**PASS sau khi sửa**: v9.5 ghi đúng 12 dòng CR-004 và các mục A - K của decision 0009, không có câu nào của J3, J5. Còn 2 Major ở spec (thiếu cách lưu cho hai ô achievement và chưa ghi cách giao goal sheet cho người vào giữa chu kỳ). Hai lỗi này không làm sai tài liệu nhưng sẽ làm INC-5 đến INC-7 xây sai. Sửa xong thì stamp được, không cần recheck tài liệu.

## 2. Kết quả chạy máy

- `python scripts/check_all.py`: mọi mục OK, chỉ `drift` FAIL (329 ref, 84 ref chờ duyệt, đúng như dự kiến). Backend tests, lint, typecheck, briefs, ERD, RTM, file size, changelog đều OK.
- `python tools/rtm.py --check`: OK (INC-1 22/22, P3 15/15; INC-9 từ 10 lên 26 mục vì thêm OV-CHR, OV-CAHR, OV-L1, OV-EMP và D1 - D10).
- `check_drift --list-changed`: 84 ref, khớp danh sách thay đổi của CR-004. Không có ref lạ.
- Lưu ý: `tools/*.py` phải chạy **không có** `-I` (có `-I` thì không import được `speclib`). Chỉ các helper đọc file nguồn mới chạy `-I`.

## 3. Findings

| # | Mức | Vị trí | Bằng chứng (trích ngắn) | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| 1 | Major | xlsx Data_Dictionary (Goal Line `progress`, `suggested_level`); `spec/physical_overrides.yaml` (`achievement_edited`); docx 4.9 | `suggested_level` … "nhân viên và L1 mỗi bên có mức gợi ý … (ví dụ: phía L1)"; `achievement_edited`: "Y khi L1 đã tự sửa ô Achievement (Manager)" | BR-17.2 cần một mức gợi ý **cho từng bên** và **cho từng đợt** (MY / YE). Data_Dictionary chỉ có một field `progress` và một field `suggested_level`. Cờ "đã sửa tay" cũng chỉ có cho L1. BR-18.1 lại cho nhân viên sửa ô của mình ở KPI Automation. Ví dụ: COM-03 của Cao Minh Quân, nhân viên sửa 36 thành 34 giờ, lần đồng bộ giả lập sau sẽ ghi đè số 34 vì không có cờ của nhân viên | Hoặc ghi rõ progress / mức gợi ý là số tính khi hiển thị, không lưu; hoặc tách thành field riêng cho từng bên và từng đợt. Thêm cờ đã sửa tay cho ô của nhân viên và cho Mid-Year (ở `physical_overrides`, design 04 §6). Không phải sửa docx nếu chọn cách "tính khi hiển thị" |
| 2 | Major | `spec/statuses.yaml`, Goal Sheet, `- → Assigned` và `- → Exception` | `br: [BR-13.1, BR-39.1]`, note "Chạy sau khi Campus HR bấm Apply …" | BR-13.2 (mới) giao goal sheet khi HRMS đưa người mới vào, tới hết 31/07, không cần Campus HR bấm Apply. Transition chưa có event này và chưa có điều kiện "tới hết 31/07". Ví dụ TS-35: giáo viên A vào C03 ngày 15/06 thì spec không chỉ ra event nào tạo goal sheet; giáo viên B vào ngày 05/08 cũng không có điều kiện nào chặn | Thêm transition `- → Assigned` / `- → Exception`, event kiểu `hrms_new_employee`, actor SYS, br [BR-13.2, BR-13.3, BR-14.1], guard "tới hết 31/07; Active, PMS eligible = Y, có tài khoản" |
| 3 | Minor | docx mục 8 dòng 57 | "(hạn để nhắc: 28/02 hoặc ngày giao + số ngày Submit lại của policy, lấy ngày muộn hơn)" | Thiếu vế "không quá 31/07" của J2 (BR-13 trong xlsx và BR-13.2 thì có). Ví dụ: người vào ngày 28/07 thì 28/07 + 7 = 04/08, quá ngày đóng Mid-Year | Thêm "không quá 31/07" vào dòng 57 ở lần build sau. Không chặn stamp vì BR-13 (thứ bậc cao hơn) đã đúng |
| 4 | Minor | BR-27, TS-13.1 / TS-13.2 (số liệu Calibration_Pool) | Tính lại 43 người trước chuẩn hóa: 1B = 0 người, lệch **-5.00** đúng bằng dung sai | 2B +18.23, 3A -6.72, 4A -5.02 đúng; sau chuẩn hóa không còn mức nào quá 5 (lớn nhất 2B +4.28). Nhưng 1B nằm đúng mốc 5.00, nên thiếu test ranh giới: nếu code dùng `>=` thay cho `>` thì báo 4 mức thay vì 3 | Thêm vào TS-13.2 (hoặc test INC-8, INC-9): "1B lệch đúng -5.00 thì **không** cảnh báo" |
| 5 | Minor | xlsx Role_Permission `PM-16`, `PM-23`; docx mục 8 dòng 44 | Ô Campus HR: "X (campus mình, trừ goal sheet của chính mình)" | Campus nào có 2 Campus HR thì người này vẫn gia hạn / giao lại được cho goal sheet của người kia. Dòng 44 lại viết "việc HR cho họ do Corporate HR làm". Ví dụ: C01 có 2 Campus HR, A gia hạn cho B là đúng hay sai? | Hỏi BA lead (câu hỏi Q1). Cách sửa có sẵn: ghi "trừ goal sheet của Campus HR" |
| 6 | Minor | `spec/permissions.yaml` PM-18, PM-28 | xlsx: "C U (tới khi Submit hoặc hết hạn)", "C U (tới khi Submit)"; spec: `CU/self`, `CU/team` | Spec bỏ mất phần điều kiện thời gian mà xlsx v9.5 mới thêm (PM-21, PM-42, PM-43 thì có ghi) | Ghi lại điều kiện vào ô, giống PM-42 / PM-43 |
| 7 | Minor | docx 5.1.1 Bảng 3, dòng "Tài liệu tải lên KPI", cột Employee | "file của L1: xem khi được thấy rating của L1 (Year-End: sau publish)" | Thiếu vế Mid-Year ("khi L1 Submit"). BR-46, dòng 54 và Role_Permission đã đủ nên không mâu thuẫn, chỉ thiếu | Thêm "; Mid-Year: khi L1 Submit" ở lần build sau |
| 8 | Nit | `docs/change_requests/CR-004.md` dòng 1; docstring `tools/speclib.py` | Tiêu đề: "còn chờ bro chốt … (0009 mục J) rồi build"; docstring chưa liệt kê id `OV-*`, `D1 - D10`, `BR@INC` | Ghi chú đã cũ | Sửa khi cập nhật CHANGELOG |

## 4. Câu hỏi cho BA lead

- **Q1 (finding 5).** Ở campus có 2 Campus HR, người này có được gia hạn / giao lại goal sheet của người kia không? **Đề xuất: không**, mọi goal sheet của Campus HR đều do Corporate HR xử lý, cho khớp với dòng 44.
- **Nhắc J3** (không phải lỗi của v9.5): BR-43 hiện viết chung cho mọi goal sheet "còn Assigned tới hết 31/07 thì sang MY Completed, có cờ". Nếu bro không chốt khác, người vào giữa chu kỳ sẽ đi theo luật này. Vậy khi trả lời J3 bro chỉ cần chọn: giữ BR-43 như hiện tại, hay đặt luật riêng cho người mới.

## 5. Đã kiểm tra, không thấy lỗi

- **6 chức danh HQ (A4, DR-39):** Designation = N, đã gỡ khỏi TPL-LDR / NAM / NAS; docx 1.2, 3.6 và dòng 53 đã sửa; vẫn 43 người (Calibration_Pool có 43 dòng; test DR-39 sẽ fail nếu cờ eligible bị bật lại).
- **Hai ô achievement (C4, E6, G1):** BR-17, BR-18, BR-36, docx 4.7 - 4.9, 5.1 menu 5 / 6, 6.3, thuật ngữ, dòng 18, 36, 37, Data_Flow 13, 16, 17, 22. Sample_Calculation có thêm cột T. Tính lại theo rubric (cả Rubric_Custom VB-01, VB-02): 11 số Achievement (Emp.) đều ra đúng mức self. Điểm 8.08 / 7.62 / 7.758 giữ nguyên.
- **Tải file (E5, G2, I1):** BR-46, TS-34, Role_Permission (3 dòng mới), entity KPI Attachment (Entity_Overview E26, Data_Dictionary, field_map, `gen_structured`), Data_Flow 31, docx 7.1, 7.3 (46 BR).
- **Cảnh báo ±5% (E3):** BR-27, docx 6.6, 6.7, Overview Corporate HR, D7. Số liệu kiểm ở finding 4.
- **Điểm 5B vẫn vào điểm trung bình pool (A5):** BR-26, dòng 55, TS-18.2.
- **Ghi chú "đã điều chỉnh khi chuẩn hóa" (A7):** BR-36, dòng 37, Bảng 3, PM-35, TS-22.
- **Bỏ menu 1.2 (E10):** đã bỏ ở Menu_Structure, docx 5.1, `menu_access`, `menu.yaml` và 3 file test. Grep docx không còn "1.2 Báo cáo".
- **Việc HR trên goal sheet của Campus HR (C2):** BR-14, BR-34, PM-16, PM-23, Data_Dictionary `self_ext_by`, TS-18.
- **Không khiếu nại; người vào hoặc nghỉ giữa chu kỳ (A8, A9, I2, I3, K1):** BR-13 (5 vế), BR-45 (câu cuối), TS-35 (3 bước), docx 1.2, 1.5, 3, dòng 11, 56, 57. Mục 5.2 E giữ nguyên.
- **J3, J5 chưa ghi vào đâu cả:** grep "số tháng / chia theo / target cả năm" trong docx, xlsx, spec chỉ ra câu cũ không liên quan. BR-13.2 có note ghi rõ hai điểm này chưa chốt.
- **Dữ liệu 2025 (E8, G3):** dòng 49, D7, D9, Appraisal_Cycle, README, DR-34, TS-20.
- **Lỗi chữ (dòng 10 CR-004):** BR-14 trỏ TS-08; TS-12; TS-08; Status_Catalog có New → Revoked; dòng 32 trỏ BR-14; "tới 17/11/2026"; đường dẫn `Buiness Docs/…`.
- **Tools và test:** `speclib` chỉ thêm `also` cho BR và các mục Dashboard; `gen_briefs` thêm nhóm DB; `gen_structured` thêm `kpi_attachment`. Số ô quyền 109 = 100 + 9 (đếm lại khớp). Test menu chỉ bỏ MN-1.2, không bị nới lỏng. Vị trí cột của PM-16, 18, 23, 28, 29, 42 - 44 khớp với `spec/raw`.

**Phải sửa trước khi stamp:** finding 1 và 2 (chỉ sửa spec, không phải build lại tài liệu). Finding 3 - 8 sửa ở lần build hoặc lần sửa spec sau.

**Kết luận: PASS sau khi sửa (sửa #1, #2 trước khi stamp).**

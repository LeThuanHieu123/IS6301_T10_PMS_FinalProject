# Báo cáo reviewer: soát lại G1 (sau khi tác giả sửa 28 finding)

Ngày soát: 09/11/2026. Đối chiếu với `review_G1/G1_report.md` của chính reviewer, với docx / xlsx v9.2 (SHA vẫn khớp `SOURCE.lock`) và `spec/raw`. Không dựa vào lời tác giả.

## 1. Kết luận

**PASS có điều kiện.**
- 28 / 28 finding cũ đã được xử lý đúng nguồn. Năm finding còn dư nhỏ: F11, F12, F14, F18, F20.
- Các câu hỏi mở đã ghi ở plan mục 13, kèm increment bị chặn (trừ Q-11).
- Riêng bước sửa đã sinh **2 Major mới**: R1 (nút import HRMS đặt ở menu 7.2) và R2 (bỏ khóa tài khoản tự động).

G1 qua khi R1 và R2 đã sửa. Reviewer chỉ cần soát lại đúng hai chỗ này, rồi mới chạy `check_drift --stamp-all` và chụp snapshot G1. Các Minor còn lại sửa trước increment ghi ở cột đề xuất.

## 2. Findings mới hoặc còn dư

| # | Mức | Vị trí | Bằng chứng (trích ngắn) | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| R1 | Major | brief INC-01 mục 7.2 và mục 4; permissions.yaml PM-02 `note`; plan mục 13 Q-11 ("Cần trước: Demo INC-1") | Brief: "Corporate HR bấm 'Import từ HRMS (giả lập)'" ở 7.2. Plan mục 1: "import HRMS mock… nằm trong một vùng 'Demo tools' riêng, ngoài 8 menu". Mục 13 câu 7: BA lead "đồng ý". `docs/design/03_Screens_API.md`: HRMS giả lập ở Demo tools | Đặt chức năng giả lập vào menu thật, trái quyết định BA lead đã duyệt và trái tài liệu thiết kế. Q-11 quyết phạm vi INC-1 mà hẹn tới lúc demo, tức là làm trước, hỏi sau | Giữ import HRMS ở Demo tools như đã duyệt; 7.2 chỉ xem, ghi "nguồn: HRMS". Hiểu C R U của dòng 6 là quản lý department / designation ở 7.1, còn hồ sơ đi qua HRMS. Đổi Q-11 thành "cần trước INC-1" |
| R2 | Major | statuses.yaml User Account (chỉ còn `lock_account` do CHR); brief INC-01 AC-7 | Status_Catalog: "Tài khoản dùng được / bị khóa **khi nhân viên nghỉ**". BR-45.2: L1 nghỉ việc thì backup "làm thay mọi việc của L1". Menu 8.3: "Tạo / khóa tài khoản" | Bản trước có chuyển tự động (khi HRMS chuyển Inactive) và đúng với câu "bị khóa khi nhân viên nghỉ". Bản mới bỏ chuyển này mà không ghi `note`, không có Q. Hệ quả: L1 đã nghỉ (Inactive) vẫn đăng nhập được và vẫn là Reports To của team cho tới khi Corporate HR bấm khóa. Người đó Submit thay được, trái BR-45.2 và lệch nhật ký "người thực sự làm" | Giữ cả hai chuyển: SYS khóa khi HRMS chuyển Inactive, và CHR khóa tay ở 8.3. Nếu muốn chỉ khóa tay thì phải có guard: nhân viên Inactive không đăng nhập và mất quyền L1. Ghi `note` và hỏi BA lead (Q-12) |
| R3 | Minor | BR-29.3 (vế Year-End) | BR-29: "rating **và comment** đã Submit giữ nguyên, lưu người đã làm" | Vế Year-End bỏ chữ "comment". Ở Year-End có nhận xét của L1 và trao đổi L1 ↔ HR, các phần này cũng phải giữ nguyên | Sửa thành: rating, nhận xét và trao đổi đã ghi giữ nguyên, lưu người đã làm |
| R4 | Minor | docx_rules.yaml `section8` | Dòng 10: "có người thay thì org chart và goal sheet chuyển sang người mới". Dòng 20: "ngày mở Mid-Year… khóa khi đã giao mục tiêu". Dòng 26: "tới khi chu kỳ Closed" | Map chưa đủ: dòng 10 thiếu BR-29.2 - 29.4 và BR-45.6 / 45.7; dòng 20 thiếu BR-35.10; dòng 26 thiếu BR-39.9. Tool chỉ kiểm vế được trỏ tới có tồn tại, không kiểm map đủ | Bổ sung các map còn thiếu |
| R5 | Minor | Phần dư của F14 | docx bảng 22: "Mã không trùng". docx 5.1.2: "Policy dùng chung cho nhiều campus: chỉ cần một chu kỳ đã chốt tới mốc đó là field bị khóa" | Hai rule chỉ có trong docx vẫn chưa có BR / DR | Thêm DR (INC-2) |
| R6 | Minor | Mục "Câu hỏi mở" của các brief; `note` trong spec | INC-02 thiếu Q-09. INC-06 thiếu Q-01. INC-07 thiếu Q-09 và Q-10a. INC-08 còn ghi Q-03 (đã đóng) và Q-01 (nay cần trước INC-6), lại thiếu Q-04, Q-05, Q-06, Q-08, Q-10b. BR-36.5 không có note Q-04. BR-44.4 / guard publish không có note Q-08. Chuyển `date_norm_start` không có note Q-09. PM-02 không nhắc Q-11 | Brief và spec lệch với plan mục 13. Người làm increment đọc brief sẽ bỏ sót câu cần chốt | Đồng bộ mục câu hỏi của brief theo cột "Cần trước"; thêm các note còn thiếu |
| R7 | Minor | TS-08.1 `given`; brief INC-01 ("Cột template của designation… chốt ở INC-3 / INC-5") | Data_Dictionary Designation.`template_code` là 1 FK, "Template mặc định". Template_Library lại có "Designation áp dụng" là danh sách. TS-08: "C03: map DES-SRT vào 2 template; C05: gỡ TPL-AST khỏi DES-AST" | Nguồn chưa rõ mapping designation ↔ template lưu ở đâu, có theo campus không. Mapping là toàn cục, nên ghi "ở C05" dễ dẫn tới tự đặt ra mapping theo campus. Chưa ghi vào PROGRESS / Q | Ghi vào "Mâu thuẫn nguồn" và hỏi BA lead (Q-13, trước INC-3). Đề xuất: mapping toàn cục ở template (bản gốc); TS-08 chỉ kiểm kết quả ở C03 / C05 |
| R8 | Minor | tools/speclib.py | `PM-{i:02d}`, `VIS-{i}` đánh số theo thứ tự dòng | Chèn thêm một dòng Role_Permission thì mọi ID sau nó đổi nghĩa. Test gắn `PM-07` sẽ âm thầm phủ một quyền khác, RTM không báo | Dùng ID ổn định, ví dụ slug của key hoặc của cột `data` |
| R9 | Minor | tools/check_drift.py | DR-04 trỏ `row::Status_Catalog::Template \| Draft`, cùng ref với statuses.yaml. Bản cũ có lỗi "BR has no parts"; bản mới không còn | Hai mục trỏ cùng một dòng thì hash YAML của mục sau ghi đè mục trước. BR không có vế, TS không có bước sẽ không bị báo | Ghép key ref theo từng mục spec, ví dụ `row::sheet::key#owner-entry`. Khôi phục kiểm "phải có ít nhất một vế / bước" |
| R10 | Nit | statuses.yaml `delete_policy` `from: Inactive` | docx 5.1.2: "chỉ xóa policy chưa chu kỳ nào dùng" | Nguồn không đòi policy phải Inactive mới xóa được | Ghi `note`, hoặc cho xóa từ cả Active |
| R11 | Nit | Plan mục 7 | Dòng INC-2 vẫn ghi "BR-32 (hạ tầng thông báo)", trong khi BR-32.1 thuộc P3 (8.4 là PM-37 của INC-2). Cột TS của INC-6 / INC-7 chưa phản ánh TS-31.2 (chỉ có ở gạch đầu dòng bên dưới) | Lệch nhỏ | Sửa câu chữ |
| R12 | Nit | tools/rtm.py; BR-32.5 | `rtm.py` luôn ghi đè `docs/RTM.md`. BR-32.5: "Thông báo phản hồi chính là thông báo comment mới của BR-16.3" | Chạy để kiểm thì lại sửa file dự án (reviewer chạy theo yêu cầu, nên RTM.md đã được ghi lại, nội dung sinh tự động). Câu ở BR-32.5 là diễn giải nhưng không ghi `note` | Thêm chế độ `--check` hoặc in ra stdout. Chuyển câu đó sang `note` |

## 3. Đối chiếu 28 finding cũ

| # | Kết quả | Ghi chú |
|---|---|---|
| F1 | Đã đóng | 13 / 13 system task. BR-32.5 / 32.6 / 32.7 khớp docx 4.7 - 4.9 và Phụ lục A. Còn dư nhỏ: R11, R12 |
| F2 | Đã đóng | DR-18 (INC-7); Q-02 áp cho cả nhân viên |
| F3 | Đã đóng | TS-31.2 và BR-43.5 thuộc INC-7; TS-31.1 không còn bước Year-End |
| F4 | Đã đóng | BR-35.6 (INC-2) / BR-35.10 (INC-5), đúng docx 5.1.2 "sau khi đã có goal sheet" |
| F5 | Đã đóng | BR-25.2 / 26.1 / 27.1 theo cấu hình. Đã kiểm lại "điểm TB pool" là TB điểm số lẻ: chỉ cách này ra 6.50 của ví dụ C01, còn TB điểm theo mức ra 6.63. Q-03 đóng bằng nguồn hợp lệ (cột dung sai 0.05 cùng đơn vị với tỷ lệ chuẩn) |
| F6, F7, F8 | Đã đóng (chuyển thành Q) | Q-04, Q-05, Q-06 ghi ở plan mục 13 với "trước INC-8". BR-39.9 (INC-8). Còn dư: R6 |
| F9 | Đã đóng | (a) có chuyển `Exception → Assigned` khi chạy lại giao tự động. (b) chuyển thành Q-07 (trước INC-5) |
| F10 | Đã đóng | AC-1 ghi 9 department |
| F11 | Đóng một phần | Đã thêm: Show details (DR-01), tab Designation, quản lý department, khóa tài khoản, xem phạm vi role. Nhưng sinh ra R1 |
| F12 | Đã đóng | `given` cho TS-04.1, TS-05.1 (scenario trước 05/01/2026, template còn Draft) và TS-08.1. Còn dư: R7 |
| F13 | Đã đóng | Theo dõi mọi sheet, mọi mục và bảng docx, hash mục YAML; stamp theo ref, bắt buộc lý do, có `stamp_log.md`; `--stamp-all` chỉ cho lần đầu. Lỗ hổng mới nhỏ: R8, R9 |
| F14 | Đóng phần lớn | Mục 8 có đủ 30 / 30 dòng; DR-01 - DR-14 và DR-18 có owner và mốc trích dẫn. Còn dư: R4, R5 |
| F15 | Đã đóng | PROGRESS ghi 5 mâu thuẫn. (b) có `note` theo BR-41.4. (c) golden theo BR-22 |
| F16 | Đã đóng | `note` và Q-10a |
| F17 | Đã đóng | BR-35.7 ghi "campus đã có chu kỳ chốt policy thì không bỏ ra được" |
| F18 | Đã đóng | BR-29.4 và BR-45.7 thuộc INC-6. Còn dư: R3 |
| F19 | Đã đóng | Có `also:`; RTM gồm cả PM, VIS, TR, DR (322 mục) |
| F20 | Đóng nhưng sinh lỗi | Tạo / khóa tài khoản, xóa policy, liệt kê rõ status nguồn, bỏ `Applied → Applied`. Nhưng sinh ra R2 và R10 |
| F21 | Đã đóng | `note` dựa vào docx 4.10, ghi hệ quả cho D1 |
| F22 | Đã đóng | Kiểu dữ liệu tách theo từng cột (Datetime, Y/N, Int…) |
| F23 | Đã đóng | Bảng không còn vỡ; TS-27 có ở dòng INC-4. Còn dư: R11 |
| F24 | Đã đóng | Hai event `apply_campus_version` (2.2) và Apply Template Library to Employee (menu 3); brief INC-04 / INC-05 ghi rõ |
| F25 | Đã đóng | BR-02.3, 05.1, 06.1, 35.9, 39.3, 39.4, 43.3 đã bổ sung mệnh đề bị rơi |
| F26 | Đã đóng | `note` TS-17; BR-39.9 |
| F27 | Đã đóng | 8 / 8 dòng Bảng 3 khớp nguyên văn (kiểm bằng script) |
| F28 | Đã đóng | TS-18 ghi đúng lời nguồn |

## 4. Câu hỏi cho BA lead (mới)

- **Q-12 (trước INC-1).** Nhân viên nghỉ việc (HRMS chuyển Inactive) thì tài khoản PMS tự khóa, hay chờ Corporate HR khóa ở 8.3?
  - Đề xuất: hệ thống tự khóa, Corporate HR vẫn khóa tay được.
  - Lý do: Status_Catalog ghi "bị khóa khi nhân viên nghỉ"; tránh để L1 đã nghỉ còn thao tác song song với backup (BR-45).
- **Q-13 (trước INC-3).** Một chức danh gắn với template ở đâu (cột "Designation áp dụng" của template hay `template_code` của designation)? Có được gắn hai template không?
  - Đề xuất: gắn ở template bản gốc, toàn cục, do Corporate HR sửa. Trùng template (BR-14) xảy ra khi hai template Published cùng liệt kê một chức danh.
  - Lý do: TS-08 cần ca trùng, mà `template_code` chỉ là một FK.
- **Q-11.** Đổi "cần trước" từ "Demo INC-1" thành "trước INC-1", xem R1.

## 5. Đã kiểm tra mà không thấy lỗi

**Kết quả chạy tool (từ pms-prototype)**
- `python tools/check_drift.py`: exit 1, `295 refs checked, 295 pending review`.
  - Script riêng của reviewer (`review_G1/scripts/all_errors.py`) xác nhận: 0 lỗi cấu trúc, 0 cảnh báo; cả 295 lỗi đều là "never reviewed".
  - 295 ref gồm 158 dòng (45 BR + 33 TS + 41 Status + 39 Permission), 23 sheet, 52 mục docx, 45 bảng docx, 17 mục YAML.
- `gen_briefs --check`: OK.
- `gen_structured --check`: OK.
- `rtm.py`: 322 mục, chưa mục nào có test (đúng ở P1).

**Spec sau khi sửa**
- Mọi vế BR mới hoặc sửa đối chiếu đúng nguồn, không thêm rule nào mà không có `note` (trừ R12).
- Tính lại: C01 123.46 / 19 = 6.498, ra −15.4%, làm tròn thành −15%.
- 30 / 30 dòng docx mục 8 có ánh xạ.
- Mọi mốc `contains` của DR đều tìm thấy trong docx.
- Owner của TS-31.2, BR-43.5, BR-35.10, BR-29.4, BR-45.7, BR-39.9 khả thi theo thứ tự increment.

**Các mục khác đã soát**
- PROGRESS ghi đủ 5 mâu thuẫn.
- Plan mục 13 có Q-01 - Q-11 kèm đề xuất và increment cần trước.
- INC-01 AC-1 tới AC-10 khớp nguồn, trừ AC-7 (xem R2).

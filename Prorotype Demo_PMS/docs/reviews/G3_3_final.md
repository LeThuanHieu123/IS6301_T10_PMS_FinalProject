# Báo cáo reviewer G3.3 (final): recheck G3_2 + Q-24 / DR-37, 10/11/2026

Phạm vi:
- 3 Major của `G3_2_recheck_v93.md` và phần vừa đổi: `snapdiff v9.3-docs v9.3c-fixes` (2 file thêm, 35 file sửa); snapshot `v9.3c-fixes` trùng với thư mục hiện tại.
- docx / xlsx dump lại và so với bản trước.
- Test chạy trên `pms_review`. Không sửa file nào ngoài file này.

## 1. Kết luận

**PASS.**
- Ba Major đã đóng thật, ở cả nguồn (docx / xlsx), spec, code và test.
- Q-24 / DR-37 có mặt nhất quán ở docx mục 8 dòng 52, menu 7.2, Role_Permission, PM-02 và brief INC-01 (mục 2, AC-11).
- Chỉ còn 3 Nit. Không cần chặn gate vì chúng.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| 1 | Nit | `spec/permissions.yaml:11` (PM-01); brief INC-01 AC-12 | `menu_access.yaml` có `no_role: [MN-1.1, MN-7.1]`, nhưng PM-01 chỉ cấp quyền theo 4 role. | Tài khoản chưa có role thấy menu 7.1, nhưng gọi API org structure thì `grants()` rỗng và bị 403: trang 7.1 trống. | INC-1 ghi rõ trong AC-12 tài khoản chưa có role xem được gì ở 7.1. Đề xuất: chỉ xem tổng quan R/all, không có org chart theo người. Thêm một ô hoặc note cho PM-01, kèm test API. |
| 2 | Nit | PM-02 ô CHR / CAHR "cả người đã nghỉ"; PM-01 "org chart theo người theo PM-02" | PM-01 dẫn phạm vi org chart theo người sang PM-02, mà PM-02 nay ghi "cả người đã nghỉ". | Người đọc có thể hiểu Corporate HR / Campus HR thấy người đã nghỉ trên org chart, trái BR-30.1. | Thêm vào ô hoặc note của PM-02: "cả người đã nghỉ: chỉ ở 7.2; org chart theo BR-30.1". |
| 3 | Nit | Drift WARN; `docs/PROGRESS.md` ("`--stamp-all` sau khi reviewer PASS"); `tools/check_drift.py:216-218` | `stamp without ref: row::Role_Permission::Quản lý hồ sơ nhân viên, department, designation \| Nền#PM-02`. `--stamp-all` chỉ chạy được khi chưa có `stamps.json`. | Còn một stamp mồ côi của khóa PM-02 cũ. Lệnh stamp ghi trong PROGRESS sẽ bị tool từ chối. | Stamp bằng `--stamp <refs> --reason "G3_3_final"` và xóa stamp mồ côi. Sửa câu lệnh trong PROGRESS. Sau đó có thể ghi E03 "Nền, SP1" thành "Nền, SP3" cho khớp docx 7.1 và PM-40 (nhỏ). |

## 3. Câu hỏi cho BA lead

- Không có. Q-24 do session chính áp theo đề xuất của reviewer, dựa trên ủy quyền "entrust 100%". Decision 0007 ghi rõ việc này và nói BA lead muốn khác thì đi CR.

## 4. Đã kiểm tra mà không thấy lỗi

- **Máy kiểm** (`check_all`, `PMS_DB=review`):
  - 46 test xanh; ruff 0; tsc OK; briefs, api client, erd khớp; file size OK; RTM P3 16 / 16, INC-1 0 / 20;
  - drift FAIL vì 86 ref chờ duyệt. Tôi đã rà từng ref: mỗi ref ứng với một thay đổi đã soát ở G3_2 hoặc lượt này. Không có ref lạ.
  - Sheet Functional_Role đổi vì cột "Làm gì" của Corporate HR có thêm 3 việc.
- **Major 1 (menu):**
  - MN-7.2 cho L1 = Y, EMP = Y; 14 dòng MN khớp 2 bảng Menu_Structure v9.3;
  - `menu_for(set())` trả MN-1.1 và MN-7.1 (`no_role` đọc từ spec); test đơn role và test tập role rỗng đã sửa;
  - `pages/NoRole.tsx` chỉ còn là trang dự phòng, không nhắc câu hỏi mở;
  - DR-32 owner INC-1; brief INC-01 có AC-11, AC-12; design 04:72 đã cập nhật.
- **Major 2 (Q-17):**
  - xlsx BR-29 và Data_Dictionary `l1_emp_code` ghi "trừ goal sheet đã Published: giữ L1 lúc publish";
  - BR-29.2 có cả rule lẫn note DR-31;
  - design 02 bỏ chữ "câu hỏi".
- **Major 3 (Q-11 / Q-13):**
  - docx 7.1: Org Unit, Department, Designation = "HRMS, chỉ xem (Dev seed)"; ví dụ không còn TPL-NAS;
  - Entity_Overview E01, E02, E03 = HRMS;
  - sheet Designation: cột "Template áp dụng (suy ra từ Template_Library)" kèm câu giải thích;
  - README dòng Designation đã sửa;
  - dump docx không còn "Corporate HR (quản lý)", "Đã nghỉ việc" hay TPL-NAS ở dòng Designation.
- **Minor / Nit cũ:**
  - BR-09, thuật ngữ Enable Rating, docx 6.3: đã có nhân viên khi tự chấm;
  - Status_Catalog Confirmed: "hệ thống tự đặt khi Corporate HR publish pool, không có nút riêng"; statuses.yaml dùng `publish_pool` (actor SYS);
  - section8 dòng 33 trỏ thêm `statuses.yaml` (unlock_account); dòng 52 → DR-37, PM-02;
  - comment Q-14 → DR-29;
  - test có bước HRMS đổi Reports To thì EMP-022 mất L1;
  - Calibration_Pool G10 = 7.758 (số thật); PM-40 CAHR `R/all`;
  - docx 3.6 thêm 3 việc của Corporate HR;
  - header docx ghi "dòng 31 - 52".

**Đồng ý stamp: CÓ** cho 86 ref drift đang chờ, bằng `--stamp <refs> --reason "G3_3_final"` (xem Nit 3), rồi snapshot `G3`. Ba Nit sửa khi tiện (Nit 1 làm ở INC-1), không cần recheck.

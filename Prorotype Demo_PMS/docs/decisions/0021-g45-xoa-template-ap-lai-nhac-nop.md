# 0021 - G4.5: xóa template đã giao, bản mới không đổi mục tiêu, nhắc nộp mục tiêu | 24/11/2026 | Đã chốt

Bối cảnh: reviewer G4.5 (`docs/reviews/G4_5_report.md`) cho INC-5 PASS có điều kiện và nêu 3 câu hỏi Q1 - Q3 cho BA lead (F1, F2, F5). Mình hỏi BA lead ngay, kèm ví dụ trên dữ liệu dự án.

## A. Lời gốc của BA lead (24/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Q1: template Revoked đã giao xuống goal sheet (Assigned, chưa ai Submit) mà Corporate HR bấm Xóa | > "Cho xóa, về Exception" (xóa được; goal sheet Assigned chuyển sang Exception "chưa có template", báo Corporate HR) | B1 |
| A2 | Q2: bản đang dùng đổi version mà mục tiêu trên goal sheet không đổi (ví dụ v2 chỉ thêm chức danh) | > "Không bắt Submit lại (Recommended)" (chỉ ghi bản mới vào goal sheet và History, giữ status) | B2 |
| A3 | Q3: BR-13.2 ghi "hạn để hệ thống nhắc", danh mục 18 thông báo đã duyệt (Q-19) không có thông báo nhắc nộp mục tiêu | > "Giữ 18 thông báo (Recommended)" | B3 |

## B. Quyết định

### B1. Xóa template Revoked đã giao xuống goal sheet (BR-38.7, BR-38.8, BR-14.2)
- "Đã có nhân viên Submit goal giao từ template" tính **cả lịch sử**: goal sheet từng Submit rồi bị áp lại (về Assigned) vẫn tính là đã Submit. Ví dụ sau `S-REAPPLY2026`: GS-2026-019 (TPL-NAS) đang Assigned nhưng đã Submit trong tháng 02, trước lần áp lại 15/03, nên TPL-NAS không xóa được (F1 của G4.5).
- Template Revoked mà chưa ai Submit thì **xóa được**. Mỗi goal sheet Assigned giao từ template đó:
  - chuyển sang **Exception "chưa có template"** (transition `delete_template`, actor hệ thống, như các bước giao tự động);
  - bỏ dòng mục tiêu, template, bản lúc giao và hạn nộp; History ghi "Template bị xóa";
  - hệ thống báo Corporate HR (`NO_TEMPLATE`), như người không có template.
- Sau đó đi tiếp như mọi Exception "chưa có template" (BR-14.2, decision 0020 B3): khi đã có template dùng được, Campus HR bấm Apply ở menu 3 lần nữa thì goal sheet sang Assigned; nếu khi đó trùng template thì Campus HR giao lại thủ công (BR-14.1).
- Cùng lý do (giữ lịch sử, BR-38.8): ở dữ liệu seed, trước `S-TPL2026` 8 template còn Draft nhưng đã có goal sheet 2025 giao từ đó, nên template Draft đó cũng không xóa được (trước đây bấm Xóa thì lỗi hệ thống).
- Hộp xác nhận Xóa template ở menu 2.2 báo trước số goal sheet sẽ về Exception. Ví dụ: TPL-008 mới, chỉ C01 dùng; 15/01 C01 Apply, 8 người Assigned; 20/01 Corporate HR revoke rồi xóa TPL-008 → hộp xác nhận ghi "8 goal sheet đang Assigned (chưa ai Submit) sẽ về Exception…"; xóa xong 8 goal sheet đó ở Exception "chưa có template".

### B2. Bản mới không đổi mục tiêu thì không bắt Submit lại (BR-39.4, BR-39.5)
- Áp lại (về Assigned, Submit lại) chỉ khi **mục tiêu trên goal sheet đổi**: KRA hoặc KPI thêm / bỏ / chuyển KRA, trọng số KRA, trọng số KPI trong KRA, target và thuộc tính KPI, rubric, tên KRA / KPI.
- Bản đang dùng đổi version mà mục tiêu không đổi (ví dụ TPL-TCH v2 chỉ thêm chức danh DES-SRT, C01 Theo hết v2): goal sheet chỉ ghi bản mới ("TPL-TCH v2 (C01, Applied)") và một dòng History "Ghi bản mới (mục tiêu không đổi)"; giữ status, giữ ngày Submit, giữ dấu đã xem rubric; không báo ai.
- Hộp xác nhận ở 2.2 (BR-39.5) khi đó ghi số goal sheet chỉ ghi bản mới và "không ai phải Submit lại".

### B3. Nhắc nộp mục tiêu (BR-13.2, Q-19)
- Giữ đúng 18 thông báo đã duyệt; không thêm thông báo nhắc nộp mục tiêu.
- "Hạn để hệ thống nhắc" của BR-13.2 là hạn hệ thống tính cho từng goal sheet và hiện ở menu 3: cột "Nộp mục tiêu" ghi "Hạn dd/mm/yyyy", quá hạn thì chữ đỏ "· quá hạn"; nhân viên, L1, Campus HR, Corporate HR đều thấy. Không đổi docx / xlsx.

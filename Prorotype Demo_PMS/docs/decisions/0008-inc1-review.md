# 0008 - Chốt sau review INC-1 (G4.1): phạm vi xem của HQ, chặn ở 8.3, Reports To ở 7.2 | 10/11/2026 | Đã chốt

## Lời gốc của BA lead (trả lời 3 câu hỏi của reviewer G4.1, 10/11/2026)

- Q1: > "HQ ở đây là văn phòng tập đoàn chứ không còn là campus. làm ở đây thì có thể manage và view across all campuses nhé. tức ý bro recommended là đúng nhưng dùng từ "campus mình" là sai nha bro"
- Q2: chọn **"Chặn cả 3 (Recommended)"**.
- Q3: chọn **"Tên + (đã nghỉ) cho HR (Recommended)"**.

## Quyết định

| # | Quyết định | Nơi ghi |
|---|---|---|
| Q1 | HQ là văn phòng tập đoàn, không phải campus. Org chart theo người và Employee Directory: Corporate HR và mọi người làm ở HQ xem mọi campus; Campus HR, L1, Employee làm ở campus chỉ xem campus mình; L1 xem thêm direct report của mình (kể cả team làm thay khi là backup, BR-45). Chỉ người Active với L1 / Employee (DR-37). Phạm vi `campus` trong code = đơn vị của người xem theo cây Org Unit (BR-12) | docx / xlsx **v9.4**: mục 8 dòng 34, 3.1 "Ai xem được", Role_Permission (dòng org chart, dòng hồ sơ), Menu_Structure 7.1, 7.2, bảng menu theo role; PM-01, PM-02 |
| Q2 | Chặn kỹ thuật ở 8.3 (không đổi luồng PMS, chỉ ghi ở tài liệu prototype): (a) Corporate HR không tự khóa và không tự bỏ role CHR của chính mình; (b) không bỏ role CHR của Corporate HR cuối cùng còn Active; (c) chỉ gán Campus HR cho nhân viên thuộc một campus (`org_type = Campus`). Nút ẩn theo `allowed_actions`; API trả 409 / 422 | brief INC-01 AC-13; `backend/app/services/access/` |
| Q3 | Ở 7.2, cột Reports To của Corporate HR / Campus HR ghi tên L1 đã nghỉ kèm "(đã nghỉ)" và backup đang làm thay; org chart, panel 7.1, L1, Employee vẫn ghi "Vị trí trống" | docx mục 8 dòng 52; Menu_Structure 7.2; DR-38 |

- Tài liệu: `_build_scripts/patch_v94_inc1.py`; bản v9.3d giữ ở `_build_scripts/v93dbak/`.
- Các Minor còn lại của G4.1 (F3 - F6) là việc kỹ thuật, không cần quyết định: sửa trong INC-1; F3 thêm điều kiện vào DoR của INC-5.

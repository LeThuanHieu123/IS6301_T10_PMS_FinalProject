# 0026 - Mở INC-6 (Mid-Year); ai nhận thông báo comment; comment và nhận xét là chữ thường | 28/11/2026 | Đã chốt

Bối cảnh: INC-5 đã đóng (G4.5, decision 0025). BA lead bảo làm tiếp INC-6 (menu 5, 6 tab Mid-Year, menu 3 cho HR comment). Khi chi tiết hóa brief INC-06, mình gặp 2 chỗ tài liệu chưa nói rõ và hỏi trước khi code.

## A. Lời gốc của BA lead (28/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Mở INC-6, reviewer | > "INC-5 đã done -> nhờ bro build tiếp INC-6 nhé" · "reviewer luôn ở fresh nested session để ko bị tràn context window" · "make no mistake" | B1 |
| A2 | Ai nhận thông báo khi có comment Mid-Year mới (BR-16.3 "báo những người còn lại") | > "Người trong cuộc (Recommended)" | B2 |
| A3 | Ô viết comment Mid-Year và ô nhận xét khi chọn khác mức gợi ý (DR-18) | > "Chữ thường (Recommended)" | B3 |

## B. Quyết định

### B1. Mở INC-6
- Snapshot `before-INC-6`. Làm theo brief INC-06 (viết chi tiết trước khi code, DoR). Chỗ tự diễn giải ghi ở brief.
- Reviewer: một session **mới** (không dùng lại session reviewer cũ), Opus; recheck (nếu có) gửi lại đúng session reviewer đó.

### B2. Thông báo comment Mid-Year mới (`MY_COMMENT_NEW`, BR-16.3)
- **Luôn nhận:** nhân viên của goal sheet và L1 hiện tại (L1 đã nghỉ mà chưa có người thay: backup resource đang làm thay, BR-45.2).
- **HR (Campus HR, Corporate HR):** chỉ nhận khi đã từng comment trên goal sheet đó (người trong cuộc trao đổi). HR theo dõi các goal sheet khác ở menu 3.
- Không ai nhận thông báo về comment của chính mình.
- Ví dụ C02: L1 Hoàng Gia Huy (EMP-037) comment ở ACA-01 của Phan Trọng Nghĩa (EMP-039) → Nghĩa nhận. Võ Phương Thảo (EMP-041, Campus HR C02) comment chung → Nghĩa và Huy nhận. Từ đó Nghĩa trả lời ở ACA-01 → Huy và Thảo nhận.
- Campus HR không bao giờ nhận thông báo về goal sheet của Campus HR khác (BR-36.9: không xem, không comment, nên không thể là người trong cuộc).

### B3. Chữ thường cho comment và nhận xét
- Comment Mid-Year hiện như khung chat: tên, role, giờ, nội dung. Ô nhập là ô chữ thường có đếm "0 / 1000" (Feedback.content Text(1000)).
- Nhận xét khi chọn khác mức gợi ý (DR-18, Mid-Year cả nhân viên và L1) cũng là ô chữ thường có đếm chữ.
- Không dùng bộ soạn thảo có định dạng (Tiptap) ở hai chỗ này; ô Mô tả / Ghi chú của các bản ghi khác giữ như cũ (decision 0015 B4).

# 0012 - KPI Number chỉ chiều Higher (G4.3 Q2), danh sách 2.1 lồng KRA - KPI, stamp bản 15, bản xem web | 19/11/2026 | Đã chốt

Bối cảnh: trả lời của BA lead cho 2 câu hỏi cuối CR-011 (Q2, stamp drift bản 15), kèm 2 góp ý mới khi xem prototype từ xa.

## A. Lời gốc của BA lead (19/11/2026)

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Chốt đề xuất Q2: KPI cách đo Number chỉ có chiều tốt Higher; KPI càng thấp càng tốt dùng cách đo Percentage. Phân biệt "càng thấp càng tốt" bằng thuộc tính Chiều tốt (Higher / Lower) của KPI. | > "chốt đề xuất Q2 nhưng làm cách nào để phân biệt cái càng thấp càng tốt vậy bro" | CR-012 phần A; BR-42.4; docx / xlsx bản 16 |
| A2 | Menu 2.1 là một danh sách: KPI lồng dưới từng KRA, không tách tab KRA và tab KPI. | > "tại sao lại tách tab KRA và KPI ra riêng vậy bro -> tui đã từng chốt với bro là KPI là nested list của từng KRA trên cùng 1 list mà bro -> sửa lại giúp tui nhé" | CR-012 phần B; brief INC-03 |
| A3 | Cho stamp 31 mục drift của bản 15 (CR-011). | > "chốt stamp" | `spec/stamp_log.md` |
| A4 | Có bản xem prototype trên claude.ai (artifact), vì BA lead dùng Claude web trên Mac, không mở được localhost. | > "bro chịu khó deploy artifact giúp tui để view được trên mac (tui đang dùng claude web) vì tui ko thể view localhost được bro" | `tools/web_demo/record.py`, `frontend/vite.web.config.ts`, `frontend/web-demo/`; PROGRESS |

- A1: cách phân biệt đã có sẵn: Corporate HR chọn **Chiều tốt** lúc tạo KPI ở 2.1 (Higher = càng cao càng tốt, Lower = càng thấp càng tốt). Hệ thống không đoán từ tên KPI.
- A2: docx mục 8 để cách hiện màn hình chốt qua prototype, nên không đổi docx / xlsx.
- A4: bản xem web chỉ để xem: dữ liệu demo ghi lại từ DB demo (01/01/2026), không lưu được. Chạy lại `record.py` rồi build lại mỗi khi prototype đổi.
- Chi tiết luật và các chỗ tui tự diễn giải ở `docs/change_requests/CR-012.md`.

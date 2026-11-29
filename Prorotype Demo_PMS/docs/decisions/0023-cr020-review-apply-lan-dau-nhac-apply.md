# 0023 - Sau review CR020_1: Apply lần đầu tới 31/07, nhắc Apply template, thông báo goal sheet của Campus HR | 28/11/2026 | Đã chốt

Bối cảnh: reviewer CR020_1 (`docs/reviews/CR020_1_report.md`) hỏi 2 câu (Q1 cho F1, Q2 cho F3). Tui hỏi lại BA lead bằng ví dụ dữ liệu mẫu; BA lead trả lời ngày 28/11/2026.

## A. Lời gốc của BA lead (28/11/2026)

| # | Câu hỏi | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Q1: template ở campus chưa Apply lần nào mà tới ngày khóa (02/05) thì sao? Ví dụ C03 quên Apply TPL-NAS, 2 nhân sự của C03 mất năm 2026 | > "Đồng ý vs đề xuất của bro nhưng chắc phải bổ sung thêm 1 alert để nhắc campus hr apply template nếu chưa cover goal sheet for all employees" | B1, B2 |
| A2 | "Alert" là thông báo hay chỉ dải báo trên màn hình? | > "Thông báo + dải báo (Recommended)" | B2 |
| A3 | Q2: goal sheet của một Campus HR rơi vào "chưa có template" thì có báo Campus HR khác cùng campus không? | > "Chỉ báo Corporate HR (Recommended)" | B3 |

## B. Quyết định

### B1. Lần Apply đầu của template ở campus được bấm tới hết ngày đóng Mid-Year (thêm ngoại lệ cho BR-39.6)
- Từ ngày khóa tới khi chu kỳ Closed, bản đang dùng của campus không đổi (BR-39.6 giữ nguyên) **trừ lần Apply đầu**: template ở campus chưa có bản đang dùng trong chu kỳ thì Campus HR vẫn bấm Apply được (cả 3 cách: Apply, Apply bản đã duyệt, Apply nguyên bản gốc) tới hết ngày đóng Mid-Year (31/07).
- Lý do: lần Apply đầu không đổi goal sheet nào đã giao, nên không trái mục đích của ngày khóa (mục tiêu đã giao đứng yên).
- Người chờ được giao ngay; hạn nhắc = ngày giao + số ngày Submit lại (BR-13.2).
- **Ví dụ:** C03 quên Apply TPL-NAS. Ngày 10/05/2026 bấm Apply thì 2 nhân viên TPL-NAS của C03 có goal sheet, hạn 17/05/2026. TPL-TCH ở C03 đã Apply từ 14/01 thì từ 02/05 vẫn không Apply lại được.
- Sau 31/07: không giao nữa (BR-13.3, DR-24). Menu 3 giữ dòng người đó với kết quả **"Không được giao"** và lý do, không bảo bấm Apply nữa.

### B2. Thông báo "Nhắc Apply template" + dải báo ở 2.2
- Loại thông báo thứ 21 ở 8.4: `TEMPLATE_APPLY_REMINDER` "Nhắc Apply template", nhóm nhắc hạn.
  - Gửi Campus HR của campus khi còn nhân viên đủ điều kiện **chưa được giao** vì template của họ chưa Apply ở campus trong chu kỳ.
  - Lịch mặc định tính từ hạn nộp mục tiêu của chu kỳ (28/02): 3 ngày trước, đúng ngày, 7 và 14 ngày sau; Corporate HR sửa được ở 8.4.
  - Dừng khi đã giao đủ, hoặc sau ngày đóng Mid-Year.
  - Ví dụ: 25/02/2026 C03 chưa Apply TPL-NAS → Campus HR C03 nhận "Còn 2 nhân viên ở C03 chưa được giao mục tiêu CYC-2026 vì template chưa Apply: TPL-NAS (2). Bấm Apply ở menu 2.2 (tới hết 31/07/2026)."
- 2.2 (Campus HR): dải báo trên danh sách, ví dụ "TPL-NAS chưa Apply: 2 nhân viên chưa được giao". Menu 3 giữ dải báo hiện có.
- DR-33: 21 loại.

### B3. Goal sheet của Campus HR "chưa có template": chỉ báo Corporate HR
- Giống `RESUBMIT_OVERDUE` (DR-29): Campus HR không xem goal sheet của Campus HR khác (BR-36.9), nên `NO_TEMPLATE` của goal sheet một Campus HR chỉ gửi Corporate HR phụ trách campus (không ai phụ trách thì mọi Corporate HR).
- Goal sheet của người khác: vẫn báo cả Corporate HR và Campus HR như decision 0022 B4.
- Ví dụ: GS-2026-050 (Trương Hồng Nhung, Campus HR C03) chỉ báo Corporate HR phụ trách C03, không báo EMP-077.

## C. Tài liệu và code
- docx / xlsx bản 19 build lại (`_build_scripts/patch_v19c.py`): BR-14, BR-39 (xlsx), mục 4.5, 5.2 C, 5.2 E, mục 8 dòng 48, dòng phiên bản; TS-41 mới.
- Chi tiết thay đổi code và test ở `docs/change_requests/CR-020.md` mục E.

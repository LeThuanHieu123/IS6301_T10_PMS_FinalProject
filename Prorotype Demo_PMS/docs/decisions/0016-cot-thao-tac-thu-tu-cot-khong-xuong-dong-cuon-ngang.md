# 0016 - Cột Thao tác, thứ tự cột cuối, không xuống dòng, cuộn ngang khóa cột đầu | 20/11/2026 | Đã chốt

Bối cảnh: BA lead xem CR-015 (bản xem web bản 7), gửi 1 ảnh chụp bảng 8.1: chip campus "C01 C02" bị đẩy "+2" xuống dòng dưới, tỉ lệ "40 : 60" bị tách 2 dòng, tiêu đề "Self : L1" và "Campus áp dụng" cũng tách 2 dòng, trong khi bảng còn chỗ trống.

## A. Lời gốc của BA lead (20/11/2026)

| # | Việc | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Đổi tên cột "Bật" | > "cột "bật" đổi term thành cột "thao tác" nghe ô cê hơn nha bro" | B1; CR-016 mục 1 |
| A2 | Status rồi Thao tác là 2 cột cuối | > "hierarchy của table / list luôn để cột "status" gòi đến cột "thao tác" là 2 cột tận cùng bên phải (ko có "thao tác" thì "status" luôn đứng cuối còn có thì "thao tác" đứng cuối)" | B2; CR-016 mục 2 |
| A3 | Còn chỗ thì không xuống dòng | > "table / list còn nhiều space thì đừng để lệch xuống dòng như ảnh tui gửi" | B3; CR-016 mục 3 |
| A4 | Nhiều cột thì cuộn ngang, khóa 2 cột đầu | > "update thêm 1 rule nhỏ là table / list mà quá nhiều cột thì allow scroll ngang qua lại để view thêm (lock 2 cột đầu để user vẫn track được tên khi scroll)" | B4; CR-016 mục 4 |
| A5 | Xong thì cho reviewer chạy ở session mới và chốt stamp | > "sau khi bro sửa done thì cứ cho reviewer ở fresh nested session start chạy và chốt stamp nhé"; > "ko chạy reviewer ở nested session hiện tại vì context window đã nhiều" | B5 |

## B. Quyết định

- **B1 (A1): cột "Bật" thành cột "Thao tác".** Mỗi dòng chỉ có một cột Thao tác, tiêu đề ghi chữ "Thao tác". Trong cột có công tắc Bật / Tắt (nếu bản ghi có) rồi nút ⋮. Có ở 8.1 (policy) và 8.4 (thông báo); các danh sách khác cột này chỉ có ⋮. Chữ trên chính công tắc vẫn là "Bật / tắt …" (chuẩn UI mục 11).
  - Không đổi: cột "Bật" trong lưới 10 mức rubric của form KPI. Đó là ô nhập Enable Rating của từng mức, không phải thao tác trên dòng.
- **B2 (A2): thứ tự cột.** Từ trái sang phải: `#` → cột tên → các cột dữ liệu → **Tạo** → **Cập nhật** → **Status** → **Thao tác**.
  - Không có cột Thao tác thì Status đứng cuối. Không có Status thì Thao tác đứng cuối.
  - Áp cho mọi bảng: danh sách 2.1, 2.2, 7.2, 8.1 - 8.4; bảng trong tab của trang chi tiết. Ví dụ tab Campus của template là Campus → Version nền → Status. History của chu kỳ là Ngày → Việc → Người làm → Ghi chú → Status.
- **B3 (A3): còn chỗ thì không xuống dòng.**
  - Giá trị ngắn luôn nằm trên một dòng: chip, tỉ lệ "30 : 70", ngày, mã, số đếm, status, Tạo / Cập nhật. Tiêu đề cột cũng vậy.
  - Cột rộng theo nội dung của nó. Cột tên lấy phần còn lại.
  - Chỉ chữ dài được xuống dòng: tên, "Khi nào gửi", Ghi chú. Tên tối đa 2 dòng rồi "…".
  - Ví dụ: ô campus của POL-2026 hiện "C01 C02 +2" trên một dòng; ô Self : L1 hiện "40 : 60" trên một dòng.
- **B4 (A4): nhiều cột thì cuộn ngang trong khung bảng.**
  - Chỉ khi các cột không vừa khung (màn hẹp, hoặc bảng nhiều cột như 7.2). Trang không cuộn ngang, chỉ khung bảng cuộn.
  - Khóa bên trái: `#` và cột tên. Bảng 2.1 và tab KRA & KPI có mã và tên ở 2 cột riêng, nên khóa nút mở, `#`, Mã KRA và Tên KRA, để tên vẫn đứng yên.
  - Cột Thao tác khóa bên phải, để nút ⋮ và công tắc bấm được mà không phải cuộn (giữ luật CR008_1 Q3).
  - Khi đang cuộn, mép cột khóa có đường kẻ mảnh để thấy phần bị che.
  - Bảng đã phải cuộn thì cột tên rộng tối thiểu 14rem, để tên dài vẫn gọn trong 2 dòng; bảng vừa khung thì cột tên tối thiểu 9rem như cũ.
  - Phần mở dưới một dòng (thẻ KPI dưới KRA ở 2.1) đứng yên trong khung, không cuộn theo bảng.
- **B5 (A5): reviewer và stamp.**
  - Reviewer chạy ở **một session mới** (Opus, không dùng lại session reviewer cũ vì context đã nhiều). Phạm vi: CR-015 và CR-016.
  - BA lead đồng ý stamp drift. Mình stamp sau khi reviewer báo và mình đã sửa các điểm Blocker / Major, từng ref một, lý do trích lời A5 (không dùng `--stamp-all`).

## C. Không đổi

- docx / xlsx: không đổi. Đây là cách hiện bảng, ghi ở chuẩn UI `docs/design/06_UI_Standard.md` mục 6 và 10.
- Gộp thông tin phụ dưới tên (năm của policy, campus của chu kỳ, số KRA · KPI của template, đơn vị của tài khoản; CR-015) giữ nguyên.

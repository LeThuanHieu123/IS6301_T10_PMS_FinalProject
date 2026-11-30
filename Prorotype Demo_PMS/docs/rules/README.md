# Luật làm việc BA lead đã chốt

Các file trong thư mục này là luật BA lead (Lê Thuận Hiếu) đã nói rõ trong quá trình build INC-1 tới INC-6, chép nguyên văn từ bộ nhớ làm việc của agent (tiếng Anh, có trích lời gốc tiếng Việt). Mỗi file có 3 phần: luật, **Why** (vì sao BA lead yêu cầu), **How to apply** (làm thế nào).

- "the user", "bro", "BA lead" = BA lead. "I", "me" = agent đang làm việc.
- Thứ bậc: `docs/decisions/` cao hơn các file ở đây; các file ở đây bổ sung cho `../../CLAUDE.md` và `../design/06_UI_Standard.md`, không thay chúng.
- Một số file nhắc tới `_build_scripts` hoặc ổ `D:\DevTools`: đó là máy của BA lead (xem README gốc, mục "Không có trong repo").
- Luật mới: BA lead chốt thì thêm file mới (cùng khuôn), ghi decision, và thêm một dòng vào bảng dưới.

## Giao diện (đọc cùng `06_UI_Standard.md`)
| File | Tóm tắt |
|---|---|
| [feedback-ui-list-drawer](feedback-ui-list-drawer.md) | Mọi màn hình một khuôn: danh sách + tab status, nút ⋮, badge, mọi form ở drawer bên phải, từ ngữ thao tác (CR-013) |
| [feedback-form-consistency](feedback-form-consistency.md) | Mọi field là input (mã tự sinh = ô khóa "Mã tự sinh sau khi lưu"); 1 lựa chọn = Select / Combobox, nhiều = MultiSelect; không native select |
| [feedback-table-columns](feedback-table-columns.md) | Cột cuối "Thao tác"; thứ tự … Tạo → Cập nhật → Status → Thao tác; không xuống dòng khi còn chỗ; cuộn ngang trong khung, khóa # + tên + Thao tác (CR-016) |
| [feedback-record-stamps-description](feedback-record-stamps-description.md) | Mọi bản ghi có người / thời gian tạo, cập nhật; Mô tả / Ghi chú rich text; nút ← ở trang chi tiết (CR-015) |
| [feedback-null-dash-and-change-colour](feedback-null-dash-and-change-colour.md) | Ô trống chỉ hiện "—"; màu nhấn chỉ lấy trong bảng màu (đổi = indigo) (CR-018) |
| [feedback-count-badges-critical-buttons](feedback-count-badges-critical-buttons.md) | Số đếm cạnh tab / tiêu đề luôn là badge; nút revoke / reject / withdraw màu destructive, nút chính màu Rose (CR-019) |
| [feedback-sample-ui-reference](feedback-sample-ui-reference.md) | UI mẫu là tham khảo, không chép mù; status và version ở 2 cột riêng |
| [feedback-rating-words-and-status](feedback-rating-words-and-status.md) | Luôn "đánh giá", không "chấm"; không chữ "MY" trong nhãn (Self Rated, Manager Rated, Mid-Year Completed); mỗi status đánh giá một màu; double-click dòng / thẻ mở chi tiết (decision 0027) |
| [feedback-spacious-layout](feedback-spacious-layout.md) | Drawer / thẻ / trang chi tiết thoáng: một dòng một nhóm thông tin, nhãn trên giá trị, mỗi khối một khung, khung KRA / KPI đóng mở, "Xem thêm" chỉ khi chữ bị cắt (CR-026) |
| [feedback-ui-verification](feedback-ui-verification.md) | Kiểm UI trên server đang chạy bằng công cụ đọc chữ, không chụp màn hình để soát |

## Nghiệp vụ và tài liệu
| File | Tóm tắt |
|---|---|
| [feedback-no-business-doc-change-for-ui](feedback-no-business-doc-change-for-ui.md) | Bật / tắt không phải rule mới; không sửa docx / xlsx khi BA lead chưa quyết; đối chiếu field bắt buộc với dữ liệu mẫu |
| [feedback-doc-style](feedback-doc-style.md) | Tài liệu nhóm: gạch đầu dòng, tiếng Việt dễ hiểu, Times New Roman; sơ đồ draw.io → PNG → docx; thuật ngữ cấu hình cấp trung ương / cấp đơn vị |
| [feedback-plain-explanations](feedback-plain-explanations.md) | Câu hỏi / phát hiện gửi BA lead: lời thường + ví dụ cụ thể, mã ID để cuối, không phương án dự phòng |

## Code và quy trình
| File | Tóm tắt |
|---|---|
| [feedback-prototype-code-rules](feedback-prototype-code-rules.md) | Mọi file prototype trong `Prorotype Demo_PMS`; pages / components / data; một file một việc; ≤ 300 dòng; dùng lại trước |
| [feedback-reviewer-agent](feedback-reviewer-agent.md) | Reviewer Opus ở phiên riêng mới tinh, phạm vi hẹp, 1 review + tối đa 1 recheck |
| [feedback-wait-before-next-inc](feedback-wait-before-next-inc.md) | Xong review / sửa thì báo và chờ BA lead cho phép; mỗi INC một phiên mới có brief đầy đủ |
| [feedback-subagent-token-budget](feedback-subagent-token-budget.md) | Hạn chế sub-agent song song: dùng lại kết quả có sẵn, tối đa 1 sub-agent có giới hạn |
| [feedback-close-servers](feedback-close-servers.md) | Chỉ bật server khi cần kiểm và tắt ngay; giữ Postgres 5432; demo bằng `Chạy Demo PMS.bat` |

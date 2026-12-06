# 0037 - Bản 28 / 29: bước Appraisal Policy đầu BPMN, thông báo cho yêu cầu sửa đổi của campus | 06/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 06/12/2026.

## A. Lời gốc (rút gọn)
- **A1:** "tui mới update cái bpmn tổng (thêm một bước đầu tiên ở corp hr là create and activate appraisal policy) -> nhờ bro update lại các diagram hiện tại nếu bị ảnh hưởng (cập nhật lại docx định hướng luôn nha)"; "sửa lại sp5 vì cái line vàng (các lượt comment, không giới hạn) đang bị đè lên boundary between 2 lanes".
- **A2:** mốc báo Corporate HR bắt đầu chuẩn hóa: "giữ đúng tài liệu".
- **A3:** thông báo cho Corporate HR khi Campus HR gửi đề xuất sửa template: "là common logic ... sửa docx / xlsx và mention trong diagram đi, prototype thì cho tui câu prompt đưa claude của a Hưng".

## B. Quyết định
- **B1 (bản 28):** BPMN tổng có task đầu tiên của Corporate HR "Create and Activate Appraisal Policy" (SP1). Hình BPMN tổng, SP1, SP5 vẽ lại; docx mục 4, phụ lục A (59 task); xlsx ghi SP1 cho Appraisal Policy. Không đổi business rule.
- **B2:** báo Corporate HR bắt đầu chuẩn hóa giữ như DR-26 / BR-32.7: một lần ngày 01/12, báo thêm khi L1 trễ Submit (tới hạn đánh giá tối đa 15/12).
- **B3 (bản 29, BR-41.7):** Campus HR gửi yêu cầu sửa đổi template thì hệ thống báo Corporate HR có campus đó trong campus phụ trách (không ai phụ trách thì mọi Corporate HR), thông báo "Có yêu cầu sửa đổi mới".
- **B4 (bản 29, BR-41.8):** Corporate HR từ chối yêu cầu thì hệ thống báo Campus HR của campus kèm lý do, thông báo "Yêu cầu bị từ chối".
- **B5:** danh mục thông báo 8.4 có 23 loại (DR-33). Prototype chưa có B3, B4: anh Hưng Tăng bổ sung (thêm 2 loại vào `services/notify/catalog.py`, gửi trong `services/campus` lúc gửi duyệt và lúc từ chối, test có marker BR-41.7 / BR-41.8).

## C. Chỗ Opus tự diễn giải (BA lead soát)
- **C1** B4: BA lead chỉ nêu thông báo khi gửi yêu cầu; Opus thêm thông báo khi từ chối vì prototype đang báo Campus HR khi duyệt, tự từ chối và bị rút nhưng không báo khi Corporate HR từ chối, cùng kiểu thiếu "common logic".

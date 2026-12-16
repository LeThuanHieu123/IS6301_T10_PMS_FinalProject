# 0027 - Góp ý INC-6: giao diện đánh giá Mid-Year, tab Tổng kết, comment kiểu mạng xã hội; cách làm Opus - Sonnet | 29/11/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 29/11/2026 sau khi xem demo INC-6 (kèm 10 ảnh UI mẫu, chỉ để tham khảo ý tưởng), và 4 câu trả lời cùng ngày. Việc cụ thể: `docs/change_requests/CR-025.md`.

## A. Lời gốc

- **A1 (cách làm):** "từ giờ tui muốn bro là careful & strict orchestrator, planner, guider, reviewer for Sonnet 5.5 (extra effort) -> tức Sonnet 5.5 (extra effort) sẽ là primary builder / coder / executioner / developer"; "những gì cần sáng tạo, đề xuất, cách handle các edge cases, exceptions thì tui sẽ muốn bro - Opus 5.5 (extra effort) sẽ đảm nhiệm sau đó consult & approve từ tui if required"; "sonnet 5.5 extra effort sẽ là nested session nhé (ko cần tạo mới nhiều nested session unless I request ...) và tui chỉ trao đổi, feedback & request if required ở main session với bro".
- **A2:** "về functional flow, BE & BR thì đã đáp ứng -> đúng ý tui"; "về UI/UX thì chưa được dù hiện tại đã khá tốt -> tui cần bro tham khảo sample UI tui gửi để cải thiện as well as bổ sung thêm một vài field data lun nè (nhớ là tham khảo thui nhé)".
- **A3:** "bổ sung behavior xem chi tiết ngoài chọn thao tác > xem chi tiết or click vào title thì double click vào một record vẫn đi vào chi tiết được --> update behavior này cho consistent across system luôn".
- **A4:** "về status: (1) bỏ chữ "MY" đi bro -> giữ là "Self Rated" / "Manager Rated" là okay gòi và (2) cần khác màu để dễ nhận biết nha bro (ở các sample UI tui gửi là dùng tick mark done cũng dễ hiểu nhưng hơi thiếu context nên tùy bro decide UI/UX nào clear & dễ manage hơn)".
- **A5:** "tên cột bỏ chữ "MY" also (để tự đánh giá or L1 đánh giá) là đủ hiểu rồi".
- **A6:** "thống nhất dùng từ "đánh giá" -> ko dùng từ "chấm" nữa để consistent across system lun".
- **A7:** "UI list cho đánh giá vẫn consistent theo library list like attached sample UI".
- **A8:** "UI for comment theo kiểu giống social media app như attached sample UI".
- **A9:** "UI đánh giá vẫn phải là (1) slide drawer, (2) thể hiện rõ được progress bar để tránh confused kèm (3) navigation back & forth avoid tắt drawer để nhấp vào item khác if required như sample UI (no need tag individual kpi vì system mình ko include group kpi)".
- **A10:** "both self & manager rating cần có một form điền ở tab khác ngoài rate theo từng assigned kpi from goal sheet và cái này cũng là nơi view final score also like attached sample UI (this is probably CR)".
- **A11:** "comment for each kpi or comment tổng có thể display theo 2 cách: (1) slide drawer or (2) open trực tiếp và resize các KPI record".
- **A12 (trả lời câu hỏi):**
  - Tab Tổng kết: chọn "Form + bảng mức".
  - Comment: "giống comment social media của facebook or instagram đấy bro - response 1 cấp và có thể thả reaction được mà".
  - Tài liệu: "Agent.md và contributing.md chỉ dành cho những thành viên trong nhóm vì họ ko phải BA lead. Mọi thay đổi từ tui apply trực tiếp theo những gì tui và bro đã và đang làm chỉ khác ở chỗ sonnet 5.5 là executioner now".
  - Reviewer: "Vẫn theo bộ luật gốc của tui và bro chứ luật agent và contributing ở repo chỉ dành cho các thành viên còn lại trong nhóm --> đừng confused giữa 2 bộ rules khác nhau nhé".

## B. Quyết định

- **B1 Cách làm (A1, A12):**
  - Opus 5.5 ở session chính: lên kế hoạch, quyết định các chỗ cần sáng tạo và các trường hợp biên, hỏi BA lead khi cần, viết brief và soát kết quả.
  - Sonnet 5.5 extra effort build trong một session con và dùng lại session đó cho các việc sau.
  - Reviewer gate là session Opus mới mỗi lượt; recheck về đúng session đó.
  - `AGENTS.md` và `CONTRIBUTING.md` của repo chỉ dành cho các thành viên khác. Session của BA lead giữ quy trình gốc:
    - không branch, không commit / push / PR khi BA lead chưa bảo;
    - mốc trước / sau bằng `scripts/snapshot.py`;
    - CR nghiệp vụ thì Claude sửa `_build_scripts` và build lại docx / xlsx sau khi BA lead chốt;
    - stamp drift chỉ khi BA lead cho.
- **B2 Status (A4):**
  - Chỉ đổi chữ hiển thị; Status_Catalog và dữ liệu giữ tên gốc:
    - MY Self-Rated → "Self Rated";
    - MY Manager-Rated → "Manager Rated";
    - MY Completed → "Mid-Year Completed". Không ghi "Completed" trơn vì sang Year-End dễ hiểu là xong cả năm.
  - Màu theo từng bước:
    - Assigned: xám;
    - Goal Submitted: xanh dương;
    - Self Rated: vàng hổ phách (chờ L1);
    - Manager Rated: tím;
    - Mid-Year Completed: xanh lá;
    - Exception: đỏ.
  - Màn đánh giá có thanh bước "Tự đánh giá → L1 đánh giá → Hoàn tất", bước xong có dấu tick và ngày.
  - Status Year-End (INC-7) theo cùng cách.
- **B3 Từ ngữ (A5, A6):**
  - Dùng "đánh giá" thay "chấm" ở giao diện, câu báo, thông báo, tài liệu prototype đang dùng, và docx / xlsx bản 22.
  - Bản ghi quá khứ giữ nguyên: decision, review, CR, CHANGELOG, các dòng cũ của PROGRESS.
  - Cột "Tự đánh giá MY" → "Tự đánh giá"; "L1 chấm MY" → "L1 đánh giá".
- **B4 Double-click (A3):** mọi danh sách và thẻ có chi tiết mở được bằng 3 cách: ⋮ → Xem chi tiết, bấm tiêu đề, double-click dòng / thẻ.
- **B5 Danh sách đánh giá (A7):**
  - Áp cho menu 6, chi tiết menu 5 và tab Mid-Year menu 3.
  - Bảng KRA (cùng `DataTable` có mở dòng như library list) mở ra bảng KPI.
  - Cột KPI: KPI, Target, Achievement (Emp.), Achievement (Manager), Tiến độ, Tự đánh giá, L1 đánh giá, Comment, Thao tác.
- **B6 Drawer đánh giá (A9):**
  - Trượt từ phải, có tab "Đánh giá" và "Comment".
  - Thanh progress to có số %.
  - *(Cập nhật 16/12/2026, CR-035: thay luật thanh không vượt đầy 100% bằng "Vạch 100% + đoạn vượt" tới 200% kèm nhãn "Vượt mục tiêu".)*
  - Chân drawer: Trước / Sau / "KPI 2/10" / Hủy / Lưu. Đang có thay đổi mà bấm Trước / Sau thì tự lưu nháp rồi mới chuyển.
  - Bỏ tag Individual KPI.
- **B7 Tab Tổng kết (A10, A12):**
  - Mỗi bên điền 5 ô chữ thường, không bắt buộc, mỗi ô 0 - 1.000 chữ:
    - Thành tích nổi bật;
    - Điểm mạnh;
    - Khó khăn gặp phải;
    - Cần cải thiện;
    - Kế hoạch nửa cuối năm.
  - Kèm file như KPI.
  - Ai thấy và khi nào khóa thì giống phần đánh giá KPI của bên đó.
  - Bảng "Kết quả Mid-Year": mỗi dòng một KRA, có trọng số và mức từng KPI của hai bên. Không có điểm vì Mid-Year không tính điểm (BR-33.2). Điểm tổng hiện ở tab này từ Year-End (INC-7).
- **B8 Comment (A8, A11, A12):**
  - Kiểu mạng xã hội: avatar chữ cái, tên, vai trò, giờ, bong bóng.
  - Trả lời 1 cấp: trả lời một câu trả lời thì câu mới vẫn nằm dưới comment gốc.
  - Thả cảm xúc, 5 loại: Thích, Yêu thích, Hoan hô, Wow, Buồn. Mỗi người 1 cảm xúc trên mỗi comment.
  - Cách hiện: chọn cách (1) drawer. Comment KPI ở tab Comment của drawer KPI. Comment chung và "Tất cả comment" ở drawer mở từ nút Comment đầu trang.
  - Luật chi tiết: CR-025 mục C.
- **B9 Tài liệu:**
  - CR-025 là CR nghiệp vụ: thêm tab Tổng kết, trả lời, cảm xúc. docx / xlsx lên bản 22 trước khi code.
  - Data_Dictionary bản 22 ghi luôn 3 mục INC-6 đang ở `physical_overrides.yaml`:
    - `feedback.phase` MY-SELF / MY-L1;
    - `goal_sheet.my_self_submitted_at`, `my_l1_submitted_at`.
  - `kpi_attachment.content` vẫn là chi tiết riêng của prototype.
- **B10 Không lấy từ ảnh mẫu:**
  - chỉ số hạnh phúc;
  - mục nhân viên đánh giá quản lý;
  - mục nhân tài (tiềm năng, rủi ro nghỉ việc, người kế nhiệm, người thay thế);
  - đề xuất thăng chức;
  - gắn tên người khác (@);
  - comment nội bộ;
  - Đã đọc / Chưa đọc.

## C. Chỗ Opus tự diễn giải (BA lead xem lại khi duyệt)
- **C1:** B3 đổi chữ "chấm" cả trong docx / xlsx bản 22. Lý do: A6 nói "across system", và bản 22 đằng nào cũng build lại.
- **C2:** 5 loại cảm xúc bỏ "Haha" và "Phẫn nộ" vì dễ thành chê bai trong đánh giá. Thả cảm xúc không gửi thông báo, để tránh nhiễu.
- **C3:** "Mid-Year Completed" giữ chữ Mid-Year (lý do ở B2).
- **C4:** Thanh bước có dấu tick theo ý A4 ("tick mark ... dễ hiểu"), kèm chữ và ngày để đủ ngữ cảnh.

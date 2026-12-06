# 0036 - Góp ý INC-8 lần 2: cảnh báo theo Final, cài đặt khóa theo chu kỳ đã publish, popup / drawer thống nhất, "nhân viên", logo | 06/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 06/12/2026 sau khi xem CR-033 trên bản deploy từ `main` (6a0f03c), kèm 7 ảnh (icon cảnh báo + chip "5" ở tab "Bảng chuẩn hóa"; khối "Danh mục mức chuẩn hóa"; ô "Số người tối thiểu của campus" trong drawer; cột "Dung sai"; bell curve sau khi áp mức cả campus; cột "Cờ"; khối "Xem trước (chưa lưu)" trong drawer áp mức). Lệnh: "có gì unclear or better suggestion thì consult tui ngay / nhớ update docx / xlsx đầy đủ để tránh miss BR nào vì nhóm tui dựa vào đó để gen báo cáo docx official và làm slide báo cáo đấy bro ==> done all thì push main luôn đi nhé / make no mistake". Việc code: `docs/change_requests/CR-034.md`; tài liệu: docx / xlsx bản 27 (`_build_scripts/patch_v27.py`).

## A. Lời gốc (rút gọn)
- **A1:** "tab "bảng chuẩn hóa" để mỗi warning icon có màu rõ như cái chip "5" … chứ ko cần phải hiện ra số lượng mức điểm bị lệch".
- **A2:** chu kỳ đã qua: "ko cần hiện warning và thanh warning trong tab bảng chuẩn hóa nữa vì nó publish gòi"; "cài đặt chuẩn hóa vẫn sửa được mà ko disable nút sửa đi? --> cái này là logical issue".
- **A3:** "title popup confirm … cần to hơn … phải có line ngăn cách title kèm close icon button … giống như phần title của side drawer … rà lại các popup khác".
- **A4:** "danh mục mức chuẩn hóa … khá rối, nhét 1 dòng và font thì ko đều … CTA / button view details … OR expand / collapse … tự bro decide".
- **A5:** "số người tối thiểu của campus trong drawer cài đặt chuẩn hóa đặt ở đầu và rộng hết khối".
- **A6:** "đừng dùng chữ "người" --> đây là HRMS … phải dùng "Nhân sự" or "Nhân viên" … rà lại across system".
- **A7:** ""Dung sai" là gì … logical issue về văn phong và grammar".
- **A8:** "line chart mất animation … tại sao bỏ vậy bro trong khi nó smooth và đẹp".
- **A9:** sau khi áp mức cả campus: "final post norm càng trùng - gần với ideal (standard) mới đúng chứ --> sau khi áp thì 2 line lại xa nhau"; "warning lệch vẫn còn là sao vậy bro?".
- **A10:** "cột "cờ" … nên đổi tên thành "Thiếu Self Rating" còn giá trị thì "Có" / "Không"".
- **A11:** drawer áp mức cho campus: "cải thiện cái ui/ux xem trước … bỏ "chưa lưu""; "nút action "hủy" & "áp mức" thì vẫn phải fixed ở dưới drawer … rà lại các drawer khác".
- **A12:** logo PMS: 2 file ảnh (một bản đã tách nền, một bản nền đen) trong thư mục prototype, "cân nhắc sử dụng 1 trong 2 cái nào cho đẹp".

## B. Quyết định
- **B1 Cảnh báo lệch tính trên Final (Post Norm) (A9, BR-27.1 làm rõ):** thẻ mức, icon tab, thanh lệch và khối xem trước so **Final (Post Norm)** với Ideal (Standard). Chưa áp mức thì Final = Actual nên cảnh báo như cũ; áp mức xong cảnh báo đổi theo kết quả thật sẽ công bố. Góc thẻ "Lệch" = Final − Standard. Dashboard INC-9 (BR-27.2) giữ cách tính riêng của nó.
  - Trả lời A9 (đúng luật, không phải lỗi): một mức cho cả campus nhân **mọi** nhân viên với cùng một %, nên cả đường dời sang trái / phải mà không đổi dáng. Vd C01: 9 nhân viên đang ở 2B (47,4%); áp mức campus thì cả 9 cùng xuống 3A (47,4%), trong khi Ideal 3A chỉ 23% (4 nhân viên). Mức campus đưa **điểm trung bình** của campus về gần điểm trung bình chuẩn (5,50); muốn đường Final sát dáng Ideal thì Corporate HR chỉnh mức riêng cho từng nhân viên (BR-23.2). Cảnh báo chỉ để tham chiếu, không chặn publish (BR-27.1).
- **B2 Icon tab (A1):** icon cảnh báo đặt trong chip nền hổ phách nhạt, cùng màu và cỡ chip số, không ghi số. Nhãn đọc màn hình "Có mức lệch guideline".
- **B3 Chu kỳ đã publish (A2):** tab Bảng chuẩn hóa không có icon, không có thanh lệch, thẻ mức không tô cảnh báo (vẫn ghi số "Lệch").
- **B4 Cài đặt theo chu kỳ (A2, luật mới BR-27.3):** khi publish, hệ thống lưu lại cài đặt chuẩn hóa đang dùng cho campus đó (guideline từng mức, mức lệch cho phép, số nhân viên tối thiểu). Chu kỳ đã publish luôn hiện theo bản lưu này (bell curve, thẻ mức, tab Cài đặt) và tab Cài đặt của chu kỳ đó chỉ xem: nút "Sửa" mờ, gợi ý "Chu kỳ đã publish: cài đặt chỉ xem (bản lưu lúc publish dd/mm/yyyy)". Sửa cài đặt chỉ ảnh hưởng các campus chưa publish. Lý do: không có bản lưu thì sửa cài đặt hôm nay sẽ làm đổi bell curve của năm đã công bố.
- **B5 Popup (A3):** mọi popup (hộp xác nhận, popup chọn KPI, xem rubric, đổi trạng thái, xóa, publish…) cùng khuôn với đầu drawer: tiêu đề cỡ lớn đậm, nút X đóng ở góc, đường kẻ ngăn dưới tiêu đề; nút ở dưới cùng ngăn bằng đường kẻ. Sửa ở component chung, không vá từng chỗ.
- **B6 Danh mục mức chuẩn hóa (A4):** giữ (là các mức Corporate HR được chọn khi áp mức) nhưng thu gọn: khung đóng / mở, mặc định đóng, tiêu đề "Danh mục mức chuẩn hóa · 7 mức (cố định)"; mở ra là bảng 3 cột Mã · Tên mức · Điều chỉnh (−15% … +15%), cùng một font.
- **B7 Drawer cài đặt (A5):** "Số nhân viên tối thiểu của campus" đứng đầu drawer, ô rộng hết khối.
- **B8 Văn phong "nhân viên" (A6):** mọi chữ "người" chỉ nhân viên trên giao diện (đếm số, "người chưa áp mức", "người vào sau", "người trong campus"…) đổi thành "nhân viên"; chữ chỉ người dùng hệ thống theo vai thì gọi đúng vai hoặc "tài khoản". Tài liệu bản 27: các luật sửa trong lượt này dùng "nhân viên".
- **B9 "Dung sai" → "Mức lệch cho phép" (A7):** cột và nhãn "Mức lệch cho phép", giá trị "± 5%", dưới bảng một câu ví dụ "Vd 3A chuẩn 23% ± 5%: từ 18% đến 28% là đạt". Tài liệu đổi theo (BR-27.1, Data_Dictionary).
- **B10 Animation bell curve (A8):** bật lại hiệu ứng vẽ đường mượt; tắt khi máy đặt giảm chuyển động (prefers-reduced-motion).
- **B11 Cột "Cờ" (A10):** đổi thành cột "Thiếu Self Rating" giá trị "Có" / "Không". Cờ "Mới vào chuẩn hóa" bỏ khỏi cột này, gộp vào cột mức áp: "Chưa áp mức · vào sau khi áp mức campus".
- **B12 Xem trước trong drawer áp mức (A11):** tiêu đề "Xem trước", bỏ "(chưa lưu)"; dòng tóm tắt to "16 / 19 nhân viên đổi rating" và "Mức lệch guideline: 5 → 3"; các mức lệch thành bảng nhỏ Mức · Ideal (Standard) · Final (Post Norm) · Lệch (số nhân viên nguyên + %), mức hết lệch ghi "đạt".
- **B13 Nút drawer cố định đáy (A11):** mọi drawer có nút (Hủy / Lưu / Áp mức…) để hàng nút dính ở đáy drawer, nội dung cuộn phía trên, như drawer đánh giá KPI. Sửa ở component chung.
- **B14 Logo (A12):** dùng bản tách nền làm mặt nạ tô màu chính của hệ thống (đổi theo theme, nét sắc ở mọi cỡ) ở đầu thanh menu và trang đăng nhập; bản nền đen cắt vuông bo góc làm favicon. Ảnh gốc chuyển vào thư mục tài sản của frontend.
- **B15 Tài liệu bản 27:** docx / xlsx cập nhật: BR-27.1 (Final, mức lệch cho phép, nhân viên), BR-27.3 mới, publish qua hộp xác nhận áp No Change 0% có lý do (CR-033, DR-25 / BR-44.4), tên đường / thẻ bell curve (Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm)), menu 4 có 3 tab (Bảng chuẩn hóa · Cài đặt chuẩn hóa · Lịch sử chuẩn hóa), Data_Dictionary (mức lệch cho phép, bản lưu cài đặt). Spec sửa tay, stamp đúng ref đã đổi.
- **B16 Cách làm:** code ở phiên sửa Opus (clear trước khi giao); tài liệu ở session chính; xong check_all INC-8 rồi push `main`.

## C. Chỗ Opus tự diễn giải (BA lead soát khi xem demo)
- **C1** B1: đổi cơ sở cảnh báo từ Actual sang Final là làm rõ BR-27.1 (luật chỉ nói "tỷ lệ người ở một mức"), vì cảnh báo để Corporate HR biết kết quả sắp công bố còn lệch chỗ nào.
- **C2** B4: bản lưu cài đặt gắn với chu kỳ của từng campus; dữ liệu mẫu các chu kỳ đã công bố (2025) có bản lưu bằng cài đặt mặc định.
- **C3** B6: chọn khung đóng / mở thay cho nút "Xem chi tiết", vì cả tab Cài đặt là trang xem; đóng / mở giữ trang gọn mà không thêm bước bấm mở popup.

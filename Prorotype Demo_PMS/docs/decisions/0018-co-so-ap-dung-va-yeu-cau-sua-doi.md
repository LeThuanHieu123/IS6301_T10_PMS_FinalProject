# 0018 - Cơ sở áp dụng của template; tab Yêu cầu sửa đổi; Withdrawn chỉ là status của yêu cầu | 23/11/2026 | Đã chốt

Bối cảnh: BA lead review INC-4 (menu 2.2 phía Campus HR) ngày 23/11/2026 và đổi cách tổ chức yêu cầu duyệt. Mình đối chiếu với docx / xlsx bản 16 / 16.1, gửi 5 chỗ xung đột X1 - X5; BA lead trả lời cùng ngày.

## A. Lời gốc của BA lead (23/11/2026)

| # | Chủ đề | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Cơ sở áp dụng | > "designation based template tui nghĩ nên thêm attribute (cột) là "Cơ sở áp dụng" / "Applicable Campus"; trên system / prototype thì campus hr của campus nào thì sẽ chỉ thấy templates của campus đó -> phải update bổ sung trong các file docx định hướng và xlsx sample master data" | B1 |
| A2 | Ô trống | > "UI của list / table khi thể null thì chỉ cần "—" như bro đang dùng hiện tại là được gòi chứ ko cần phải có description cue (e.g: "Chưa gắn") -> make it consistent across system lun nhé" | B6 |
| A3 | Tab yêu cầu | > "tab "chờ duyệt" đổi tên thành -> "Yêu cầu sửa đổi"" · "tab "Yêu cầu sửa đổi" hiển thị bằng nested list / table với nested items là các request từ said template (sẽ có 2 header accordingly để ko bị rối)" · "số lượng hiển thị trên tab chờ duyệt sẽ là số lượng template đang waiting approval (not số lượng request) và UI also use tag / badge" | B3, B5 |
| A4 | Xem yêu cầu | > "corp hr vẫn có thể view toàn bộ thông tin của template có highlight những phần cần duyệt thay đổi chứ ko phải view riêng mà ko thể view phần còn lại -> UI sample như image attached" | B4 |
| A5 | Withdrawn | > ""Withdrawn" là status riêng của request -> request chỉ có chung 2 statuses với template (approved / rejected); template đang waiting approval thì khi withdrawn all its existing requests thì trả template về status trước đó" · "template bị revoke thì its request cũng mang status là withdrawn (lý do auto filled)" | B2 |
| A6 | History | > "corp hr sau khi duyệt thì vẫn chỉ thấy template gốc đã tạo (vẫn có thể view được local / campus version khi view approved request ở tab "Yêu cầu sửa đổi") -> corp hr chỉ view audit log from their own change" · Campus HR: "sau khi được approved thì thấy được local version đã được approved of their own campus" · "campus hr view audit log from their own local / campus change (corp hr view cái này qua request)" | B5 |
| A7 | Trả lời X1 - X5 | > "X1: okay chốt đề xuất của bro except ý #3" · "giải thích thêm cho tui về ý đề xuất #3" · "cái trùng chức danh và cùng campus vẫn allow nhưng có alert ở bước sau khi template đã được apply bởi campus hr khi lúc này 1 employee - 1 designation có nhiều template assign cho họ thì campus hr sẽ thấy alert và select 1 template cho goal sheet (trong phần employee goal setting nằm ở INC-5)" · "chốt X2" · "chốt X3 theo bro đề xuất except ý #4 -> ko cần thêm rule mới thắt chặt đến vậy đâu" · "chốt X4" · "chốt X5" | B1 - B5 |
| A8 | Màu phần đổi | > "phần đổi bro ko thể để khung cam được vì màu đó ko có trong bộ màu hiện tại -> cái này nếu được thì chỉ sử dụng trong bộ màu hiện tại thui nhé -> ko thì tìm màu nào phù hợp hơn (nhớ check lại các installed skills liên quan UI/UX)" | B4 |
| A10 | Ý #3 của X1 | > "chốt luôn đề xuất ý #3 -> làm lun đi bro" | B1.3 |
| A9 | Q1 của G4.4 | > "mấy mismatch lặt vặt như Q1 tự sửa được theo đề xuất thì sửa gòi notify ngắn gọn là được" | B7 |

## B. Quyết định

### B1. Cơ sở áp dụng (X1, A1, A7) - đổi docx / xlsx
1. Template bản gốc có thêm field **Cơ sở áp dụng** (chọn nhiều campus). Draft để trống được; Publish thì phải có ít nhất một campus. Corporate HR sửa khi Draft hoặc Revoked. (Chức danh áp dụng không bắt buộc khi Publish, giữ như cũ.)
2. Publish (lần đầu hoặc lại): chỉ các campus trong Cơ sở áp dụng nhận status New. Campus HR chỉ thấy template áp cho campus mình (và không thấy Draft, DR-04). Corporate HR thấy mọi template.
3. **Chốt sau khi giải thích lại (A7, A10):** bỏ một campus khỏi Cơ sở áp dụng của template Revoked thì lần publish sau campus đó không nhận New, không thấy template ở tab Template; yêu cầu cũ và bản campus cũ giữ làm lịch sử (yêu cầu vẫn xem ở tab Yêu cầu sửa đổi); goal sheet đã giao giữ nguyên (Campus HR giao lại ở menu 3, INC-5); thêm campus trở lại thì lần publish sau campus đó nhận New, bản đang dùng cũ giữ hiệu lực tới khi campus xử lý (BR-40.3).
4. Trùng template = **cùng chức danh và cùng campus** ở hai template Published. Publish không chặn; ở menu 3 (INC-5) nhân viên khớp hơn một template vào danh sách ngoại lệ, Campus HR thấy cảnh báo và chọn một template cho goal sheet (BR-14.1 giữ nguyên, chỉ đổi nghĩa "khớp").
   - Ví dụ: TPL-TCH áp C01 - C04 và một template giáo viên khác chỉ áp C05: không trùng. Hai template cùng DES-TCH cùng áp C05: giáo viên C05 vào danh sách ngoại lệ.
5. Dữ liệu mẫu: 8 template Published áp cho cả 5 campus (C01 - C05; không đổi số liệu, goal sheet, test nào); TPL-DRAFT áp C01, C03 (để thấy chọn nhiều campus).

### B2. Withdrawn chỉ là status của yêu cầu (X2, A5) - đổi docx / xlsx
1. Template ở campus: **New, Applied, Waiting Approval, Approved, Rejected, Revoked** (bỏ Withdrawn).
2. Yêu cầu: **Waiting Approval, Approved, Rejected, Withdrawn**. Ba status đầu trùng tên với status của template ở campus (lời gốc ghi "2" là thiếu Waiting Approval: yêu cầu đang chờ thì template ở campus cũng Waiting Approval).
3. Campus HR Withdraw: yêu cầu thành Withdrawn; template ở campus về status ngay trước khi gửi (như BR-41.3).
4. Corporate HR revoke: **mọi campus thành Revoked**, kể cả campus đang chờ; yêu cầu đang chờ thành Withdrawn, lý do tự điền "Corporate HR đã revoke template", báo Campus HR.
   - Ví dụ TS-24.1: revoke TPL-TCH ngày 25/04/2026 lúc C03 chờ REQ-005: C01 - C05 đều Revoked; REQ-005 Withdrawn.
5. Publish lại: mọi campus áp dụng về New (không còn "kể cả Withdrawn").

### B3. Một yêu cầu chờ tại một thời điểm (X3, A3, A7) - giữ rule
- Tính riêng cho **từng template ở từng campus** (như hiện tại: đang Waiting Approval thì không gửi thêm). Campus khác vẫn gửi được cho cùng template. Không thêm rule chặn cả template (A7: "ko cần thêm rule mới thắt chặt đến vậy").
  - Ví dụ: C03 đang chờ REQ-005 của TPL-TCH thì C03 không gửi thêm; C01 vẫn gửi được yêu cầu cho TPL-TCH.

### B4. Xem một yêu cầu = xem cả template, phần đổi được tô (A4, A8) - giao diện
- Trang yêu cầu hiện cả template theo tab như trang template (Thông tin, KRA & KPI, Rubric); tab có phần đổi gắn chấm "Có thay đổi"; phần đổi đặt trong khung, New ở trên, Old ở dưới (Old đóng mở được); phần không đổi hiện bình thường. Đầu trang: ←, tên, status, mã yêu cầu + ngày gửi, nút Từ chối / Duyệt (Corporate HR) hoặc Rút yêu cầu (Campus HR; nút ghi "Withdraw" như docx 5.2 C).
- Màu khung: **indigo #3730A3** (màu thứ ba của bộ màu, đang dùng cho chart / stat card). Không dùng rose (màu nút và mục đang chọn), emerald (chỉ để nhận diện, không làm status), amber (status Waiting Approval). Soát theo skill design-system ngày 23/11/2026.

### B5. Tab Yêu cầu sửa đổi và History (X3, X4, X5, A3, A6) - đổi docx / xlsx
1. Danh sách 2.2 có 2 tab cho **cả Corporate HR và Campus HR**: Template và **Yêu cầu sửa đổi** (thay tên "Chờ duyệt").
2. Tab Yêu cầu sửa đổi là danh sách lồng: dòng cha là template (header riêng), dòng con là các yêu cầu của template đó (header riêng), mọi status. Corporate HR thấy yêu cầu của mọi campus; Campus HR thấy yêu cầu của campus mình.
3. Số trên tab là badge = **số template đang có ít nhất một yêu cầu Waiting Approval** (TPL-TCH có 2 campus cùng chờ vẫn tính 1).
4. Tab History của template:
   - Corporate HR: chỉ thay đổi của bản gốc (tạo, sửa, publish, revoke, version). Không còn yêu cầu ở đây.
   - Campus HR: các lần bản đang dùng của campus mình đổi (Apply, theo version mới, được duyệt REQ-…, bị từ chối / tự rút không đổi bản đang dùng nên không có dòng), kèm dòng "nhận version vN".
   - Yêu cầu chỉ xem ở tab Yêu cầu sửa đổi; mở yêu cầu đã duyệt thì Corporate HR thấy bản campus lúc đó.
5. Corporate HR xem template: vẫn chỉ thấy bản gốc (tab Campus giữ, chỉ status từng campus). Campus HR xem template: thấy bản đang dùng của campus mình (đã là rule: BR-10.1, BR-40.2).

### B6. Ô trống hiện "—" (A2) - giao diện
- Mọi bảng và mọi ô giá trị ở trang chi tiết: không có dữ liệu thì hiện "—", không ghi chữ gợi ý ("Chưa gắn", "Chưa có mô tả", "Chưa có role", "Chưa publish", "Chưa Apply"…). Trang trống (EmptyState) giữ câu hướng dẫn.

### B7. Q1 của G4.4 (A9) - đổi xlsx / docx
- Theo đề xuất reviewer: dữ liệu mẫu theo DR-44 (mã yêu cầu tăng theo ngày gửi): **REQ-004 = C05 (TPL-NAS, gửi 20/03, tự rút), REQ-005 = C03 (TPL-TCH, gửi 20/04)**. Sửa Local_Config_CR, câu ví dụ ở Business_Rules, TS-24.1, docx 5.2 và bảng thực thể. Đi chung lần build tài liệu của B1, B2, B5.

## C. Không đổi
- BR-14.1 (ngoại lệ trùng template, Campus HR giao lại) - chỉ đổi nghĩa "khớp" (B1.4). BR-39 (cửa sổ điều chỉnh, ngày khóa tự từ chối). BR-40 (bản campus, Theo / Giữ).

# 0034 - Khung các bước đủ bước, dòng khóa vào thanh hạn, kết quả Year-End đọc theo thứ tự tính | 06/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 06/12/2026 khi xem INC-7 sau CR-030 (bản web 25, dữ liệu S-YE2026L1, chu kỳ 2025 đã công bố), kèm 2 ảnh: thẻ "Kết quả cuối cùng" (3A, công bố 12/12/2025, điểm tự đánh giá tổng 6.4200, điểm L1 tổng 6.3600, mức chuẩn hóa đã áp −5%, điểm sau chuẩn hóa 6.0534) và tab Tổng kết Year-End phía L1 (bảng "Kết quả Year-End" theo KRA → thẻ "Final rating 3A" → bảng "Điểm Year-End trước chuẩn hóa" → 3 thẻ 6.4200 / 6.3600 / 6.3720). Đề xuất của Opus gửi cùng ngày; BA lead duyệt: "okay, plan và suggestion good đấy". Việc cụ thể: `docs/change_requests/CR-031.md`. Số 0034 / CR-031 chưa ai dùng (đã soát `main`, `inc-9/dashboard`).

## A. Lời gốc
- **A1 (lỗi #1 Opus báo: GS-2025-022 đã Published mà vẫn ghi "chờ chuẩn hóa và công bố"):** "progress bar có thể resolve #1 mà --> tại sao có progress bar mà ko hiển thị đầy đủ các steps mà phải tách cái dòng "Đã đánh giá Year-End (tự đánh giá và L1) · chờ chuẩn hóa và công bố" ra riêng --> rất vô nghĩa".
- **A2 (lỗi #2: final rating hiện hai lần):** "cái thanh "kết quả cuối cùng" như attached image để tránh lặp thì có cách nào thiết kế một button / CTA view details trong cái khung "final rating" gòi mới hiển thị ra ở dưới luôn được ko? ... cái này chỉ là lấy dữ liệu normalization từ INC-8 nên tui nghĩ ko liên quan đến issue này lắm đâu bro".
- **A3 (lỗi #3: Mid-Year đã đóng mà bước "Hoàn tất" vẫn "Đang chờ"):** "tương tự với solution từ point #1 để cho consistent".
- **A4 (góp ý INC-7 #1):** "tui suggest cho mấy dòng cue tương tự như này "Mid-Year đã đóng ngày 31/07/2026 · Comment đã khóa từ 01/10/2026" vào trong thanh nhắc hạn luôn nhỉ -> chứ để ở ngoài lạc quẻ quá bro".
- **A5 (góp ý INC-7 #2, tab Tổng kết Year-End phía L1):** "final rating lại sắp xếp trước điểm year-end trước chuẩn hóa??? ... chỗ này tự sắp xếp & update UI làm sao cho logic, intuitive, ko bị confused, đẹp".
- **A6 (duyệt):** "okay, plan và suggestion good đấy"; "triển đi nha bro"; "make no mistake".
- **A7 (cách làm):** phiên sửa code là phiên Opus extra effort MỚI thuộc session chính hiện tại, clear context trước mỗi lần giao việc; không chạy skill frontend-design / design-critique / accessibility-review vì gần hết token (Opus đề xuất bỏ, BA lead hỏi về chi phí); "chỉ dựng lại bản web khi tui request".

## B. Quyết định
- **B0 Mỗi loại thông tin một chỗ:** thanh hạn = mốc ngày và cái gì đã khóa; khung các bước = goal sheet đang ở bước nào (gồm cờ thiếu / chưa hoàn tất); tab Tổng kết = điểm và kết quả, đọc theo thứ tự tính. Không còn dải chữ riêng dưới khung các bước, không còn chip cờ riêng.
- **B1 Khung các bước Year-End có 4 bước (A1):** Tự đánh giá → L1 đánh giá → Chuẩn hóa → Công bố.
  - Đã Published: cả 4 bước xong; bước Công bố ghi "Đã công bố 12/12/2025" và link "Xem kết quả" mở tab Tổng kết (không ghi mức, tránh lặp).
  - Chờ chuẩn hóa (Pre-Normalized, Normalized): bước Chuẩn hóa "Đang chờ" với dòng "Campus HR / Corporate HR đang chuẩn hóa".
  - Quá hạn tự đánh giá (YE Self-Missing hoặc cờ self_missing): bước 1 là trạng thái "thiếu" (dấu "!"), ghi "Quá hạn <ngày> · tính 5B mọi KPI". Chip "Thiếu self-rating" bỏ.
  - L1 quá hạn tối đa (YE Manager-Missing): bước 2 "Thiếu L1 rating"; bước 3, 4 mờ, ghi "Không vào chuẩn hóa". Chip "Thiếu L1 rating" bỏ.
  - Dòng trạng thái Year-End kiểu "Đã đánh giá Year-End … chờ chuẩn hóa và công bố", "Đã Submit tự đánh giá Year-End · L1 đánh giá trước …", "Quá hạn đánh giá tối đa …", "Hết hạn tự đánh giá … tính 5B" không hiện riêng nữa: khung các bước nói thay.
- **B2 Khung các bước Mid-Year (A3):** bước "Hoàn tất" xong khi Mid-Year đã qua ngày đóng (hoặc goal sheet đã sang Year-End), ghi "Đã đóng 31/07/2026"; bước chưa Submit lúc đóng vẫn là "Chưa Submit". Cờ "Mid-Year chưa hoàn tất" (BR-43) chuyển vào dòng của bước "Hoàn tất" ("Đã đóng 31/07/2026 · chưa hoàn tất", chữ đỏ có biểu tượng cảnh báo), bỏ chip riêng.
- **B3 Dòng khóa vào thanh hạn (A4):** thanh hạn ghi các mốc hạn trước, rồi các dòng "đã khóa", mỗi dòng một biểu tượng ổ khóa. Vd tab Mid-Year 2026 ngày 05/11/2026: "Tự đánh giá: trước 20/06/2026 (hạn để nhắc)" / "L1 đánh giá: trước 15/07/2026 (hạn để nhắc)" / "Submit được tới hết 31/07/2026" / "🔒 Mid-Year đã đóng ngày 31/07/2026: đánh giá đã khóa" / "🔒 Comment đã khóa từ 01/10/2026 (mở Year-End): chỉ xem". Các dòng chưa mở / đã đóng khác ("Mid-Year mở từ …", "Tự đánh giá Year-End đã đóng ngày …") cũng vào thanh. Dòng cần người xem làm việc ("Nộp mục tiêu ở menu 3 trước …", goal sheet Exception) vào thanh và thanh đổi màu hổ phách (cảnh báo).
- **B4 Tab Tổng kết Year-End đọc theo thứ tự tính (A2, A5):** một khối "Kết quả Year-End":
  1. Bảng theo KRA (gộp bảng mức và bảng điểm làm một): mỗi ô điểm kèm chip mức; vd Values & Behaviour 10% · Tự đánh giá 4.6000 3B · L1 4.0000 4A · Điểm KRA 4.1200 4A.
  2. Ba thẻ điểm tổng nối bằng mũi tên: Tự đánh giá 6.4200 3A → L1 6.3600 3A → Trước chuẩn hóa (20 : 80) 6.3720 3A; dòng "Điểm tổng cộng từ số lẻ …" ngay dưới.
  3. Thẻ Final rating to đứng cuối (3A "Đạt kỳ vọng", công bố 12/12/2025) có nút "Xem chi tiết chuẩn hóa"; bấm thì mở ngay dưới: mức áp (vd pool −5%) và phép tính 6.3720 × (1 − 5%) = 6.0534 → 3A. Thẻ "Kết quả cuối cùng" ở đầu khối bỏ.
  - Ai thấy gì giữ đúng như hiện nay (không đổi luật): trước publish L1 / HR thấy 1 - 2, thẻ Final rating ở trạng thái chờ (khung nét đứt "Có sau khi chuẩn hóa và công bố"); nhân viên không bao giờ thấy điểm KRA, điểm trước chuẩn hóa, %, nút chi tiết chuẩn hóa (PM-35, BR-36.5, BR-36.8, Q-04), chỉ thấy câu "Đã điều chỉnh khi chuẩn hóa" khi có; goal sheet thiếu L1 rating: thẻ màu cảnh báo "Chưa có kết quả: thiếu L1 rating" (BR-44.6).
  - Mid-Year giữ khuôn bảng KRA → thẻ mức tổng ở cuối (CR-029); hai pha cùng một khuôn.
- **B5 Bỏ C2, C3 của decision 0033:** C2 (dòng thông báo khác đứng dưới thanh hạn) thay bằng B1 - B3; C3 (thẻ "Mức tổng Year-End (chưa chuẩn hóa)") thay bằng B4 (mức trước chuẩn hóa chỉ ở thẻ điểm thứ 3). C1 (chu kỳ cũ chỉ ghi ngày, tỷ lệ theo policy của chu kỳ) giữ.
- **B6 Không đổi docx / xlsx / spec, không stamp:** chỉ sắp xếp giao diện, không thêm luật nghiệp vụ. Logic bước / dòng thanh hạn ở backend (luật dự án: frontend chỉ hiển thị).
- **B7 Cách làm (A7):** phiên sửa Opus mới thuộc session chính; không chạy 3 skill thiết kế, tự kiểm theo checklist `06_UI_Standard.md` mục 10; không dựng lại bản web khi BA lead chưa yêu cầu.

## C. Chỗ Opus tự diễn giải (BA lead soát lại khi xem demo)
- **C1 Tên bước:** "Chuẩn hóa" và "Công bố" (không "Normalization" / "Publish") cho cùng giọng với "Tự đánh giá", "L1 đánh giá".
- **C2 Tiêu đề thanh hạn giữ như cũ** ("Hạn đánh giá Mid-Year", "Hạn tự đánh giá Year-End", "Hạn đánh giá Year-End") và nút "Xem hạn …", vì dòng khóa cũng là mốc ngày.
- **C3 Nhân viên sau publish:** bảng theo KRA chỉ có mức (không điểm), thẻ điểm tổng chỉ có tự đánh giá tổng và L1 tổng như thẻ "Kết quả cuối cùng" cũ đã cho nhân viên thấy, không có thẻ "Trước chuẩn hóa".
- **C4 Cờ "Mid-Year chưa hoàn tất" chỉ ở tab Mid-Year** (trong bước "Hoàn tất"); tab Year-End không hiện cờ này nữa vì cờ không ảnh hưởng Year-End (BR-43). Danh sách ở menu 3 / 5 vẫn lọc theo cờ như cũ.
- **C5 Chi tiết chuẩn hóa:** ngoài mức áp và phép tính, nếu người này được chỉnh mức riêng ở menu 4 thì thêm dòng mức của pool, mức chỉnh riêng và lý do (chỉ L1 / HR thấy, như %).

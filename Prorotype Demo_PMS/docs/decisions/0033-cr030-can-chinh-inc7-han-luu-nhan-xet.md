# 0033 - Căn chỉnh INC-7 theo INC-6, thanh hạn, nút Lưu, "nhận xét tổng kết" | 05/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 05/12/2026, sau khi merge PR #3 (main `9014833`, tag `after-merge-PR3`), kèm 2 ảnh: drawer L1 đánh giá Year-End (KPI 7 / 8, Achievement (Manager) 4, Mức 3A = Mức gợi ý, nút "Lưu" bị mờ) và thẻ "Tổng kết đã điền 5 / 5 ô". Việc cụ thể: `docs/change_requests/CR-030.md`. Số 0033 / CR-030 chưa ai dùng (đã soát `main`, `inc-9/dashboard`).

## A. Lời gốc
- **A0:** "okay ngoài 3 cái chưa làm thì tui feedback thêm" (3 việc còn lại sau merge: khối mức tổng ở Year-End, nút Comment / Submit của Year-End lên dòng tiêu đề, hàng KPI / Tổng kết của Year-End dùng tab như Mid-Year).
- **A1:** "làm consistent cái thanh nhắc hạn và nút nhắc hạn (cạnh nav tab mid-year - year-end) luôn nha bro --> làm consistent across system cho cả sample past data và mid-year view khi đang rate year-end luôn".
- **A2:** "thanh nhắc hạn thì để dòng này "Tỷ lệ tính điểm Year-End: Tự đánh giá 30% · L1 70% (Appraisal Policy của chu kỳ)" vào cũng được luôn nha bro và làm ơn đừng nhét 1 dòng mà cứ tách dòng ra cho mỗi ý để dễ nhìn bro".
- **A3:** "cái nút "lưu" luôn phải enabled chứ bro; đối với case tui gặp phải như attached image: khi achievement & mức gợi ý đều khớp nhưng nút "Lưu" disabled và click nút "Sau" thì không lưu lại gì - ko tính là đã rate said KPI, mà tui cần nhập gì đó optional hoặc chọn mức khác gòi back lại mức gợi ý mới enabled được cái nút "lưu" và click "sau" mới lưu và tính là đã rate ==> vô lý vãi luôn bro ==> unclear thì consult lại tui ngay vì tui phát hiện phần này ở year end rating còn mid year ko biết có bị the same ko".
- **A4:** "card tổng kết đã điền ... đừng kêu nó là ô mà kêu là "nhận xét" nhé bro: "Tổng kết đã điền" -> "Nhận xét tổng kết"; "5 / 5 ô" -> "5 / 5 nhận xét"; "Đã điền đủ Tổng kết" -> "Đã điền đủ Nhận xét tổng kết"; implement cái này tương tự ở INC-6 luôn cho consistent across system nhé".
- **A5:** "xong những phần đó trước đi gòi tui review kỹ qua INC-8 (Normalization) để feedback sửa tiếp only when INC-7 đã ổn & match my expectation"; "make no mistake".

## B. Quyết định
- **B0 Ba việc còn lại sau merge + BR-47.5:**
  - Year-End dùng `LevelResultTable` + `LevelResultCard` theo decision 0032 B3, C6.
  - Comment / Submit / "Trao đổi với HR" của Year-End lên dòng tiêu đề trang (`HeaderSlots`) như Mid-Year.
  - Hàng KPI / Tổng kết của Year-End dùng `StatusTabs`.
  - Submit Year-End bắt đủ 5 nhận xét tổng kết (BR-47.5, decision 0031 E4).
- **B1 Thanh hạn và nút xem hạn giống nhau ở mọi nơi (A1):**
  - Một thanh hạn (`NoticeBanner`, đóng / mở lại được) đứng trên cùng tab đang xem, trên khung các bước và thẻ tiến độ.
  - Một nút xem hạn cạnh nút chuyển Mid-Year / Year-End, mở lại thanh khi đã đóng.
  - Có ở mọi trường hợp: tab Mid-Year và tab Year-End, chu kỳ đang chạy và chu kỳ cũ (dữ liệu mẫu quá khứ), kể cả khi xem tab Mid-Year lúc chu kỳ đã sang Year-End.
  - Nội dung theo tab đang xem: hạn Mid-Year ở tab Mid-Year, hạn Year-End ở tab Year-End.
- **B2 Mỗi ý một dòng (A2):**
  - Thanh hạn ghi mỗi ý trên một dòng riêng, không nối nhiều ý vào một dòng.
  - Thanh hạn Year-End có thêm dòng "Tỷ lệ tính điểm Year-End: Tự đánh giá 30% · L1 70% (Appraisal Policy của chu kỳ)". Dòng này bỏ khỏi chỗ cũ ở đầu trang để không lặp.
- **B3 Nút Lưu luôn bấm được (A3), áp cho cả Mid-Year và Year-End, cả tự đánh giá và L1 đánh giá:**
  - "Lưu" không bao giờ bị mờ. Giống "Sau" / "Trước", "Lưu" lưu nháp dở như hiện nay; ô bắt buộc chỉ kiểm khi Submit.
  - **Nguyên nhân thật (phiên sửa tái hiện bằng E2E, 05/12):** hệ thống không điền sẵn Mức. Khi bấm Trước / Sau, ô Mức của drawer giữ lại mức đã chọn ở KPI trước. KPI mới chưa có mức nhưng ô vẫn hiện mức cũ, còn bản nháp thật thì rỗng, nên "Lưu" mờ và "Sau" không lưu gì. Ở ảnh của BA lead, mức cũ tình cờ trùng mức gợi ý 3A. Mid-Year dùng cùng ô nên cũng bị.
  - Sửa: ô Mức luôn hiện đúng bản nháp của KPI đang mở (chưa có mức thì ghi "Chọn mức"). "Lưu", "Sau", "Trước" lưu đúng cái đang hiện, và KPI có mức thì được tính là đã đánh giá.
- **B4 "Nhận xét tổng kết" thay cho "ô" (A4):** thẻ ghi "Nhận xét tổng kết", "5 / 5 nhận xét", "Đã điền đủ Nhận xét tổng kết". Mọi chữ đếm phần Tổng kết bằng "ô" trên giao diện và trong câu lỗi đổi sang "nhận xét", ở cả Mid-Year và Year-End. Chỉ đổi chữ hiển thị, không đổi luật nên không đổi docx / xlsx.

## C. Chỗ Opus tự diễn giải (BA lead soát lại khi xem demo)
- **C1 Chu kỳ cũ:** thanh hạn vẫn hiện các mốc hạn của chu kỳ đó; hạn đã qua thì chỉ ghi ngày, không đếm ngược.
- **C2 Thông báo khác:** các dải thông báo trạng thái khác (vd đã đóng, ngoại lệ) giữ nguyên, đứng dưới thanh hạn.
- **C3 Tên khối mức tổng Year-End:**
  - Trước khi publish, L1 và HR thấy mức Year-End chưa chuẩn hóa; nhân viên chưa thấy (BR-36).
  - Sau khi publish, mọi người thấy "Final rating" sau chuẩn hóa.
- **C4 Bản nháp rỗng:** KPI chưa có gì để lưu thì "Lưu", "Sau", "Trước" không lưu và không báo lỗi; "Sau" / "Trước" chỉ chuyển KPI.

## D. BA lead chốt thêm (05/12/2026)
- **D1 Mức gợi ý điền sẵn, lưu bằng nút Lưu:** "tui chọn hướng 2 nhưng mà ko phải bấm sau như bro nói mà phải bấm lưu chứ. Hướng 2 cũng ko phải làm thêm gì mà tận dụng đc sẵn input field hiện tại".
  - KPI chưa có mức đã lưu mà có mức gợi ý: ô Mức hiện sẵn mức gợi ý (vd VB-03 của GS-2026-022 hiện 1A).
  - Chỉ khi bấm "Lưu" thì mức đó mới được lưu và KPI được tính là đã đánh giá. Bấm "Sau" / "Trước" mà không sửa gì thì không lưu.
  - Đã sửa gì (đổi mức, gõ nhận xét, sửa Achievement) thì "Sau" / "Trước" vẫn lưu như cũ, lưu đúng cái đang hiện.
  - Không có mức gợi ý thì ô ghi "Chọn mức".

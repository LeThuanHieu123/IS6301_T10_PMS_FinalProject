# 0032 - Kết quả Mid-Year có mức tổng (tham khảo) | 04/12/2026 | BA lead đã chốt

Nguồn: tin nhắn của BA lead ngày 04/12/2026, kèm 2 ảnh: bảng Kết quả Mid-Year hiện tại (chip mức từng KPI) và khối "Final Rating" của UI mẫu. Ảnh để ngoài repo: `../../_build_scripts/ref_ui/inc6_gop_y_0412c/`. Việc cụ thể: `docs/change_requests/CR-029.md`. Số 0032 / CR-029 chưa ai dùng (đã soát `main`, `quochung`, `inc-9/dashboard`).

## A. Lời gốc
- **A1:** "Tuy Mid year rating chỉ là reference và ko tính for final rating --> Nhưng mà đâu thể để user view kết quả từng mức điểm như attached image được bro".
- **A2:** "Vẫn phải calculate ra final result chứ bro (tương tự với tổng kết - Final rating display ở INC-7 luôn)".
- **A3:** "quy mô của nó ở tầm CR"; "sửa feedback vẫn là nested session & phải clear trước nhé bro".

## B. Quyết định
- **B1 Mid-Year có mức tổng (A1, A2):** bảng Kết quả Mid-Year (tab Tổng kết) tính ra mức KRA và mức tổng Mid-Year, thay cho dãy chip mức từng KPI.
- **B2 Vẫn chỉ để tham khảo:** BR-33.2 giữ nguyên. Mức tổng Mid-Year không cộng, không lấy trung bình vào điểm Year-End hay final rating.
- **B3 Year-End dùng chung cách hiện:** khối final rating ở tab Tổng kết của Year-End (INC-7) hiện giống khối của Mid-Year. Làm sau khi merge PR #3.

## C. Chỗ Opus tự diễn giải (BA lead soát lại khi xem demo)
- **C1 Công thức:** dùng đúng công thức Year-End BR-20.2 và cách làm tròn BR-21.1, với mức Mid-Year hai bên và tỷ lệ Self : L1 của policy đã chốt vào chu kỳ (POL-2026 30 : 70). Ví dụ một KPI tự đánh giá 3A (6 điểm), L1 4B (3 điểm): 0,3 × 6 + 0,7 × 3 = 3,9 → 4A.
- **C2 Chỉ hiện mức, không hiện số lẻ:** mức KRA, mức Tự đánh giá tổng, mức L1 tổng và mức kết quả (kèm nhãn tiếng Việt của thang mức, vd "Đạt"). Không hiện điểm số lẻ (BR-21.1 hiện mức ở mọi tầng; nhân viên không thấy số lẻ, BR-36.5).
- **C3 Ai thấy:** mỗi bên theo BR-36.7 / BR-47.3 (phần của L1: nhân viên thấy khi L1 Submit). Mức kết quả chỉ có khi người xem thấy được cả hai bên; thiếu một bên thì khối ghi "Có kết quả khi cả hai bên đã Submit" và chỉ hiện bên đã có.
- **C4 Một chỗ tính điểm:** backend tính, frontend chỉ hiện. Dùng lại đúng file `services/rating/score.py` của PR #3 (chép nguyên văn để lúc merge không xung đột).
- **C5 L1 đang đánh giá:** L1 chưa Submit vẫn thấy mức kết quả khi hai bên đã đủ mức (L1 vốn thấy cả hai bên, BR-47.4 "người xem thấy được cả hai bên"); nhân viên và HR thấy từ khi L1 Submit.
- **C6 Year-End (B3):** dùng cùng khối; mức lớn theo BR-36: trước publish L1 / HR thấy mức của điểm Year-End trước chuẩn hóa, nhân viên chưa thấy; sau publish mọi người thấy final rating (sau chuẩn hóa).

## E. Vòng 2, chỉ giao diện (04/12/2026)
- BA lead giữ C5, C6: "phiên sửa hỏi 2 câu -> bro answer đúng theo rule gòi --> no further adjustment".
- **E1 Khung kết quả đậm hơn:** "cái khung kết quả cho màu đậm hơn đi bro vì nhìn khá mờ nhạt - ko nổi bật & rất dễ miss". Khối mức tổng (`LevelResultCard`) phải nổi bật hẳn so với nền trang.
- **E2 Thanh nhắc hạn lên trên cùng:** "thanh xem nhắc hạn nên ở trên thanh progress nhé bro vì thanh này ý nghĩa là thông báo vì có thể close / open tùy thích mà". Thanh "Hạn đánh giá Mid-Year" (đóng / mở lại được) đứng trên khung các bước (`ReviewStepper`) và trên thẻ Tiến độ đánh giá.
- Không đổi luật, không đổi docx / xlsx.

## F. Vòng 3, sau review `G4_6_cr028_cr029_report.md` (05/12/2026)
- Lời gốc: "sửa 3 chỗ trong phiên sửa luôn -> nhớ clear trước khi sửa nhé"; "riêng minor 1 rào lại luôn --> KPI phải luôn có trọng số > 0% (ko có KPI nào = 0% cả)"; "minor 2 + 1 Nit thì sửa như bro recommended".
- **F1 (Minor 1):** trên goal sheet không có KPI hay KRA trọng số 0%. Luật sẵn có: BR-02.5, DR-10 (template được để 0%, nhưng dòng 0% không giao xuống goal sheet). Rào thêm ở tầng dữ liệu để không đường nào ghi được dòng 0% vào goal sheet, kèm test. *Opus diễn giải:* không đổi BR-02.1 (template vẫn cho 0 - 100%), nên không đổi docx / xlsx; BA lead muốn cấm 0% ngay ở template thì đó là đổi luật (tài liệu v26).
- **F1 sửa lại thành đổi luật (05/12/2026):** "cái rào KPI ko được 0% là luật đó bro -> chắc do ban đầu tui miss cái này (chỉ allow nhập anything from more than 0% to 100%) --> cập nhật luôn trong docx / xlsx lun đi bro". Trọng số KPI trong KRA phải lớn hơn 0 tới 100%; nhập 0% bị chặn khi lưu (template của Corporate HR và bản campus của Campus HR). BA lead nói thêm: "KRA vẫn phải lớn hơn 0% bro ơi". Vậy **cả trọng số KRA và trọng số KPI đều lớn hơn 0 tới 100%**, nhập 0% bị chặn khi lưu; không còn trường hợp "KRA / KPI 0% không giao". Tài liệu v26 (`_build_scripts/patch_v26.py`, `out_v26`, build lại một lần, đè bản v26 chỉ có KPI) đã cài; spec BR-02.1, BR-02.3, BR-02.4, BR-02.5, DR-10 (owner INC-3), TS-19.1 sửa tay; 13 ref stamp đúng tên, DRIFT OK.
- **F2 (Minor 2), F3 (Nit):** sửa như báo cáo đề xuất.
- **E1 sửa lại:** "tui muốn cường độ màu đậm hơn chứ ko phải đổi nguyên style ui/ux of previous ver -> ... back về style trước đó với cường độ màu cần mạnh / đậm hơn để nổi bật --> chứ ko fill hết như hiện tại thì tù lắm". Ảnh mẫu: `../../_build_scripts/ref_ui/inc6_gop_y_0412c/3_khung_final_rating_mau.webp`. Quay về kiểu bản 22 (nền nhạt, viền, mức to màu Indigo, chip nhãn viền), chỉ tăng độ đậm của viền, nền và chữ; không đổ đặc cả khối.

## D. Tài liệu
- Đổi: BR-47.4 (bỏ "Mid-Year không có điểm", thêm mức KRA / mức tổng tham khảo), dòng menu 6 / menu 3 trong `spec/menu.yaml`, brief INC-06. BA lead cho sửa ("Sửa v25 luôn", 04/12/2026): docx / xlsx v25 đã build (`_build_scripts/patch_v25.py`, `out_v25`) và cài; spec BR-47.4, TS-42.2 sửa tay, menu.yaml / glossary.yaml / brief INC-06 sinh lại; 13 ref stamp đúng tên, DRIFT OK.

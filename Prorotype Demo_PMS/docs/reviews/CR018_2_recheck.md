# CR018_2: recheck M1 của CR018_1 (24/11/2026, reviewer Opus)

Phạm vi: chỉ M1, tức `docs/demo/INC-4/demo_script.md` sau khi viết lại (diff với snapshot `after-CR-018`). Mình soát từng câu của kịch bản với code hiện tại và decision 0018 B1 - B7. Không chạy app; không đụng `pms_proto`. Các mục Minor / Nit mà session làm việc báo đã sửa thì không recheck, chỉ xem lướt những chỗ kịch bản có nhắc tới.

## 1. Kết luận

**M1: PASS.** Mọi chỗ trái decision 0018 mà CR018_1 nêu đã sửa:
- Dòng 3, 26: tab **Yêu cầu sửa đổi** cho cả 2 role, badge = số template có yêu cầu chờ.
- Dòng 33: TS-24.1 thì C01 - C05 Revoked, REQ-005 Withdrawn.
- Dòng 17: History theo role, khớp test TS-39.2.
- Dòng 27 - 29: trang yêu cầu 3 tab, khung Indigo, ACA-05 Old "—". Khớp `items.value()` nay trả `None`.
- Dòng 11: bỏ ghi chú Q1.
- Thêm mục 6 cho TS-38.

Còn 1 Minor mới: thứ tự chạy các mục làm kết quả mục 4, 5 khác kịch bản (R1). Lỗi này có từ bản kịch bản cũ, CR018_1 bỏ sót. Không làm M1 fail, nhưng **nên sửa trước buổi demo** vì chỉ cần thêm 2 dòng.

## 2. Findings mới

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| R1 | Minor | `demo_script.md:23`, `:30`, `:33`, `:38` | Mục 2: C02 gửi rồi Withdraw (tạo **REQ-006**). Mục 3: "Từ chối → Rejected; C03 sửa rồi gửi lại … Duyệt". Mục 4: "kể cả C03 đang chờ … **REQ-005 thành Withdrawn**". Mục 5: lý do tự từ chối "… CYC-2026 (C03) …" | Làm liền mạch từ mục 1 tới 5 thì tới mục 4 REQ-005 đã **Rejected** ở mục 3. Yêu cầu C03 gửi lại là **REQ-007**: nếu đã duyệt thì revoke không rút yêu cầu nào; nếu chưa duyệt thì REQ-007 thành Withdrawn, không phải REQ-005. Mục 5 cũng vậy: sau revoke và publish v2 thì C03 không còn yêu cầu chờ, nên không có câu tự từ chối "(C03)". Thêm nữa, mục 3 (dòng 26) liệt kê nhóm TPL-TCH chỉ có REQ-005 và REQ-001, nhưng lúc đó đã có thêm REQ-006 (C02, Withdrawn) từ mục 2 | Đầu mục 4 và đầu mục 5 thêm dòng "Demo tools → chạy lại scenario **S-REQ2026** (25/04/2026, REQ-005 của C03 đang chờ)". Dòng 26 ghi thêm "(kèm REQ-006 Withdrawn của C02 nếu vừa làm mục 2)", hoặc chạy lại S-REQ2026 ở đầu mục 3 |
| R2 | Nit | `demo_script.md:18`, `:33` | "không có badge (C02 không có yêu cầu đang chờ)"; "badge trên tab Yêu cầu sửa đổi mất" | `WaitingPill` (`RequestGroups.tsx:28 - 30`) vẫn hiện số **0** trên nền xám khi không có gì chờ; chỉ màu vàng là mất | Sửa câu thành "badge hiện 0 (xám)" |
| R3 | Nit | `demo_script.md:41` | Publish TPL-DRAFT trước, rồi mới viết "Bỏ trống Cơ sở áp dụng thì Publish bị chặn …" | Publish xong thì TPL-DRAFT đã Published, không sửa được nữa nên không thử bỏ trống được. TS-38.1 làm theo thứ tự ngược lại: bỏ trống → bị chặn → chọn C01, C03 → Publish | Đưa câu bỏ trống lên trước bước Publish |

## 3. Đã soát mà không thấy lỗi (theo từng câu)

- Mục Chuẩn bị (dòng 7 - 11): diễn biến S-REQ2026 và mã REQ-004 = C05, REQ-005 = C03 khớp `inc4_campus.py` và xlsx bản 18.
- Mục 1 (dòng 14 - 18):
  - C02 thấy TPL-TCH Approved, các template khác Applied; TPL-DRAFT không hiện.
  - Tab Campus chỉ có C02.
  - History C02 có "Nhận version v1 (Corporate HR publish)" và "Duyệt REQ-001 · bản đang dùng của C02 đổi" (dòng Rubric COM-01), đúng chữ trong `campus/history.py`.
  - Tab Yêu cầu sửa đổi của C02 chỉ có TPL-TCH với REQ-001.
- Mục 2 (dòng 21 - 23):
  - ⋮ Withdraw có ở trang template (`CampusActions`); nút **Withdraw** ở đầu trang yêu cầu (`RequestDetail.tsx:64`). Khớp decision B4 đã sửa ("nút ghi 'Withdraw' như docx 5.2 C").
  - Badge Withdrawn màu xám (`status.ts:8` `neutral`).
  - C02 quay về Approved (BR-41.3).
- Mục 3 (dòng 26 - 30):
  - Badge 1; danh sách lồng, header riêng; TPL-TCH mở sẵn; thứ tự nhóm TPL-TCH, TPL-AST, TPL-NAS đúng với EMP-007 (phụ trách C02, DR-06).
  - Trang "Yêu cầu sửa đổi: Teacher Template" mở sẵn ở tab KRA & KPI; KRA-01 có 3 thẻ ACA-05 / ACA-01 / ACA-02; ACA-05 có Old "—".
  - "Tóm tắt thay đổi (3)" với các cột Bản gốc v1 | Đề xuất của C03 | Ghi nhận; ⋮ Xem rubric ở dòng ACA-05.
- Mục 4 (dòng 33 - 35), xét riêng nội dung, khi bắt đầu từ S-REQ2026 mới:
  - C01 - C05 Revoked; REQ-005 Withdrawn với lý do tự điền; thông báo tới Campus HR C03.
  - v2 thì C01 - C05 New, bản đang dùng giữ v1.
  - TS-26.1 không đổi so với bản đã qua G4.4.
- Mục 6 (dòng 41 - 43):
  - TPL-DRAFT áp C01, C03; hộp Publish ghi "Cơ sở áp dụng (C01, C03)" (`StatusDialogs.tsx:33`); tab Campus có 2 dòng.
  - C02 không thấy TPL-DRAFT; C01 thấy với status New; Corporate HR thấy 9 template, có cột và bộ lọc Cơ sở áp dụng.
  - Ô trống hiện "—".

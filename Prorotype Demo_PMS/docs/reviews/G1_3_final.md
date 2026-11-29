# G1: kiểm tra cuối (R1 - R12)

Ngày: 09/11/2026. Chỉ đối chiếu R1 - R12 của `G1_recheck.md` với file thật. Reviewer chỉ đọc file dự án.

## Kết luận

**G1 PASS.**
- R1 - R12 đã đóng, đúng nguồn, không thêm rule tự đặt.
- Không còn Blocker / Major. Chỉ còn 2 Nit, không chặn gate.
- Câu hỏi mở Q-01, Q-02, Q-04 - Q-13 đều ghi ở plan mục 13, kèm increment cần trước.

Bước tiếp theo được phép: `check_drift --stamp-all --reason "G1 PASS"`, rồi chụp snapshot G1.

## Kết quả chạy tool (từ pms-prototype)

**`check_drift.py`**
- Exit 1: `298 refs checked, 298 pending review`.
- Script riêng của reviewer xác nhận 0 lỗi cấu trúc, 0 cảnh báo; mọi lỗi còn lại đều là "never reviewed".
- 298 ref = 295 ref cũ + DR-15 + DR-16 + ref riêng của DR-04 (ref nay tách theo từng mục spec).

**Các tool còn lại**
- `gen_briefs.py --check`: OK.
- `gen_structured.py --check`: OK.
- `rtm.py --check`: exit 0, không ghi file (`docs/RTM.md` giữ nguyên thời điểm sửa).
  - Số mục theo owner: INC-1 15, INC-2 31, INC-3 49, INC-4 48, INC-5 33, INC-6 26, INC-7 67, INC-8 45, INC-9 7, P3 2, P5 2.

## Đối chiếu R1 - R12

| # | Kết quả | Bằng chứng |
|---|---|---|
| R1 | Đóng | Brief INC-01 ghi 7.2 "màn hình chỉ xem, ghi rõ 'nguồn: HRMS'… không có nút import trong menu". HRMS giả lập "chỉ ở vùng Demo tools". API `/demo/hrms/*` "chỉ khi bật demo mode". Q-11 cần trước INC-1; note PM-02 ghi rõ cách hiểu |
| R2 | Đóng | User Account có cả `lock_account` (CHR) và `employee_inactive` (SYS), kèm note Q-12 (trước INC-1). Note BR-45.2: "L1 đã Inactive không còn quyền L1". AC-7 đã sửa |
| R3 | Đóng | BR-29.3: "rating, nhận xét của L1 và trao đổi L1 ↔ HR đã có giữ nguyên" |
| R4 | Đóng | section8: dòng 10 thêm BR-29.2 - 29.4, 45.6, 45.7; dòng 20 thêm BR-35.10; dòng 26 thêm BR-39.9 |
| R5 | Đóng | DR-15 "Mã policy không trùng", DR-16 "chỉ cần một chu kỳ đã chốt tới mốc đó…"; owner INC-2; mốc trích dẫn tìm thấy trong docx |
| R6 | Đóng | Mục câu hỏi của brief INC-02, 03, 06, 07, 08 khớp plan mục 13 (INC-08 không còn Q-03). Đã có note Q-04 (BR-36.5), Q-08 (BR-44.4), Q-09 (`date_norm_start`), Q-11 (PM-02) |
| R7 | Đóng | Plan Q-13 (trước INC-3); TS-08.1 `given` trỏ Q-13; brief INC-03 liệt kê Q-13 |
| R8 | Đóng | 39 dòng `id: PM-..` và 8 dòng `id: VIS-..` cố định; speclib dùng `r['id']`; check_drift bắt id phải có và không trùng |
| R9 | Đóng | Ref dạng `row::<sheet>::<key>#<entry>`, trùng ref là lỗi; đã khôi phục kiểm "has no parts / steps" |
| R10 | Đóng | `delete_policy from: [Inactive, Active]`, guard theo docx 5.1.2 |
| R11 | Đóng | Dòng INC-2 ghi "cấu hình thông báo 8.4 (hạ tầng BR-32.1 làm ở P3)"; cột TS của INC-7 có TS-31.2 |
| R12 | Đóng | `rtm.py --check` không ghi file; diễn giải của BR-32.5 đã chuyển sang `note` |

## Còn lại (không chặn G1)

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| N1 | Nit | Brief INC-01 mục 7.1 | "ai sửa và sửa ở đâu chốt ở INC-3 / INC-5 (TS-08)" | Chưa trỏ tới Q-13, câu hỏi đã có | Ghi "theo Q-13 (trước INC-3)" |
| N2 | Nit | Plan mục 7, dòng INC-6 | Cột TS: "TS-09, TS-31" | TS-31.2 thuộc INC-7, nên ở đây phải là TS-31.1 | Ghi "TS-31.1" |

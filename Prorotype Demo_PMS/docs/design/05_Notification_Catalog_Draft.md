# 05. Danh mục thông báo mẫu cho menu 8.4 (Q-19 duyệt 10/11/2026; v19 thêm 3 loại, decision 0022 B5, 0023 B2; v29 thêm 2 loại, decision 0037: 23 loại)

> **Vì sao có file này:** xlsx chỉ định nghĩa entity Notification Setting và một ví dụ (`YE_L1_LATE_REMINDER`), chưa có danh mục. Tui lập danh mục **chỉ từ các thông báo đã có trong nguồn**: BR, DR, 13 system task của BPMN, ghi chú của Data_Dictionary.
>
> Cột "Lịch" dùng đúng field `offset_days` của Data_Dictionary: âm là trước hạn, dương là sau hạn. Ví dụ của Data_Dictionary là -3, 0, +3, +7, +14. Các giá trị dưới đây là **mặc định đề xuất**; Corporate HR sửa được ở 8.4.

## A. Thông báo theo sự kiện (gửi ngay khi việc xảy ra)

| event_code | Khi nào | Người nhận | Nguồn | Increment |
|---|---|---|---|---|
| GOAL_ASSIGNED | Hệ thống giao mục tiêu xong | Employee | SP3 Notify Employee (BR-32.2) | INC-5 |
| NO_TEMPLATE | Nhân viên chưa có template khi giao | Corporate HR, Campus HR của campus (v19, decision 0022 B4); goal sheet của Campus HR: chỉ Corporate HR (decision 0023 B3) | SP3 Notify Corporate HR (BR-14.2) | INC-5 |
| CYCLE_NO_POLICY | Kích hoạt chu kỳ bị chặn vì chưa có policy Active | Corporate HR | BR-35.5, TS-21.2 | INC-2 |
| GOAL_REAPPLIED | Goal sheet được áp lại trong cửa sổ điều chỉnh | Employee, L1 | DR-08 | INC-5 |
| REQUEST_SUBMITTED | Campus HR gửi yêu cầu sửa đổi template (Send for Approval ở 2.2) | Corporate HR phụ trách campus; không ai phụ trách thì mọi Corporate HR (như DR-43) | BR-41.7, decision 0037 | INC-4 |
| REQUEST_AUTO_REJECTED | Yêu cầu còn chờ tới ngày khóa bị hệ thống từ chối | Campus HR | BR-39.7 | INC-4 |
| REQUEST_WITHDRAWN_BY_REVOKE | Corporate HR revoke template lúc campus đang chờ duyệt | Campus HR | BR-41.4 | INC-4 |
| REQUEST_APPROVED | Corporate HR duyệt yêu cầu; bản đã duyệt chỉ dùng khi Campus HR bấm Apply ở 2.2 | Campus HR | CR-020, decision 0022 B2, B5 | INC-4 |
| REQUEST_REJECTED | Corporate HR từ chối yêu cầu (kèm lý do) | Campus HR của campus | BR-41.8, decision 0037 | INC-4 |
| MY_SELF_SUBMITTED | Nhân viên Submit tự đánh giá Mid-Year | L1 (hoặc backup) | SP5 Notify to Manager (BR-32.5) | INC-6 |
| MY_L1_SUBMITTED | L1 Submit rating Mid-Year | Employee | SP6 Notify to Employee (BR-32.5) | INC-6 |
| MY_COMMENT_NEW | Có comment Mid-Year mới | Những người còn lại của goal sheet: Employee, L1, HR đã tham gia | BR-16.3, các Notify phản hồi của SP5 / SP6 | INC-6 |
| YE_SELF_SUBMITTED | Nhân viên Submit tự đánh giá Year-End | L1 (hoặc backup) | SP7 Notify to Manager (BR-32.6) | INC-7 |
| NORMALIZATION_START | Bắt đầu chuẩn hóa | Corporate HR | SP8 Notify Corp HR to start Normalization (BR-32.7). Chạy khi nào: Q-09 | INC-2 / INC-7 |
| RESULT_PUBLISHED | Corporate HR publish pool | Employee của pool | Data_Dictionary ("publish"), SP8 Publish Final Rating Score & Feedback for Employee | INC-8 |

## B. Nhắc hạn (theo lịch `offset_days`)

| event_code | Hạn tính từ | Người nhận | Lịch mặc định đề xuất | Nguồn | Increment |
|---|---|---|---|---|---|
| GOAL_SUBMIT_REMINDER | Hạn nộp mục tiêu của goal sheet (28/02; người vào giữa năm: ngày giao + số ngày Submit lại) | Employee còn Assigned | -3, 0, +7, +14 (không sau 31/07; goal sheet đang áp lại thì nhận RESUBMIT_OVERDUE thay) | BR-13.2, BR-43.6, CR-021 | INC-5 |
| TEMPLATE_APPLY_REMINDER | Hạn nộp mục tiêu của chu kỳ (28/02); chỉ khi còn nhân viên chưa được giao vì template chưa Apply ở campus | Campus HR của campus | -3, 0, +7, +14 (dừng khi đã giao đủ hoặc sau 31/07) | BR-39.12, decision 0023 B2 | INC-5 |
| RESUBMIT_OVERDUE | Hạn Submit lại (BR-39.4) | Employee chưa Submit lại, Campus HR | +1, +3 | BR-39.8 | INC-5 |
| MY_SELF_REMINDER | Hạn tự đánh giá Mid-Year (20/06) | Employee chưa Submit | -3, 0, +7, +14 (tới hết 31/07) | BR-43.1 | INC-6 |
| MY_L1_REMINDER | Hạn L1 đánh giá Mid-Year (15/07) | L1 còn người chưa đánh giá | -3, 0, +7 (tới hết 31/07) | BR-43.1 | INC-6 |
| YE_SELF_REMINDER | Hạn tự đánh giá Year-End (31/10, hoặc hạn đã gia hạn) | Employee chưa Submit | -3, 0 | BR-34.1 | INC-7 |
| YE_L1_REMINDER | Hạn L1 đánh giá Year-End (30/11) | L1 còn người chưa đánh giá | -3, 0 | BR-44.1 | INC-7 |
| YE_L1_LATE_REMINDER | Sau hạn 30/11, tới hết hạn đánh giá tối đa (15/12) | L1 còn người chưa đánh giá, Campus HR | +1, +7, +14 (giống ví dụ Data_Dictionary: tới 14/12, vẫn trước 15/12) | BR-44.2 (ví dụ của Data_Dictionary) | INC-7 |

## C. Ghi chú

- Không có email thật: mọi thông báo vào hộp chuông của từng người và nhật ký gửi (BR-32.1).
- Mẫu nội dung (`template`) dùng biến như `{tên nhân viên}`, `{hạn}`; tui soạn câu mẫu tiếng Việt ngắn khi làm INC-2.
- **Không thêm thông báo nào ngoài bảng trên.** Ví dụ nguồn không nói có báo, nên không có thông báo: tin mới trong trao đổi nội bộ L1 ↔ HR ở Year-End. Bro muốn thêm thì ghi thành CR.
- **v19 (27/11/2026):** BA lead thêm 2 loại qua CR:
  - `GOAL_SUBMIT_REMINDER` (CR-021): trước đây không có nhắc nộp mục tiêu trước 28/02;
  - `REQUEST_APPROVED` (CR-020): duyệt yêu cầu không còn có hiệu lực ngay, Campus HR cần biết để bấm Apply.
- **v19 sau review (28/11/2026):** `TEMPLATE_APPLY_REMINDER` (decision 0023 B2): campus quên Apply một template thì người của template đó không có mục tiêu.

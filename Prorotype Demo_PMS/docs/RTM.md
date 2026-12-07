# RTM (sinh bởi tools/rtm.py, không sửa tay)

## Độ phủ theo owner

| Owner | Có test / tổng |
|---|---|
| INC-1 | 25 / 25 |
| INC-2 | 40 / 40 |
| INC-3 | 64 / 64 |
| INC-4 | 68 / 68 |
| INC-5 | 58 / 58 |
| INC-6 | 59 / 59 |
| INC-7 | 94 / 94 |
| INC-8 | 63 / 63 |
| INC-9 | 28 / 28 |
| P3 | 15 / 15 |
| P5 | 0 / 2 |

## Chi tiết

| ID | Owner | Nội dung | Test |
|---|---|---|---|
| BR-01.1 | INC-3 | Chỉ KPI status Active hiện trong danh sách chọn khi thêm KPI vào template (KPI Draft, Inactive không | backend/tests/test_inc3_template.py |
| BR-02.1 | INC-3 | Mỗi trọng số KRA và KPI trong template lớn hơn 0 tới 100% (không KRA / KPI nào 0%, nhập 0% bị chặn k | backend/tests/test_inc3_cr029c_weight_above_zero.py, backend/tests/test_inc3_template.py |
| BR-02.2 | INC-3 | Template Draft hoặc Revoked lưu được khi tổng chưa đủ; Publish chỉ được khi tổng KRA = 100% và tổng  | backend/tests/test_inc3_publish.py, backend/tests/test_inc3_template.py |
| BR-02.3 | INC-4 | Campus HR gửi duyệt bản campus mà 2 tầng chưa đúng 100% thì bị chặn: không tạo yêu cầu, không lưu nh | backend/tests/test_inc4_proposal.py |
| BR-02.4 | INC-3 | Mọi KRA của template đều kiểm tổng KPI bên trong = 100% (không còn KRA 0% được miễn). | backend/tests/test_inc3_template.py |
| BR-02.5 | INC-5 | Mọi KRA - KPI của template đều được giao xuống goal sheet; goal sheet không có dòng trọng số 0%. | backend/tests/test_inc5_assign.py |
| BR-03.1 | INC-3 | KRA và KPI trong library không có trọng số; KRA không có rubric. | backend/tests/test_inc3_seed.py |
| BR-03.2 | INC-3 | Trọng số hiệu lực của KPI = trọng số KRA × trọng số KPI trong KRA, hệ thống tự tính, chỉ để xem (ACA | backend/tests/test_inc3_seed.py, backend/tests/test_inc3_template.py |
| BR-03.3 | INC-3 | KPI tạo mới ngay trong template được lưu vào library, không kèm trọng số. | backend/tests/test_inc3_template.py |
| BR-04.1 | INC-3 | Tạo designation based template thì hệ thống sinh rubric chung của template (10 mức, từ thang cố định | backend/tests/test_inc3_rubric_chung.py, backend/tests/test_inc3_template.py |
| BR-05.1 | INC-3 | KPI Number: target, achievement, range ghi theo đơn vị của KPI; default range = % của rubric chung × | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| BR-06.1 | INC-3 | Sửa rubric rồi lưu thì rubric thành Customized. Sửa rubric chung của template: mọi KPI line còn Defa | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| BR-06.2 | INC-4 | Campus HR chỉ đề xuất sửa rubric qua bản campus. | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review.py, backend/tests/test_inc4_review_fixes.py |
| BR-07.1 | INC-3 | Reset To Default chọn phần reset: chỉ range, chỉ description, hoặc cả hai; reset cả hai thì rubric v | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| BR-07.2 | INC-4 | Reset To Default dùng được khi Campus HR soạn đề xuất rubric của bản campus. | backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review_fixes.py |
| BR-08.1 | INC-3 | Range tính cả from, không tính to; from = to là đúng giá trị đó và được ưu tiên; chỉ sửa from, to tự | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| BR-08.2 | INC-4 | Cùng quy tắc range khi Campus HR soạn đề xuất rubric. | backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review_fixes.py |
| BR-08.3 | INC-7 | Tra mức theo progress dùng đúng quy tắc range: 100% → 3A, 100.5% → 2B, 130% → 1A (default rubric). | backend/tests/test_inc7_self_rating.py |
| BR-09.1 | INC-3 | Tắt Enable Rating một mức thì range của mức đó gộp vào mức kế dưới đang bật (TPL-AST tắt 1A: từ 110% | backend/tests/test_inc3_rubric_chung.py |
| BR-09.2 | INC-7 | Mức đã tắt không chọn được khi L1 đánh giá; gợi ý mức dùng range đã gộp; khi nhân viên tự đánh giá c | backend/tests/test_inc7_l1_rating.py |
| BR-10.1 | INC-4 | Campus HR chỉ xem và đề xuất bản campus của campus mình, ở template áp cho campus mình (Cơ sở áp dụn | backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review_fixes.py, backend/tests/test_inc4_seed.py |
| BR-10.2 | INC-4 | Campus HR không sửa target, cách đo, chiều tốt, Auto Rating. | backend/tests/test_inc4_proposal.py |
| BR-10.3 | INC-4 | Mọi thay đổi của campus chỉ có hiệu lực khi Corporate HR duyệt. | backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review.py |
| BR-11.1 | INC-4 | Từ chối yêu cầu bắt buộc có lý do (ghi được ở từng dòng); campus sửa rồi gửi lại. | backend/tests/test_inc4_br41_notify.py, backend/tests/test_inc4_review.py |
| BR-11.2 | INC-4 | Không duyệt từng phần; Corporate HR không sửa trực tiếp yêu cầu của campus. | backend/tests/test_inc4_review.py |
| BR-12.1 | INC-1 | Corporate HR xem và quản lý mọi campus; campus phụ trách chỉ để chia việc, không giới hạn quyền. | backend/tests/test_inc1_access.py, backend/tests/test_inc1_org_structure.py |
| BR-13.1 | INC-5 | Hệ thống tự giao mục tiêu theo designation cho nhân viên Active có pms_eligible = Y và có tài khoản, | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py, backend/tests/test_inc5_g45_fixes.py, backend/tests/test_inc5_joiner.py |
| BR-13.2 | INC-5 | Sau lần giao đầu, mỗi khi HRMS đưa hồ sơ người mới vào PMS tới hết ngày đóng Mid-Year (31/07), hệ th | backend/tests/test_inc5_cr020_apply_goals.py, backend/tests/test_inc5_cr020_review.py, backend/tests/test_inc5_g45_fixes.py, backend/tests/test_inc5_joiner.py |
| BR-13.3 | INC-5 | Người được HRMS đưa vào sau 31/07 không có goal sheet của chu kỳ, không được rating, bắt đầu từ chu  | backend/tests/test_inc5_cr020_review.py, backend/tests/test_inc5_cr022_list.py, backend/tests/test_inc5_joiner.py |
| BR-13.4 | INC-8 | Người vào giữa chu kỳ (tới hết 31/07) được đánh giá Year-End như mọi người và vào calibration pool c | backend/tests/test_inc8_late_leave.py |
| BR-13.4@INC-7 | INC-7 | Người vào giữa chu kỳ (tới hết 31/07) được đánh giá Year-End như mọi người và vào calibration pool c | backend/tests/test_inc7_l1_rating.py |
| BR-13.5 | INC-8 | Người nghỉ việc (HRMS chuyển Inactive) trước khi pool publish: goal sheet giữ status lúc nghỉ, không | backend/tests/test_inc8_late_leave.py |
| BR-13.6 | INC-7 | Target của KPI không chia theo số tháng làm việc: người vào giữa năm dùng target cả năm như mọi ngườ | backend/tests/test_inc7_l1_rating.py |
| BR-13.6@INC-6 | INC-6 | Target của KPI không chia theo số tháng làm việc: người vào giữa năm dùng target cả năm như mọi ngườ | backend/tests/test_inc6_joiner_lists.py |
| BR-14.1 | INC-5 | Nhân viên khớp hơn một template (cùng chức danh và cùng campus trong Cơ sở áp dụng, v18; publish khô | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py, backend/tests/test_inc5_g45_fixes.py |
| BR-14.2 | INC-5 | Nhân viên chưa có template thì hệ thống báo Corporate HR bổ sung và báo cả Campus HR của campus; goa | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py, backend/tests/test_inc5_cr020_review.py, backend/tests/test_inc5_g45_fixes.py, backend/tests/test_inc5_joiner.py |
| BR-15.1 | INC-5 | Nhân viên nộp mục tiêu trước hạn (28/02); nút Submit chỉ bật khi đã mở rubric của mọi KPI. | backend/tests/test_inc5_submit.py |
| BR-15.2 | INC-5 | Goal sheet được áp lại trong cửa sổ điều chỉnh thì Submit lại theo hạn ở BR-39. | backend/tests/test_inc5_reapply.py |
| BR-16.1 | INC-6 | Mid-Year: comment chung cho goal sheet và comment trên từng KPI; Employee, L1, Campus HR, Corporate  | backend/tests/test_inc6_comments.py |
| BR-16.2 | INC-6 | Không có nút Yes / No hay nút chốt; comment không làm đổi status. | backend/tests/test_inc6_comments.py |
| BR-16.3 | INC-6 | Có comment mới thì hệ thống báo những người còn lại. | backend/tests/test_inc6_comments.py, backend/tests/test_inc6_cr025_replies.py, backend/tests/test_inc6_cr026_replies.py |
| BR-16.4 | INC-6 | Comment mở từ khi chu kỳ vào Mid-Year (01/06) tới khi mở Year-End (01/10); từ 01/10 chỉ xem. | backend/tests/test_inc6_comments.py, backend/tests/test_inc6_cr025_reactions.py, backend/tests/test_inc6_cr025_replies.py, backend/tests/test_inc6_cr026_files.py, backend/tests/test_inc6_cr026_replies.py |
| BR-16.5 | INC-6 | Trả lời nhiều tầng: mỗi comment (chung hoặc trên KPI) và mỗi câu trả lời có nút Trả lời; dưới commen | backend/tests/test_inc6_cr025_block.py, backend/tests/test_inc6_cr025_replies.py, backend/tests/test_inc6_cr026_replies.py, e2e/test_inc6_cr026_comments.py |
| BR-16.6 | INC-6 | Cảm xúc: thả được trên comment và câu trả lời; 5 loại theo thứ tự Thích, Yêu thích, Hoan hô, Wow, Bu | backend/tests/test_inc6_cr025_block.py, backend/tests/test_inc6_cr025_reactions.py |
| BR-16.7 | INC-6 | File trên comment: comment và câu trả lời kèm được file theo BR-46.3: tối đa 5 file mỗi comment, mỗi | backend/tests/test_inc6_cr026_files.py, e2e/test_inc6_cr026_comments.py |
| BR-17.1 | INC-7 | Progress của từng ô achievement: Percentage = achievement ÷ target × 100 (KPI càng thấp càng tốt: ta | backend/tests/test_inc7_self_rating.py |
| BR-17.2 | INC-7 | Hệ thống so progress của từng ô với achievement range để gợi ý mức cho từng bên. Achievement chỉ để  | backend/tests/test_inc7_l1_rating.py |
| BR-17.3 | INC-6 | Mỗi KPI có hai ô achievement: Achievement (Emp.) do nhân viên nhập khi tự đánh giá (menu 6), Achieve | backend/tests/test_inc6_self_rating.py |
| BR-17.3@INC-7 | INC-7 | Mỗi KPI có hai ô achievement: Achievement (Emp.) do nhân viên nhập khi tự đánh giá (menu 6), Achieve | backend/tests/test_inc7_l1_rating.py |
| BR-17.4 | INC-7 | Thanh progress trên màn hình tính theo ô của L1 khi người xem thấy được số đó (BR-36), còn không thì | backend/tests/test_inc7_l1_rating.py |
| BR-17.5 | INC-6 | Mỗi KPI có một target cho cả năm, dùng chung cho Mid-Year và Year-End. Ở Mid-Year, KPI có cumulative | backend/tests/test_inc6_progress.py |
| BR-17.5@INC-7 | INC-7 | Mỗi KPI có một target cho cả năm, dùng chung cho Mid-Year và Year-End. Ở Mid-Year, KPI có cumulative | backend/tests/test_inc7_self_rating.py |
| BR-17.6 | INC-6 | Mid-Year, KPI cộng dồn: màn hình ghi 'Tiến độ giữa năm', kèm số so với cả năm và nhãn 'Đạt mốc giữa  | backend/tests/test_inc6_progress.py |
| BR-18.1 | INC-7 | Auto Rating On: hệ thống đồng bộ số từ hệ thống ngoài (giả lập) vào cả hai ô achievement và gợi ý mứ | backend/tests/test_inc7_l1_rating.py |
| BR-18.2 | INC-7 | Auto Rating Off: nhân viên nhập ô của mình; ô của L1 được điền sẵn bằng số của nhân viên và L1 sửa đ | backend/tests/test_inc7_l1_rating.py |
| BR-18.3 | INC-7 | Ở cả hai chế độ, nhân viên và L1 đều chọn được mức khác mức gợi ý của mình; chọn khác thì bắt buộc g | backend/tests/test_inc7_l1_rating.py |
| BR-19.1 | INC-7 | Nhân viên phải tự đánh giá đủ mọi KPI có trọng số hiệu lực > 0 mới Submit self rating; L1 cũng phải  | backend/tests/test_inc7_l1_rating.py |
| BR-19.2 | INC-8 | Chỉ người đã có L1 rating Submit (và self đã Submit hoặc đã bị tính 5B) mới vào chuẩn hóa; YE Manage | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_late_leave.py |
| BR-20.1 | INC-7 | Điểm của mức: 1A = 10, 1B = 9, 2A = 8, 2B = 7, 3A = 6, 3B = 5, 4A = 4, 4B = 3, 5A = 2, 5B = 1. | backend/tests/test_inc7_l1_score.py |
| BR-20.2 | INC-7 | Điểm KPI Year-End = self% × điểm mức self + L1% × điểm mức L1; điểm KRA = Σ(điểm KPI × trọng số KPI  | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_score.py |
| BR-21.1 | INC-7 | Làm tròn half-up (dưới .5 xuống, từ .5 lên) sau khi làm tròn 6 chữ số; backend giữ số lẻ; giao diện  | backend/tests/test_inc7_cr030_result.py, backend/tests/test_inc7_l1_score.py |
| BR-22.1 | INC-8 | Điểm sau chuẩn hóa = MIN(10, MAX(1, điểm Year-End số lẻ × (1 + mức %))); final rating = làm tròn điể | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py, backend/tests/test_inc8_publish.py |
| BR-23.1 | INC-8 | Mức chuẩn hóa -15% .. +15%, bước 5%, có No Change (0%); chuẩn hóa lại luôn tính từ điểm trước chuẩn  | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py |
| BR-23.2 | INC-8 | Mức theo người ghi đè mức theo pool. | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_norm_oracle.py |
| BR-24.1 | INC-8 | Chỉ Corporate HR được chuẩn hóa và công bố. | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_publish.py |
| BR-24.2 | INC-8 | Chuẩn hóa bắt buộc ghi lý do; chỉnh riêng từng người phải có lý do riêng. | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_visibility.py, e2e/test_inc8_cr033_ui.py, e2e/test_inc8_cr034_ui.py |
| BR-25.1 | INC-8 | Pool = mọi nhân viên được đánh giá của một campus trong chu kỳ; Academic và Non-Academic chung pool; | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py |
| BR-25.2 | INC-8 | Pool có ít người hơn số người tối thiểu của pool (Settings của menu 4, mặc định 5) thì không có mức  | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_cr034_settings.py, backend/tests/test_inc8_norm_oracle.py |
| BR-26.1 | INC-8 | Mức gợi ý của pool = (điểm TB của bell curve chuẩn ÷ điểm TB pool) - 1, làm tròn tới bước 5% (rơi đú | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py |
| BR-26.2 | INC-8 | Điểm TB pool tính trên mọi người đang ở trong pool, kể cả người bị tính 5B phần self (BR-34). | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py |
| BR-27.1 | INC-8 | Guideline distribution (Corporate HR cấu hình ở tab Cài đặt chuẩn hóa của menu 4) chỉ để tham chiếu: | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_cr034_settings.py, backend/tests/test_inc8_norm_oracle.py, e2e/test_inc8_cr033_ui.py, e2e/test_inc8_cr034_ui.py |
| BR-27.3 | INC-8 | Khi publish, hệ thống lưu lại cài đặt chuẩn hóa đang dùng cho campus đó (tỷ lệ chuẩn và mức lệch cho | backend/tests/test_inc8_cr034_settings.py, e2e/test_inc8_cr034_ui.py |
| BR-27.2 | INC-9 | Ở Overview và trang D7, cảnh báo lệch guideline tính trên cả chu kỳ (mọi pool), ghi kèm số người lệc | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| BR-28.1 | INC-8 | Calibration Board hiện rating đã làm tròn; Corporate HR xem được điểm số lẻ (tooltip / cột phụ) và x | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_cr034_settings.py, backend/tests/test_inc8_norm_oracle.py, e2e/test_inc8_cr034_ui.py |
| BR-28.2 | INC-8 | Nhân viên chỉ thấy rating cuối cùng. | backend/tests/test_inc8_visibility.py |
| BR-29.1 | INC-1 | L1 của nhân viên = reports_to hiện tại trong hồ sơ Employee (HRMS), theo org chart; functional manag | backend/tests/test_inc1_org_structure.py |
| BR-29.2 | INC-5 | Goal sheet luôn theo L1 hiện tại (l1 suy ra từ Reports To, không chép cố định), trừ goal sheet đã Pu | backend/tests/test_inc5_locks.py |
| BR-29.3 | INC-7 | Year-End: HRMS đổi Reports To thì người mới làm các bước còn lại; rating, nhận xét của L1 và trao đổ | backend/tests/test_inc7_l1_late_backup.py |
| BR-29.4 | INC-6 | Mid-Year: HRMS đổi Reports To thì người mới làm các bước còn lại; rating và comment đã Submit giữ ng | backend/tests/test_inc6_backup.py |
| BR-30.1 | INC-1 | Org chart hiện mọi Employee Active; người Inactive không hiện. Vị trí L1 đã nghỉ mà chưa có người th | backend/tests/test_inc1_hrms.py, backend/tests/test_inc1_org_structure.py |
| BR-30.3 | INC-1 | HRMS chuyển nhân viên sang Inactive thì User Account tự Locked. | backend/tests/test_inc1_access.py, backend/tests/test_inc1_hrms.py |
| BR-30.2 | INC-1 | Chỉ Employee có User Account Active mới đăng nhập được PMS (78 nhân viên, 62 tài khoản). | backend/tests/test_inc1_seed_login.py |
| BR-31.1 | INC-1 | Employee Category (Academic / Non-Academic) lấy theo Designation, không nhập tay. | backend/tests/test_inc1_seed_login.py |
| BR-32.1 | P3 | System task chạy với actor System, có nhật ký; hạ tầng thông báo (hộp chuông, nhật ký gửi) dùng chun | backend/tests/test_p3_core.py, backend/tests/test_p3_core_more.py |
| BR-32.2 | INC-5 | SP3: Automatically Assign Goal, Notify Employee (đã có mục tiêu), Notify Corporate HR và Campus HR ( | backend/tests/test_inc5_assign.py |
| BR-32.5 | INC-6 | SP5: Notify to Manager (2 task: nhân viên Submit tự đánh giá Mid-Year; nhân viên phản hồi), Notify t | backend/tests/test_inc6_close.py, backend/tests/test_inc6_comments.py |
| BR-32.6 | INC-7 | SP7: Notify to Manager khi nhân viên Submit tự đánh giá Year-End. | backend/tests/test_inc7_self_rating.py |
| BR-32.7 | INC-7 | SP8: Notify Corp HR to start Normalization là system task. | backend/tests/test_inc7_l1_late_backup.py |
| BR-32.3 | INC-7 | Calculate Score pre Normalization là system task, chạy khi L1 Submit. | backend/tests/test_inc7_l1_rating.py |
| BR-32.4 | INC-8 | Re-Calculate Rating Score là system task, chạy khi Corporate HR chọn mức chuẩn hóa. | backend/tests/test_inc8_board_oracle.py |
| BR-33.1 | INC-7 | Final rating chỉ lấy từ Year-End; tỷ lệ Self : L1 lấy từ Appraisal Policy đã chốt vào chu kỳ (POL-20 | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_score.py |
| BR-33.2 | INC-6 | Mid-Year (my_self_level, my_l1_level) chỉ để định hướng: không cộng, không lấy trung bình vào điểm. | backend/tests/test_inc6_close.py, backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr029_result.py, e2e/test_inc6_cr029_result.py |
| BR-34.1 | INC-7 | Hạn tự đánh giá Year-End 31/10; Campus HR gia hạn cho từng người tối đa self_ext_max_days ngày làm v | backend/tests/test_inc7_self_extend_missing.py |
| BR-34.2 | INC-7 | Hết hạn (kể cả gia hạn) mà chưa Submit (kể cả đã lưu nháp): khóa, phần self = 5B ở mọi KPI, cờ 'Thiế | backend/tests/test_inc7_cr031_steps.py, backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_score.py |
| BR-35.1 | INC-2 | Appraisal Policy giữ tỷ lệ Self : L1, số ngày làm việc gia hạn tự đánh giá tối đa, hạn đánh giá tối  | backend/tests/test_inc2_policy.py, backend/tests/test_inc2_policy_locks.py |
| BR-35.2 | INC-2 | Status chỉ Active / Inactive (toggle); tạo mới và clone luôn Inactive. | backend/tests/test_inc2_policy.py |
| BR-35.3 | INC-2 | Policy có năm và campus áp dụng; một campus chỉ thuộc một policy Active trong cùng năm: bật hoặc lưu | backend/tests/test_inc2_policy.py |
| BR-35.4 | INC-2 | Kiểm tra khi lưu: tỷ lệ self số nguyên 0 - 100; số ngày gia hạn không âm; hạn đánh giá tối đa của L1 | backend/tests/test_inc2_cycle.py, backend/tests/test_inc2_policy.py |
| BR-35.5 | INC-2 | Chu kỳ chốt mã policy lúc kích hoạt (Draft → Active); chưa có policy Active cho campus + năm thì khô | backend/tests/test_inc2_cycle.py |
| BR-35.6 | INC-2 | Trước khi chu kỳ bắt đầu giao mục tiêu: ngày mở Mid-Year của chu kỳ, số ngày khóa và số ngày Submit  | backend/tests/test_inc2_cycle.py, backend/tests/test_inc2_policy_locks.py |
| BR-35.10 | INC-5 | Từ khi chu kỳ bắt đầu giao mục tiêu (đã có goal sheet): ngày mở Mid-Year của chu kỳ, số ngày khóa và | backend/tests/test_inc5_locks.py |
| BR-35.7 | INC-2 | Khóa theo giai đoạn: campus đã chốt vào chu kỳ khóa ngay (campus đã có chu kỳ chốt policy thì không  | backend/tests/test_inc2_policy_locks.py |
| BR-35.8 | INC-2 | Không tắt được khi còn chu kỳ chưa Closed đã chốt; không xóa được policy đã chốt vào chu kỳ. | backend/tests/test_inc2_policy.py, backend/tests/test_inc2_policy_locks.py |
| BR-35.11 | INC-2 | Mã policy do hệ thống sinh (POL-<năm>, năm đã có thì POL-<năm>-02...); năm đặt một lần lúc tạo, muốn | backend/tests/test_inc2_cr009_codes_and_cycles.py |
| BR-35.9 | INC-2 | Mỗi lần lưu tạo một version, bắt buộc lý do; tab History so New / Old; bật / tắt không tạo version,  | backend/tests/test_inc2_policy.py |
| BR-36.1 | INC-7 | Trước publish, Employee không thấy mức L1, điểm L1, điểm Year-End, final rating; self rating của mìn | backend/tests/test_inc7_cr030_result.py, backend/tests/test_inc7_l1_rating.py |
| BR-36.2 | INC-7 | Campus HR (campus mình) và L1 (direct report) xem L1 rating đã Submit và điểm Year-End trước chuẩn h | backend/tests/test_inc7_l1_view_talk.py |
| BR-36.3 | INC-8 | Dữ liệu chuẩn hóa (mức % pool / người, mức gợi ý, Post Norm, phân bố sau chuẩn hóa) chỉ Corporate HR | backend/tests/test_inc8_visibility.py |
| BR-36.4 | INC-7 | Nhận xét của L1 ở Year-End: Campus HR, Corporate HR thấy khi L1 Submit. | backend/tests/test_inc7_l1_view_talk.py |
| BR-36.5 | INC-8 | Sau publish, Employee thấy final rating, điểm self tổng, điểm L1 tổng, mức self / L1 từng KPI, nhận  | backend/tests/test_inc8_visibility.py |
| BR-36.6 | INC-9 | Các quy tắc xem trên áp cho Dashboard (Overview, D1 - D10) theo bảng 3 docx 5.1.1. | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| BR-36.7 | INC-6 | Ô Achievement (Manager) đi theo L1 rating: màn hình của nhân viên luôn có cả hai ô achievement; ô củ | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr029_result.py, backend/tests/test_inc6_l1_rating.py, e2e/test_inc6_cr026_drawer.py, e2e/test_inc6_cr029_result.py, e2e/test_inc6_cr029b_ui.py |
| BR-36.7@INC-7 | INC-7 | Ô Achievement (Manager) đi theo L1 rating: màn hình của nhân viên luôn có cả hai ô achievement; ô củ | backend/tests/test_inc7_cr030_result.py, backend/tests/test_inc7_l1_rating.py |
| BR-36.8 | INC-8 | Sau publish, khi final rating khác mức tính từ điểm self tổng và điểm L1 tổng theo tỷ lệ của policy  | backend/tests/test_inc8_visibility.py |
| BR-36.9 | INC-5 | Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal she | backend/tests/test_inc5_scope.py |
| BR-36.9@INC-6 | INC-6 | Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal she | backend/tests/test_inc6_comments.py, backend/tests/test_inc6_joiner_lists.py |
| BR-36.9@INC-7 | INC-7 | Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal she | backend/tests/test_inc7_l1_view_talk.py |
| BR-36.9@INC-8 | INC-8 | Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal she | backend/tests/test_inc8_visibility.py |
| BR-36.9@INC-9 | INC-9 | Goal sheet của Campus HR: Campus HR mở goal sheet của chính mình thì chỉ có quyền Employee; goal she | backend/tests/test_inc9_dashboard.py |
| BR-37.1 | INC-7 | Year-End không có trao đổi giữa Employee và L1; L1 ghi nhận xét trên từng KPI. | backend/tests/test_inc7_l1_view_talk.py, backend/tests/test_inc7_self_rating.py |
| BR-37.2 | INC-7 | Trao đổi nhiều vòng chỉ giữa L1 và Campus HR / Corporate HR trên goal sheet, trong Year-End tới khi  | backend/tests/test_inc7_l1_view_talk.py |
| BR-37.3 | INC-7 | L1 Submit thì rating khóa; trao đổi không mở lại rating; HR muốn điều chỉnh thì qua chuẩn hóa. | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_view_talk.py |
| BR-37.4 | INC-8 | Publish thì đóng trao đổi L1 ↔ HR; Employee thấy nhận xét của L1, không thấy đoạn trao đổi. | backend/tests/test_inc8_publish.py, backend/tests/test_inc8_visibility.py |
| BR-38.1 | INC-3 | Template bản gốc: Draft / Published / Revoked. Draft: sửa, xóa, Publish. | backend/tests/test_inc3_publish.py, backend/tests/test_inc3_template.py |
| BR-38.2 | INC-3 | Published: không sửa trực tiếp; muốn sửa thì Revoke trước. | backend/tests/test_inc3_publish.py |
| BR-38.3 | INC-3 | Revoked: Corporate HR sửa trong lúc vẫn giữ Revoked (không về Draft). | backend/tests/test_inc3_publish.py |
| BR-38.4 | INC-4 | Template Revoked: campus không sửa, không gửi duyệt. | backend/tests/test_inc4_version.py |
| BR-38.5 | INC-5 | Template Revoked: không Apply cho nhân viên mới (chức danh vào lọc 'chưa có template'); goal sheet đ | backend/tests/test_inc5_locks.py |
| BR-38.6 | INC-3 | Publish (lần đầu hoặc lại) kiểm Cơ sở áp dụng có ít nhất một campus, 2 tầng trọng số 100%, mọi KPI A | backend/tests/test_inc3_cr018_applicable_campus.py, backend/tests/test_inc3_kra.py, backend/tests/test_inc3_publish.py, backend/tests/test_inc3_rubric_chung.py |
| BR-38.7 | INC-3 | Xóa: Draft xóa được; Revoked xóa được khi chưa có nhân viên nào Submit goal giao từ template. | backend/tests/test_inc3_publish.py |
| BR-38.9 | INC-3 | Cơ sở áp dụng (các campus dùng template) chọn ở bản gốc, sửa khi Draft hoặc Revoked; Campus HR chỉ t | backend/tests/test_inc3_cr018_applicable_campus.py |
| BR-38.9@INC-4 | INC-4 | Cơ sở áp dụng (các campus dùng template) chọn ở bản gốc, sửa khi Draft hoặc Revoked; Campus HR chỉ t | backend/tests/test_inc4_cr018_applicable_campus.py |
| BR-38.10 | INC-4 | Bỏ một campus khỏi template Revoked thì lần publish sau campus đó không nhận New, không thấy templat | backend/tests/test_inc4_cr018_applicable_campus.py |
| BR-38.10@INC-5 | INC-5 | Bỏ một campus khỏi template Revoked thì lần publish sau campus đó không nhận New, không thấy templat | backend/tests/test_inc5_locks.py |
| BR-38.8 | INC-5 | Template Revoked đã có goal sheet được Submit thì không xóa được (chỉ giữ Revoked hoặc publish lại). | backend/tests/test_inc5_g45_fixes.py, backend/tests/test_inc5_locks.py |
| BR-39.1 | INC-5 | Goal sheet là snapshot bản đang dùng của campus lúc giao. | backend/tests/test_inc5_locks.py |
| BR-39.2 | INC-4 | Bản đang dùng (của template ở campus trong chu kỳ) chỉ đổi khi Campus HR bấm Apply ở 2.2: theo hết v | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_review.py, backend/tests/test_inc4_version.py |
| BR-39.10 | INC-5 | Campus HR bấm Apply thì hệ thống tự giao mục tiêu ngay (SP3, Automatically Assign Goal) cho người củ | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py |
| BR-39.3 | INC-2 | Cửa sổ điều chỉnh mục tiêu: từ khi chu kỳ giao mục tiêu tới trước ngày khóa; ngày khóa = ngày mở Mid | backend/tests/test_inc2_cycle.py |
| BR-39.4 | INC-5 | Trong cửa sổ, bản đang dùng đổi thì áp lại cho mọi goal sheet của template đó ở campus trong chu kỳ  | backend/tests/test_inc5_g45_fixes.py, backend/tests/test_inc5_reapply.py |
| BR-39.5 | INC-5 | Trước khi Apply, hệ thống báo số người sẽ được giao, số người trùng template, số nhân viên phải Subm | backend/tests/test_inc5_cr020_apply_goals.py, backend/tests/test_inc5_g45_fixes.py, backend/tests/test_inc5_reapply.py |
| BR-39.6 | INC-4 | Từ ngày khóa: Campus HR không Apply, không gửi duyệt; Corporate HR không duyệt (trừ lần Apply đầu, B | backend/tests/test_inc4_cr020_review.py, backend/tests/test_inc4_lock.py |
| BR-39.11 | INC-4 | Riêng lần Apply đầu của template ở campus trong chu kỳ (chưa có bản đang dùng) vẫn bấm được tới hết  | backend/tests/test_inc4_cr020_review.py |
| BR-39.12 | INC-5 | Còn nhân viên chưa được giao vì template chưa Apply thì hệ thống nhắc Campus HR (Nhắc Apply template | backend/tests/test_inc5_cr020_review.py |
| BR-39.9 | INC-8 | Chặn của BR-39.6 kéo dài tới khi chu kỳ Closed. | backend/tests/test_inc8_publish.py |
| BR-39.7 | INC-4 | Yêu cầu còn Waiting Approval tới ngày khóa thì hệ thống tự Rejected, lý do tự điền, báo Campus HR. | backend/tests/test_inc4_lock.py, backend/tests/test_inc4_seed.py |
| BR-39.8 | INC-5 | Quá hạn Submit lại thì hệ thống nhắc nhân viên và Campus HR. | backend/tests/test_inc5_reapply.py |
| BR-40.1 | INC-4 | Bản campus chỉ lưu phần khác bản gốc (KRA - KPI bỏ / thêm, trọng số KRA, trọng số KPI, rubric); có h | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_review.py, backend/tests/test_inc4_seed.py |
| BR-40.2 | INC-4 | Bản đang dùng = version bản gốc campus đã nhận + phần đã duyệt. | backend/tests/test_inc4_review.py, backend/tests/test_inc4_seed.py |
| BR-40.3 | INC-4 | Version mới của bản gốc: bản đang dùng giữ hiệu lực tới khi campus xử lý; item khác bản đang dùng có | backend/tests/test_inc4_cr020_review.py, backend/tests/test_inc4_version.py |
| BR-40.4 | INC-4 | Theo hết, không sửa thêm: Apply ngay, không cần duyệt (Applied; phần đã duyệt mà version mới không đ | backend/tests/test_inc4_review_fixes.py, backend/tests/test_inc4_version.py |
| BR-40.5 | INC-4 | Giữ giá trị cũ ở item vừa đổi hoặc sửa thêm: phải gửi duyệt. | backend/tests/test_inc4_lock.py, backend/tests/test_inc4_version.py |
| BR-40.6 | INC-4 | Apply nguyên bản gốc không cần duyệt; bản gốc không gắn với chu kỳ. | backend/tests/test_inc4_cr022_cycle_selector.py, backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review_fixes.py, backend/tests/test_inc4_version.py |
| BR-40.7 | INC-4 | Template ở campus theo chu kỳ: kích hoạt chu kỳ thì mọi template Published áp cho campus về New tron | backend/tests/test_inc4_cr020_campus_cycle.py |
| BR-41.1 | INC-4 | Mỗi template ở mỗi campus trong mỗi chu kỳ có một status: New, Applied (đang dùng bản đã Apply), Wai | backend/tests/test_inc4_cr018_requests.py, backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_seed.py |
| BR-41.2 | INC-4 | Campus HR không có bản nháp: sửa xong thì gửi duyệt hoặc hủy. | backend/tests/test_inc4_proposal.py |
| BR-41.3 | INC-4 | Campus HR Withdraw yêu cầu đang chờ thì yêu cầu thành Withdrawn, template ở campus về status ngay tr | backend/tests/test_inc4_cr018_requests.py, backend/tests/test_inc4_review.py |
| BR-41.4 | INC-4 | Corporate HR revoke template: mọi campus áp dụng thành Revoked; yêu cầu đang chờ thành Withdrawn với | backend/tests/test_inc4_cr018_requests.py, backend/tests/test_inc4_cr020_review.py, backend/tests/test_inc4_version.py |
| BR-41.5 | INC-4 | Publish lại thì mọi campus áp dụng về New. | backend/tests/test_inc4_cr018_applicable_campus.py, backend/tests/test_inc4_version.py |
| BR-41.6 | INC-4 | Mỗi template ở mỗi campus chỉ có một yêu cầu đang chờ; campus khác vẫn gửi được cho cùng template. | backend/tests/test_inc4_cr018_requests.py |
| BR-41.7 | INC-4 | Campus HR gửi yêu cầu sửa đổi (Send for Approval) thì hệ thống báo Corporate HR có campus đó trong c | backend/tests/test_inc4_br41_notify.py |
| BR-41.8 | INC-4 | Corporate HR từ chối yêu cầu thì hệ thống báo Campus HR của campus, kèm lý do (thông báo Yêu cầu bị  | backend/tests/test_inc4_br41_notify.py |
| BR-42.1 | INC-3 | Danh mục KRA - KPI và mọi thuộc tính KPI (đơn vị, cách đo, chiều tốt, cộng dồn trong năm, target, Au | backend/tests/test_inc3_kpi.py, backend/tests/test_inc3_kra.py, e2e/test_inc3_library.py |
| BR-42.2 | INC-3 | KPI nằm trong template Published thì không Inactive được, không sửa target, cách đo, chiều tốt, cộng | backend/tests/test_inc3_kpi.py, backend/tests/test_inc3_kra.py |
| BR-42.3 | INC-3 | Cộng dồn trong năm = Y chỉ đặt được với KPI cách đo Percentage; KPI Number luôn là N, lưu Y thì bị c | backend/tests/test_inc3_kpi.py |
| BR-42.4 | INC-3 | Chiều tốt Lower (càng thấp càng tốt) chỉ đặt được với KPI cách đo Percentage (progress = target ÷ ac | backend/tests/test_inc3_kpi.py |
| BR-43.1 | INC-6 | Hạn tự đánh giá Mid-Year 20/06 và hạn L1 đánh giá 15/07 là hạn để nhắc (lịch ở 8.4); nhân viên và L1 | backend/tests/test_inc6_close.py, backend/tests/test_inc6_self_rating.py |
| BR-43.2 | INC-6 | L1 đánh giá Mid-Year sau khi nhân viên đã Submit tự đánh giá Mid-Year. | backend/tests/test_inc6_l1_rating.py |
| BR-43.3 | INC-6 | Hết 31/07 hệ thống tự đóng Mid-Year: rating khóa; goal sheet ở Assigned, Goal Submitted, MY Self-Rat | backend/tests/test_inc6_close.py, backend/tests/test_inc6_cr025_summary_rules.py |
| BR-43.4 | INC-6 | Thiếu self rating hoặc L1 rating Mid-Year thì gắn cờ 'Mid-Year chưa hoàn tất'. | backend/tests/test_inc6_close.py |
| BR-43.6 | INC-6 | Hết 31/07, goal sheet còn Assigned (chưa nộp mục tiêu) thì hệ thống nộp mục tiêu thay nhân viên, dùn | backend/tests/test_inc6_close.py |
| BR-43.5 | INC-7 | Cờ 'Mid-Year chưa hoàn tất' không chặn Year-End: người đó tự đánh giá và được đánh giá Year-End bình | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_self_rating.py |
| BR-44.1 | INC-7 | Hạn L1 đánh giá Year-End 30/11; tới hết hạn đánh giá tối đa của policy (POL-2026: 15/12/2026) L1 vẫn | backend/tests/test_inc7_l1_late_backup.py, backend/tests/test_inc7_l1_rating.py |
| BR-44.2 | INC-7 | Hệ thống chỉ báo hạn và nhắc (L1, kèm báo Campus HR) theo lịch ở 8.4; không tự đánh giá thay. | backend/tests/test_inc7_l1_late_backup.py |
| BR-44.3 | INC-7 | Quá hạn tối đa mà L1 chưa Submit: khóa phần đánh giá, goal sheet sang YE Manager-Missing, cờ 'Thiếu  | backend/tests/test_inc7_cr031_steps.py, backend/tests/test_inc7_l1_late_backup.py |
| BR-44.4 | INC-8 | Người được L1 đánh giá trễ vào pool khi L1 Submit; mức gợi ý của pool tính lại; pool đã có mức chuẩn | backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_late_leave.py, e2e/test_inc8_cr033_ui.py |
| BR-44.5 | INC-8 | Corporate HR publish một pool khi mọi người trong pool đã có L1 rating hoặc đã qua hạn đánh giá tối  | backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_cr034_settings.py, backend/tests/test_inc8_late_leave.py, backend/tests/test_inc8_publish.py, e2e/test_inc8_cr033_ui.py |
| BR-44.6 | INC-8 | Sau publish, nhân viên YE Manager-Missing thấy 'Chưa có kết quả: thiếu L1 rating' ở menu 6. | backend/tests/test_inc8_publish.py, backend/tests/test_inc8_visibility.py |
| BR-45.1 | INC-1 | Mỗi nhân viên có thể có một backup resource, dữ liệu từ HRMS, PMS chỉ đọc, không có chức năng gán; b | backend/tests/test_inc1_hrms.py, backend/tests/test_inc1_org_structure.py |
| BR-45.2 | INC-6 | L1 Inactive mà chưa có người thay: backup resource của L1 làm thay mọi việc Mid-Year của L1 với các  | backend/tests/test_inc6_backup.py, backend/tests/test_inc6_cr025_summary_rules.py |
| BR-45.3 | INC-7 | Như BR-45.2 ở Year-End, kể cả bản L1 đang đánh giá dở và trao đổi với HR. | backend/tests/test_inc7_l1_late_backup.py |
| BR-45.4 | INC-6 | Backup phải có tài khoản PMS và không đánh giá goal sheet của chính mình; không có backup dùng được  | backend/tests/test_inc6_backup.py |
| BR-45.5 | INC-9 | Goal sheet không có backup dùng được hiện 'chưa có người đánh giá' ở D1. | backend/tests/test_inc9_dashboard.py |
| BR-45.6 | INC-7 | Year-End: HRMS đổi Reports To sang L1 mới thì backup thôi quyền, L1 mới làm tiếp. | backend/tests/test_inc7_l1_late_backup.py |
| BR-45.7 | INC-6 | Mid-Year: HRMS đổi Reports To sang L1 mới thì backup thôi quyền, L1 mới làm tiếp. | backend/tests/test_inc6_backup.py |
| BR-46.1 | INC-6 | Nhân viên (khi tự đánh giá ở menu 6) tải được file lên từng KPI, không bắt buộc, không ảnh hưởng điể | backend/tests/test_inc6_files.py |
| BR-46.1@INC-7 | INC-7 | Nhân viên (khi tự đánh giá ở menu 6) tải được file lên từng KPI, không bắt buộc, không ảnh hưởng điể | backend/tests/test_inc7_self_view_files.py |
| BR-46.2 | INC-6 | L1 hoặc người làm thay (khi đánh giá ở menu 5) tải được file lên từng KPI, không bắt buộc; thêm / xó | backend/tests/test_inc6_files.py |
| BR-46.2@INC-7 | INC-7 | L1 hoặc người làm thay (khi đánh giá ở menu 5) tải được file lên từng KPI, không bắt buộc; thêm / xó | backend/tests/test_inc7_l1_view_talk.py |
| BR-46.3 | INC-6 | Mỗi bên tối đa 5 file mỗi KPI mỗi đợt, mỗi file tối đa 5 MB; loại file: PDF, Word, Excel, PowerPoint | backend/tests/test_inc6_cr025_summary_rules.py, backend/tests/test_inc6_cr026_files.py, backend/tests/test_inc6_files.py |
| BR-46.3@INC-7 | INC-7 | Mỗi bên tối đa 5 file mỗi KPI mỗi đợt, mỗi file tối đa 5 MB; loại file: PDF, Word, Excel, PowerPoint | backend/tests/test_inc7_l1_view_talk.py |
| BR-46.4 | INC-6 | Ai thấy rating của bên nào thì thấy và tải về được file của bên đó: file của nhân viên theo self rat | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_files.py |
| BR-46.4@INC-7 | INC-7 | Ai thấy rating của bên nào thì thấy và tải về được file của bên đó: file của nhân viên theo self rat | backend/tests/test_inc7_l1_view_talk.py |
| BR-46.4@INC-8 | INC-8 | Ai thấy rating của bên nào thì thấy và tải về được file của bên đó: file của nhân viên theo self rat | backend/tests/test_inc8_visibility.py |
| BR-47.1 | INC-6 | Tab Tổng kết, 5 ô: nhân viên điền khi tự đánh giá; L1 hoặc người làm thay điền khi đánh giá. Mỗi bên | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr028_summary_required.py |
| BR-47.5 | INC-7 | Year-End dùng lại tab Tổng kết, ô thứ 5 tên là Kế hoạch năm tới; Submit Year-End (tự đánh giá và L1  | backend/tests/test_inc7_cr030_summary_required.py |
| BR-47.2 | INC-6 | File: phần Tổng kết của mỗi bên tải file theo BR-46.3: tối đa 5 file mỗi bên mỗi đợt, mỗi file tối đ | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr025_summary_rules.py |
| BR-47.3 | INC-6 | Lưu, khóa, ai thấy: lưu nháp được tới khi bên đó Submit; Submit hoặc qua ngày đóng Mid-Year thì khóa | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr025_summary_rules.py, backend/tests/test_inc6_cr029_result.py, e2e/test_inc6_cr029_result.py, e2e/test_inc6_cr029b_ui.py |
| BR-47.4 | INC-6 | Bảng kết quả: tab Tổng kết có bảng Kết quả Mid-Year, mỗi dòng một KRA, gồm trọng số KRA, mức KRA của | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr029_result.py, backend/tests/test_inc6_cr029c_formula.py, backend/tests/test_inc6_cr029c_zero_weight.py, e2e/test_inc6_cr029_result.py, e2e/test_inc6_cr029b_ui.py |
| TS-01.1 | P5 | Chạy trọn SP1 - SP8 cho EMP-022 (Cao Minh Quân), L1 EMP-020. → Goal sheet tới Published; điểm Year-E | - |
| TS-02.1 | P5 | Như TS-01 cho EMP-029 (La Thị Xuân), TPL-NAS; OPS-01 lấy từ helpdesk (giả lập). → Giao đúng TPL-NAS; | - |
| TS-03.1 | INC-3 | Tạo template mới với 3 KPI, lưu. → Template có rubric chung Default; mỗi KPI line có rubric 10 mức D | backend/tests/test_inc3_template.py, e2e/test_inc3_library.py |
| TS-04.1 | INC-3 | TPL-TCH, ACA-01: sửa description, lưu; Reset chỉ range; Reset cả hai. → Customized; reset range giữ  | backend/tests/test_inc3_rubric.py, e2e/test_inc3_library.py |
| TS-05.1 | INC-3 | TPL-AST: sửa rubric chung (nới range, tắt 1A), lưu. → ACA-02, COM-02, COM-03, VB-04 (còn Default) đổ | backend/tests/test_inc3_rubric_chung.py, e2e/test_inc3_library.py |
| TS-05.2 | INC-7 | Đánh giá một KPI của goal sheet TPL-AST. → Không chọn được 1A. | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_self_rating.py |
| TS-06.1 | INC-3 | Corporate HR lưu TPL-DRAFT (tổng KRA 80%) rồi bấm Publish. → Lưu Draft được; Publish bị chặn, báo tổ | backend/tests/test_inc3_publish.py, e2e/test_inc3_library.py |
| TS-06.2 | INC-4 | Campus HR C04 sửa TPL-AST: tổng KPI trong KRA-03 = 110%, bấm gửi duyệt. → Bị chặn; không tạo yêu cầu | backend/tests/test_inc4_proposal.py, e2e/test_inc4_campus.py |
| TS-07.1 | INC-4 | REQ-002 (C04, TPL-AST) bị từ chối kèm lý do; Campus HR sửa, gửi lại REQ-003; Corporate HR duyệt; Cam | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_review.py, e2e/test_inc4_campus.py |
| TS-08.1 | INC-5 | Campus HR C03, C05 bấm Apply ở 2.2; hệ thống chạy Automatically Assign Goal; Campus HR C03 giao lại  | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py, e2e/test_inc5_goals.py |
| TS-08.2 | INC-5 | Để goal sheet Exception của C05 qua hết 31/07 rồi thử giao. → Sau 31/07 không giao được nữa; goal sh | backend/tests/test_inc5_assign.py |
| TS-09.1 | INC-6 | C02: L1 EMP-037 comment ở ACA-01 và một comment chung cho EMP-039; nhân viên trả lời ở ACA-01; Campu | backend/tests/test_inc6_comments.py, e2e/test_inc6_cr028_ui.py, e2e/test_inc6_midyear.py |
| TS-09.2 | INC-6 | C02: nhân viên EMP-039 bấm Trả lời comment của L1 EMP-037 ở ACA-01 (tầng 1); L1 trả lời câu đó (tầng | backend/tests/test_inc6_cr025_replies.py, backend/tests/test_inc6_cr026_replies.py, e2e/test_inc6_cr025.py, e2e/test_inc6_cr026_comments.py |
| TS-09.3 | INC-6 | Campus HR C02 EMP-041 thả Thích lên comment của EMP-039, rồi đổi sang Hoan hô; EMP-039 thả Yêu thích | backend/tests/test_inc6_cr025_reactions.py, e2e/test_inc6_cr025.py |
| TS-09.4 | INC-6 | C02: L1 EMP-037 gửi ở ACA-01 một comment kèm 1 ảnh PNG và 1 file PDF; thử thêm file thứ 6, thử file  | backend/tests/test_inc6_cr026_files.py, e2e/test_inc6_cr026_comments.py |
| TS-10.1 | INC-7 | EMP-022 mở menu 6: COM-03 (Automation) đã đồng bộ 36 giờ ở ô Achievement (Emp.), COM-02 (Manual) nhậ | backend/tests/test_inc7_self_rating.py, e2e/test_inc7_cr030_ui.py, e2e/test_inc7_self_yearend.py |
| TS-10.2 | INC-7 | L1 EMP-020 mở menu 5: COM-03 đã có 36 giờ, COM-02 điền sẵn 95%; L1 sửa COM-02 thành 90%, đổi 4A → 3B | backend/tests/test_inc7_l1_rating.py, e2e/test_inc7_cr030_save.py, e2e/test_inc7_cr030_ui.py, e2e/test_inc7_l1_yearend.py |
| TS-11.1 | INC-7 | Default rubric: achievement đúng 100%, 100.5%, 130%. → 3A, 2B, 1A. | backend/tests/test_inc7_cr030_result.py, backend/tests/test_inc7_l1_score.py, backend/tests/test_inc7_self_rating.py, e2e/test_inc7_cr030_ui.py |
| TS-12.1 | INC-7 | Theo Sample_Calculation: đổi mức self chọn và mức L1 chọn để điểm tổng = 7.49 và 7.50. → 7.49 → 2B,  | backend/tests/test_inc7_l1_score.py |
| TS-13.1 | INC-8 | Calibration_Pool: xem gợi ý C01 -15%, C04 +15%; áp dụng; xem bell curve và cảnh báo lệch guideline c | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py, e2e/test_inc8_norm.py |
| TS-13.2 | INC-9 | Mở Overview và D7 trước và sau khi áp mức gợi ý cho 5 pool. → Cảnh báo tính trên cả chu kỳ, kèm số n | backend/tests/test_inc9_dashboard.py |
| TS-14.1 | INC-8 | Pool C01: vòng 1 -5% → vòng 2 -10%; chỉnh riêng EMP-022 về 0% kèm lý do; thử không ghi lý do. → Vòng | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py, e2e/test_inc8_norm.py |
| TS-15.1 | INC-8 | Pool C02 (gợi ý 0%): chọn No Change rồi publish. → Điểm sau = điểm trước; vẫn ghi Normalization Reco | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py |
| TS-16.1 | INC-1 | Corporate HR phụ trách C02 mở dữ liệu C04; người không có tài khoản thử đăng nhập. → Corporate HR xe | backend/tests/test_inc1_org_structure.py, backend/tests/test_inc1_seed_login.py, e2e/test_inc1_org.py |
| TS-17.1 | INC-7 | Theo Sample_Calculation: đổi mức self của ACA-01 từ 1B xuống 2A; đổi tỷ lệ self sang 0%. → Điểm KPI  | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_score.py |
| TS-18.1 | INC-7 | Campus HR EMP-027 gia hạn EMP-022 tới 04/11 kèm lý do, rồi gia hạn tiếp tới 06/11; thử gia hạn tới 0 | backend/tests/test_inc7_l1_rating.py, e2e/test_inc7_self_yearend.py |
| TS-18.2 | INC-8 | Chuẩn hóa pool C01 khi EMP-022 bị tính 5B phần self. → Điểm 5.634 của EMP-022 vẫn tính vào điểm trun | backend/tests/test_inc8_norm_oracle.py |
| TS-19.1 | INC-3 | Template mới: thêm KRA-07 không nhập trọng số; thêm OPS-03 vào KRA-07 không nhập trọng số; tạo KPI m | backend/tests/test_inc3_cr029c_weight_above_zero.py, backend/tests/test_inc3_template.py, e2e/test_inc3_library.py |
| TS-20.1 | INC-9 | Campus HR C02 EMP-041, L1 EMP-020, Employee EMP-022 mở Overview; từ thẻ, biểu đồ và danh sách 'Tất c | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| TS-21.1 | INC-2 | Campus HR C01 EMP-027 clone CYC-2025 thành CYC-2026 và kích hoạt. → Chốt POL-2026 (30 : 70), không d | backend/tests/test_inc2_cycle.py, e2e/test_inc2_config.py |
| TS-21.2 | INC-2 | Thử kích hoạt chu kỳ 2028 (chưa có policy). → Không kích hoạt được; Corporate HR nhận thông báo. | backend/tests/test_inc2_cycle.py, e2e/test_inc2_config.py |
| TS-21.3 | INC-5 | Sau khi chu kỳ đã giao mục tiêu: Corporate HR sửa số ngày khóa; Campus HR sửa ngày mở Mid-Year. → Cả | backend/tests/test_inc5_locks.py |
| TS-21.4 | INC-2 | Corporate HR EMP-011 sửa tỷ lệ trước 01/10 và sau 01/10 (đồng hồ demo). → Trước 01/10 sửa được, bắt  | backend/tests/test_inc2_policy_locks.py, e2e/test_inc2_config.py |
| TS-21.5 | INC-2 | Thử tắt POL-2026. → Bị chặn (còn chu kỳ chưa Closed đã chốt). | backend/tests/test_inc2_policy_locks.py, e2e/test_inc2_config.py |
| TS-22.1 | INC-8 | Corporate HR thử -15% cho pool C01 (chưa publish); Campus HR EMP-027, L1 EMP-020, Employee EMP-022 m | backend/tests/test_inc8_visibility.py |
| TS-23.1 | INC-2 | Corporate HR EMP-011 clone POL-2026 rồi bật bản clone; bật POL-2027 và POL-2027-C05; sửa POL-2027 th | backend/tests/test_inc2_policy.py, e2e/test_inc2_config.py |
| TS-24.1 | INC-4 | Dựng trạng thái 25/04/2026, REQ-005 của C03 đang chờ; Corporate HR EMP-011 revoke TPL-TCH; Campus HR | backend/tests/test_inc4_version.py, e2e/test_inc4_campus.py |
| TS-24.2 | INC-5 | Campus HR C01 thử Apply cho người mới; Corporate HR thử xóa TPL-TCH. → Apply bị chặn; goal sheet đã  | backend/tests/test_inc5_locks.py |
| TS-24.3 | INC-4 | Corporate HR sửa rubric ACA-02 rồi Publish TPL-TCH. → Thành v2; mọi campus về New. | backend/tests/test_inc4_version.py |
| TS-25.1 | INC-3 | TPL-DRAFT sửa trọng số KRA đủ 100%; Publish; Revoke ngay khi chưa giao cho ai; Xóa. → Publish được;  | backend/tests/test_inc3_publish.py, e2e/test_inc3_library.py |
| TS-26.1 | INC-4 | TPL-TCH v2 (đổi rubric ACA-02): C01 (Applied) chọn Theo; C02 (Applied, rubric COM-01 riêng) chọn The | backend/tests/test_inc4_version.py, e2e/test_inc4_campus.py |
| TS-27.1 | INC-5 | Dựng trạng thái 15/03/2026 (một số người C01 đã Submit goal TPL-NAS); Corporate HR publish TPL-NAS v | backend/tests/test_inc5_reapply.py, e2e/test_inc5_goals.py |
| TS-27.2 | INC-4 | C02 gửi yêu cầu giữ rubric OPS-01 cũ ngày 25/04, để chờ tới 02/05/2026. → Hệ thống tự Rejected ngày  | backend/tests/test_inc4_lock.py, backend/tests/test_inc4_seed.py |
| TS-27.3 | INC-4 | C03 thử Apply và thử gửi duyệt ngày 02/05/2026. → Bị chặn; bản đang dùng giữ v1 tới khi CYC-2026 Clo | backend/tests/test_inc4_lock.py |
| TS-28.1 | INC-7 | L1 EMP-020 nhận xét COM-02 của EMP-022 rồi Submit; Campus HR EMP-027 hỏi về COM-02; L1 trả lời; L1 t | backend/tests/test_inc7_l1_view_talk.py, e2e/test_inc7_l1_yearend.py |
| TS-28.2 | INC-8 | Sau publish, Employee EMP-022 mở tab Year-End. → Thấy nhận xét của L1 ở COM-02; không thấy đoạn trao | backend/tests/test_inc8_visibility.py, e2e/test_inc8_norm.py |
| TS-29.1 | INC-3 | Corporate HR sửa target ACA-01 (trong 4 template Published) từ 80 lên 85; thử Inactive ACA-01; Campu | backend/tests/test_inc3_kpi.py, e2e/test_inc3_library.py |
| TS-29.2 | INC-3 | Corporate HR tạo KPI mới cách đo Number, chọn Cộng dồn trong năm = Y rồi lưu. → Bị chặn khi lưu: chỉ | backend/tests/test_inc3_kpi.py, e2e/test_inc3_library.py |
| TS-29.3 | INC-3 | Corporate HR tạo KPI mới cách đo Number, chiều tốt Lower rồi lưu; đổi sang Percentage rồi lưu lại. → | backend/tests/test_inc3_kpi.py, e2e/test_inc3_library.py |
| TS-30.1 | INC-2 | POL-2027: Submit lại = 30 khi khóa = 30; tỷ lệ self 105%; khóa = 0; để trống hạn đánh giá tối đa của | backend/tests/test_inc2_policy.py, e2e/test_inc2_config.py |
| TS-31.1 | INC-6 | C02: EMP-038 không tự đánh giá Mid-Year; EMP-040 tự đánh giá 25/07, L1 EMP-037 đánh giá 30/07; C03:  | backend/tests/test_inc6_close.py, e2e/test_inc6_cr028b_ui.py, e2e/test_inc6_midyear.py |
| TS-31.2 | INC-7 | Ngày 01/10/2026 mở Year-End; EMP-038 (có cờ Mid-Year chưa hoàn tất) và EMP-040 tự đánh giá Year-End. | backend/tests/test_inc7_self_rating.py |
| TS-32.1 | INC-7 | C04: L1 EMP-056 chưa đánh giá tới 30/11; 10/12 Submit EMP-057, EMP-058; để EMP-059 tới hết 15/12/202 | backend/tests/test_inc7_l1_late_backup.py |
| TS-32.2 | INC-8 | Board pool C04 sau 10/12; Corporate HR thử publish pool C04 ngày 12/12 và 16/12; EMP-059 mở menu 6 s | backend/tests/test_inc8_late_leave.py, e2e/test_inc8_cr033_ui.py |
| TS-33.1 | INC-1 | Import HRMS giả lập: EMP-037 (L1 C02) sang Inactive, Reports To của EMP-038/039/040 chưa đổi; bấm và | backend/tests/test_inc1_hrms.py, e2e/test_inc1_org.py |
| TS-33.2 | INC-7 | Dựng trạng thái 05/11/2026 (L1 đã đánh giá dở 1 người); EMP-037 Inactive; backup EMP-036 mở menu 5,  | backend/tests/test_inc7_l1_late_backup.py |
| TS-33.3 | INC-7 | Biến thể: HRMS chuyển EMP-002 (backup của 5 Principal) sang Inactive, rồi chuyển Principal C02 EMP-0 | backend/tests/test_inc7_l1_late_backup.py |
| TS-33.4 | INC-9 | Biến thể trên, mở D1. → 3 goal sheet của EMP-037, EMP-041, EMP-076 hiện 'chưa có người đánh giá'. | backend/tests/test_inc9_dashboard.py |
| TS-34.1 | INC-7 | EMP-022 mở menu 6, tab Year-End: tải file PDF 1 MB lên ACA-01; thử tải file 6 MB, file .exe và file  | backend/tests/test_inc7_self_view_files.py, e2e/test_inc7_self_yearend.py |
| TS-34.2 | INC-7 | L1 EMP-020 mở menu 5: xem và tải về file của nhân viên, tải một file lên ACA-01, Submit, thử xóa fil | backend/tests/test_inc7_l1_view_talk.py |
| TS-34.3 | INC-8 | EMP-022 mở lại tab Year-End trước và sau publish. → Nhân viên chỉ thấy file của L1 sau publish. | backend/tests/test_inc8_visibility.py |
| TS-35.1 | INC-5 | HRMS đưa hồ sơ A vào PMS ngày 15/06; A mở menu 3, Submit mục tiêu ngày 20/06; HRMS đưa hồ sơ B vào n | backend/tests/test_inc5_joiner.py |
| TS-35.2 | INC-6 | A tự đánh giá Mid-Year, L1 đánh giá (trước khi hết 31/07). → Mid-Year của A làm như mọi người. | backend/tests/test_inc6_joiner_lists.py, e2e/test_inc6_midyear.py |
| TS-35.3 | INC-8 | Tới Year-End A tự đánh giá, L1 đánh giá; ngày 10/12 HRMS chuyển EMP-048 (đã có L1 rating Year-End, p | backend/tests/test_inc8_late_leave.py |
| TS-36.1 | INC-6 | Mid-Year: LMS đồng bộ 15 giờ cho COM-03 (cộng dồn, target 30) của EMP-022; EMP-022 nhập 80 cho ACA-0 | backend/tests/test_inc6_self_rating.py, e2e/test_inc6_cr025.py, e2e/test_inc6_cr026_drawer.py, e2e/test_inc6_cr028_ui.py, e2e/test_inc6_cr028b_ui.py, e2e/test_inc6_cr028c_ui.py, e2e/test_inc6_cr029b_ui.py, e2e/test_inc6_cr032_ui.py, e2e/test_inc6_midyear.py |
| TS-36.2 | INC-6 | L1 EMP-020 mở menu 5, sửa ô Achievement (Manager) của COM-03 thành 12 giờ. → 80%, nhãn 'Chưa đạt mốc | backend/tests/test_inc6_l1_rating.py, e2e/test_inc6_midyear.py |
| TS-36.3 | INC-7 | Year-End: COM-03 có 36 giờ. → So với target cả năm: 36 giờ = 120%, gợi ý 1B. | backend/tests/test_inc7_self_rating.py |
| TS-37.1 | INC-5 | EMP-027 mở menu 3; mở thẳng đường dẫn goal sheet của EMP-075. → Danh sách của EMP-027 không có goal  | backend/tests/test_inc5_scope.py, e2e/test_inc5_goals.py |
| TS-37.2 | INC-7 | EMP-027 mở thẳng đường dẫn goal sheet của EMP-075 và thử viết trao đổi Year-End; Corporate HR mở goa | backend/tests/test_inc7_l1_view_talk.py |
| TS-37.3 | INC-9 | EMP-027 và Corporate HR mở Dashboard, thẻ '% đã tự đánh giá Year-End' của C01. → Thẻ của Campus HR t | backend/tests/test_inc9_dashboard.py |
| TS-38.1 | INC-3 | Corporate HR EMP-004 bỏ trống Cơ sở áp dụng rồi bấm Publish; chọn lại C01, C03 rồi Publish. → Bỏ trố | backend/tests/test_inc3_cr018_applicable_campus.py |
| TS-38.2 | INC-4 | Campus HR C01 EMP-027 và Campus HR C02 EMP-041 mở menu 2.2; Corporate HR mở menu 2.2. → Campus HR C0 | backend/tests/test_inc4_cr018_applicable_campus.py, e2e/test_inc4_cr018.py |
| TS-39.1 | INC-4 | Corporate HR EMP-011 mở tab Yêu cầu sửa đổi rồi mở REQ-005; Campus HR C04 EMP-060 mở tab Yêu cầu sửa | backend/tests/test_inc4_cr018_requests.py, e2e/test_inc4_cr018.py |
| TS-39.2 | INC-4 | Corporate HR và Campus HR C02 EMP-041 mở tab History của TPL-TCH. → Corporate HR thấy dòng publish v | backend/tests/test_inc4_cr018_requests.py |
| TS-40.1 | INC-4 | Campus HR C02 kích hoạt CYC-2027; mở 2.2, chọn chu kỳ 2027, mở TPL-TCH, bấm Apply; chọn lại chu kỳ 2 | backend/tests/test_inc4_cr020_campus_cycle.py |
| TS-41.1 | INC-5 | Đẩy ngày tới 25/02/2026, Campus HR C03 mở chuông và 2.2; đẩy ngày tới 10/05/2026 (sau ngày khóa 02/0 | backend/tests/test_inc5_cr020_review.py |
| TS-42.1 | INC-6 | C01: EMP-022 mở menu 6, tab Mid-Year, tab Tổng kết: điền Thành tích nổi bật và Kế hoạch nửa cuối năm | backend/tests/test_inc6_cr025_summary.py, e2e/test_inc6_cr025.py, e2e/test_inc6_cr028_ui.py |
| TS-42.2 | INC-6 | L1 EMP-020 điền đủ 5 ô cho EMP-022 rồi Submit đánh giá Mid-Year; EMP-022 và Campus HR C01 EMP-027 mở | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr029_result.py |
| DR-18 | INC-7 | Hai ô achievement trên mỗi KPI, Mid-Year làm giống Year-End: hệ thống gợi ý mức cho từng bên ở mọi K | backend/tests/test_inc7_l1_rating.py |
| DR-01 | INC-1 | Ở màn hình Org Structure, bấm 'Show details' một department thì mở organization chart của department | backend/tests/test_inc1_org_structure.py, e2e/test_inc1_org.py |
| DR-02 | INC-2 | Nếu ngày khóa rơi vào hoặc trước hạn nộp mục tiêu thì chu kỳ không còn cửa sổ điều chỉnh sau hạn nộp | backend/tests/test_inc2_cycle.py |
| DR-15 | INC-2 | Mã policy không trùng (kiểm khi lưu). | backend/tests/test_inc2_cr009_codes_and_cycles.py |
| DR-16 | INC-2 | Policy dùng chung cho nhiều campus: chỉ cần một chu kỳ đã chốt tới mốc đó là field bị khóa. | backend/tests/test_inc2_policy_locks.py |
| DR-03 | INC-3 | Cho lưu khi tổng trọng số khác 100%, nhưng khóa nút Publish; hiện tổng KRA của template và tổng KPI  | backend/tests/test_inc3_template.py |
| DR-04 | INC-3 | Campus không thấy template Draft. | backend/tests/test_inc3_publish.py |
| DR-04@INC-4 | INC-4 | Campus không thấy template Draft. | backend/tests/test_inc4_proposal.py |
| DR-05 | INC-3 | Hai người cùng sửa một bản: mỗi lần lưu tăng số version của bản ghi; người lưu sau được báo và phải  | backend/tests/test_inc3_template.py |
| DR-05@INC-4 | INC-4 | Hai người cùng sửa một bản: mỗi lần lưu tăng số version của bản ghi; người lưu sau được báo và phải  | backend/tests/test_inc4_proposal.py |
| DR-06 | INC-4 | Hai Corporate HR cùng duyệt một yêu cầu: người bấm trước được ghi nhận; người sau thấy 'đã được xử l | backend/tests/test_inc4_review.py, backend/tests/test_inc4_review_fixes.py |
| DR-07 | INC-4 | Apply nguyên bản gốc: phần riêng cũ của campus (nếu có) thôi hiệu lực, lịch sử vẫn giữ. | backend/tests/test_inc4_version.py |
| DR-08 | INC-5 | Áp lại xong, hệ thống báo nhân viên và L1. | backend/tests/test_inc5_reapply.py |
| DR-09 | INC-5 | Người được giao sau khi bản đang dùng đổi (nhân viên mới vào) nhận luôn bản mới; từ ngày khóa, versi | backend/tests/test_inc5_joiner.py |
| DR-10 | INC-3 | KRA và KPI không được trọng số 0%: nhập 0% bị chặn khi lưu (vd C01 sửa VB-02 trong TPL-TCH về 0%, ho | backend/tests/test_inc3_cr029c_weight_above_zero.py |
| DR-11 | INC-7 | Self rating Year-End đã Submit thì khóa; L1 không sửa được self rating. | backend/tests/test_inc7_self_rating.py |
| DR-12 | INC-7 | Hiện cả mức gợi ý và mức L1 chọn, để Corporate HR thấy chỗ L1 đổi. | backend/tests/test_inc7_l1_rating.py |
| DR-13 | INC-8 | Người bị tính 5B phần self có cờ 'Thiếu self-rating' trên Calibration Board. | backend/tests/test_inc8_board_api.py |
| DR-14 | INC-9 | Sau publish, Dashboard của Campus HR và L1 hiện cả điểm trước và sau chuẩn hóa, ghi rõ nhãn. | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| DR-19 | INC-5 | Đổi cờ PMS eligible chỉ ảnh hưởng lần giao mục tiêu sau; goal sheet đã giao giữ nguyên. | backend/tests/test_inc5_seed_roles.py |
| DR-20 | INC-3 | Danh sách chức danh áp dụng và Cơ sở áp dụng lưu ở template bản gốc (Corporate HR sửa ở 2.2); cùng c | backend/tests/test_inc3_cr018_applicable_campus.py, backend/tests/test_inc3_seed.py |
| DR-20@INC-5 | INC-5 | Danh sách chức danh áp dụng và Cơ sở áp dụng lưu ở template bản gốc (Corporate HR sửa ở 2.2); cùng c | backend/tests/test_inc5_assign.py |
| DR-21 | INC-2 | Mốc 'từ ngày' trong bảng mốc chỉ là mốc kế hoạch; hệ thống chỉ chặn / chuyển giai đoạn ở ngày có tro | backend/tests/test_inc2_cycle_jobs.py |
| DR-21@INC-6 | INC-6 | Mốc 'từ ngày' trong bảng mốc chỉ là mốc kế hoạch; hệ thống chỉ chặn / chuyển giai đoạn ở ngày có tro | backend/tests/test_inc6_self_rating.py |
| DR-21@INC-7 | INC-7 | Mốc 'từ ngày' trong bảng mốc chỉ là mốc kế hoạch; hệ thống chỉ chặn / chuyển giai đoạn ở ngày có tro | backend/tests/test_inc7_self_rating.py |
| DR-22 | INC-7 | Chọn khác mức hệ thống gợi ý thì bắt buộc nhận xét (L1 và nhân viên); nhận xét của nhân viên lưu cùn | backend/tests/test_inc7_l1_rating.py |
| DR-23 | INC-8 | Normalization Record sang Confirmed khi Corporate HR publish pool; không có nút riêng. | backend/tests/test_inc8_publish.py |
| DR-24 | INC-5 | Goal sheet Exception chỉ giao được tới hết ngày đóng Mid-Year (31/07); sau đó giữ Exception, không đ | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_review.py |
| DR-25 | INC-8 | L1 đánh giá trễ khi pool đã có mức: người mới ở Pre-Normalized, không tự nhận mức; Corporate HR áp m | backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_late_leave.py, e2e/test_inc8_cr033_ui.py |
| DR-26 | INC-8 | Báo Corporate HR bắt đầu chuẩn hóa một lần ngày 01/12; L1 Submit trễ sau ngày đó thì báo có người mớ | backend/tests/test_inc8_late_leave.py |
| DR-26@INC-2 | INC-2 | Báo Corporate HR bắt đầu chuẩn hóa một lần ngày 01/12; L1 Submit trễ sau ngày đó thì báo có người mớ | backend/tests/test_inc2_cycle_jobs.py |
| DR-27 | INC-7 | Mức đã tắt Enable Rating thì nhân viên cũng không chọn được khi tự đánh giá. | backend/tests/test_inc7_self_rating.py |
| DR-28 | INC-8 | Mức gợi ý rơi đúng giữa hai bước 5% thì làm tròn ra xa 0 (-7.5% thành -10%). | backend/tests/test_inc8_norm_oracle.py |
| DR-29 | INC-5 | Campus HR với goal sheet của chính mình chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả  | backend/tests/test_inc5_scope.py |
| DR-29@INC-7 | INC-7 | Campus HR với goal sheet của chính mình chỉ có quyền Employee; goal sheet của Campus HR khác (kể cả  | backend/tests/test_inc7_l1_view_talk.py, backend/tests/test_inc7_self_extend_missing.py |
| DR-30 | INC-7 | Gia hạn tự đánh giá chỉ trước khi hạn hiện tại qua; nhiều lần được nếu tổng không quá số ngày tối đa | backend/tests/test_inc7_self_extend_missing.py |
| DR-31 | INC-8 | Goal sheet đã Published giữ L1 lúc publish; L1 hiện tại vẫn xem D9 (lịch sử) của direct report hiện  | backend/tests/test_inc8_publish.py |
| DR-31@INC-9 | INC-9 | Goal sheet đã Published giữ L1 lúc publish; L1 hiện tại vẫn xem D9 (lịch sử) của direct report hiện  | backend/tests/test_inc9_dashboard.py |
| DR-32 | INC-1 | Tài khoản chưa có role thấy 1.1 (ghi 'chưa có việc') và 7.1. | backend/tests/test_inc1_cr023_designations.py, backend/tests/test_inc1_seed_login.py |
| DR-33 | INC-2 | Danh mục thông báo 8.4: 23 loại mẫu (v19 thêm Nhắc nộp mục tiêu GOAL_SUBMIT_REMINDER và Yêu cầu được | backend/tests/test_inc2_notification.py, e2e/test_inc2_config.py |
| DR-34 | INC-9 | Chu kỳ 2025 là chu kỳ đã Closed (POL-2025, tỷ lệ 20 : 80): cùng 43 người được đánh giá và bộ KRA - K | backend/tests/test_inc9_dashboard.py |
| DR-35 | INC-7 | KPI càng thấp càng tốt mà achievement = 0: gợi ý mức cao nhất đang bật của rubric; nhân viên và L1 v | backend/tests/test_inc7_l1_rating.py |
| DR-36 | INC-5 | Người nhiều role: menu 3 là một danh sách gộp có bộ lọc 'Quan hệ' (Của tôi / Direct report / Campus  | backend/tests/test_inc5_cr022_list.py, backend/tests/test_inc5_g45_fixes.py, backend/tests/test_inc5_scope.py, e2e/test_inc5_goals.py |
| DR-36@INC-9 | INC-9 | Người nhiều role: menu 3 là một danh sách gộp có bộ lọc 'Quan hệ' (Của tôi / Direct report / Campus  | backend/tests/test_inc9_dashboard.py |
| DR-37 | INC-1 | Employee Directory: Corporate HR, Campus HR thấy cả người đã nghỉ việc (lọc theo trạng thái, mặc địn | backend/tests/test_inc1_directory.py, backend/tests/test_inc1_scope_hq.py, e2e/test_inc1_cr008_ui.py |
| DR-38 | INC-1 | Ở 7.2, cột Reports To của Corporate HR / Campus HR ghi tên L1 đã nghỉ kèm '(đã nghỉ)' và backup đang | backend/tests/test_inc1_hrms.py, e2e/test_inc1_org.py |
| DR-39 | INC-1 | 8 chức danh chỉ có ở HQ (DES-DACA, DES-HRD, DES-DOPS, DES-DMKT, DES-CHRM, DES-CHRE, DES-FC, DES-FINS | backend/tests/test_inc1_cr023_designations.py, backend/tests/test_inc1_seed_login.py |
| DR-40 | INC-1 | Mỗi campus có 2 - 3 Campus HR (C01: 3, C02 - C05: 2); ai cũng có đủ quyền Campus HR của campus mình; | backend/tests/test_inc1_seed_login.py |
| DR-40@INC-5 | INC-5 | Mỗi campus có 2 - 3 Campus HR (C01: 3, C02 - C05: 2); ai cũng có đủ quyền Campus HR của campus mình; | backend/tests/test_inc5_scope.py |
| DR-40@INC-7 | INC-7 | Mỗi campus có 2 - 3 Campus HR (C01: 3, C02 - C05: 2); ai cũng có đủ quyền Campus HR của campus mình; | backend/tests/test_inc7_l1_view_talk.py |
| DR-41 | INC-2 | Mỗi campus mỗi năm chỉ chạy một chu kỳ: campus đã có chu kỳ từ Active tới Published (chưa Closed) th | backend/tests/test_inc2_cycle.py |
| DR-42 | INC-2 | Sửa chu kỳ: Draft sửa tên và các mốc (trong năm của chu kỳ); từ Active chỉ tên và ngày mở Mid-Year,  | backend/tests/test_inc2_cr009_codes_and_cycles.py, backend/tests/test_inc2_cycle.py |
| DR-42@INC-5 | INC-5 | Sửa chu kỳ: Draft sửa tên và các mốc (trong năm của chu kỳ); từ Active chỉ tên và ngày mở Mid-Year,  | backend/tests/test_inc5_locks.py |
| DR-43 | INC-2 | Thông báo chưa có policy để kích hoạt chu kỳ và thông báo bắt đầu chuẩn hóa gửi Corporate HR có camp | backend/tests/test_inc2_cr009_codes_and_cycles.py, backend/tests/test_inc2_cycle.py, backend/tests/test_inc2_cycle_jobs.py |
| DR-43@INC-8 | INC-8 | Thông báo chưa có policy để kích hoạt chu kỳ và thông báo bắt đầu chuẩn hóa gửi Corporate HR có camp | backend/tests/test_inc8_late_leave.py |
| DR-44 | INC-2 | Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (P | backend/tests/test_inc2_cr009_codes_and_cycles.py, e2e/test_inc2_config.py |
| DR-44@INC-3 | INC-3 | Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (P | backend/tests/test_inc3_kpi.py |
| DR-44@INC-4 | INC-4 | Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (P | backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_seed.py |
| DR-44@INC-5 | INC-5 | Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (P | backend/tests/test_inc5_seed_roles.py |
| DR-45 | INC-2 | Corporate HR tạo, clone, sửa, kích hoạt chu kỳ của mọi campus (tạo mới thì chọn campus, clone thì th | backend/tests/test_inc2_cr009_codes_and_cycles.py, e2e/test_inc2_config.py |
| DR-46 | INC-1 | Ở 8.3 Campus HR xem và quản lý tài khoản của nhân viên campus mình: tạo, gán / bỏ role Campus HR, kh | backend/tests/test_inc1_cr010_campus_hr_access.py, e2e/test_inc1_cr010_access_form.py |
| DR-47 | INC-3 | Template có rubric chung do hệ thống sinh lúc tạo template (thang 10 mức); rubric từng KPI lấy từ ru | backend/tests/test_inc3_rubric_chung.py |
| DR-47@INC-4 | INC-4 | Template có rubric chung do hệ thống sinh lúc tạo template (thang 10 mức); rubric từng KPI lấy từ ru | backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review_fixes.py |
| DR-48 | INC-3 | Chiều tốt của KPI: Higher (càng cao càng tốt) hoặc Lower (càng thấp càng tốt). Lower chỉ đặt được vớ | backend/tests/test_inc3_kpi.py |
| DR-50 | INC-4 | Danh sách 2.2 có tab Template và Yêu cầu sửa đổi cho Corporate HR (mọi campus) và Campus HR (campus  | backend/tests/test_inc4_cr018_requests.py |
| DR-51 | INC-4 | Tab History của template: Corporate HR thấy thay đổi của bản gốc (version, publish, revoke); Campus  | backend/tests/test_inc4_cr018_requests.py |
| DR-52 | INC-5 | Chức danh cấp lãnh đạo có PMS eligible = N và không thuộc template nào: Principal, Vice Principal (A | backend/tests/test_inc5_cr022_list.py |
| DR-52@INC-1 | INC-1 | Chức danh cấp lãnh đạo có PMS eligible = N và không thuộc template nào: Principal, Vice Principal (A | backend/tests/test_inc1_cr023_designations.py |
| PM-01 | INC-1 | Xem org structure / organization chart / Nền / CHR: R/all, CAHR: R/all tổng quan; org chart theo ngư | backend/tests/test_inc1_org_structure.py, backend/tests/test_inc1_scope_hq.py |
| PM-02 | INC-1 | Xem hồ sơ nhân viên, department, designation (dữ liệu từ HRMS, PMS chỉ xem) / Nền / CHR: R/all cả ng | backend/tests/test_inc1_directory.py, backend/tests/test_inc1_org_structure.py, backend/tests/test_inc1_scope_hq.py, e2e/test_inc1_cr008_ui.py, e2e/test_inc1_org.py |
| PM-03 | INC-1 | Quản lý tài khoản, gán role, gán campus phụ trách / Nền / CHR: CRU/all, CAHR: CRU/campus, SYS: X | backend/tests/test_inc1_access.py, backend/tests/test_inc1_access_guards.py, backend/tests/test_inc1_cr010_campus_hr_access.py, backend/tests/test_inc1_directory.py, e2e/test_inc1_cr010_access_form.py |
| PM-04 | INC-3 | Quản lý KRA - KPI library (kèm target, cách đo, Auto Rating) / SP1 / CHR: CRU/all, CAHR: R/all | backend/tests/test_inc3_kpi.py |
| PM-05 | INC-3 | Tạo template, trọng số KRA và KPI trong KRA; lưu Draft; publish / SP1 / CHR: CRUA/all, CAHR: R/all | backend/tests/test_inc3_template.py, e2e/test_inc3_cr022_ui.py, e2e/test_inc3_library.py |
| PM-06 | INC-3 | Revoke template, sửa khi Revoked, publish lại (version mới), xóa khi chưa có dữ liệu / SP1 / CHR: X/ | backend/tests/test_inc3_publish.py |
| PM-07 | INC-3 | Sinh rubric chung của template và default rubric cho KPI line / SP1 / SYS: X | backend/tests/test_inc3_template.py |
| PM-08 | INC-3 | Sửa rubric (rubric chung của template hoặc từng KPI), Reset To Default / SP1 / CHR: U/all | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| PM-09 | INC-2 | Tạo / clone / kích hoạt appraisal cycle / SP2 / CHR: CRU/all, CAHR: CRU/campus, SYS: X | backend/tests/test_inc2_cr009_codes_and_cycles.py, backend/tests/test_inc2_cycle.py, backend/tests/test_inc2_policy_locks.py |
| PM-10 | INC-2 | Appraisal Policy: tạo / sửa / clone / bật tắt (menu 8.1) / SP2 / CHR: CRU/all, CAHR: R/campus, L1: R | backend/tests/test_inc2_policy.py |
| PM-10@INC-7 | INC-7 | Appraisal Policy: tạo / sửa / clone / bật tắt (menu 8.1) / SP2 / CHR: CRU/all, CAHR: R/campus, L1: R | backend/tests/test_inc7_self_rating.py |
| PM-11 | INC-4 | Đề xuất chọn / bỏ / thêm KRA - KPI, trọng số, rubric cho campus; gửi duyệt; Withdraw / SP2 / CHR: R/ | backend/tests/test_inc4_proposal.py, backend/tests/test_inc4_review.py, backend/tests/test_inc4_seed.py |
| PM-12 | INC-4 | Duyệt / từ chối yêu cầu của campus / SP2 / CHR: A/all, CAHR: R/campus | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_review.py, backend/tests/test_inc4_seed.py |
| PM-13 | INC-5 | Apply template (bản đang dùng của campus) cho nhân viên / SP2 / CHR: R/all, CAHR: X/campus | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py |
| PM-14 | INC-5 | Áp lại mọi goal sheet của template khi bản đang dùng của campus đổi (trong cửa sổ điều chỉnh) / SP2, | backend/tests/test_inc5_reapply.py |
| PM-15 | INC-5 | Giao mục tiêu tự động / SP3 / CAHR: R/campus, SYS: X | backend/tests/test_inc5_assign.py |
| PM-16 | INC-5 | Giao lại mục tiêu thủ công (tới hết 31/07) / SP3 / CHR: X/all (goal sheet của Campus HR), CAHR: X/ca | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py, backend/tests/test_inc5_cr020_review.py, backend/tests/test_inc5_scope.py |
| PM-17 | INC-5 | Xem mục tiêu và rubric; nộp mục tiêu / SP4 / CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus H | backend/tests/test_inc5_scope.py, backend/tests/test_inc5_submit.py |
| PM-18 | INC-6 | Tự đánh giá (Mid-Year, Year-End): nhập Achievement (Emp.), chọn mức, ghi nhận xét; điền phần Tổng kế | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr025_summary_rules.py, backend/tests/test_inc6_cr028_summary_required.py, backend/tests/test_inc6_joiner_lists.py, backend/tests/test_inc6_self_rating.py |
| PM-18@INC-7 | INC-7 | Tự đánh giá (Mid-Year, Year-End): nhập Achievement (Emp.), chọn mức, ghi nhận xét; điền phần Tổng kế | backend/tests/test_inc7_self_rating.py |
| PM-19 | INC-6 | Xem tự đánh giá của nhân viên / SP5, SP7 / CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR) | backend/tests/test_inc6_joiner_lists.py, backend/tests/test_inc6_l1_rating.py |
| PM-19@INC-7 | INC-7 | Xem tự đánh giá của nhân viên / SP5, SP7 / CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR) | backend/tests/test_inc7_cr030_summary_required.py, backend/tests/test_inc7_self_view_files.py |
| PM-20 | INC-6 | Comment Mid-Year (chung và trên từng KPI), trả lời, kèm file, thả cảm xúc / SP5, SP6 / CHR: CR/all,  | backend/tests/test_inc6_comments.py, backend/tests/test_inc6_cr025_reactions.py, backend/tests/test_inc6_cr025_replies.py, backend/tests/test_inc6_cr026_files.py, backend/tests/test_inc6_cr026_replies.py |
| PM-21 | INC-7 | Nhận xét của L1 trên từng KPI (Year-End) / SP7 / CHR: R/all, CAHR: R/campus (trừ goal sheet của Camp | backend/tests/test_inc7_cr030_summary_required.py, backend/tests/test_inc7_l1_rating.py |
| PM-21@INC-8 | INC-8 | Nhận xét của L1 trên từng KPI (Year-End) / SP7 / CHR: R/all, CAHR: R/campus (trừ goal sheet của Camp | backend/tests/test_inc8_visibility.py |
| PM-22 | INC-7 | Trao đổi Year-End nội bộ L1 ↔ HR / SP7, SP8 / CHR: CR/all, CAHR: CR/campus (trừ goal sheet của Campu | backend/tests/test_inc7_l1_view_talk.py |
| PM-23 | INC-7 | Gia hạn tự đánh giá Year-End (tối đa số ngày làm việc của Appraisal Policy) / SP7 / CHR: RX/all (X c | backend/tests/test_inc7_self_extend_missing.py |
| PM-24 | INC-7 | Khóa tự đánh giá quá hạn, ghi 5B phần self / SP7 / SYS: X | backend/tests/test_inc7_self_extend_missing.py |
| PM-25 | INC-6 | Tự đóng Mid-Year hết 31/07, gắn cờ "Mid-Year chưa hoàn tất" / SP5, SP6 / SYS: X | backend/tests/test_inc6_close.py |
| PM-26 | INC-7 | Khóa phần đánh giá của L1 quá hạn đánh giá tối đa / SP7 / SYS: X | backend/tests/test_inc7_l1_late_backup.py |
| PM-27 | INC-6 | Làm thay L1 đã nghỉ việc (backup resource) / SP5 - SP7 / CHR: R/all, CAHR: R/campus (trừ goal sheet  | backend/tests/test_inc6_backup.py, backend/tests/test_inc6_cr025_summary_rules.py |
| PM-27@INC-7 | INC-7 | Làm thay L1 đã nghỉ việc (backup resource) / SP5 - SP7 / CHR: R/all, CAHR: R/campus (trừ goal sheet  | backend/tests/test_inc7_l1_late_backup.py |
| PM-28 | INC-6 | Nhập / sửa Achievement (Manager), chọn mức điểm KPI; điền phần Tổng kết Mid-Year / SP6, SP7 / L1: CU | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr025_summary_rules.py, backend/tests/test_inc6_cr028_summary_required.py, backend/tests/test_inc6_l1_rating.py |
| PM-28@INC-7 | INC-7 | Nhập / sửa Achievement (Manager), chọn mức điểm KPI; điền phần Tổng kết Mid-Year / SP6, SP7 / L1: CU | backend/tests/test_inc7_l1_rating.py |
| PM-29 | INC-7 | Đồng bộ achievement vào hai ô, gợi ý mức (Auto Rating = On) / SP5 - SP7 / L1: R/team, EMP: R/self, S | backend/tests/test_inc7_self_rating.py |
| PM-29@INC-6 | INC-6 | Đồng bộ achievement vào hai ô, gợi ý mức (Auto Rating = On) / SP5 - SP7 / L1: R/team, EMP: R/self, S | backend/tests/test_inc6_self_rating.py |
| PM-30 | INC-8 | Tính điểm trước / sau chuẩn hóa, gợi ý mức chuẩn hóa / SP8 / CHR: R/all, SYS: X | backend/tests/test_inc8_board_oracle.py, backend/tests/test_inc8_norm_oracle.py, backend/tests/test_inc8_visibility.py |
| PM-30@INC-7 | INC-7 | Tính điểm trước / sau chuẩn hóa, gợi ý mức chuẩn hóa / SP8 / CHR: R/all, SYS: X | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_score.py |
| PM-31 | INC-7 | Xem L1 rating đã Submit và điểm Year-End trước chuẩn hóa / SP7, SP8 / CHR: R/all, CAHR: R/campus (tr | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_view_talk.py |
| PM-31@INC-8 | INC-8 | Xem L1 rating đã Submit và điểm Year-End trước chuẩn hóa / SP7, SP8 / CHR: R/all, CAHR: R/campus (tr | backend/tests/test_inc8_visibility.py |
| PM-32 | INC-8 | Calibration Board (bell curve, pool, mức gợi ý, Post Norm) trước publish / SP8 / CHR: RU/all | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_board_oracle.py |
| PM-33 | INC-8 | Chuẩn hóa (Scale Up / No Change / Scale Down) / SP8 / CHR: X/all | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_board_oracle.py, e2e/test_inc8_cr034_ui.py |
| PM-34 | INC-8 | Công bố điểm cuối cùng / SP8 / CHR: X/all | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_cr033_publish.py, backend/tests/test_inc8_cr034_settings.py, backend/tests/test_inc8_publish.py, e2e/test_inc8_cr033_ui.py, e2e/test_inc8_cr034_ui.py |
| PM-35 | INC-8 | Xem điểm cuối cùng / SP8 / CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team, EM | backend/tests/test_inc8_visibility.py |
| PM-35@INC-9 | INC-9 | Xem điểm cuối cùng / SP8 / CHR: R/all, CAHR: R/campus (trừ goal sheet của Campus HR), L1: R/team, EM | backend/tests/test_inc9_dashboard.py |
| PM-36 | INC-8 | Cấu hình guideline distribution, mức chuẩn hóa / SP8 / CHR: CRU/all | backend/tests/test_inc8_board_api.py, backend/tests/test_inc8_cr034_settings.py, e2e/test_inc8_cr033_ui.py, e2e/test_inc8_cr034_ui.py |
| PM-37 | INC-9 | Xem Dashboard Overview và trang báo cáo D1 - D10 / Tất cả / CHR: R/all, CAHR: R/campus (trừ goal she | backend/tests/test_inc9_dashboard.py |
| PM-38 | INC-2 | Cấu hình thông báo (menu 8.4: loại, mẫu nội dung, lịch nhắc hạn) / Tất cả / CHR: CRU/all, CAHR: R/al | backend/tests/test_inc2_notification.py, e2e/test_inc2_config.py |
| PM-39 | P3 | Gửi thông báo / Tất cả / SYS: X | backend/tests/test_p3_core.py |
| PM-40 | INC-1 | Bật / tắt PMS eligible của designation (menu 7.1, tab Designation) / SP3 / CHR: U/all, CAHR: R/all | backend/tests/test_inc1_access.py |
| PM-41 | INC-8 | Đóng chu kỳ (Published → Closed, menu 8.2) khi mọi pool của chu kỳ đã publish / SP8 / CHR: X/all, CA | backend/tests/test_inc8_publish.py |
| PM-42 | INC-6 | Tải / xóa tài liệu trên KPI hoặc phần Tổng kết khi tự đánh giá (BR-46, BR-47) / SP5, SP7 / EMP: CU/s | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr025_summary_rules.py, backend/tests/test_inc6_files.py |
| PM-42@INC-7 | INC-7 | Tải / xóa tài liệu trên KPI hoặc phần Tổng kết khi tự đánh giá (BR-46, BR-47) / SP5, SP7 / EMP: CU/s | backend/tests/test_inc7_self_view_files.py |
| PM-43 | INC-6 | Tải / xóa tài liệu trên KPI hoặc phần Tổng kết khi đánh giá (BR-46, BR-47) / SP6, SP7 / L1: CU/team  | backend/tests/test_inc6_cr025_summary.py, backend/tests/test_inc6_cr025_summary_rules.py, backend/tests/test_inc6_files.py |
| PM-43@INC-7 | INC-7 | Tải / xóa tài liệu trên KPI hoặc phần Tổng kết khi đánh giá (BR-46, BR-47) / SP6, SP7 / L1: CU/team  | backend/tests/test_inc7_l1_view_talk.py |
| PM-44 | INC-6 | Xem, tải về tài liệu trên KPI (BR-46) / SP5 - SP8 / CHR: R/all (file của bên nào thì từ lúc bên đó S | backend/tests/test_inc6_files.py |
| PM-44@INC-7 | INC-7 | Xem, tải về tài liệu trên KPI (BR-46) / SP5 - SP8 / CHR: R/all (file của bên nào thì từ lúc bên đó S | backend/tests/test_inc7_l1_view_talk.py |
| PM-44@INC-8 | INC-8 | Xem, tải về tài liệu trên KPI (BR-46) / SP5 - SP8 / CHR: R/all (file của bên nào thì từ lúc bên đó S | backend/tests/test_inc8_visibility.py |
| VIS-1 | INC-6 | Comment Mid-Year (chung và trên từng KPI), trả lời và cảm xúc / CHR: Xem, viết tới khi mở Year-End,  | backend/tests/test_inc6_comments.py, backend/tests/test_inc6_cr025_block.py, backend/tests/test_inc6_cr025_reactions.py, backend/tests/test_inc6_cr025_replies.py, backend/tests/test_inc6_cr026_files.py, backend/tests/test_inc6_cr026_replies.py |
| VIS-2 | INC-7 | Self rating Year-End đã Submit / CHR: Xem, CAHR: Xem, L1: Xem, EMP: Xem (cả bản nháp) | backend/tests/test_inc7_self_view_files.py |
| VIS-3 | INC-7 | L1 rating đang đánh giá dở (chưa Submit) / CHR: Không, CAHR: Không, L1: Xem, sửa (người đang đánh gi | backend/tests/test_inc7_l1_view_talk.py |
| VIS-4 | INC-7 | L1 rating đã Submit, điểm L1 tổng, điểm Year-End trước chuẩn hóa (30 : 70) / CHR: Xem, CAHR: Xem, bấ | backend/tests/test_inc7_l1_rating.py, backend/tests/test_inc7_l1_view_talk.py |
| VIS-5 | INC-7 | Nhận xét của L1 trên từng KPI (Year-End) / CHR: Xem khi L1 Submit, CAHR: Xem khi L1 Submit, L1: Viết | backend/tests/test_inc7_l1_view_talk.py |
| VIS-6 | INC-7 | Trao đổi Year-End nội bộ L1 ↔ HR / CHR: Xem, viết, CAHR: Xem, viết, L1: Xem, viết, EMP: Không bao gi | backend/tests/test_inc7_l1_view_talk.py |
| VIS-7 | INC-8 | Đang chuẩn hóa: mức % pool / từng người, mức gợi ý, Post Norm, phân bố sau chuẩn hóa / CHR: Xem, sửa | backend/tests/test_inc8_visibility.py |
| VIS-8 | INC-8 | Sau publish: final rating, mức chuẩn hóa đã áp, phân bố sau chuẩn hóa (D7, D10) / CHR: Xem, CAHR: Xe | backend/tests/test_inc8_visibility.py |
| VIS-9 | INC-6 | Tổng kết Mid-Year của nhân viên (5 ô, file; BR-47) / CHR: Xem từ khi nhân viên Submit, CAHR: Xem từ  | backend/tests/test_inc6_cr025_summary.py |
| VIS-10 | INC-6 | Tổng kết Mid-Year của L1 (5 ô, file; BR-47) / CHR: Xem từ khi L1 Submit, CAHR: Xem từ khi L1 Submit, | backend/tests/test_inc6_cr025_summary.py |
| MN-1.1 | P3 | 1.1 Overview (trang mặc định) / CHR: Y, CAHR: Y, L1: Y, EMP: Y | backend/tests/test_p3_auth_menu.py |
| MN-2.1 | P3 | 2.1 KRA - KPI Library / CHR: Y, CAHR: Y, L1: N, EMP: N | backend/tests/test_p3_auth_menu.py |
| MN-2.2 | P3 | 2.2 Designation Based Template Library / CHR: Y, CAHR: Y, L1: N, EMP: N | backend/tests/test_p3_auth_menu.py |
| MN-3 | P3 | (một màn hình) / CHR: Y, CAHR: Y, L1: Y, EMP: Y | backend/tests/test_p3_auth_menu.py |
| MN-4 | P3 | (một màn hình) / CHR: Y, CAHR: N, L1: N, EMP: N | backend/tests/test_p3_auth_menu.py |
| MN-5 | P3 | (một màn hình, 2 tab) / CHR: N, CAHR: N, L1: Y, EMP: N | backend/tests/test_p3_auth_menu.py |
| MN-6 | P3 | Appraisal Review (một màn hình, 2 tab) / CHR: N, CAHR: N, L1: N, EMP: Y | backend/tests/test_p3_auth_menu.py |
| MN-7.1 | P3 | 7.1 Org Structure / CHR: Y, CAHR: Y, L1: Y, EMP: Y | backend/tests/test_p3_auth_menu.py |
| MN-7.2 | P3 | 7.2 Employee Directory / CHR: Y, CAHR: Y, L1: Y, EMP: Y | backend/tests/test_p3_auth_menu.py |
| MN-8.1 | P3 | 8.1 Appraisal Policy / CHR: Y, CAHR: Y, L1: N, EMP: N | backend/tests/test_p3_auth_menu.py |
| MN-8.2 | P3 | 8.2 Appraisal Cycle / CHR: Y, CAHR: Y, L1: N, EMP: N | backend/tests/test_p3_auth_menu.py |
| MN-8.3 | P3 | 8.3 Access Management / CHR: Y, CAHR: Y, L1: N, EMP: N | backend/tests/test_p3_auth_menu.py |
| MN-8.4 | P3 | 8.4 Notification / CHR: Y, CAHR: Y, L1: Y, EMP: Y | backend/tests/test_p3_auth_menu.py |
| OV-CHR | INC-9 | Overview của Corporate HR: thẻ: Giai đoạn hiện tại của chu kỳ và số ngày tới hạn; % hoàn thành từng  | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| OV-CAHR | INC-9 | Overview của Campus HR: thẻ: Của campus mình (không tính goal sheet của Campus HR, BR-36): % đã giao | backend/tests/test_inc9_dashboard.py |
| OV-L1 | INC-9 | Overview của L1 Manager: thẻ: Số direct report; số bản tự đánh giá chờ xem; số người chờ đánh giá Ye | backend/tests/test_inc9_dashboard.py |
| OV-EMP | INC-9 | Overview của Employee: thẻ: Giai đoạn hiện tại và hạn của mình; status goal sheet; KRA và trọng số c | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| D1 | INC-9 | D1 Tiến độ chu kỳ: Phễu theo giai đoạn: giao mục tiêu → nộp mục tiêu → MY tự đánh giá → MY L1 đánh g | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| D2 | INC-9 | D2 Giao mục tiêu và ngoại lệ: Số goal sheet đã giao / đã nộp / chưa có template / trùng template / đ | backend/tests/test_inc9_dashboard.py |
| D3 | INC-9 | D3 Template và phê duyệt: Template theo status (Draft / Published / Revoked); status của từng campus | backend/tests/test_inc9_dashboard.py |
| D4 | INC-9 | D4 Tự đánh giá Year-End và gia hạn: Ai đã nộp, ai đang được gia hạn (tới ngày nào, lý do), ai quá hạ | backend/tests/test_inc9_dashboard.py |
| D5 | INC-9 | D5 Chênh lệch Self và L1: Chênh lệch trung bình (theo mức) giữa self rating và L1 rating theo campus | backend/tests/test_inc9_dashboard.py |
| D6 | INC-9 | D6 Xu hướng đánh giá của L1: Điểm L1 trung bình của từng L1 so với trung bình campus; phân bố mức th | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| D7 | INC-9 | D7 Phân bố rating (bell curve): Phân bố trước / sau chuẩn hóa so với Ideal, theo pool (campus), cate | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| D8 | INC-9 | D8 Phân tích KPI / KRA: Điểm trung bình từng KPI / KRA giữa các campus; tỷ lệ 1A và 5B của từng KPI; | backend/tests/test_inc9_dashboard.py |
| D9 | INC-9 | D9 Kết quả và lịch sử cá nhân: Final rating từng chu kỳ (2025, 2026); điểm self, điểm L1, điểm Year- | backend/tests/test_inc9_dashboard.py |
| D10 | INC-9 | D10 Tác động chuẩn hóa: Mức áp cho từng pool / người, số người lên / xuống mức, lý do, người thực hi | backend/tests/test_inc9_dashboard.py, e2e/test_inc9_dashboard_ux.py |
| TR-kpi.create_kpi>draft | INC-3 | KPI: - → Draft (create_kpi, CHR) | backend/tests/test_inc3_kpi.py |
| TR-kpi.activate_kpi>active | INC-3 | KPI: Draft/Inactive → Active (activate_kpi, CHR) | backend/tests/test_inc3_kpi.py |
| TR-kpi.inactivate_kpi>inactive | INC-3 | KPI: Active → Inactive (inactivate_kpi, CHR) | backend/tests/test_inc3_kpi.py |
| TR-kra.create_kra>active | INC-3 | KRA: - → Active (create_kra, CHR) | backend/tests/test_inc3_kra.py |
| TR-kra.inactivate_kra>inactive | INC-3 | KRA: Active → Inactive (inactivate_kra, CHR) | backend/tests/test_inc3_kra.py |
| TR-kra.activate_kra>active | INC-3 | KRA: Inactive → Active (activate_kra, CHR) | backend/tests/test_inc3_kra.py |
| TR-template.create_template>draft | INC-3 | Template: - → Draft (create_template, CHR) | backend/tests/test_inc3_template.py |
| TR-template.publish_template>published | INC-3 | Template: Draft → Published (publish_template, CHR) | backend/tests/test_inc3_publish.py, backend/tests/test_inc3_seed.py |
| TR-template.revoke_template>revoked | INC-3 | Template: Published → Revoked (revoke_template, CHR) | backend/tests/test_inc3_publish.py |
| TR-template.publish_template>published<revoked | INC-3 | Template: Revoked → Published (publish_template, CHR) | backend/tests/test_inc3_publish.py |
| TR-template.delete_template>x_a | INC-3 | Template: Draft → (xóa) (delete_template, CHR) | backend/tests/test_inc3_publish.py |
| TR-template.delete_template>x_a<revoked | INC-3 | Template: Revoked → (xóa) (delete_template, CHR) | backend/tests/test_inc3_publish.py |
| TR-rubric.create_template_line>default | INC-3 | Rubric: - → Default (create_template_line, SYS) | backend/tests/test_inc3_template.py |
| TR-rubric.create_template>default | INC-3 | Rubric: - → Default (create_template, SYS) | backend/tests/test_inc3_rubric_chung.py, backend/tests/test_inc3_template.py |
| TR-rubric.save_rubric_edit>customized | INC-3 | Rubric: Default → Customized (save_rubric_edit, CHR) | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| TR-rubric.reset_partial>customized | INC-3 | Rubric: Customized → Customized (reset_partial, CHR) | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| TR-rubric.reset_both>default | INC-3 | Rubric: Customized → Default (reset_both, CHR) | backend/tests/test_inc3_rubric.py, backend/tests/test_inc3_rubric_chung.py |
| TR-rubric.apply_campus_version>customized | INC-4 | Rubric: Default → Customized (apply_campus_version, CAHR) | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_review.py, backend/tests/test_inc4_seed.py |
| TR-campus_template.publish_template>new | INC-3 | Campus Template: - → New (publish_template, SYS) | backend/tests/test_inc3_cr018_applicable_campus.py, backend/tests/test_inc3_seed.py |
| TR-campus_template.activate_cycle>new | INC-4 | Campus Template: - → New (activate_cycle, SYS) | backend/tests/test_inc4_cr020_campus_cycle.py |
| TR-campus_template.publish_template>new<revoked | INC-4 | Campus Template: Revoked → New (publish_template, SYS) | backend/tests/test_inc4_cr020_review.py, backend/tests/test_inc4_version.py |
| TR-campus_template.apply_campus_version>applied | INC-4 | Campus Template: New/Applied/Approved/Rejected → Applied (apply_campus_version, CAHR) | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_version.py |
| TR-campus_template.send_for_approval>waiting_approval | INC-4 | Campus Template: New/Applied/Approved/Rejected → Waiting Approval (send_for_approval, CAHR) | backend/tests/test_inc4_proposal.py |
| TR-campus_template.approve_request>approved | INC-4 | Campus Template: Waiting Approval → Approved (approve_request, CHR) | backend/tests/test_inc4_cr020_campus_cycle.py, backend/tests/test_inc4_review.py |
| TR-campus_template.reject_request>rejected | INC-4 | Campus Template: Waiting Approval → Rejected (reject_request, CHR) | backend/tests/test_inc4_review.py |
| TR-campus_template.lock_date_reached>rejected | INC-4 | Campus Template: Waiting Approval → Rejected (lock_date_reached, SYS) | backend/tests/test_inc4_lock.py, backend/tests/test_inc4_seed.py |
| TR-campus_template.withdraw_request>status_tr_c_khi_g_i | INC-4 | Campus Template: Waiting Approval → (status trước khi gửi) (withdraw_request, CAHR) | backend/tests/test_inc4_review.py |
| TR-campus_template.revoke_template>revoked | INC-4 | Campus Template: New/Applied/Waiting Approval/Approved/Rejected → Revoked (revoke_template, SYS) | backend/tests/test_inc4_cr020_review.py, backend/tests/test_inc4_version.py |
| TR-campus_request.send_for_approval>waiting_approval | INC-4 | Campus Request: - → Waiting Approval (send_for_approval, CAHR) | backend/tests/test_inc4_cr018_requests.py |
| TR-campus_request.approve_request>approved | INC-4 | Campus Request: Waiting Approval → Approved (approve_request, CHR) | backend/tests/test_inc4_cr018_requests.py |
| TR-campus_request.reject_request>rejected | INC-4 | Campus Request: Waiting Approval → Rejected (reject_request, CHR) | backend/tests/test_inc4_cr018_requests.py |
| TR-campus_request.lock_date_reached>rejected | INC-4 | Campus Request: Waiting Approval → Rejected (lock_date_reached, SYS) | backend/tests/test_inc4_seed.py |
| TR-campus_request.withdraw_request>withdrawn | INC-4 | Campus Request: Waiting Approval → Withdrawn (withdraw_request, CAHR) | backend/tests/test_inc4_cr018_requests.py |
| TR-campus_request.revoke_template>withdrawn | INC-4 | Campus Request: Waiting Approval → Withdrawn (revoke_template, SYS) | backend/tests/test_inc4_version.py |
| TR-appraisal_cycle.create_or_clone_cycle>draft | INC-2 | Appraisal Cycle: - → Draft (create_or_clone_cycle, CAHR, CHR) | backend/tests/test_inc2_cr009_codes_and_cycles.py, backend/tests/test_inc2_cycle.py |
| TR-appraisal_cycle.activate_cycle>active | INC-2 | Appraisal Cycle: Draft → Active (activate_cycle, CAHR, CHR) | backend/tests/test_inc2_cr009_codes_and_cycles.py, backend/tests/test_inc2_cycle.py |
| TR-appraisal_cycle.date_my_start>mid_year | INC-2 | Appraisal Cycle: Active → Mid-Year (date_my_start, SYS) | backend/tests/test_inc2_cycle_jobs.py |
| TR-appraisal_cycle.date_ye_start>year_end | INC-2 | Appraisal Cycle: Mid-Year → Year-End (date_ye_start, SYS) | backend/tests/test_inc2_cycle_jobs.py |
| TR-appraisal_cycle.date_norm_start>normalization | INC-2 | Appraisal Cycle: Year-End → Normalization (date_norm_start, SYS) | backend/tests/test_inc2_cycle_jobs.py |
| TR-appraisal_cycle.publish_pool>published | INC-8 | Appraisal Cycle: Normalization → Published (publish_pool, CHR) | backend/tests/test_inc8_publish.py |
| TR-appraisal_cycle.close_cycle>closed | INC-8 | Appraisal Cycle: Published → Closed (close_cycle, CHR) | backend/tests/test_inc8_publish.py |
| TR-appraisal_policy.create_or_clone_policy>inactive | INC-2 | Appraisal Policy: - → Inactive (create_or_clone_policy, CHR) | backend/tests/test_inc2_cr009_codes_and_cycles.py, backend/tests/test_inc2_policy.py |
| TR-appraisal_policy.toggle_on>active | INC-2 | Appraisal Policy: Inactive → Active (toggle_on, CHR) | backend/tests/test_inc2_policy.py |
| TR-appraisal_policy.toggle_off>inactive | INC-2 | Appraisal Policy: Active → Inactive (toggle_off, CHR) | backend/tests/test_inc2_policy.py |
| TR-appraisal_policy.delete_policy>x_a | INC-2 | Appraisal Policy: Inactive/Active → (xóa) (delete_policy, CHR) | backend/tests/test_inc2_policy.py |
| TR-goal_sheet.auto_assign_goal>assigned | INC-5 | Goal Sheet: - → Assigned (auto_assign_goal, SYS) | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py |
| TR-goal_sheet.auto_assign_goal>exception | INC-5 | Goal Sheet: - → Exception (auto_assign_goal, SYS) | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py |
| TR-goal_sheet.hrms_new_employee>assigned | INC-5 | Goal Sheet: - → Assigned (hrms_new_employee, SYS) | backend/tests/test_inc5_joiner.py |
| TR-goal_sheet.hrms_new_employee>exception | INC-5 | Goal Sheet: - → Exception (hrms_new_employee, SYS) | backend/tests/test_inc5_joiner.py |
| TR-goal_sheet.create_account>assigned | INC-5 | Goal Sheet: - → Assigned (create_account, SYS) | backend/tests/test_inc5_joiner.py |
| TR-goal_sheet.create_account>exception | INC-5 | Goal Sheet: - → Exception (create_account, SYS) | backend/tests/test_inc5_joiner.py |
| TR-goal_sheet.becomes_eligible>assigned | INC-5 | Goal Sheet: - → Assigned (becomes_eligible, SYS) | backend/tests/test_inc5_g45_fixes.py |
| TR-goal_sheet.becomes_eligible>exception | INC-5 | Goal Sheet: - → Exception (becomes_eligible, SYS) | backend/tests/test_inc5_joiner.py |
| TR-goal_sheet.manual_reassign_goal>assigned | INC-5 | Goal Sheet: Exception → Assigned (manual_reassign_goal, CAHR, CHR) | backend/tests/test_inc5_assign.py, backend/tests/test_inc5_cr020_apply_goals.py |
| TR-goal_sheet.auto_assign_goal>assigned<exception | INC-5 | Goal Sheet: Exception → Assigned (auto_assign_goal, SYS) | backend/tests/test_inc5_assign.py |
| TR-goal_sheet.submit_goal>goal_submitted | INC-5 | Goal Sheet: Assigned → Goal Submitted (submit_goal, EMP) | backend/tests/test_inc5_submit.py |
| TR-goal_sheet.reapply_template>assigned | INC-5 | Goal Sheet: Assigned/Goal Submitted → Assigned (reapply_template, SYS) | backend/tests/test_inc5_reapply.py |
| TR-goal_sheet.delete_template>exception | INC-5 | Goal Sheet: Assigned → Exception (delete_template, SYS) | backend/tests/test_inc5_g45_fixes.py |
| TR-goal_sheet.submit_my_self>my_self_rated | INC-6 | Goal Sheet: Goal Submitted → MY Self-Rated (submit_my_self, EMP) | backend/tests/test_inc6_self_rating.py |
| TR-goal_sheet.submit_my_l1>my_manager_rated | INC-6 | Goal Sheet: MY Self-Rated → MY Manager-Rated (submit_my_l1, L1) | backend/tests/test_inc6_l1_rating.py |
| TR-goal_sheet.date_my_close>my_completed | INC-6 | Goal Sheet: Assigned/Goal Submitted/MY Self-Rated/MY Manager-Rated → MY Completed (date_my_close, SY | backend/tests/test_inc6_close.py |
| TR-goal_sheet.submit_ye_self>ye_self_rated | INC-7 | Goal Sheet: MY Completed → YE Self-Rated (submit_ye_self, EMP) | backend/tests/test_inc7_self_rating.py |
| TR-goal_sheet.date_self_due_passed>ye_self_missing | INC-7 | Goal Sheet: MY Completed → YE Self-Missing (date_self_due_passed, SYS) | backend/tests/test_inc7_self_extend_missing.py |
| TR-goal_sheet.submit_ye_l1>ye_manager_rated | INC-7 | Goal Sheet: YE Self-Rated/YE Self-Missing → YE Manager-Rated (submit_ye_l1, L1) | backend/tests/test_inc7_l1_rating.py |
| TR-goal_sheet.calculate_score_pre_normalization>pre_normalized | INC-7 | Goal Sheet: YE Manager-Rated → Pre-Normalized (calculate_score_pre_normalization, SYS) | backend/tests/test_inc7_l1_rating.py |
| TR-goal_sheet.date_l1_max_passed>ye_manager_missing | INC-7 | Goal Sheet: YE Self-Rated/YE Self-Missing → YE Manager-Missing (date_l1_max_passed, SYS) | backend/tests/test_inc7_l1_late_backup.py |
| TR-goal_sheet.recalculate_rating_score>normalized | INC-8 | Goal Sheet: Pre-Normalized/Normalized → Normalized (recalculate_rating_score, SYS) | backend/tests/test_inc8_board_oracle.py |
| TR-goal_sheet.publish_pool>published | INC-8 | Goal Sheet: Normalized → Published (publish_pool, CHR) | backend/tests/test_inc8_publish.py |
| TR-normalization_record.choose_level>draft | INC-8 | Normalization Record: - → Draft (choose_level, CHR) | backend/tests/test_inc8_board_oracle.py |
| TR-normalization_record.recalculate_rating_score>applied | INC-8 | Normalization Record: Draft → Applied (recalculate_rating_score, SYS) | backend/tests/test_inc8_board_oracle.py |
| TR-normalization_record.redo>draft | INC-8 | Normalization Record: Applied → Draft (redo, CHR) | backend/tests/test_inc8_board_oracle.py |
| TR-normalization_record.publish_pool>confirmed | INC-8 | Normalization Record: Applied → Confirmed (publish_pool, SYS) | backend/tests/test_inc8_publish.py |
| TR-user_account.create_account>active | INC-1 | User Account: - → Active (create_account, CHR, CAHR) | backend/tests/test_inc1_access.py, backend/tests/test_inc1_cr010_campus_hr_access.py, backend/tests/test_inc1_hrms.py |
| TR-user_account.lock_account>locked | INC-1 | User Account: Active → Locked (lock_account, CHR, CAHR) | backend/tests/test_inc1_access.py, backend/tests/test_inc1_cr010_campus_hr_access.py |
| TR-user_account.employee_inactive>locked | INC-1 | User Account: Active → Locked (employee_inactive, SYS) | backend/tests/test_inc1_hrms.py |
| TR-user_account.unlock_account>active | INC-1 | User Account: Locked → Active (unlock_account, CHR, CAHR) | backend/tests/test_inc1_access.py, backend/tests/test_inc1_cr010_campus_hr_access.py, backend/tests/test_inc1_hrms.py |

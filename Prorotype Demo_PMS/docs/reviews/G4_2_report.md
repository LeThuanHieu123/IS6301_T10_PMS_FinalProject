# G4.2: review INC-2 Policy, Cycle, Notification (sau code) | 18/11/2026 | Thẩm định viên PMS (Opus)

Phạm vi: snapdiff `before-INC-2` → `INC-2-code` (57 file mới, 15 file sửa), brief INC-02 (AC-1 - AC-11, "Chỗ tự diễn giải"), spec BR-35, BR-39.3, DR-02/15/16/21/26/33, TS-21/23/30, statuses, PM-09/10/38, design 05, test `test_inc2_*`, E2E `test_inc2_config.py`. Chạy trên `PMS_DB=review`, kèm probe riêng (scratch, không ghi vào dự án).

## 1. Kết luận

**PASS có điều kiện.** 1 Major: hàm chờ INC-5 "chu kỳ đã bắt đầu giao mục tiêu chưa" luôn trả Không, nên Corporate HR vẫn sửa được số ngày khóa của policy đã chốt vào chu kỳ Closed hoặc đã qua ngày khóa, và ngày khóa của các chu kỳ đó bị tính lại. Sửa F1 kèm test rồi recheck. 7 Minor, 2 Nit không chặn gate.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| F1 | **Major** | `services/cycle/stage.py:139-142`; `services/policy/policies.py:146-147`; `services/cycle/milestones.py:49-53` | Probe: ngày reset, EMP-011 sửa POL-2025 số ngày khóa 30 → 10: **200**, CYC-2025 C01 (Closed) đổi ngày khóa 02/05/2025 → 22/05/2025. Ngày 05/10/2026 (Year-End) sửa POL-2026 30 → 10: **200**, ngày khóa CYC-2026 C01 đổi 02/05 → 22/05/2026 | Chu kỳ đã sang Mid-Year trở đi thì chắc chắn đã giao mục tiêu (Data_Dictionary: `goal_lock_days` "khóa khi chu kỳ đã chốt policy bắt đầu giao mục tiêu"). Hiện sửa được ngày khóa của chu kỳ đã Closed (DR-34: 2025 chỉ xem), và mở lại cửa sổ điều chỉnh đã đóng từ tháng 5. Mâu thuẫn với chính diễn giải "Closed = không sửa gì" | `goal_assignment_started` trả Có khi status không phải Draft / Active; INC-5 chỉ thêm phần tra goal sheet cho Active. Thêm test: POL-2025 có `locked_fields` cho `goal_lock_days`, `goal_resubmit_days`; PUT bị 409 BR-35.6 |
| F2 | Minor | `services/cycle/cycles.py:144-160` | Probe: ngày 10/03/2026, Campus HR C01 dời ngày mở Mid-Year CYC-2026 về 01/03/2026: 200, ngày khóa 30/01/2026, chu kỳ vẫn Active | Dời ngày mở Mid-Year về quá khứ: ngày khóa lùi về trước hôm nay, job chuyển Mid-Year chạy ngày 11/03 chứ không phải 01/03 (đồng hồ chỉ chạy tới) | Từ Active: ngày mở Mid-Year mới và ngày khóa mới phải sau ngày hệ thống, báo lỗi dưới ô |
| F3 | Minor | `services/cycle/cycles.py:148-157`; `api/cycles.py:111` | Probe: đổi mã chu kỳ Draft CYC-2026 → CYC-26: History chỉ còn dòng "Sửa: cycle_code", mất dòng Clone. Đổi sang CYC-2025 (đã có ở C01): IntegrityError, lỗi 500 | Audit tra theo "mã + campus" nên đổi mã làm mất lịch sử; sửa không kiểm trùng / độ dài mã (create có kiểm); nhãn thô `cycle_code` | Không cho đổi mã sau khi tạo (hoặc tra audit theo id); nếu cho đổi thì kiểm trùng, ≤ 10 ký tự; thêm nhãn cho `cycle_code`, `cycle_name` |
| F4 | Minor | `services/policy/rules.py:193`; `services/cycle/cycles.py:130,151` | Probe: tên policy 120 ký tự: `StringDataRightTruncation`, 500 | Thiếu kiểm độ dài theo Data_Dictionary: tên policy Text(80), mô tả Text(500), tên chu kỳ Text(60) | Kiểm độ dài, báo dưới ô (409 kèm `fields`) |
| F5 | Minor | `services/policy/policies.py:75-81` | `cycles` của chi tiết policy không lọc theo campus | Campus HR C01 mở POL-2026 thấy CYC-2026 của C02 - C05 kèm status; bấm vào thì 403. PM-09 của Campus HR là R/campus | Với Campus HR chỉ trả chu kỳ của campus mình; câu lý do khóa (DR-16) giữ nguyên |
| F6 | Minor | `services/cycle/stage_job.py:96`; `services/access/hr_people.py:1-3` | `NORMALIZATION_START` gửi theo "campus phụ trách" | Diễn giải này chưa có trong mục "Chỗ tự diễn giải" (chỉ ghi `CYCLE_NO_POLICY`); design 05 ghi người nhận "Corporate HR". Theo seed, EMP-011 (phụ trách C04) chỉ nhận báo của C04 | Ghi thêm vào brief (BR-12.1 "chia việc" đỡ được). Kịch bản demo TS-21.2 phải mở chuông bằng EMP-004 hoặc EMP-003, không phải EMP-011 |
| F7 | Minor | `tests/test_inc2_cycle.py:51-53`; `tests/test_inc2_policy_locks.py:33-41` | Không có assert tương ứng | Chưa có test cho 2 ý của AC: AC-6 "không ai phụ trách thì mọi Corporate HR"; AC-7 "thêm campus vẫn được" | Thêm 2 assert: bỏ campus phụ trách C01 của mọi Corporate HR rồi kích hoạt CYC-2028; POL-2026 thêm campus thì lưu được (dùng policy cùng năm, không trùng) |
| F8 | Minor | `pages/CycleDetail.tsx:48-66` | `HistoryTab` chỉ xử lý trạng thái đang tải | Thiếu trạng thái lỗi và trạng thái trống (chuẩn UI mục 10: đủ 4 trạng thái) | Làm giống `PolicyHistory.tsx:19` |
| F9 | Nit | `services/notify/settings.py:66-69` | Probe: lịch nhắc `[]` và `[-400, 900]` đều 200 | Loại nhắc hạn đang "Bật" mà lịch rỗng thì không bao giờ gửi; số ngày không giới hạn | Loại nhắc hạn cần ít nhất 1 mốc, giới hạn khoảng hợp lý (ví dụ -30 đến +30) |
| F10 | Nit | `policies.py:50`, `policy/history.py:109`, `api/cycles.py:109-113` | 3 bản hàm "tên nhân viên hoặc mã" | Viết trùng; API 8.2 tự dựng dòng History (việc của service) | Một helper dùng chung; chuyển History chu kỳ sang `services/cycle` |

## 3. Câu hỏi cho BA lead

- **Q1. Một campus có được có hai chu kỳ trong cùng một năm không?** Hiện được. Ví dụ: C01 đã có CYC-2026 Active, Campus HR EMP-027 tạo thêm CYC-2026B (năm 2026) và kích hoạt được, cả hai cùng chốt POL-2026. Tới INC-5, mỗi nhân viên C01 có thể bị giao hai goal sheet năm 2026, và pool C01 bị tách làm hai (BR-25.1: pool là "một campus trong chu kỳ"). Nguồn không có câu nào cấm hay cho phép. **Đề xuất:** chặn kích hoạt khi campus đã có một chu kỳ chưa Closed cùng năm; vẫn cho tạo bản Draft.

## 4. Đã kiểm tra mà không thấy lỗi

- `check_all.py --gate INC-2` trên `PMS_DB=review`: xanh hết (backend test, lint, 13 / 13 E2E, typecheck, drift, briefs, api client, ERD, RTM INC-2 34 / 34, mọi file ≤ 300 dòng).
- Seed L1 khớp AC-1: 4 policy (POL-2026: v1 20 : 80 là bản clone, v2 30 : 70 "Tăng phần self lên 30%"), 5 chu kỳ CYC-2025 Closed, khóa 02/05/2025, đối chiếu sheet B lúc nạp; 18 loại thông báo đều bật, đúng design 05.
- BR-35.2, 35.3, 35.4, 35.8, 35.9, DR-15: test đúng nghĩa. TS-30.1 đủ 4 ca, có thêm 3 ca; TS-23.1 đủ 3 vế, câu báo nêu campus và policy; bật / tắt chỉ ghi sự kiện; lưu mà không đổi gì thì không lên version.
- BR-35.5, BR-39.3, TS-21.1, TS-21.2: chốt POL-2026, ngày khóa 02/05/2026, cửa sổ tới hết 01/05/2026; clone không chép policy; không có policy thì chặn kích hoạt, thông báo vẫn được lưu (commit trước khi trả lỗi), loại thông báo đang tắt thì không gửi. DR-02 cảnh báo cả lúc kích hoạt (toast) và ở trang chi tiết.
- BR-35.7, DR-16, TS-21.4: khóa năm, khóa campus đã chốt, khóa tỷ lệ / số ngày gia hạn / hạn chấm tối đa L1 khi một chu kỳ sang Year-End; tên, mô tả vẫn sửa được.
- Job chuyển giai đoạn: chỉ chạy ở 3 mốc của statuses.yaml (DR-21), đi từng ngày, mỗi bước có dòng audit actor System; `NORMALIZATION_START` gửi đúng một lần cho mỗi chu kỳ (DR-26, Q-09).
- Quyền: PM-09 (gọi chu kỳ campus khác thì 403; Corporate HR chỉ xem, không có nút; L1, Employee bị chặn); PM-10 (Campus HR C01 thấy POL-2025, POL-2026; POL-2027 và History của nó 403); PM-38. Nút chỉ hiện theo `allowed_actions`; công tắc bị chặn có ghi lý do.
- Diễn giải 1, 2, 4, 5 của brief không mâu thuẫn nguồn: Data_Dictionary chỉ nói về `my_start_date`; thứ tự mốc khớp ví dụ 2026; PM-38 không cho sửa người nhận. Diễn giải 3 dựa được vào BR-12.1.

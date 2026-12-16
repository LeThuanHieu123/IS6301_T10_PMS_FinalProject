# Case study "Giáo viên" — Dữ liệu danh mục, câu chuyện và kịch bản quay video (chu kỳ 2027)

Nguồn sự thật cho CR-036 (bộ 5 kịch bản `CS-GV-1` – `CS-GV-5` trong Demo tools) và chương case study của báo cáo đồ án. Các dữ liệu mẫu khác (chu kỳ 2025, các kịch bản 2026 `S-*`) giữ nguyên dạng dữ liệu mô phỏng.

---

## 1. Bối cảnh thiết lập
- **Tổ chức:** VietGrowth Group — hệ thống trường phổ thông tư thục liên cấp K-12 (Tiểu học, THCS, THPT) gồm 5 campus. Mỗi campus là một cơ sở trường học của tập đoàn (trả lời câu hỏi Q3 của giảng viên).
- **Vị trí & nhân vật trung tâm:** Giáo viên (*Teacher*), template `TPL-TCH`. Nhân vật: **`EMP-022` Cao Minh Quân**, Giáo viên bậc Tiểu học, campus `C01`. Quản lý trực tiếp (L1): **`EMP-020` Lâm Thị Thu**.
- **Chu kỳ áp dụng:** Năm **`2027`** (`CYC-2027` tại campus `C01`, chính sách `POL-2027` tỷ trọng **Self 30% : L1 70%**, hạn nộp mục tiêu 28/02/2027, mở Mid-Year 01/06/2027, hạn L1 Year-End muộn nhất 15/12/2027). Câu chuyện bắt đầu từ việc Corporate HR thiết lập danh mục Giáo viên 2027 để chứng minh *"hệ thống PMS là khung dùng chung, đơn vị tự thiết kế bộ KRA/KPI và rubric phù hợp"* (góp ý G8).
- **Lý do chọn vị trí Giáo viên phổ thông:** Mọi ngưỡng định lượng đều có cơ sở từ văn bản quy phạm giáo dục Việt Nam công khai, kiểm chứng được (mục 2); dữ liệu mẫu đã có sẵn vị trí và nhân vật; chu kỳ mới 2027 tái lập trọn vẹn từ đầu tới cuối bằng một cú bấm cho từng giai đoạn.

---

## 2. Cơ sở nghiên cứu (xác minh 16/12/2026)

| Nguồn tham chiếu | Nội dung áp dụng vào thiết kế KPI / rubric |
|---|---|
| **Thông tư 30/2026/TT-BGDĐT (14/4/2026)**, quy định chuẩn nghề nghiệp giáo viên cơ sở giáo dục phổ thông; bãi bỏ toàn bộ TT 20/2018 (việc đánh giá theo TT 20/2018 tiếp tục đến hết năm học 2025-2026) | Cấu trúc KRA: chuẩn đạo đức nhà giáo (Điều 6) → `KRA-09`; năng lực chuyên môn (kế hoạch, giảng dạy, kiểm tra đánh giá, hỗ trợ học sinh, phối hợp phụ huynh, tự bồi dưỡng) → `KRA-01`, `KRA-10`, `KRA-03`, `KRA-04`. TT 30/2026 quy định chuẩn theo hạng (hạng III/II/I) nhưng không quy định thang điểm từng tiêu chí, vì vậy rubric PMS nội bộ của trường là thiết kế cấp đơn vị hợp lệ, không trùng lặp đánh giá công chức/viên chức nhà nước. |
| **Thông tư 99/2026/TT-BGDĐT** (hiệu lực 30/11/2026; thay TT 05/2025): 40 giờ/tuần, 42 tuần/năm học, 37 tuần giảng dạy (35 tuần thực học + 2 tuần dự phòng), 24 tiết/tuần cho giáo viên tiểu học, giáo viên chủ nhiệm giảm 4 tiết | Cỡ mẫu thực tế để chia ngưỡng rubric: khoảng 35 kế hoạch bài dạy hằng tuần + khoảng 5 đề kiểm tra định kỳ = **~40 hồ sơ chuyên môn/năm**; **~200 ngày làm việc/năm** cho KPI đúng giờ. |
| **Thông tư 19/2019/TT-BGDĐT** (sửa đổi bởi TT 17/2022): bồi dưỡng thường xuyên 120 tiết mỗi năm học | Mục tiêu KPI bồi dưỡng thường xuyên (`COM-06`) = **120 tiết/năm** (mốc giữa năm 60 tiết), thay thế cho con số mô phỏng "30 giờ". |
| **Thông tư 27/2020/TT-BGDĐT**: học sinh tiểu học được đánh giá theo 4 mức Hoàn thành xuất sắc / Hoàn thành tốt / Hoàn thành / Chưa hoàn thành; không còn danh hiệu "Giỏi/Khá" | KPI cũ `ACA-04` ("tỷ lệ học sinh đạt loại Giỏi") không còn tồn tại ở bậc tiểu học; kết hợp góp ý **G3** của giảng viên (không gắn KPI điểm số học sinh cho giáo viên để tránh lạm phát điểm), loại bỏ hoàn toàn `KRA-02` khỏi template Giáo viên. |
| **Công văn 5512/BGDĐT-GDTrH (2020)**, Phụ lục 5 phiếu đánh giá bài dạy; **Danielson Framework for Teaching 2022** (4 miền, 22 thành tố, 4 mức Unsatisfactory / Basic / Proficient / Distinguished) | Phiếu dự giờ thang 100 điểm và lời mô tả hành vi cho từng mức dự giờ; lập kế hoạch (Miền 1), môi trường học tập và tổ chức hoạt động học (Miền 2–3), thực hành chuyên môn gồm phối hợp phụ huynh và phát triển bản thân (Miền 4). |

### Các giả định (nêu rõ trong báo cáo như giả định mô hình)
- Sĩ số lớp chủ nhiệm: **35 học sinh**.
- Hồ sơ chuyên môn nộp trong năm: **~40 hồ sơ** (35 kế hoạch bài dạy tuần + 5 đề kiểm tra định kỳ).
- Kế hoạch phụ đạo năm: **~50 buổi** theo danh sách học sinh cần hỗ trợ do tổ chuyên môn chốt.
- Cỡ mẫu chấm lại xác suất: **20–30 bài kiểm tra/năm** (trong kịch bản: 24 bài).
- Số ngày làm việc trong năm: **~200 ngày**.
- Phiếu dự giờ thang 100 điểm: xếp loại **Tốt** ≥ 85, **Khá** 70–<85, **Đạt** 55–<70, **Chưa đạt** < 55.
- Cửa sổ số liệu: **Mid-Year** tính từ 01/01 đến 31/05; **Year-End** tính cả năm dương lịch tới ngày chốt số liệu.

---

## 3. Danh mục thư viện mới (Corporate HR `EMP-004` tạo ở bước B1, trạng thái Active)

Giữ nguyên các mã cũ (`ACA-01/02`, `COM-02/03`) cho các template khác (KPI nằm trong template đã publish bị khóa theo BR-42.2). Các KPI mới dùng cách đo **Number** để ngưỡng rubric hiển thị theo giá trị thực (ví dụ "từ 95 điểm / 100"), ngoại trừ KPI bồi dưỡng thường xuyên dùng **Percentage** vì có tính cộng dồn trong năm (BR-42.3: chỉ Percentage mới được chọn cộng dồn).

> **Ghi chú mã tự sinh (DR-44):** Theo quy ước sinh mã tự động (`library_codes.py`), vì `KRA-10` là KRA mới chưa có KPI tiền tố sẵn, hệ thống sinh mã **`KPI-01`** (*Learning Support Delivery*) và **`KPI-02`** (*Grading Consistency*). Các KRA đã có KPI tiếp nối tiền tố sẵn (`ACA-07`, `ACA-08`, `COM-05`, `COM-06`).

| Mã sinh thực tế | KRA | Tên KPI (EN) | Đơn vị | Mục tiêu | Cách đo | Nguồn nhập | Chiều tốt | Cộng dồn |
|---|---|---|---|---|---|---|---|---|
| `KRA-10` (mới) | — | Student Support & Fair Assessment | — | — | — | — | — | — |
| `ACA-07` | `KRA-01` | Classroom Observation Score | điểm / 100 | 80 | Number | Manual | Higher | N |
| `ACA-08` | `KRA-01` | Lesson Plans & Tests Approved On-time | % | 95 | Number | Manual | Higher | N |
| `KPI-01` | `KRA-10` | Learning Support Delivery | % | 90 | Number | Manual | Higher | N |
| `KPI-02` | `KRA-10` | Grading Consistency | % | 90 | Number | Manual | Higher | N |
| `COM-05` | `KRA-03` | Parent Contact Coverage | % | 85 | Number | Automation (Sổ liên lạc điện tử) | Higher | N |
| `COM-06` | `KRA-04` | Continuing Professional Development | tiết | 120 | Percentage | Automation (LMS nội bộ) | Higher | Y (mốc giữa năm 60 tiết) |

### Mô tả nghiệp vụ của 6 KPI mới
- **`ACA-07` (Classroom Observation Score):** Điểm trung bình các phiếu dự giờ trong kỳ (thang 100 điểm, xây dựng theo Công văn 5512/BGDĐT-GDTrH Phụ lục 5 và Danielson miền 2–3). Tối thiểu 2 tiết dự giờ mỗi học kỳ, trong đó ít nhất 1 tiết do Ban giám hiệu hoặc giáo viên tổ chuyên môn khác dự.
- **`ACA-08` (Lesson Plans & Tests Approved On-time):** Tỷ lệ hồ sơ chuyên môn (kế hoạch bài dạy hằng tuần, đề kiểm tra định kỳ kèm ma trận đề, đáp án và hướng dẫn chấm) nộp đúng hạn và được tổ trưởng chuyên môn duyệt ngay từ lần đầu.
- **`KPI-01` (Learning Support Delivery):** Tỷ lệ buổi phụ đạo đã thực hiện so với kế hoạch hỗ trợ cá nhân của học sinh cần phụ đạo (tối đa 100%, không tính buổi ngoài kế hoạch). Danh sách học sinh do tổ chuyên môn chốt sau khảo sát đầu năm và cập nhật sau học kỳ 1; giáo viên không tự rút bớt.
- **`KPI-02` (Grading Consistency):** Tỷ lệ bài kiểm tra định kỳ chấm lại xác suất khớp với điểm giáo viên chấm (chênh lệch không quá 1 điểm trên thang 10) và lời phê bám sát hướng dẫn chấm. Mỗi đợt lấy mẫu tối thiểu 10% số bài, ít nhất 5 bài; lệch theo cả hai hướng nới tay hoặc khắt khe đều tính nhằm chống lạm phát điểm.
- **`COM-05` (Parent Contact Coverage):** Tỷ lệ học sinh lớp chủ nhiệm có phụ huynh trao đổi riêng hai chiều với giáo viên ít nhất 1 lần trong kỳ (ngoài buổi họp phụ huynh chung), có ghi nhận trên sổ liên lạc điện tử.
- **`COM-06` (Continuing Professional Development):** Số tiết bồi dưỡng thường xuyên hoàn thành có chứng nhận trên LMS nội bộ trong năm học (theo Thông tư 19/2019/TT-BGDĐT: 120 tiết/năm; mốc giữa năm 60 tiết).
- **Các KPI có sẵn được giữ lại:** `COM-01` (*Parent Satisfaction*, thang điểm / 5, mục tiêu 4,2 — câu hỏi khảo sát về giao tiếp và quan tâm học sinh, không hỏi về điểm số), `VB-01`..`VB-03` (thang hành vi điểm / 5, mục tiêu 4), `VB-04` (*Punctuality*, % ngày đúng giờ, mục tiêu 97, cách đo Percentage).

---

## 4. Template `TPL-TCH` bản 2 cho chu kỳ 2027 (Corporate HR, Published v2)

- **Ghi chú phiên bản (Mô tả):** *"Bản 2027 theo case study: bỏ KPI kết quả điểm số học sinh (góp ý G3), KPI đo việc giáo viên kiểm soát được, ngưỡng rubric theo số thật có minh chứng."*
- **Các mục đã bỏ khỏi template Giáo viên:** `KRA-02` (*Student Outcomes*: `ACA-03`, `ACA-04`), `COM-02`, `COM-03`, `ACA-01`, `ACA-02`.

| KRA | Trọng số KRA | KPI | Trọng số trong KRA | Trọng số thực tế |
|---|---|---|---|---|
| `KRA-01` Teaching Quality | 40% | `ACA-07` Classroom Observation Score | 60% | 24% |
| | | `ACA-08` Lesson Plans & Tests Approved On-time | 40% | 16% |
| `KRA-10` Student Support & Fair Assessment | 25% | `KPI-01` Learning Support Delivery | 60% | 15% |
| | | `KPI-02` Grading Consistency | 40% | 10% |
| `KRA-03` Parent & Student Engagement | 15% | `COM-01` Parent Satisfaction | 50% | 7,5% |
| | | `COM-05` Parent Contact Coverage | 50% | 7,5% |
| `KRA-04` Professional Development | 10% | `COM-06` Continuing Professional Development | 100% | 10% |
| `KRA-09` Values & Behaviour | 10% | `VB-01` Accountability | 40% | 4% |
| | | `VB-02` Communication & Teamwork | 20% | 2% |
| | | `VB-03` Respect & Integrity | 20% | 2% |
| | | `VB-04` Punctuality | 20% | 2% |
| **Tổng** | **100%** | **11 KPI** | — | **100%** |

---

## 5. Bộ rubric tùy chỉnh của `TPL-TCH` v2

Quy ước thang 10 mức (`1A` = 10 điểm … `5B` = 1 điểm): cận dưới (`from`) lấy dấu ≥, cận trên (`to`) lấy dấu <; mức tắt (*Off*) gộp khoảng sang mức kế dưới đang bật (BR-09.1). Riêng `VB-01` giữ nguyên rubric tùy chỉnh sẵn có trong hệ thống.

### 5.1 `ACA-07` — Classroom Observation Score (điểm / 100, Number)

| Mức | Bật | Ngưỡng | Mô tả |
|---|---|---|---|
| 1A | Có | ≥ 95 | Mọi tiết dự giờ đều xếp loại Tốt; học sinh làm việc độc lập và thảo luận nhóm thực chất; bài tập có phân hóa; tiết dạy được chọn làm tiết mẫu. |
| 1B | Có | 90 – <95 | Tất cả các tiết dự giờ xếp loại Tốt; mục tiêu bài học rõ ràng, nhiệm vụ học tập có phân hóa, xử lý linh hoạt tình huống sư phạm trên lớp. |
| 2A | Có | 86 – <90 | Phần lớn tiết dự giờ xếp loại Tốt, không có tiết dưới Khá; thường xuyên kiểm tra mức độ hiểu bài trong giờ và điều chỉnh kịp thời. |
| 2B | Có | 83 – <86 | Tất cả các tiết dự giờ đạt Khá trở lên, có ít nhất một tiết xếp loại Tốt; tiếp thu và khắc phục rõ rệt góp ý từ lần dự giờ trước. |
| 3A | Có | 80 – <83 | Đạt chuẩn chuyên môn của trường; các tiết dự giờ xếp loại Khá, đủ các bước theo kế hoạch bài dạy, quản lý lớp học tốt. |
| 3B | Có | 77 – <80 | Các tiết dự giờ xếp loại Khá nhưng còn lặp lại 1–2 tiêu chí yếu (phân bổ thời gian, câu hỏi chưa phân hóa). |
| 4A | Có | 72 – <77 | Có tiết dự giờ chỉ xếp loại Đạt; giáo viên thuyết giảng phần lớn thời gian, học sinh ít cơ hội tương tác. |
| 4B | Có | 67 – <72 | Nhiều tiết dự giờ chỉ xếp loại Đạt; bài dạy chưa bám sát mục tiêu; cần kế hoạch hỗ trợ và dự giờ lại. |
| 5A | Có | 60 – <67 | Có tiết dự giờ Chưa đạt (sai kiến thức chuyên môn hoặc mất kiểm soát lớp học); tổ chuyên môn dự giờ lại trong tháng. |
| 5B | Có | < 60 | Nhiều tiết dự giờ Chưa đạt; bắt buộc áp dụng kế hoạch hỗ trợ chuyên môn có giám sát của tổ trưởng và Ban giám hiệu. |

### 5.2 `ACA-08` — Lesson Plans & Tests Approved On-time (%, Number; ~40 hồ sơ/năm)

*(Mức `1B` và `2B` tắt vì với ~40 hồ sơ/năm, 1 hồ sơ trễ đã là 97,5% và 2 hồ sơ là 95%; trong dữ liệu đặt ngưỡng trung gian `1B=99`, `2B=96` để đảm bảo khoảng liên tục theo BR-08.1 và không cản mốc `100` / `97,5`.)*

| Mức | Bật | Ngưỡng hiệu lực | Mô tả |
|---|---|---|---|
| 1A | Có | ≥ 100 | Toàn bộ kế hoạch bài dạy và đề kiểm tra định kỳ nộp đúng hạn, được tổ trưởng chuyên môn duyệt ngay từ lần đầu. |
| 1B | Tắt | (gộp vào 2A; lưu `from=99`) | Tắt: với khoảng 40 hồ sơ/năm, chỉ 1 hồ sơ trễ hoặc sửa đã ở mức 97,5%. |
| 2A | Có | 97,5 – <100 | Tối đa 1 hồ sơ nộp trễ hoặc phải chỉnh sửa lại, có báo trước với tổ trưởng chuyên môn. |
| 2B | Tắt | (gộp vào 3A; lưu `from=96`) | Tắt: với khoảng 40 hồ sơ/năm, 2 hồ sơ trễ hoặc sửa đã về mức 95%. |
| 3A | Có | 95 – <97,5 | Có 2 hồ sơ nộp trễ hoặc chỉnh sửa, không hồ sơ nào trễ quá 2 ngày; không bao giờ lên lớp khi chưa có kế hoạch bài dạy được duyệt. |
| 3B | Có | 92,5 – <95 | Có 3 hồ sơ nộp trễ hoặc phải chỉnh sửa theo góp ý của tổ trưởng chuyên môn. |
| 4A | Có | 90 – <92,5 | Có 4 hồ sơ nộp trễ hoặc phải làm lại, tổ trưởng chuyên môn phải nhắc nhở. |
| 4B | Có | 85 – <90 | Có 5–6 hồ sơ nộp trễ hoặc phải chỉnh sửa, gồm đề kiểm tra định kỳ phải làm lại do sai ma trận đề. |
| 5A | Có | 80 – <85 | Có 7–8 hồ sơ nộp trễ hoặc chưa đạt chuẩn duyệt của tổ chuyên môn. |
| 5B | Có | < 80 | Từ 9 hồ sơ trở lên nộp trễ/phải làm lại, hoặc lên lớp giảng dạy khi chưa có kế hoạch bài dạy được duyệt. |

### 5.3 `KPI-01` — Learning Support Delivery (%, Number; ~50 buổi kế hoạch)

| Mức | Bật | Ngưỡng | Mô tả |
|---|---|---|---|
| 1A | Có | ≥ 100 | Thực hiện đủ 100% buổi phụ đạo theo kế hoạch; ghi nhận tiến bộ từng học sinh hằng tháng trong sổ theo dõi phụ đạo và thông tin đầy đủ tới phụ huynh. |
| 1B | Có | 97 – <100 | Thiếu tối đa 1 buổi có lý do chính đáng và đã tổ chức dạy bù đầy đủ. |
| 2A | Có | 95 – <97 | Thiếu 2 buổi theo kế hoạch, phần lớn đã được tổ chức dạy bù và ghi nhận trong sổ theo dõi phụ đạo. |
| 2B | Có | 92 – <95 | Thiếu 3–4 buổi phụ đạo; ghi nhận tiến bộ học sinh chưa đều hằng tháng. |
| 3A | Có | 90 – <92 | Đạt mức tối thiểu kế hoạch phụ đạo; duy trì sổ theo dõi phụ đạo đầy đủ, có nhận xét cuối học kỳ cho từng học sinh. |
| 3B | Có | 85 – <90 | Thiếu 6–7 buổi phụ đạo so với kế hoạch hỗ trợ cá nhân đã chốt. |
| 4A | Có | 80 – <85 | Thiếu 8–10 buổi phụ đạo; ghi chép trong sổ theo dõi phụ đạo còn sơ sài, thiếu nội dung cụ thể. |
| 4B | Có | 70 – <80 | Thiếu 11–15 buổi phụ đạo; có học sinh trong danh sách hầu như chưa được hỗ trợ. |
| 5A | Có | 60 – <70 | Thiếu 16–20 buổi phụ đạo; tổ trưởng chuyên môn phải phân công giáo viên dạy thay phụ đạo. |
| 5B | Có | < 60 | Hầu như bỏ dở kế hoạch phụ đạo hoặc không có sổ theo dõi phụ đạo. |

### 5.4 `KPI-02` — Grading Consistency (%, Number; cỡ mẫu ~24 bài)

*(Mức `1B` và `2B` tắt vì với cỡ mẫu ~24 bài, 1 bài lệch đã là 95,8% và 2 bài lệch là 91,7%; lưu ngưỡng trung gian `1B=97.5`, `2B=92.5`.)*

| Mức | Bật | Ngưỡng hiệu lực | Mô tả |
|---|---|---|---|
| 1A | Có | ≥ 100 | 100% bài kiểm tra định kỳ chấm lại xác suất khớp điểm với tổ chuyên môn; lời phê cụ thể, bám sát hướng dẫn chấm. |
| 1B | Tắt | (gộp vào 2A; lưu `from=97.5`) | Tắt: với cỡ mẫu khoảng 24 bài/năm, chỉ 1 bài lệch đã về mức khoảng 95,8%. |
| 2A | Có | 95 – <100 | Có 1 bài lệch so với kết quả chấm lại xác suất, đã giải trình rõ ràng và điều chỉnh kịp thời. |
| 2B | Tắt | (gộp vào 3A; lưu `from=92.5`) | Tắt: với cỡ mẫu khoảng 24 bài/năm, 2 bài lệch đã về mức khoảng 91,7%. |
| 3A | Có | 90 – <95 | Có 2 bài lệch so với chấm lại xác suất, không có bài nào lệch quá 2 điểm trên thang 10. |
| 3B | Có | 85 – <90 | Có 3 bài lệch so với chấm lại xác suất; lời phê trên bài còn chung chung. |
| 4A | Có | 80 – <85 | Có 4 bài lệch cùng một hướng (nới tay hoặc chấm khắt khe hơn hướng dẫn chấm). |
| 4B | Có | 75 – <80 | Có 5–6 bài lệch; tổ chuyên môn phải tổ chức chấm lại cả đợt kiểm tra định kỳ. |
| 5A | Có | 70 – <75 | Có 7 bài lệch; xuất hiện bài lệch quá 2 điểm so với hướng dẫn chấm. |
| 5B | Có | < 70 | Sai lệch điểm mang tính hệ thống, có dấu hiệu nới điểm hoặc hạ điểm bất thường; chuyển Ban giám hiệu xem xét. |

### 5.5 `COM-01` — Parent Satisfaction (điểm / 5, Number; giữ ngưỡng sẵn)

| Mức | Ngưỡng | Mô tả |
|---|---|---|
| 1A | ≥ 4,8 | Phụ huynh gần như hài lòng tuyệt đối; khen ngợi sự quan tâm sát sao từng học sinh, không có khiếu nại. |
| 1B | 4,6 – <4,8 | Phụ huynh đánh giá cao việc trao đổi thông tin kịp thời, rõ ràng và thái độ tận tâm. |
| 2A | 4,4 – <4,6 | Phản hồi của phụ huynh phần lớn tích cực; giáo viên phản hồi yêu cầu đúng hạn và chu đáo. |
| 2B | >4,2 – <4,4 | Cao hơn mục tiêu khảo sát; có 1–2 góp ý nhỏ mang tính xây dựng. |
| 3A | Đúng 4,2 | Đạt đúng mục tiêu khảo sát hài lòng phụ huynh của trường (4,2 điểm / 5). |
| 3B | 4,0 – <4,2 | Gần đạt mục tiêu; có phản ánh về việc phản hồi thông tin cho phụ huynh đôi lúc còn chậm. |
| 4A | 3,8 – <4,0 | Nhiều góp ý về cách trao đổi và phối hợp với phụ huynh; cần lập kế hoạch cải thiện giao tiếp. |
| 4B | 3,5 – <3,8 | Có khiếu nại chính thức của phụ huynh về trao đổi thông tin hoặc thái độ giao tiếp. |
| 5A | 3,2 – <3,5 | Có nhiều khiếu nại từ phụ huynh; Ban giám hiệu phải trực tiếp làm việc với phụ huynh. |
| 5B | < 3,2 | Mất niềm tin của phụ huynh lớp chủ nhiệm; ảnh hưởng nghiêm trọng tới uy tín nhà trường. |

### 5.6 `COM-05` — Parent Contact Coverage (%, Number; lớp 35 học sinh)

| Mức | Ngưỡng | Mô tả |
|---|---|---|
| 1A | ≥ 100 | 100% học sinh trong lớp có phụ huynh trao đổi riêng hai chiều với giáo viên và được ghi nhận trên sổ liên lạc điện tử. |
| 1B | 97 – <100 | Còn 1 học sinh chưa trao đổi được với phụ huynh, có ghi rõ lý do trên sổ liên lạc điện tử (liên hệ 3 lần chưa phản hồi). |
| 2A | 94 – <97 | Còn 2 học sinh chưa có trao đổi riêng hai chiều với phụ huynh trong kỳ. |
| 2B | 91 – <94 | Còn 3 học sinh chưa có trao đổi riêng hai chiều với phụ huynh. |
| 3A | 85 – <91 | Đạt chuẩn phủ liên lạc (còn 4–5 học sinh chưa trao đổi riêng); duy trì trao đổi định kỳ trên sổ liên lạc điện tử. |
| 3B | 80 – <85 | Còn 6–7 học sinh chưa trao đổi riêng hai chiều với phụ huynh. |
| 4A | 70 – <80 | Còn 8–10 học sinh chưa trao đổi riêng; phần lớn mới gửi thông báo chung cả lớp. |
| 4B | 60 – <70 | Còn 11–14 học sinh chưa có trao đổi riêng với phụ huynh. |
| 5A | 50 – <60 | Còn 15–17 học sinh chưa có trao đổi riêng với phụ huynh. |
| 5B | < 50 | Hơn một nửa lớp chưa có trao đổi riêng hai chiều với phụ huynh. |

### 5.7 `COM-06` — Continuing Professional Development (Percentage của 120 tiết, cộng dồn; mốc giữa năm 60 tiết)

| Mức | Ngưỡng (% mục tiêu) | Mô tả |
|---|---|---|
| 1A | ≥ 150% (≥ 180 tiết) | Hoàn thành vượt lộ trình bồi dưỡng thường xuyên có chứng nhận, vận dụng hiệu quả vào bài dạy (ghi nhận qua phiếu dự giờ) và chia sẻ chuyên đề trong tổ chuyên môn. |
| 1B | 135 – <150% | Đạt 135% đến dưới 150% lộ trình bồi dưỡng thường xuyên; có đầy đủ chứng nhận trên LMS nội bộ và chia sẻ trong tổ. |
| 2A | 125 – <135% | Đạt 125% đến dưới 135% lộ trình bồi dưỡng thường xuyên; hoàn thành đầy đủ chứng nhận và áp dụng tốt vào bài dạy. |
| 2B | 110 – <125% | Đạt 110% đến dưới 125% (vượt mục tiêu bồi dưỡng thường xuyên), có đầy đủ chứng nhận trên LMS nội bộ. |
| 3A | 100 – <110% | Đạt mục tiêu bồi dưỡng thường xuyên (120 tiết/năm) hoặc đạt mốc giữa năm (60 tiết), có chứng nhận đầy đủ. |
| 3B | 90 – <100% | Đạt 90% đến dưới 100% lộ trình; còn thiếu một chuyên đề ngắn hạn. |
| 4A | 80 – <90% | Đạt 80% đến dưới 90% lộ trình; thiếu hoặc bỏ dở 1–2 khóa bồi dưỡng thường xuyên. |
| 4B | 70 – <80% | Đạt 70% đến dưới 80%; học bồi dưỡng không đều, dồn vào cuối năm. |
| 5A | 50 – <70% | Chỉ hoàn thành khoảng một nửa lộ trình bồi dưỡng thường xuyên đăng ký. |
| 5B | < 50% | Hầu như không tham gia bồi dưỡng thường xuyên trong kỳ. |

### 5.8 `VB-02` & `VB-03` (điểm / 5, Number; giữ ngưỡng sẵn)

| Mức | Ngưỡng | `VB-02` Communication & Teamwork | `VB-03` Respect & Integrity (TT 30/2026 Điều 6) |
|---|---|---|---|
| 1A | ≥ 5 | Chủ động chia sẻ kế hoạch bài dạy và học liệu dùng chung, kèm cặp đồng nghiệp mới; được phụ huynh và tổ chuyên môn khen ngợi. | Gương mẫu về đạo đức nhà giáo (Thông tư 30/2026/TT-BGDĐT Điều 6), đánh giá học sinh trung thực, khách quan và kịp thời nhắc nhở đồng nghiệp giữ chuẩn mực. |
| 1B | 4,75 – <5 | Tích cực đóng góp xây dựng chuyên môn trong tổ, chủ động hỗ trợ đồng nghiệp và giao tiếp chuẩn mực với phụ huynh. | Luôn tôn trọng nhân cách học sinh, công bằng trong giảng dạy và đánh giá; là điểm tựa tin cậy của phụ huynh và đồng nghiệp. |
| 2A | 4,5 – <4,75 | Phối hợp nhịp nhàng với tổ chuyên môn, chủ động chia sẻ kinh nghiệm giảng dạy và lắng nghe góp ý. | Giữ vững chuẩn mực đạo đức nhà giáo, minh bạch trong đánh giá và tôn trọng sự khác biệt của từng học sinh. |
| 2B | >4 – <4,5 | Phối hợp tốt trong các công việc chung của tổ và trường; trao đổi rõ ràng, tích cực. | Ứng xử chuẩn mực, trung thực trong chuyên môn và bảo mật thông tin học sinh, phụ huynh. |
| 3A | Đúng 4 | Giao tiếp chuẩn mực với đồng nghiệp và phụ huynh, tham gia đầy đủ các buổi sinh hoạt tổ chuyên môn. | Tôn trọng học sinh, trung thực trong đánh giá và báo cáo; không có vi phạm quy định đạo đức nhà giáo. |
| 3B | 3,75 – <4 | Phối hợp ở mức cơ bản; đôi khi còn thụ động khi tham gia công việc chung của tổ chuyên môn. | Cơ bản tuân thủ quy định nhưng đôi lúc ứng xử thiếu kiềm chế nhẹ, đã tiếp thu ngay khi được góp ý. |
| 4A | 3,5 – <3,75 | Trao đổi thông tin đôi lúc chưa rõ ràng hoặc chậm phối hợp, cần tổ trưởng chuyên môn nhắc nhở. | Có sơ suất trong bảo mật thông tin hoặc cách nhận xét khiến học sinh, phụ huynh băn khoăn; cần nhắc nhở. |
| 4B | 3,0 – <3,5 | Thiếu tinh thần hợp tác trong sinh hoạt chuyên môn, gây khó khăn cho tiến độ chung của tổ. | Có lời nói hoặc hành vi thiếu tôn trọng học sinh, hoặc thiếu khách quan khi đánh giá. |
| 5A | 2,5 – <3,0 | Thường xuyên né tránh phối hợp hoặc giao tiếp thiếu chuẩn mực với đồng nghiệp, phụ huynh. | Lặp lại hành vi thiếu chuẩn mực với học sinh hoặc báo cáo chuyên môn thiếu trung thực. |
| 5B | < 2,5 | Từ chối hợp tác, gây chia rẽ hoặc làm ảnh hưởng nghiêm trọng đến công việc chung của tổ và nhà trường. | Vi phạm nghiêm trọng đạo đức nhà giáo hoặc tính trung thực trong giảng dạy, đánh giá; báo cáo Ban giám hiệu xử lý. |

### 5.9 `VB-04` — Punctuality (% ngày đúng giờ, Percentage, mục tiêu 97%; ~200 ngày làm việc)

| Mức | Ngưỡng (% của mục tiêu 97%) | Tương đương thực tế | Mô tả |
|---|---|---|---|
| 1A | ≥ 103,0927% | 100% đúng giờ | Đúng giờ 100% số ngày làm việc trong năm: không đi trễ lần nào. |
| 1B | 102,5773 – <103,0927% | ≥ 99,5% | Đúng giờ từ 99,5% trở lên: đi trễ tối đa 1 lần trong năm. |
| 2A | 102,0618 – <102,5773% | 99% – <99,5% | Đúng giờ từ 99% đến dưới 99,5%: đi trễ 2 lần trong năm. |
| 2B | 101,0309 – <102,0618% | 98% – <99% | Đúng giờ từ 98% đến dưới 99%: đi trễ 3–4 lần trong năm. |
| 3A | 100 – <101,0309% | 97% – <98% | Đúng giờ từ 97% đến dưới 98% (đạt mục tiêu): đi trễ 5–6 lần trong năm, không bao giờ trễ tiết dạy. |
| 3B | 98,9690 – <100% | 96% – <97% | Đúng giờ từ 96% đến dưới 97%: đi trễ 7–8 lần trong năm. |
| 4A | 96,9072 – <98,9690% | 94% – <96% | Đúng giờ từ 94% đến dưới 96%: đi trễ 9–12 lần trong năm. |
| 4B | 94,8453 – <96,9072% | 92% – <94% | Đúng giờ từ 92% đến dưới 94%: đi trễ 13–16 lần trong năm hoặc có 1 lần trễ tiết dạy. |
| 5A | 92,7835 – <94,8453% | 90% – <92% | Đúng giờ từ 90% đến dưới 92%: đi trễ 17–20 lần trong năm. |
| 5B | < 92,7835% | < 90% | Đúng giờ dưới 90%: đi trễ hơn 20 lần trong năm. |

---

## 6. Số liệu câu chuyện của thầy Cao Minh Quân (`EMP-022`, `GS-2027-022`)

### 6.1 Mid-Year 2027 (Self = L1; màn hình chỉ hiện mức, BR-21.1)

| KPI | Số liệu giữa năm | Mức gợi ý / chọn | Điểm KRA tham chiếu |
|---|---|---|---|
| `ACA-07` | 2 tiết dự giờ (82 và 86) → **84** | `2B` (7) | `KRA-01`: 6,600000 (`2B`) |
| `ACA-08` | 20 hồ sơ, 1 trễ → **95%** | `3A` (6) | |
| `KPI-01` | 22/24 buổi phụ đạo → **91,7%** | `3A` (6) | `KRA-10`: 6,000000 (`3A`) |
| `KPI-02` | 10 bài chấm lại, 1 lệch → **90%** | `3A` (6) | |
| `COM-01` | Khảo sát phụ huynh **4,3 / 5** | `2B` (7) | `KRA-03`: 7,000000 (`2B`) |
| `COM-05` | 32/35 học sinh → **91,4%** | `2B` (7) | |
| `COM-06` | **48 tiết** / mốc 60 tiết = **80%** | `4A` (4) · *Chưa đạt mốc giữa năm* | `KRA-04`: 4,000000 (`4A`) |
| `VB-01`, `VB-02`, `VB-03`, `VB-04` | 4 / 4 / 4,5 / 99% (100 ngày, 1 trễ) | `3A` / `3A` / `2A` / `2A` | `KRA-09`: 6,800000 (`2B`) |
| **Tổng Mid-Year tham chiếu** | | **6,270000 → `3A`** | Cảnh báo sớm thiếu tiến độ bồi dưỡng thường xuyên |

### 6.2 Year-End 2027 (tỷ trọng `POL-2027`: Self 30% : L1 70%)

| KPI | Trọng số thực tế | Self (số → mức) | L1 `EMP-020` (số → mức) | Điểm KPI (30:70) | Ghi chú / Minh chứng |
|---|---|---|---|---|---|
| `ACA-07` | 24% | 86,5 → `2A` (8) | 86,5 → `2A` (8) | 8,000000 | 4 phiếu dự giờ (82, 86, 88, 90); tiến độ **108,13%** (thanh vượt mục tiêu CR-035); 2 file PNG |
| `ACA-08` | 16% | 97,5 → `2A` (8) | 97,5 → `2A` (8) | 8,000000 | 39/40 hồ sơ đúng hạn; 2 file PNG |
| `KPI-01` | 15% | 96 (48/50) → `2A` (8) | **92 (46/50) → `2B` (7)** | 7,300000 | L1 đối chiếu sổ theo dõi phụ đạo: 2 buổi tự khai chưa có chữ ký tổ trưởng; 2 file PNG |
| `KPI-02` | 10% | 91,7 (22/24) → `3A` (6) | 91,7 → `3A` (6) | 6,000000 | 24 bài chấm lại xác suất, 2 bài lệch; 2 file PNG |
| `COM-01` | 7,5% | 4,4 → `2A` (8) | 4,4 → `2A` (8) | 8,000000 | Tự động đồng bộ từ Công cụ khảo sát |
| `COM-05` | 7,5% | 94,3 (33/35) → `2A` (8) | 94,3 → `2A` (8) | 8,000000 | Tự động đồng bộ từ Sổ liên lạc điện tử |
| `COM-06` | 10% | 132 tiết (110%) → `2B` (7) | 132 tiết → `2B` (7) | 7,000000 | Bứt phá từ 48 tiết giữa năm lên 132/120 tiết trên LMS nội bộ |
| `VB-01` | 4% | 4,5 → `2A` (8) | 4,5 → `2A` (8) | 8,000000 | |
| `VB-02` | 2% | 4,5 → `2A` (8) | **4 → `3A` (6)** | 6,600000 | L1 nhận xét cụ thể về việc chia sẻ kế hoạch bài dạy dùng chung |
| `VB-03` | 2% | 4,5 → `2A` (8) | 4,5 → `2A` (8) | 8,000000 | |
| `VB-04` | 2% | 98% (4 lần trễ/200 ngày) → `2B` (7) | 98% → `2B` (7) | 7,000000 | Tự động đồng bộ từ Máy chấm công |

- **Tổng điểm đã kiểm chứng (trước chuẩn hóa — hết B4):**
  - Tổng Self: **`7,680000` (`2A`)**
  - Tổng L1: **`7,490000` (`2B`)**
  - **Tổng trước chuẩn hóa (30:70): `7,547000` → `2A` (Vượt kỳ vọng)**
- **Sau chuẩn hóa và công bố (hết B5, 21/12/2027):**
  - Campus `C01` (19 nhân viên) được áp mức gợi ý **`NL-M15` (−15%)** và công bố kết quả.
  - Thầy Cao Minh Quân (`GS-2027-022`): `final_score = 6,414950` → **`3A`** (Đạt kỳ vọng), ngày công bố `21/12/2027`.

---

## 7. Kịch bản quay video demo (B1 → B5)

> **Lưu ý:** Dùng nút **Chạy** trong thẻ **Case study: Giáo viên (dùng khi quay video demo)** ở `/demo` để dựng lại nhanh từng bước, hoặc chuyển tài khoản bằng khối **Đổi tài khoản** ngay trên trang `/demo`. Tài liệu này chỉ ghi mã nhân viên, không ghi mật khẩu.

| Bước | Chạy kịch bản | Tài khoản đăng nhập | Màn hình cần mở | Điểm nhấn cần chỉ ra khi thuyết minh |
|---|---|---|---|---|
| **B1** | `CS-GV-1` (20/12/2026) | `EMP-004` (Corporate HR) | 1. **2.1 KRA - KPI Library** (`/library/kpi`)<br>2. **2.2 Template Library** → `TPL-TCH` (`/library/templates/TPL-TCH`)<br>3. **8.1 Appraisal Policy** (`/config/policy`) | - Cho thấy `KRA-10` mới cùng 6 KPI Active (`ACA-07`, `ACA-08`, `KPI-01`, `KPI-02`, `COM-05`, `COM-06`).<br>- Mở `TPL-TCH` bản **v2 Published**: đọc ghi chú phiên bản *"bỏ KPI kết quả điểm số học sinh (góp ý G3)"*, bảng trọng số 2 tầng 100%, và tab **Rubric** (10 rubric tùy chỉnh theo số thật, mức `1B`/`2B` tắt trên `ACA-08` và `KPI-02`).<br>- Chỉ `POL-2027` đã ở trạng thái Active (30% Self : 70% L1). Chứng minh hệ thống là khung dùng chung (G8). |
| **B2** | `CS-GV-2` (01/03/2027) | `EMP-027` (Campus HR C01) → đổi sang `EMP-022` (Giáo viên) | 1. **8.2 Appraisal Cycle** (`/config/cycle`)<br>2. **3. Employee Goal Setting** → `GS-2027-022` (`/goal-setting/GS-2027-022`) | - Chu kỳ `CYC-2027` campus `C01` ở trạng thái `Active` gắn `POL-2027`.<br>- Tất cả 19 nhân viên C01 đã nộp mục tiêu (`Goal Submitted`); mở `GS-2027-022` của thầy Cao Minh Quân xác nhận đang dùng `TPL-TCH v2`, 11 KPI đúng trọng số và rubric đã được xem. |
| **B3** | `CS-GV-3` (01/08/2027) | `EMP-022` (Giáo viên) hoặc `EMP-020` (L1) | **6. My Review** (`/my-review`, chọn `CYC-2027`) hoặc **3. Goal Sheets** → `GS-2027-022` tab **Mid-Year** | - Cả 19 hồ sơ C01 đã `MY Completed`; màn hình Mid-Year chỉ hiển thị mức đánh giá (không hiện điểm số, BR-21.1).<br>- Mở chi tiết `COM-06`: 48/60 tiết (80% → `4A`), nhãn cảnh báo **"Chưa đạt mốc giữa năm"** — minh họa giá trị phát hiện sớm khoảng trống bồi dưỡng thường xuyên để kịp bù ở học kỳ 2. |
| **B4** | `CS-GV-4` (01/12/2027) | `EMP-020` (L1 Lâm Thị Thu) và `EMP-022` (Cao Minh Quân) | 1. **5. Team Review** (`/team-review`, chọn `CYC-2027` → `GS-2027-022`)<br>2. Tab **Year-End** và tab **Tổng kết** | - Mở `ACA-07`: tiến độ **108,13%** (86,5 / 80 điểm) hiển thị **thanh vượt mục tiêu (CR-035)** kèm vạch 100% và 2 ảnh phiếu dự giờ — trả lời trực tiếp câu hỏi **Q5** ("mức `2A` ra từ trung bình 4 phiếu dự giờ 86,5/100 có minh chứng đính kèm").<br>- Mở `KPI-01`: chỉ rõ chênh lệch **Self 96% (`2A`) vs L1 92% (`2B`)** kèm nhận xét L1 trích dẫn sổ theo dõi phụ đạo (*46/50 buổi có ghi nhận, 2 buổi tự khai chưa có chữ ký tổ trưởng*) và file minh chứng hai bên.<br>- Mở `VB-02`: Self `2A` vs L1 `3A` kèm nhận xét hành vi cụ thể; mở `COM-06` thấy thầy Quân đã hoàn thành **132/120 tiết** (`2B`).<br>- Sang tab **Tổng kết**: Self `7,68 (2A)`, L1 `7,49 (2B)`, tổng trước chuẩn hóa **`7,547 → 2A`**. |
| **B5** | `CS-GV-5` (21/12/2027) | `EMP-004` (Corporate HR) → đổi sang `EMP-022` (Giáo viên) | 1. **4. Normalization** (`/normalization`, chọn `CYC-2027`, campus `C01`)<br>2. **6. My Review** (`/my-review`, tài khoản `EMP-022`, tab **Tổng kết**) | - Ở menu 4: thấy biểu đồ bell curve của 19 nhân viên C01, mức gợi ý **`NL-M15` (−15%)** đã áp và `CYC-2027` đã **Published**, tab Cài đặt lưu snapshot lúc publish.<br>- Đổi sang `EMP-022`: thấy kết quả cuối cùng đã công bố **`3A`** (nhân viên thấy mức công bố, không lộ chi tiết chuẩn hóa nội bộ của L1/HR); đổi lại `EMP-020` hoặc `EMP-004` để mở "Xem chi tiết chuẩn hóa" (`7,547` → −15% → `6,4150`, mức `3A`). |

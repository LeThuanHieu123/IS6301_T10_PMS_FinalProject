# Báo cáo reviewer: Gate G1 (P1 baseline yêu cầu), soát spec/*.yaml, brief, tool

Ngày soát: 09/11/2026. Nguồn đối chiếu: docx và xlsx v9.2 (SHA khớp `spec/SOURCE.lock`), `spec/raw/*.json`, plan v0.3 (mục 3, 6, 7, 13), `docs/decisions/*`.

## 1. Kết luận

**FAIL (chưa qua G1).** Không có Blocker, nhưng có 15 Major. Nhóm Major chính:
- Có vế BR / bước TS giao cho increment không có dữ liệu để test.
- Một quyết định ở docx mục 8 chưa có chỗ nào trong spec.
- Hệ thống task (BR-32) mới phủ 5 / 13 task.
- Một số giá trị cấu hình bị viết cứng vào vế BR.
- Năm mâu thuẫn nguồn (finding 6, 8, 15) bị chọn ngầm, không ghi vào PROGRESS.
- Brief INC-01 (phải đạt DoR) có số liệu sai và bỏ phạm vi.
- `check_drift` không bắt được thay đổi ở docx.

Sửa xong các Major thì gọi reviewer soát lại G1.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng (trích ngắn) | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| 1 | Major | business_rules.yaml BR-32; docx Phụ lục A (table 44); plan mục 7 | Phụ lục A có 13 system task. YAML chỉ có 32.2 (task SP3), 32.3 (Calculate), 32.4 (Re-Calculate). Plan: INC-2 "BR-32 (hạ tầng thông báo)", nhưng YAML ghi `BR-32.1 owner: P3` | Thiếu vế cho 8 system task: SP5 Notify to Manager ×2 và Notify to Employee; SP6 Notify to Employee ×2 và Notify Respond to Manager; SP7 Notify to Manager; SP8 Notify Corp HR to start Normalization. Owner của hạ tầng thông báo lệch giữa plan và YAML | Thêm vế: notify Mid-Year (INC-6), notify sau YE self Submit (INC-7), Notify Corp HR to start Normalization (owner theo Q-09). Thống nhất owner BR-32.1 giữa plan và YAML |
| 2 | Major | business_rules.yaml BR-18; docx mục 8 dòng 18 (precedence 2); docx 4.9 | "Self rating của KPI Automation: … hệ thống gợi ý mức; nhân viên vẫn chọn được mức khác kèm nhận xét (giống L1)" | Quyết định đã chốt mà không có vế BR nào chứa. BR-18.1 - 18.3 chỉ nói về L1. Hệ quả: không owner, không test, không RTM | Thêm BR-18.4 (INC-7), source ghi docx mục 8 dòng 18 và docx 4.9. Q-02 phải áp cho cả nhân viên |
| 3 | Major | test_scenarios.yaml TS-31.1 (owner INC-6); business_rules.yaml BR-43.4 (INC-6); brief INC-06 "Không làm: Year-End" | TS-31 mong đợi: "01/10 tự đánh giá Year-End bình thường". BR-43.4: "không chặn Year-End" | Màn hình tự đánh giá Year-End thuộc INC-7. INC-6 chỉ test được vế này bằng cách dựng giả trạng thái, trái plan mục 7 | Tách TS-31.2 (INC-7): tự đánh giá Year-End ngày 01/10 với EMP-038, EMP-040, EMP-048 đã gắn cờ. Tách vế "không chặn Year-End" của BR-43.4 sang INC-7 |
| 4 | Major | BR-35.6, BR-35.7 (owner INC-2); TS-21.3 (INC-5); brief INC-02 "Không làm" | docx 5.1.2: "để ngày khóa không bị dời sau khi đã có goal sheet". docx mục 8 dòng 20: "khóa khi đã giao mục tiêu". Brief INC-02 tự ghi bước khóa sau khi giao mục tiêu làm ở INC-5 | Điều kiện kích hoạt khóa là đã có goal sheet, mà goal sheet thuộc INC-5. G4.2 không thể đủ 100% vế của mình nếu không dựng giả | Tách vế. INC-2 giữ: sửa được trước khi giao; năm và campus đã chốt; tỷ lệ / gia hạn / hạn L1 khóa từ Year-End; tên và mô tả. INC-5 sở hữu: Mid-Year start, số ngày khóa và số ngày Submit lại bị khóa sau khi đã có goal sheet |
| 5 | Major | BR-26.1, BR-27.1, BR-25.2 | BR-26: "Điểm TB của bell curve chuẩn = Σ(tỷ lệ chuẩn × điểm của mức) = 5.50". docx 6.6: "Corporate HR cấu hình tỷ lệ này (nút Settings…)". Menu 4 Settings có "guideline distribution, danh mục mức…, số người tối thiểu của pool". Role_Permission dòng 40: CHR C R U. Data_Dictionary: `tolerance` theo từng mức | YAML viết cứng "5.50 ÷ điểm TB pool", "±5%", "dưới 5 người". Mệnh đề cách tính 5.50 bị rơi. Nếu Corporate HR đổi guideline thì mức gợi ý vẫn tính theo 5.50, tức là sai nghiệp vụ | Viết vế theo cấu hình: TB chuẩn = Σ(standard_share × điểm của mức); ngưỡng cảnh báo = tolerance của từng mức; ngưỡng pool = số người tối thiểu trong Settings. Giữ 5.50 / 5% / 5 làm giá trị mẫu. Ghi rõ "điểm TB pool" là TB điểm Year-End số lẻ (Calibration_Pool C01: 123.46 / 19 = 6.498) |
| 6 | Major | BR-36.5 và permissions.yaml dòng "Xem L1 rating đã Submit và điểm Year-End trước chuẩn hóa" | Bên "thấy sau publish": Role_Permission dòng 35, EMP "Chỉ sau publish"; Bảng 3 dòng 4 "Không, tới khi publish"; docx 5.1.1 "…điểm Year-End hay final rating cho tới khi Corporate HR publish". Bên "chỉ thấy final": Bảng 3 dòng 8, docx 4.10, menu 6, D9 chỉ liệt kê "final rating, điểm self, điểm L1, nhận xét"; BR-28.2 "Nhân viên chỉ thấy rating cuối cùng" | Nguồn mâu thuẫn: sau publish, Employee có thấy điểm Year-End trước chuẩn hóa và mức L1 từng KPI không? Spec ghi cả hai phía: permissions `EMP: R/self (chỉ sau publish)`, còn BR-36.5 không có. Không ghi vào "Mâu thuẫn chờ chốt" | Ghi vào PROGRESS, hỏi BA lead (Q-04). Chốt xong thì sửa docx / xlsx ở v9.3 rồi sửa YAML |
| 7 | Major | statuses.yaml Normalization Record `Applied → Confirmed, event: confirm, actor: CHR, br: []` | Status_Catalog dòng 44: Confirmed do "Satisfied? = Yes". docx 4.10: "Gateway 'Satisfied?'… lặp tới khi hài lòng". Nguyên tắc BA lead (decision 0001, quy tắc reviewer): gateway Yes / No là sự hài lòng của con người, không phải nút | Tự thêm một nút "confirm" không có BR. Chưa định nghĩa sự kiện nào của hệ thống đặt Confirmed | Hỏi BA lead (Q-05). Đề xuất: hệ thống đặt Confirmed khi Corporate HR publish pool, không có nút riêng |
| 8 | Major | statuses.yaml Appraisal Cycle `Published → Closed, actor: CHR, owner: INC-8, br: []`; brief INC-08 | Status_Catalog dòng 26: "Corporate HR đóng chu kỳ". Role_Permission dòng 13: CHR "R". Menu 8.2: "Corporate HR (xem mọi campus)". Menu dòng 29: CHR "xem mọi chu kỳ" | Nguồn mâu thuẫn về người đóng chu kỳ. Không màn hình nào có nút đóng. Trạng thái Closed lại cần cho BR-35.8 (tắt policy) và BR-39.6 ("tới khi chu kỳ Closed") | Hỏi BA lead (Q-06). Chốt xong thì thêm vào Role_Permission / Menu ở v9.3 và vào brief INC-08 |
| 9 | Major | statuses.yaml Goal Sheet | Status_Catalog dòng 30, task của Assigned: "Automatically Assign Goal / Manually Re-Assign Goal / áp lại". docx 4.2: "Corporate HR phải bổ sung chức danh vào template rồi chạy lại từ SP1" | (a) Thiếu chuyển `Exception → Assigned` do chạy lại Automatically Assign Goal sau khi Corporate HR bổ sung template (BR-14.2). Chỉ có `manual_reassign_goal`. (b) Sau 31/07, Exception được giao lại thì thành Assigned và kẹt: không còn đường sang MY Completed hay Year-End. Không đạt tiêu chí G1 "mọi status có đường vào / ra" | Thêm (a). Với (b), hỏi BA lead (Q-07) rồi thêm guard ngày cho các chuyển từ Exception |
| 10 | Major | brief INC-01 AC-1 | AC-1: "10 department". Sheet Department có 9 dòng DEP-xxx. docx 3.2: "Department là danh mục chung (9 phòng ban)" | Acceptance criterion của brief đang DoR có số sai so với nguồn | Sửa thành 9 department. Đối chiếu lại các số khác: 7 org unit, 24 designation, 72 nhân viên và 56 tài khoản đã khớp |
| 11 | Major | brief INC-01 (Màn hình, Không làm); permissions.yaml dòng "Quản lý hồ sơ nhân viên, department, designation", `note` | Role_Permission dòng 6: CHR "C R U". Menu 7.1: "Corporate HR (quản lý)… Tab Designation: danh mục chức danh, Employee Category". Menu 8.3: "Tạo / khóa tài khoản… xem phạm vi dữ liệu của từng role". docx 3.1: bấm "Show details" một department thì mở org chart | Brief bỏ quyền C R U của Corporate HR với department / designation mà không có quyết định: note ghi "không có màn hình sửa tay hồ sơ". Thiếu tab Designation, thiếu khóa tài khoản, thiếu xem phạm vi dữ liệu của role. Org chart dùng "lọc" thay cho "Show details". Phần AUTO của brief vẫn ghi `CRU/all`, mâu thuẫn ngay trong brief | Thêm tab Designation (category, pms_eligible, template mặc định) và quản lý department. Thêm khóa tài khoản và xem phạm vi role. Nếu chỉ hồ sơ nhân viên là chỉ đọc (lấy từ HRMS) thì ghi rõ là mâu thuẫn Role_Permission dòng 6 với BR-45 / menu 7.2 và hỏi BA lead |
| 12 | Major | TS-04.1, TS-05.1 (INC-3), TS-08.1 (INC-5) | Template_Library: TPL-TCH, TPL-AST và mọi template khác đều Published v1. BR-38.2: "Published: không sửa trực tiếp; muốn sửa thì Revoke trước". TS-08 "map DES-SRT vào 2 template", trong khi Data_Dictionary Designation.template_code là 1 FK | Bước không ghi điều kiện đầu. Muốn chạy đúng luật thì phải Revoke rồi publish lại thành v2, làm hỏng mốc v1 → v2 mà TS-24 và TS-26 ở INC-4 cần. Nếu không thì phải dựng giả. TS-08 không nói sửa mapping ở màn hình nào | Thêm `given:` cho từng bước. Ví dụ: chạy trong scenario trước ngày 05/01/2026, khi template còn Draft (cũng là đường tạo seed), hoặc trên bản sao riêng. Với TS-08, nêu màn hình sửa "Designation áp dụng" và cách biểu diễn một designation thuộc 2 template |
| 13 | Major | tools/check_drift.py | Chỉ `refs` của BR, TS, Status, Permission và một bảng docx. `--stamp` ghi hash cho mọi dòng một lượt. Hash không gồm nội dung YAML | Lỗ hổng: (a) mọi mục docx (`docx_sections.json`) không được tham chiếu, nên chạy lại `extract_raw` (ghi lại SOURCE.lock) thì sửa ở docx 4.x, 5.1.2, 5.2, mục 8 lọt qua im lặng. (b) Một lần `--stamp` xóa mọi drift mà không bắt xem từng mục. (c) Sửa owner / rule trong YAML sau G1 thì không bị báo. (d) File sinh tự động: chạy `gen_structured.py` là nhận thay đổi, không có bước soát. (e) Sheet master data và golden (Sample_Calculation, Calibration_Pool, Rubric_Custom…) không được theo dõi | Theo dõi hash mục docx cho mọi mục spec trích từ docx. `--stamp <key…>` theo từng mục, kèm hash nội dung YAML. Thêm stamp cho nguồn của file sinh tự động. Liệt kê sheet golden và seed vào refs |
| 14 | Major | Toàn bộ spec | Rule có trong docx mà không có BR (ví dụ): 5.1.2 "Nếu ngày khóa rơi vào hoặc trước hạn nộp mục tiêu… cảnh báo Campus HR lúc kích hoạt". Bảng 22 "Mã không trùng". 5.2 E "Áp lại xong, hệ thống báo nhân viên và L1"; "nhân viên mới vào nhận luôn bản mới". 5.2 F "người bấm trước được ghi nhận; người sau thấy 'đã được xử lý bởi…'"; "người lưu sau được báo và phải tải lại". 6.4 "KPI 0%: không giao". Status_Catalog Template Draft "campus không thấy". 4.9 "Đã Submit thì khóa, L1 không sửa được self rating"; "Hiện cả mức gợi ý và mức L1 chọn". 4.10 cờ "Thiếu self-rating" trên board. 5.1.1 "Sau publish, Dashboard của Campus HR và L1 hiện cả điểm trước và sau chuẩn hóa" | Các rule đã chốt này không có owner, không vào RTM, không bị drift theo dõi. Gate G1 đòi đủ, plan 3.3 đòi truy vết | Thêm `spec/docx_rules.yaml` (DR-xx: mục docx kèm hash, rule, owner) hoặc thêm vế có source là docx. Đưa vào check_drift và rtm |
| 15 | Major | docs/PROGRESS.md "Mâu thuẫn chờ chốt: (không có)"; statuses.yaml | (a) docx 4.10: "Calculate Score pre Normalization và Notify Corp HR to start Normalization… được kích hoạt ngay khi L1 nộp điểm". Status_Catalog dòng 24 và Data_Dictionary `norm_start` 01/12: task này đổi chu kỳ sang Normalization; YAML chọn job 01/12. (b) Status_Catalog dòng 13: New đi tiếp "Applied / Approved / Waiting Approval", không có Revoked; BR-41.4 có New → Revoked; YAML theo BR. (c) Calibration_Pool EMP-022 dùng 7.76 nên ra 6.596; BR-22 và docx 6.5 ra 6.594 (golden ở plan 3.4 đọc từ cả hai) | Plan 3.1 bắt dừng và ghi lại. Spec chọn ngầm | Ghi cả 3 vào PROGRESS. (a) hỏi BA lead (Q-09). (b) ghi `note` theo BR (precedence 2). (c) sửa Calibration_Pool ở v9.3 (lấy 7.758) hoặc chốt golden lấy theo BR-22, trước INC-8 |
| 16 | Minor | BR-09.2 | BR-09 và docx 6.3: "L1 không chọn được mức đó" | YAML thêm "khi tự chấm" mà không có `note` | Thêm note (căn cứ TS-05 ghi chung "1A không chọn được") và hỏi kèm (Q-10) |
| 17 | Minor | BR-35.7 | BR-35: "năm và campus **đã chốt** khóa ngay". docx bảng 22: "Campus đã có chu kỳ chốt policy thì không bỏ ra được" | YAML ghi "năm, campus khóa ngay", tức khóa cả danh sách campus. Nghĩa bị đổi | Sửa thành: không bỏ được campus đã có chu kỳ chốt; vẫn thêm được campus khác |
| 18 | Minor | BR-29.3, BR-45.6 (INC-7) | BR-29: "rating và comment đã Submit giữ nguyên" (comment là của Mid-Year) | L1 đổi giữa Mid-Year thì không có vế nào ở INC-6 | Tách vế Mid-Year cho INC-6 |
| 19 | Minor | permissions.yaml | Dòng Appraisal Policy (owner INC-2): EMP "R (tỷ lệ, ở tab Year-End)". Dòng nhận xét của L1 và dòng xem L1 rating (owner INC-7): EMP "sau publish" | Có ô quyền chỉ test được ở increment khác: tab Year-End là INC-7, publish là INC-8. `rtm.py` cũng không quét permissions, visibility, transitions, nên owner ở ba khối này không được kiểm | Cho phép owner theo từng ô, hoặc tách dòng. Mở rộng rtm cho các khối này |
| 20 | Minor | statuses.yaml | Menu 8.3: "Tạo / khóa tài khoản". docx 5.1.2: "chỉ xóa policy chưa chu kỳ nào dùng". Campus Template `from: "*"` → New | User Account thiếu `-` → Active (CHR tạo) và CHR khóa tay. Policy thiếu chuyển xóa. `"*"` gồm cả Waiting Approval, mà thực tế không xảy ra (revoke trước sẽ đổi WA thành Withdrawn). `Applied → Applied` cũng không có trong nguồn | Thêm chuyển còn thiếu. Liệt kê rõ các status nguồn thay cho `"*"` |
| 21 | Minor | statuses.yaml Goal Sheet, `note` của `calculate_score_pre_normalization` | docx 4.10: "kích hoạt ngay khi L1 nộp điểm" | Diễn giải này đúng nhưng note dựa vào BR-36.2, trong khi căn cứ thẳng là docx 4.10. Hệ quả chưa ghi: YE Manager-Rated chỉ tồn tại thoáng qua, nên D1 phải đếm Pre-Normalized là "L1 đã chấm" | Sửa note và ghi hệ quả vào brief INC-9 |
| 22 | Minor | field_map.yaml | `template.revoked_at type: "Text / Datetime / Text"`, `template_kpi_line.target type: "Decimal / Y/N"`, `appraisal_policy.version type: "Int / Text"` | Tên field đã tách đúng, nhưng kiểu dữ liệu không tách: mỗi cột mang cả chuỗi kiểu | Tách kiểu theo vị trí (cẩn thận "Y/N"). Nếu không tách thì ghi kiểu theo từng cột bằng tay ở P2 |
| 23 | Minor | Plan mục 7 | INC-4 không liệt kê TS-27, trong khi YAML giao TS-27.2 và 27.3 cho INC-4. Dòng "Chỉnh ở P1" chèn giữa dòng INC-8 và INC-9 làm vỡ bảng Markdown | Plan và spec lệch nhau; bảng hiển thị sai | Cập nhật bảng, đưa ghi chú xuống dưới bảng |
| 24 | Minor | statuses.yaml `auto_assign_goal`; brief INC-04 / INC-05 | docx 4.4: "Apply Template Library to Employee… chuyển sang SP3". Menu 3: "Campus HR: apply template…, hệ thống tự giao" | Hai thao tác "Apply" khác nhau chưa tách rõ: Apply ở 2.2 (bản campus thành Applied) và Apply cho nhân viên ở menu 3. Chưa ghi sự kiện nào kích hoạt Automatically Assign Goal | Đặt 2 event riêng; ghi trigger của `auto_assign_goal` |
| 25 | Minor | Một số vế bị rơi mệnh đề | BR-05: "Corporate HR customize cho phù hợp". BR-06: "áp cùng range / description". BR-39: "không có bước duyệt riêng"; "cửa sổ… từ khi chu kỳ giao mục tiêu". BR-43: "vẫn ở danh sách ngoại lệ của menu 3". Data_Dictionary policy: "Bật / tắt ghi sự kiện, không tạo version". BR-02.3 thiếu ngoại lệ KRA 0% khi campus gửi duyệt | Rơi nội dung nhỏ nhưng có thể thành hành vi sai | Bổ sung vào các vế tương ứng |
| 26 | Minor | TS-17.1; BR-39.6 | TS-17: "đổi tỷ lệ self sang 0%", trong khi BR-35.7 khóa tỷ lệ từ 01/10. BR-39.6: "tới khi chu kỳ Closed" | TS-17 chỉ test được ở mức engine. Vế "sau Closed được đổi lại" không test được ở INC-4 | Ghi note "test engine, không qua policy" cho TS-17. Tách vế Closed của BR-39.6 sang INC-8 |
| 27 | Nit | permissions.yaml `visibility` | Bảng 3 ghi "Xem, viết…", YAML ghi "xem, viết…" | Không còn là bản sao nguyên văn | Giữ nguyên chữ hoa như nguồn, hoặc ghi rõ là đã chuẩn hóa chữ hoa |
| 28 | Nit | TS-18.1 | Nguồn: "thử gia hạn tới 09/11" | YAML ghi "thử 09/11", dễ đọc thành ngày thao tác | Sửa câu |

## 3. Câu hỏi cho BA lead

Mỗi câu kèm đề xuất của reviewer.

- **Q-04 (trước INC-8).** Sau publish, Employee có thấy điểm Year-End trước chuẩn hóa (7.758 / 2A) và mức L1 từng KPI không?
  - Đề xuất: thấy final rating, điểm self tổng, điểm L1 tổng, mức self / L1 từng KPI và nhận xét của L1; không thấy điểm Year-End số lẻ trước chuẩn hóa và mức % chuẩn hóa.
  - Lý do: đa số nguồn ghi như vậy (menu 6, Bảng 3 dòng 8, docx 4.10, D9, BR-28.2). Sửa câu chữ của Role_Permission dòng 35, Bảng 3 dòng 4 và docx 5.1.1 ở v9.3.
- **Q-05 (trước INC-8).** Normalization Record sang Confirmed bằng sự kiện nào?
  - Đề xuất: hệ thống đặt Confirmed khi Corporate HR publish pool, không có nút "Xác nhận".
  - Lý do: đúng nguyên tắc gateway Yes / No là sự hài lòng của con người.
- **Q-06 (trước INC-8).** Ai đóng chu kỳ (Published → Closed), ở đâu?
  - Đề xuất: Corporate HR bấm "Đóng chu kỳ" ở 8.2 khi pool của chu kỳ đó đã publish. Bổ sung X vào Role_Permission dòng 13 và vào menu 8.2.
  - Lý do: theo Status_Catalog. Cần Closed để mở lại đổi bản đang dùng (BR-39) và tắt policy (BR-35).
- **Q-07 (trước INC-5).** Goal sheet còn Exception sau khi tự đóng Mid-Year (31/07) có được giao lại không?
  - Đề xuất: chỉ giao lại (tay hoặc tự động) tới hết `my_close_date`. Sau đó Exception giữ nguyên, người đó không được đánh giá trong chu kỳ.
  - Lý do: tránh goal sheet kẹt ở Assigned; khớp BR-43.3 "Exception giữ nguyên".
- **Q-08 (trước INC-8).** Người được L1 chấm trễ vào pool sau khi pool đã áp mức thì sao? Theo statuses.yaml, pool chỉ publish được khi mọi người đã Normalized.
  - Đề xuất: không tự áp. Người đó ở Pre-Normalized; Corporate HR áp lại mức (vòng mới, có lý do) rồi mới publish được.
  - Lý do: "hệ thống gợi ý, con người quyết định" và BR-44.4 "mức gợi ý tính lại".
- **Q-09 (trước INC-2 / INC-7).** "Notify Corp HR to start Normalization" chạy khi từng L1 Submit (docx 4.10) hay một lần ở `norm_start` 01/12 (Status_Catalog, Data_Dictionary)?
  - Đề xuất: một lần ở 01/12, cùng lúc chu kỳ sang Normalization. L1 Submit trễ sau 01/12 thì báo Corporate HR có người mới vào pool. Sửa câu ở docx 4.10.
- **Q-10 (nhỏ, trước INC-7 / INC-8).**
  - (a) Mức đã tắt Enable Rating thì nhân viên cũng không chọn được khi tự chấm? Đề xuất: có, căn cứ TS-05 ghi chung "1A không chọn được".
  - (b) Mức gợi ý rơi đúng nửa bước, ví dụ −7.5% hay +12.5%, thì làm tròn thế nào? Đề xuất: làm tròn ra xa 0 (−7.5% thành −10%), cho đối xứng với quy tắc "từ .5 lên" của BR-21.
- **Mở rộng Q-01.**
  - Các mốc "Từ ngày" khác ở Appraisal_Cycle mục C ("Mid-Year: L1 chấm" từ 21/06, "Year-End: L1 chấm điểm" từ 01/11) cũng chưa rõ có chặn không. Data_Dictionary không có field cho hai mốc này.
  - Đề xuất: chỉ các mốc có field trong Data_Dictionary mới chặn hoặc chuyển giai đoạn; các mốc còn lại là mốc kế hoạch.
- **Q-03 có thể đóng bằng nguồn.** Sheet Normalization ghi "Dung sai 0.05" theo từng mức, cùng đơn vị với "Tỷ lệ chuẩn 0.23". docx 6.7 C có ví dụ 2B 30% so với 12%. Vậy độ lệch tính theo điểm phần trăm. Nên ghi bằng chứng này vào note BR-27.1 thay vì chờ trả lời.

## 4. Đã kiểm tra mà không thấy lỗi

**Độ đủ và kết quả tool**
- Đủ 45 / 45 BR, 33 / 33 TS, 41 / 41 dòng Status_Catalog, 39 / 39 dòng Role_Permission.
- ID vế / bước không trùng; owner hợp lệ.
- `check_drift`: 159 dòng, chỉ có lỗi "not reviewed yet", không có lỗi nào khác.
- `gen_structured --check` và `gen_briefs --check` đều OK.

**Bảng 3 và file sinh tự động**
- Khối `visibility` khớp đủ 8 dòng Bảng 3 (trừ chữ hoa, xem Nit 27).
- Data_Dictionary 183 / 183 dòng.
- field_map: 23 dòng gộp field tách tên đúng.
- milestones: 11 / 11 dòng của mục C.
- menu: 14 + 8 + 4 + 10 dòng.
- glossary: 97 thuật ngữ từ 5 bảng.

**Tính lại ngày và điểm**
- Ngày: khóa 02/05 (ngày cuối 01/05); hạn Submit lại 22/03, 28/02, 27/04, 08/05.
- 31/10/2026 là thứ Bảy, nên gia hạn tối đa tới 06/11 và 09/11 là ngày làm việc thứ 6; 30/11 là thứ Hai.
- Điểm: 7.758 ra 2A; 5.634 ra 3A; 6.594 ra 2B; 7.62.
- Mức gợi ý tính lại từ Calibration_Pool:

| Pool | TB điểm | Mức gợi ý |
|---|---|---|
| C01 | 6.498 | −15% |
| C02 | 5.567 | 0% |
| C03 | 5.85 | −5% |
| C04 | 4.417 | +15% (chạm trần) |
| C05 | 5.217 | +5% |

- TB bell curve chuẩn = 5.50. Số người được đánh giá: 43 = 19 + 4 × 6.

**Quy tắc gán role tạm của INC-01 (AC-8)**
- Tính lại khớp cột "Role trong PMS" của cả 56 / 56 tài khoản.

**Các diễn giải đã soát**
- L1 Submit Year-End chỉ từ YE Self-Rated / YE Self-Missing: đúng thứ tự trong Status_Catalog.
- YE Manager-Rated sang Pre-Normalized ngay khi L1 Submit: có căn cứ ở docx 4.10.
- Chỉ publish từ Normalized: đúng Status_Catalog và TS-15.

**Việc chuyển engine tính điểm sang INC-7**
- BR-20, BR-21, BR-33.1, TS-12, TS-17 chuyển sang INC-7 là hợp lý: docx 4.10, BR-36.2 và menu 5 đều cho L1 / Campus HR xem điểm trước chuẩn hóa ngay sau khi L1 Submit.

**Câu hỏi mở và vế BR / bước TS còn lại**
- Q-01, Q-02, Q-03 được tham chiếu đúng ở mục 13 của plan.
- Các vế BR và bước TS còn lại đúng nguồn, owner khả thi theo thứ tự INC-1 tới INC-9.

**Tool**
- `extract_raw` có chặn ô công thức chưa được Excel tính lại.

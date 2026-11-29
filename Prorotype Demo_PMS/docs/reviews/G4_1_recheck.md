# G4.1 recheck: INC-1 sau decision 0008 và sửa F1 - F5 | 10/11/2026 | Thẩm định viên PMS (Opus)

Phạm vi: chỉ phần vừa đổi.
- Tài liệu: decision 0008; `_build_scripts/patch_v94_inc1.py`; docx / xlsx v9.4 qua `spec/raw` (so với snapshot `INC-1-built`).
- Spec: `spec/permissions.yaml` PM-01, PM-02; `menu.yaml`; `menu_access.yaml` MN-7.2; `docx_rules.yaml` DR-38 và section8 dòng 52.
- Brief INC-01 (mục 1, 2, AC-4, AC-13) và INC-05 (DoR).
- Code: `snapdiff INC-1-built INC-1-fixes` (6 file thêm, 32 file sửa).
- Thử API thật trên `pms_review`: reset seed lúc đầu và lúc cuối.

## 1. Kết luận

**PASS.** Q1, Q2, Q3 và F3 - F5 đã sửa đúng decision 0008. Mỗi vế có test, và test sẽ đỏ nếu rule hỏng. Không còn Blocker / Major / Minor. Còn 4 Nit, không chặn gate.

- `check_all --gate INC-1`: mọi bước OK, trừ drift FAIL vì 12 ref chờ stamp (đúng như dự kiến).
- 90 test xanh; RTM INC-1 21/21.

## 2. Đối chiếu từng mục

| Mục | Kết quả | Bằng chứng |
|---|---|---|
| Q1, tài liệu v9.4 | Đúng | Đổi đủ các chỗ, khớp patch: mục 8 dòng 34; 3.1 "Ai xem được"; Menu_Structure 7.1, 7.2; bảng menu theo role (ô L1, EMP); Role_Permission ô L1, EMP của dòng org chart và dòng hồ sơ; phiên bản 9.4 ở đầu docx và README. Ngoài các chỗ đó, so với `INC-1-built` không có bảng hay đoạn nào khác bị đổi. |
| Q1, chữ "campus mình" còn sót | Không còn chỗ dùng sai | Mọi chỗ "campus mình" còn lại trong docx / xlsx đều nói về **Campus HR** (template, policy, chu kỳ, dashboard, Hình 5, ô CAHR của PM-01, PM-02 và của bảng menu theo role). Campus HR giờ chỉ gán được cho người ở campus (Q2c), nên chữ này vẫn đúng. Không còn câu "người ở HQ: HQ" ở spec, brief hay code. |
| Q1, code | Đúng | `core/scope.org_subtree`: "campus" = đơn vị mình cộng các đơn vị con. Thử: EMP-002 mở được panel của 5 Principal và chart của mọi campus. Khi EMP-037 và EMP-036 cùng nghỉ, EMP-002 (backup đang làm thay ở C02) mở được chart C02, chỉ thấy người Active. Campus HR C02 vẫn bị 403 khi mở chart HQ và panel EMP-003. L1 thêm team (`PLUS_TEAM`), chỉ người Active. Trong spec, chỉ PM-02 có ô "campus" cho L1 / EMP, nên việc đổi nghĩa "campus" toàn cục không lan sang rule khác. |
| Q2, ba chặn ở 8.3 | Đúng | `guards.py`; `allowed_actions` có thêm `remove_chr`, `assign_cahr`. Thử: tài khoản của chính mình chỉ còn `['edit_roles']`; Corporate HR khác có `lock`, `remove_chr`; EMP-002 ở HQ không có `assign_cahr`. Tự thêm CAHR cho chính mình (ở HQ) → 409 `DEC-0008`. Vế (b) qua HTTP chỉ xảy ra cùng vế (a), nên test gọi thẳng hàm chặn; cách test này đã ghi ở PROGRESS (chỗ tự diễn giải 10). |
| Q3, DR-38 | Đúng | Thử: CHR thấy Reports To của EMP-041 là "EMP-036 Phạm Văn Toàn (đã nghỉ) · Backup đang làm thay: Trần Quốc Bảo (EMP-002)". Panel 7.1, L1 và Employee vẫn thấy "Vị trí trống". Test `test_reports_to_of_a_leaver_named_for_hr_only_in_directory` kiểm cả 4 role và panel. |
| F3 | Đúng | Brief INC-05 có thêm DoR (giữ role Employee khi người đó đã có goal sheet); câu chữ trên màn hình đã đổi. |
| F4 | Đúng | Đã thêm chỗ tự diễn giải 8 vào PROGRESS, kèm test `test_back_to_active_keeps_account_locked_until_hr_unlocks`. |
| F5 | Đúng | Test `test_leaver_without_reports_simply_disappears`: không có ô vị trí trống, C02 còn 8 người. |

## 3. Nit (không chặn; sửa khi tiện)

| # | Vị trí | Vấn đề | Đề xuất |
|---|---|---|---|
| 1 | docx mục 8 dòng 34, 3.1, Menu_Structure 7.1 ("L1 thêm direct report" ở org chart theo người) và chỗ tự diễn giải 9 trong PROGRESS | Nguồn ghi L1 thấy thêm direct report ở cả org chart. Code chỉ thêm người đó ở 7.2 và panel; org chart của đơn vị khác vẫn 403. Hiện không có dữ liệu nào rơi vào case này (người duy nhất có direct report ở đơn vị khác là EMP-002 ở HQ, đã thấy mọi campus), và chỗ này đã ghi ở PROGRESS. | Giữ code. Lần build tài liệu sau, thêm vào dòng 34: "direct report ở đơn vị khác: xem ở Employee Directory và panel". |
| 2 | docx mục 8 dòng 34 ("mọi người làm ở HQ xem mọi campus") với DR-32 | Hiểu theo chữ thì cả tài khoản HQ chưa có role cũng xem mọi campus. Code theo DR-32: thử thì tài khoản này nhận 403 ở `/employees`, và đó là hành vi đúng. | Khi build lại, sửa thành "mọi người làm ở HQ có role". |
| 3 | `pages/OrgStructure.tsx:39`, `components/org/DesignationTable.tsx:15` | Câu chữ cho người dùng có tên giai đoạn nội bộ "(áp dụng từ INC-5)". | Đổi thành "Goal sheet đã giao giữ nguyên; cờ chỉ áp dụng cho lần giao mục tiêu sau". |
| 4 | `core/scope.py` docstring "BR-12"; `docs/design/03_Screens_API.md:28` | BR-12 chỉ có BR-12.1 (về Corporate HR); gốc của việc kế thừa theo cây Org Unit là docx 3.2. Dòng 7.2 trong design 03 vẫn ghi "CHR (mọi campus), CAHR (campus mình)", thiếu L1, EMP và HQ. | Ghi "docx 3.2, decision 0008". Cập nhật dòng 7.2 của design 03 theo PM-02 v9.4. |

## 4. Drift: 12 ref chờ stamp

Đã so từng ref với `INC-1-built`; mọi thay đổi khớp `patch_v94_inc1.py` và decision 0008, không có thay đổi ngoài ý muốn:
- `docx_section::(đầu tài liệu)`: dòng phiên bản 9.4.
- `docx_table::12`: 3.1 "Ai xem được".
- `docx_table::17`: Menu 7.1, 7.2.
- `docx_table::18`: bảng menu theo role, ô L1, EMP.
- `docx_table::43`: mục 8 dòng 34, 52.
- `row::Role_Permission::…#PM-01` và `#PM-02`: ô L1, EMP; spec đã chuẩn hóa đúng nghĩa (scope `campus` cộng ghi chú cây Org Unit; L1 "cộng direct report").
- `sheet::Menu_Structure`, `sheet::README`.
- `yaml::docx_rules.yaml::DR-38` (mới; `contains` khớp dòng 52).
- `yaml::docx_rules.yaml::section8` (dòng 52 trỏ thêm DR-38).
- `yaml::menu_access.yaml` (ghi chú MN-7.2; quyền Y / N không đổi).

**Đồng ý stamp: CÓ** (cả 12 ref).

# G4.3 CR-015 + CR-016: review sau code | 20/11/2026 | Thẩm định viên PMS (Opus, session mới)

Phạm vi: decision 0015, 0016; CR-015, CR-016; chuẩn UI mục 6, 9, 10, 11; brief INC-03, dòng 8.1 / 8.4 của brief INC-02; snapdiff `before-CR-015` → hiện tại (backend/app, frontend/src, spec, backend/tests, e2e, alembic); spec từ `before-CR-012` (lần stamp cuối 19/11 17:38) để soát 19 ref drift; xlsx 16.1 soát bằng `xl_grep`. Không chạy lại gate, không mở app (đọc code và E2E).

## 1. Kết luận

**PASS có điều kiện.** 0 Blocker, **1 Major** (F1: test "Demo tools và job không đổi Cập nhật" luôn xanh dù luật bị phá). Code của stamp, rich text, quyền và bảng CR-016 đúng decision 0015 / 0016. **Cả 19 ref drift stamp được** (mục 3), sau khi sửa F1, theo 0016 B5.

## 2. Findings

| # | Mức | Vị trí | Bằng chứng | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|---|
| F1 | **Major** | `backend/tests/test_cr015_stamps_text.py:30-39` | Test lấy CYC-2025 (Closed) rồi đẩy ngày 01/01 → 01/02/2026. Job duy nhất (`stage_job`) chỉ chạm chu kỳ Active / Mid-Year / Year-End vào 01/06, 01/10, 01/12 | Trong khoảng ngày đó không có gì đổi, nên test xanh kể cả khi bỏ nhánh `/api/demo` ở `auth.current_actor`. Luật B3 của bro ("job chuyển giai đoạn không đổi cập nhật") không có test thật canh | Chạy `S-CYC2026`, đẩy ngày tới 01/06/2026: CYC-2026 C01 sang Mid-Year mà `updated` giữ nguyên. Thử bỏ nhánh `/api/demo` để thấy test đỏ rồi trả lại |
| F2 | Minor | `pages/KpiLibrary.tsx:113` ↔ `pages/KraDetail.tsx` (tab KPI) | 2.1: `canCreate={canCreate}`; trang KRA: `canCreate && k.addable` | Ví dụ: Hủy kích hoạt KRA-08 (ngày reset, chưa template nào Published), mở KRA-08 ở 2.1: nút "Tạo KPI" vẫn hiện, ô KRA không khớp lựa chọn nào, bấm lưu thì bị báo "KRA-08 đang Inactive". Trái chuẩn UI mục 6 "Không hiện nút rồi báo lỗi"; trang KRA lại ẩn đúng | 2.1 dùng `canCreate && g.kra.addable` như trang KRA |
| F3 | Minor | `services/cycle/cycles.py:36-38` | "Mô tả … sửa được ở mọi status" | DR-42 (docx mục 8 dòng 62): từ Active chỉ sửa tên và ngày mở Mid-Year. Ví dụ CYC-2026 C01 đang Active vẫn sửa được Mô tả. Chỗ này chưa ghi ở CR-015 hay brief INC-02. Câu docstring cũng sai: Closed bị chặn | Chờ Q2; ghi kết quả vào "Chỗ tự diễn giải" của brief INC-02 và sửa docstring |
| F4 | Minor | `e2e/test_cr015_ui.py:43-59`; `e2e/test_cr016_tables.py` | E2E popup chỉ đi đường thành công trên TPL-DRAFT; thứ tự cột chỉ kiểm 8.1, 8.4 | Không test nào đỏ nếu: nút "Thêm KRA & KPI" hiện ở template Published (TPL-TCH sau `S-TPL2026`) hoặc với Campus HR; ô trọng số để trống ở bước 2 không báo lỗi dưới ô (CR-015 mục 7); 2.1, 8.2, 8.3 đổi thứ tự cột | Thêm 1 E2E: TPL-TCH Published → nút đếm 0; TPL-DRAFT bỏ trống "Trọng số KRA KRA-08 (%)" → lỗi dưới ô. Dùng lại `HEADS` cho 2.1, 8.2, 8.3 |
| F5 | Nit | `core/stamps.py:9` ("One place does it"); `services/notify/settings.py:66`; `services/policy/policies.py:111` | Hook chỉ ghi khi bản ghi đổi thật; policy, thông báo ghi tay mỗi lần lưu | 8.4 bấm Sửa rồi Lưu mà không đổi gì thì Cập nhật vẫn đổi; KRA-07 làm vậy thì không đổi | Một quy tắc cho mọi bản ghi; ghi chú vì sao policy và thông báo ghi tay (cột có FK Employee, không nhận SYS) |
| F6 | Nit | migration `e0150a1b2c3d` | Chu kỳ, thông báo backfill 15/12/2025 | Khác seed (chu kỳ: 30 ngày trước ngày bắt đầu); thông báo có thể ghi người sửa sau mà giờ là 15/12/2025. Chỉ đúng sau reset-demo | Ghi 1 dòng ở CR-015: sau migrate chạy reset-demo |
| F7 | Nit | `tools/check_drift.py` (vòng `statuses.yaml`) | KRA có `source_keys: []` | Mục KRA của `statuses.yaml` (CR-014) không có ref drift nào: sau này sửa luồng KRA thì `check_drift` không báo | Thêm ref `yaml::statuses.yaml::KRA` |
| F8 | Nit | `components/template/TemplateCampuses.tsx:12`; brief INC-02 dòng 23 (8.2) | Tab Campus dùng `Table` trần; brief 8.2 còn cột Campus, Ngày mở Mid-Year, Ngày khóa điều chỉnh | Tab Campus không có cột `#` (chuẩn UI mục 6: bảng trong tab dùng `DataTable`). Brief 8.2 không khớp code (Chu kỳ, Thời gian, Policy đã chốt, Tạo, Cập nhật, Status) | Dùng `DataTable paged={false}`; sửa dòng 8.2 của brief |

## 3. Drift: 19 ref (spec YAML so với nguồn)

Không có ref nào phải giữ lại. Stamp từng ref sau khi sửa F1. Lý do trích 0016 A5; riêng 3 ref Status_Catalog KPI trích thêm 0014 A1 / B2.

| Ref | YAML = nguồn? | Ghi chú |
|---|---|---|
| `docx_section::(đầu tài liệu)`, `docx_table::01` | Có (không có YAML) | Dòng phiên bản 16 và mục "Bản 16" |
| `docx_section::4.3 …`, `row::Business_Rules::BR-42#BR-42`, `yaml::docx_rules.yaml::DR-48`, `docx_table::44`, `yaml::docx_rules.yaml::section8` | Có | BR-42.4 và DR-48 đúng chữ BR-42 (xlsx) và mục 8 dòng 68; `section8` thêm 68 → DR-48. Vế "kể cả khi đổi cách đo của KPI đang Lower sang Number" là hệ quả của "KPI Number luôn Higher", không phải luật mới |
| `docx_table::08`, `docx_table::17`, `sheet::Data_Dictionary`, `sheet::Menu_Structure` | Có | `glossary.yaml`, `menu.yaml`, `data_dictionary.yaml` (sinh tự động) khớp chữ mới về chiều tốt Lower |
| `row::Status_Catalog::KPI \| Active / Draft / Inactive#statuses.yaml:KPI` (3 ref) | **Khác có chủ đích** | YAML cho Inactive → Active; Status_Catalog ghi "-". Theo lời bro ở 0014 A1 ("vẫn bật/tắt kích hoạt KRA - KPI bình thường"), không sửa xlsx. Stamp được, lý do trích 0014 |
| `row::Test_Scenarios::TS-29#TS-29` | Có | TS-29.3 đúng TS-29 (xlsx); bước "đổi sang Percentage rồi lưu lại" lấy từ ví dụ của BR-42 (xlsx) |
| `sheet::KPI_Library`, `sheet::README` | Có | `xl_grep`: ACA-06 Target 80, COM-04 Target 4, README dòng 16.1 (và 16). Docx không đổi ở CR-015 (SOURCE.lock chỉ đổi sha xlsx). Seed đọc thẳng target, trống thì dừng nạp |
| `yaml::menu_access.yaml` | Có | YAML không đổi; Menu_Structure chỉ đổi chữ "Chức năng chính" của 2.1, không đổi cột role (MN-2.1: CHR Y, CAHR Y) |
| `yaml::physical_overrides.yaml` | Có | Data_Dictionary: Policy có `created_by / updated_by / updated_at`, Notification có `updated_by`, KPI `description` Text(500) bắt buộc, Policy `description` Text(500). Phần thêm (4 cột người / thời gian, Mô tả KRA / chu kỳ, Ghi chú tài khoản, kiểu Text giữ định dạng) đúng 0015 B3 / B4. Bỏ `nullable kpi.target` đúng xlsx 16.1 |

## 4. Câu hỏi cho BA lead

- **Q1. Bản ghi do scenario Demo tools tạo hoặc sửa ghi tên ai?** Hiện scenario tính là "Hệ thống". Ví dụ: sau `S-CYC2026`, cột Tạo của CYC-2026 C01 ghi "Hệ thống", nhưng tab History ghi Campus HR C01 clone. Sau `S-TPL2026`, 8 template ghi "Cập nhật 15/12/2025 · Bùi Thị Thảo", còn dòng Publish ghi Phạm Đức Long 05/01/2026. **Đề xuất:** scenario ghi tên người mà nó đóng vai (khớp History và TS). Chỉ reset, job, đồng bộ HRMS và đẩy ngày ghi "Hệ thống".
- **Q2. Mô tả của chu kỳ có sửa được sau khi kích hoạt không** (DR-42 chỉ cho sửa tên và ngày mở Mid-Year)? **Đề xuất:** cho sửa, trừ Closed. Mô tả là field prototype, không đổi mốc ngày hay luật. Ghi vào brief như một chỗ ngoài DR-42.

## 5. Đã kiểm tra mà không thấy lỗi

- **Stamp:** hook `before_flush` lấy người từ `current_actor`; đường `/api/demo` bỏ người; job chỉ chạy qua `/api/demo/clock`. Bản ghi mới nhận cả 4 thông tin. Lưu hoặc đổi status (Kích hoạt, Publish, Revoke, khóa tài khoản) ghi lại "cập nhật". Đổi role tài khoản gọi `touch`. Seed: EMP-011, 15/12/2025 08:00; chu kỳ 30 ngày trước ngày bắt đầu (≤ 15/12/2025); thông báo EMP-004; policy `created_at` = version đầu. Backfill: thêm cột nullable → điền → NOT NULL.
- **Rich text:** backend chỉ giữ p, br, strong, em, u, ul, ol, li, không thuộc tính; script / style mất cả chữ; chữ được escape. Giới hạn đếm chữ; KPI `<p></p>` báo "Mô tả bắt buộc". 6 form có giới hạn khớp backend (1000 / 500 / 1500 / 500 / 1000 / 500). Viewer dựng React element; cả `src` không có `innerHTML` / `dangerouslySetInnerHTML`. Tiptap tắt heading, link, code, strike.
- **Quyền:** nút Tạo KPI ở thanh công cụ theo `can_create`; ô KRA chỉ có KRA `addable` (Active); backend chặn KRA Inactive. Có trang `/library/kra/:code`. Popup chỉ hiện khi có `edit` (Draft / Revoked). Popup lưu bằng `PUT` cùng `toForm` + `revision` (DR-05); backend kiểm BR-01.1, BR-02.x, KRA Inactive. Khóa lỗi `kra.<mã>.kra_weight` / `kpi.<mã>.weight_in_kra` khớp ô.
- **CR-016:** thứ tự cột đúng B2 ở 2.1, 2.2, 8.1 - 8.4, tab Campus, History chu kỳ, Chu kỳ đã chốt, Template dùng KPI; 7.2 Status cuối. Tiêu đề "Thao tác" có chữ, cột này khóa phải. `#` + tên khóa trái; 2.1, tab KRA & KPI và popup dùng `lock={2}`. Khi bảng tràn (`data-overflow`) cột tên 14rem. Thẻ KPI mở ra đứng yên, rộng bằng khung. Lưới rubric giữ cột "Bật".
- **Test đổi:** `test_inc3_library.py`, `test_inc2_config.py` chỉ sửa theo dòng meta "|" và thẻ KPI, không nới điều kiện. Không file nào quá 300 dòng (trừ `schema.d.ts` tự sinh); file mới mỗi file một việc.

## 6. Recheck F1 (20/11/2026)

**F1: đã đóng.** Lượt recheck duy nhất, chỉ xét F1 (Major). Các finding khác session làm việc báo đã xử lý: không recheck.

- **Test mới** (`backend/tests/test_cr015_stamps_text.py:28-38`):
  - Corporate HR EMP-004 chạy `S-CYC2026`. Campus HR EMP-027 mở CYC-2026 C01: Active, Tạo = Cập nhật = SYS.
  - EMP-004 đẩy ngày tới 01/06/2026. CYC-2026 C01 thành **Mid-Year** (job đổi giai đoạn chạy thật, trong lệnh của người đã đăng nhập), còn `updated` giữ nguyên.
  - Nếu `current_actor` giữ người ở `/api/demo`, job sẽ ghi Cập nhật = EMP-004 và assert cuối đỏ. Bản cũ không có bước nào đổi bản ghi nên không bao giờ đỏ.
- **Chạy:** `PMS_DB=review`, `pytest tests/test_cr015_stamps_text.py`: **4 passed**.
- **Thử phá:** session làm việc báo đã thay điều kiện `/api/demo` bằng `if False and …` và thấy test đỏ ở `after['updated'] == before['updated']`. Mình không sửa được `auth.py` để tự thử, nhưng đọc code thì đúng như vậy.
- **Code sau sửa:** `backend/app/core/auth.py` giống từng byte bản snapshot `after-CR-016` (sha `bffa168c016e`). Từ snapshot đó, `backend/app` chỉ đổi docstring ở `core/stamps.py` (F5) và `services/cycle/cycles.py` (F3), không đổi logic.
- **Spec và drift:** spec không đổi so với `after-CR-016`. `check_drift` vẫn đúng 19 ref như mục 3, không thêm lỗi mới.
- **Ghi chú (không chặn):** dòng 35 kiểm "Tạo = SYS" theo cách hiện tại "scenario = Hệ thống". BA lead trả lời Q1 khác thì sửa dòng này; phần kiểm job (dòng 36 - 38) vẫn đúng.

**Drift: 19 ref stamp được ngay.** Stamp từng ref như mục 3. Lý do trích 0016 A5; riêng 3 ref Status_Catalog KPI trích thêm 0014 A1 / B2.

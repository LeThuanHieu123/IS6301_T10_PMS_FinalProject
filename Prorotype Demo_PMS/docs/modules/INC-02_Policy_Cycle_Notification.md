# INC-02 Appraisal Policy, Appraisal Cycle, Notification (menu 8.1, 8.2, 8.4)

- **Nguồn:** docx 4.4 (SP2), 5.1.2 (Appraisal Policy: mốc neo), 1.5 (mốc thời gian); xlsx Appraisal_Cycle (A, B, C), Data_Dictionary (Appraisal Policy, Appraisal Cycle, Notification Setting), BR-35; decision 0003.
- **Phụ thuộc:** INC-1 (campus, Corporate HR, Campus HR, campus phụ trách); P3 (demo clock, job runner, hộp chuông).
- **Trạng thái brief:** sẵn sàng (DoR) ngày 18/11/2026. Giao diện theo `docs/design/06_UI_Standard.md` (khuôn L cho danh sách, khuôn T cho chi tiết).
- **Tài khoản dùng trong TS:** Corporate HR EMP-011 `thao.bt.011` (TS-21.4, TS-23.1, TS-30.1); Campus HR C01 EMP-027 `phuong.qt.027` (TS-21.1, TS-21.2).

## Màn hình

> **CR-013 (19/11/2026, decision 0013):** danh sách, nút, status và form của các màn hình dưới đây theo chuẩn UI mới (`06_UI_Standard.md` mục 6, 9, 11): khung trắng có tab status (nếu bản ghi có vòng đời), bảng có `#` và cột đặt sẵn độ rộng, chân bảng phân trang; status là badge; thao tác của dòng nằm trong nút ⋮; mọi form tạo / sửa / clone là drawer bên phải. Chỗ nào bên dưới còn ghi hộp thoại, trang tạo riêng hay `StatusDot` thì đọc theo chuẩn mới.

1. **8.1 Appraisal Policy** (Corporate HR sửa; Campus HR chỉ xem; PM-10)
   - **Danh sách** (khuôn L, kiểu Leave Policy): cột Policy (tên; dưới là mã · version · năm), Campus áp dụng, Self : L1, Tạo, Cập nhật, Status (`StatusBadge`); cột cuối **Thao tác**: công tắc Active / Inactive (Corporate HR) rồi ⋮ với Xem chi tiết, Clone, Xóa (theo `allowed_actions`) (CR-013, CR-015, CR-016).
   - Bộ lọc: tìm mã / tên; Năm, Status, Campus.
   - Nút "Tạo policy" (chỉ Corporate HR).
   - **Chi tiết** (khuôn T), 3 tab:
     - **Thông tin:** `FieldList`; Corporate HR bấm "Sửa" thì thành form. Field bị khóa ghi lý do khóa ngay dưới field (ví dụ "Khóa: CYC-2026 C01 đã sang Year-End").
       - Lưu bắt buộc ô "Lý do thay đổi"; nút "Lưu policy".
     - **Chu kỳ đã chốt:** các chu kỳ đã chốt policy này (mã, campus, status). Giải thích vì sao field bị khóa.
     - **History:** mỗi version một dòng: version, người lưu, ngày (ngày hệ thống), lý do, các field đổi (Old → New); bật / tắt là dòng sự kiện, không có version (BR-35.9).
   - **Tạo / Clone:** cùng form. Clone chép mọi field (kể cả campus), tên mới, `cloned_from` = mã nguồn, luôn Inactive (BR-35.2). Mã do hệ thống sinh khi lưu: POL-<năm>, năm đã có thì POL-<năm>-02 (BR-35.11, CR-009); năm không đổi sau khi tạo.
2. **8.2 Appraisal Cycle** (Campus HR campus mình; Corporate HR mọi campus, CR-009 / DR-45; PM-09)
   - **Danh sách** (khuôn L): Chu kỳ (tên; dưới là mã · campus), Thời gian, Policy đã chốt, Tạo, Cập nhật, Status; cột cuối Thao tác (⋮). Ngày mở Mid-Year và ngày khóa điều chỉnh xem ở tab Mốc thời gian (CR-013, CR-015, CR-016).
   - Bộ lọc: tìm mã / tên; Campus, Năm, Status.
   - Nút "Tạo chu kỳ"; cuối dòng: Clone, Kích hoạt (theo `allowed_actions`).
   - **Tạo / Clone** (form): tên, bắt đầu, kết thúc, 10 mốc của Data_Dictionary; mã do hệ thống sinh khi lưu (CYC-<năm>, campus đã có thì CYC-<năm>-02, DR-44). Campus: Campus HR = campus mình; Corporate HR chọn campus khi tạo mới, clone thì theo campus của chu kỳ nguồn (DR-45).
     - Clone chép mốc thời gian của chu kỳ nguồn, dời đúng số năm (CYC-2025 → CYC-2026: 01/06/2025 → 01/06/2026); không chép policy (BR-35.5).
   - **Chi tiết** (khuôn T), 3 tab:
     - **Mốc thời gian:** 12 ngày; ngày khóa điều chỉnh mục tiêu = ngày mở Mid-Year − số ngày khóa (02/05/2026) và "Cửa sổ điều chỉnh: tới hết 01/05/2026" (BR-39.3).
     - **Policy đã chốt:** mã policy, lúc chốt, tỷ lệ Self : L1, số ngày gia hạn, hạn đánh giá tối đa của L1, số ngày khóa, số ngày Submit lại, chỉ đọc (BR-35.5).
     - **History:** tạo / clone, kích hoạt, mỗi lần đổi status (từ audit log).
   - Ngày khóa rơi vào hoặc trước hạn nộp mục tiêu: cảnh báo vàng ở chi tiết chu kỳ và ngay lúc kích hoạt (DR-02).
3. **8.4 Notification** (PM-38; v21, CR-024: mọi role xem, chỉ Corporate HR sửa)
   - **Danh sách 21 loại** (khuôn L): Loại (tên tiếng Việt + `event_code`), Khi nào, Người nhận, Lịch nhắc, Cập nhật, Status (Đang bật / Đang tắt); cột cuối **Thao tác**: Corporate HR có công tắc Bật / tắt rồi ⋮ "Sửa" (CR-016 mục 1); role khác chỉ ⋮ "Xem chi tiết" (hộp thoại chỉ đọc, nút Đóng).
   - Bộ lọc: tìm; Nhóm (Theo sự kiện / Nhắc hạn), Giai đoạn.
   - Cuối dòng "Sửa" mở hộp thoại: mẫu nội dung (có danh sách biến dùng được), lịch nhắc (chỉ loại nhắc hạn; số âm = trước hạn, dương = sau hạn).

## API (chốt ở INC-2)
- `GET /api/policies`, `GET /api/policies/{code}`, `POST /api/policies` (tạo; `cloned_from` để clone), `PUT /api/policies/{code}` (lưu, bắt buộc `change_reason`), `POST /api/policies/{code}/toggle`, `DELETE /api/policies/{code}`, `GET /api/policies/{code}/history`.
- `GET /api/cycles`, `GET /api/cycles/{id}`, `POST /api/cycles` (tạo; `clone_from_id` để clone), `PUT /api/cycles/{id}`, `POST /api/cycles/{id}/activate`, `GET /api/cycles/{id}/history`.
- `GET /api/notification-settings`, `PUT /api/notification-settings/{event_code}`.
- Mọi chi tiết và mỗi dòng danh sách trả `allowed_actions`; policy trả thêm `locked_fields` {field: lý do}.

## Acceptance criteria
- **AC-1 Dữ liệu mẫu (CR-001 dòng 1):** reset-demo nạp thêm từ sheet Appraisal_Cycle và design 05:
  - 4 policy: POL-2025 (Inactive, 20 : 80), POL-2026 (Active, 30 : 70, version 2 "Tăng phần self lên 30%"; version 1 là bản clone từ POL-2025 với 20 : 80), POL-2027 (Inactive, C01 - C04), POL-2027-C05 (Inactive, C05, 40 : 60);
  - 5 chu kỳ CYC-2025 (C01 - C05), Closed, chốt POL-2025 lúc 02/01/2025, ngày khóa 02/05/2025;
  - 18 loại thông báo đều bật, lịch mặc định của design 05.
  - Chu kỳ 2026 không nạp thẳng: TS-21.1 là thao tác demo của Campus HR. Scenario `S-CYC2026` (02/01/2026) cho Campus HR từng campus clone CYC-2025 → CYC-2026 và kích hoạt qua lớp nghiệp vụ, ra đúng sheet Appraisal_Cycle mục B (5 chu kỳ Active, POL-2026, ngày khóa 02/05/2026).
- **AC-2 Quyền (PM-09, PM-10, PM-38):**
  - 8.1: Corporate HR tạo / sửa / clone / bật tắt / xóa; Campus HR chỉ xem policy Active có campus mình, hoặc đã chốt vào chu kỳ của campus mình (C01 ở ngày reset thấy POL-2025, POL-2026; không thấy POL-2027, POL-2027-C05); L1, Employee không mở được 8.1 (menu và API).
  - 8.2: Campus HR tạo / clone / sửa / kích hoạt chu kỳ campus mình, gọi API chu kỳ campus khác thì 403; Corporate HR làm được cho mọi campus (CR-009, DR-45); L1, Employee bị chặn.
  - 8.4: mọi role (Corporate HR, Campus HR, L1, Employee) thấy menu và đọc cả 21 loại; chỉ Corporate HR bật / tắt, sửa (API `can_edit`; role khác gọi PUT thì 403). Tài khoản chưa có role vẫn chỉ thấy 1.1, 7.1 (DR-32). v21, CR-024.
- **AC-3 Kiểm tra khi lưu policy (BR-35.4, DR-15, TS-30.1):** tỷ lệ self không phải số nguyên 0 - 100 (105); số ngày gia hạn âm; trống hạn đánh giá tối đa của L1; số ngày khóa hoặc Submit lại < 1 (khóa = 0); Submit lại ≥ khóa (30 = 30): mỗi ca bị chặn, báo đúng lý do. Lưu không có lý do thì bị chặn.
- **AC-4 Trùng campus (BR-35.3, TS-23.1):** bật hoặc lưu policy Active mà có campus đang thuộc một policy Active khác cùng năm thì bị chặn, câu báo nêu campus và policy (ví dụ "C05 đã thuộc POL-2027-C05").
- **AC-5 Bật / tắt / xóa (BR-35.2, 35.8, TS-21.5):** tạo mới và clone luôn Inactive; không tắt được policy còn chu kỳ chưa Closed đã chốt; không xóa được policy đã chốt vào chu kỳ; bật / tắt ghi dòng sự kiện ở History, không lên version.
- **AC-6 Kích hoạt chu kỳ (BR-35.5, TS-21.1, TS-21.2):** kích hoạt chốt policy Active của campus + năm, ghi lúc chốt, tính ngày khóa; chưa có policy thì bị chặn và Corporate HR phụ trách campus đó nhận thông báo `CYCLE_NO_POLICY` (8.3; không ai phụ trách thì mọi Corporate HR). Clone không chép policy.
- **AC-7 Khóa field theo giai đoạn (BR-35.6, 35.7, DR-16, TS-21.4):**
  - năm không đổi từ lúc tạo (BR-35.11, CR-009); campus đã có chu kỳ chốt thì không bỏ ra được (thêm campus vẫn được);
  - tỷ lệ, số ngày gia hạn, hạn đánh giá tối đa của L1 khóa khi một chu kỳ đã chốt policy sang Year-End (policy dùng chung: một chu kỳ là đủ khóa);
  - số ngày khóa, số ngày Submit lại và ngày mở Mid-Year của chu kỳ sửa được tới khi chu kỳ bắt đầu giao mục tiêu (INC-5 gắn điều kiện "đã giao"); sửa thì ngày khóa của các chu kỳ đã chốt tính lại;
  - tên, mô tả luôn sửa được; mỗi lần lưu lên một version, History hiện Old / New.
- **AC-8 Chuyển giai đoạn theo đồng hồ demo (TR date_*):** chu kỳ Active sang Mid-Year vào ngày mở Mid-Year của chu kỳ (01/06), sang Year-End vào ngày mở Year-End (01/10), sang Normalization vào ngày mở chuẩn hóa (01/12); nhảy đồng hồ qua nhiều mốc vẫn đi đủ từng bước; mỗi bước có dòng audit (actor System).
- **AC-9 Báo chuẩn hóa (DR-26@INC-2, Q-09):** ngày chu kỳ sang Normalization, Corporate HR nhận `NORMALIZATION_START` đúng một lần cho mỗi chu kỳ.
- **AC-10 Notification Setting (DR-33, PM-38):** đúng 18 loại của design 05; Corporate HR bật / tắt, sửa mẫu nội dung (biến lạ thì bị chặn), sửa lịch nhắc của loại nhắc hạn; loại đang tắt thì hệ thống không gửi (thử bằng `CYCLE_NO_POLICY`). Người nhận cố định theo BR, chỉ xem.
- **AC-11 Giao diện:** theo checklist mục 10 của chuẩn UI; E2E Playwright cho đường chính của TS-21.1, 21.2, 21.4, 21.5, TS-23.1, TS-30.1 với đúng tài khoản trong TS.
- **AC-12 Một chu kỳ đang chạy mỗi campus mỗi năm (DR-41, G4.2 Q1, decision 0010):** campus đã có chu kỳ từ Active tới Published (chưa Closed) thì chu kỳ khác cùng năm vẫn tạo / clone được ở Draft nhưng không kích hoạt được (409 `DR-41`); màn hình chi tiết hiện nút Kích hoạt bị tắt kèm câu lý do. Ví dụ: CYC-2026 C01 Active thì CYC-2026-02 C01 giữ Draft; C02 vẫn kích hoạt CYC-2026 của mình.
- **AC-13 Mã do hệ thống sinh (DR-44, BR-35.11, CR-009):** form policy và chu kỳ không có ô mã (hiện "Tự sinh"); POL-2028, rồi POL-2028-02 cho policy thứ hai năm 2028; clone POL-2026 năm 2026 thành POL-2026-02; mã của policy đã xóa không cấp lại; CYC-<năm> theo campus, chu kỳ thứ hai cùng năm của campus thành CYC-<năm>-02. Năm của policy và chu kỳ không đổi sau khi tạo (đổi thì báo "muốn năm khác thì clone").
- **AC-14 Corporate HR tạo chu kỳ (DR-45, PM-09, CR-009):** Corporate HR tạo chu kỳ mới cho campus đã chọn (không chọn thì báo dưới ô Campus), clone chu kỳ của campus nào thì chu kỳ mới thuộc campus đó, sửa và kích hoạt được; audit ghi role CHR; thông báo chưa có policy ghi "Corporate HR <tên>". Ví dụ EMP-011 tạo CYC-2027 cho C03.

### Diễn giải của INC-2 (từ 18/11/2026 đã ghi vào docx v12, decision 0010: DR-42, DR-43, DR-33; trừ dòng cuối)
- **Sửa chu kỳ sau khi kích hoạt:** Draft sửa được tên và các mốc trong năm của chu kỳ; mã do hệ thống sinh, không phải ô nhập (CR-009, DR-44; trước đó: reviewer G4.2 F3). Từ Active chỉ còn sửa tên và ngày mở Mid-Year (tới khi bắt đầu giao mục tiêu, BR-35.6); các mốc khác khóa vì job và lịch nhắc chạy theo chúng. Ví dụ: CYC-2026 C01 đã Active thì Campus HR không dời được hạn tự đánh giá Year-End 31/10.
  - Dời ngày mở Mid-Year của chu kỳ Active: ngày mới và ngày khóa mới phải sau ngày hệ thống, vì đồng hồ chỉ chạy tới (G4.2 F2). Ví dụ: hôm nay 10/03/2026 thì không dời về 01/04/2026 (ngày khóa 02/03 đã qua).
- **Khi nào coi là "đã bắt đầu giao mục tiêu"** (BR-35.6, G4.2 F1): chu kỳ từ Mid-Year trở đi (và Closed) chắc chắn đã giao; Draft thì chưa; Active thì INC-5 tra bảng goal sheet. Ví dụ: POL-2025 (chốt vào 5 chu kỳ CYC-2025 đã Closed) không sửa được số ngày khóa.
- **Thứ tự mốc:** khi lưu chu kỳ, các mốc phải theo đúng thứ tự thời gian và nằm trong khoảng bắt đầu - kết thúc (kiểm tra dữ liệu, không phải rule mới). Ví dụ: hạn nộp mục tiêu 28/02 phải trước ngày mở Mid-Year 01/06.
- **Người nhận `CYCLE_NO_POLICY` và `NORMALIZATION_START`** (thông báo gửi "Corporate HR" về một campus): Corporate HR có campus đó trong "campus phụ trách" (8.3), vì campus phụ trách là để chia việc (BR-12.1); không ai phụ trách thì mọi Corporate HR. Ví dụ CYC-2028 của C01: EMP-003 (Tất cả), EMP-004, EMP-005, EMP-006 nhận; EMP-011 (phụ trách C04) chỉ nhận báo của C04.
- **Lịch nhắc ở 8.4:** loại nhắc hạn cần ít nhất một ngày nhắc, mỗi ngày trong khoảng -30 đến +30 so với hạn (G4.2 F9); muốn ngừng nhắc thì tắt loại đó.
- **8.4 không sửa người nhận:** người nhận của từng loại lấy từ BR (design 05), chỉ hiện để xem, để không gửi nhầm dữ liệu cho role không được thấy (ví dụ báo chuẩn hóa không tới Employee).
- Lưu policy mà không đổi field nào thì không tạo version (báo "Không có thay đổi"). Hành vi màn hình, không đưa vào docx.
- **Mô tả của chu kỳ (field prototype, CR-015 mục 4):** sửa được cả sau khi kích hoạt, trừ khi chu kỳ Closed. Nằm ngoài DR-42 (DR-42 chỉ nói tên và ngày mở Mid-Year), vì Mô tả không đổi mốc ngày hay luật nào. Bro đã chốt 20/11/2026 (decision 0017 A2: "mô tả của chu kỳ vẫn sửa unless chu kỳ đã Closed").

## Đã chốt (10/11/2026, decision 0007)
- Q-09: một lần ngày 01/12; L1 Submit trễ sau đó thì báo có người mới vào pool (DR-26).
- Q-19: danh mục 18 loại thông báo của `docs/design/05` được duyệt.

## Không làm
- Giao mục tiêu: thuộc INC-5, nên bước khóa số ngày sau khi giao mục tiêu (TS-21.3, BR-35.10) cũng làm ở INC-5. INC-2 để sẵn một hàm "chu kỳ đã bắt đầu giao mục tiêu chưa": từ Mid-Year trở đi trả về Có; chu kỳ Active trả về Không (chưa có goal sheet), INC-5 nối phần Active vào bảng goal sheet.
- Gửi các thông báo của increment sau (giao mục tiêu, nhắc hạn Mid-Year / Year-End...): INC-2 chỉ cấu hình và có hàm tính ngày nhắc; increment sở hữu loại đó mới gửi.
- Đóng chu kỳ (PM-41): INC-8. Xóa chu kỳ: không có trong spec.
- Gửi email thật.

<!-- AUTO:START (tools/gen_briefs.py, không sửa tay) -->

### Spec mà INC-2 sở hữu (sinh từ `spec/`; test phải gắn đúng ID)

Tổng: 40 mục. Gate G4 của INC-2 cần mọi mục dưới đây có test xanh (`python tools/rtm.py --gate INC-2`).

**Vế BR**

- `BR-35.1` Appraisal Policy giữ tỷ lệ Self : L1, số ngày làm việc gia hạn tự đánh giá tối đa, hạn đánh giá tối đa của L1 (Date), số ngày khóa điều chỉnh mục tiêu, số ngày Submit lại; chỉ Corporate HR tạo / sửa / clone / bật tắt; Campus HR chỉ xem policy Active hoặc đã chốt vào chu kỳ của campus mình; không có request / duyệt.
- `BR-35.2` Status chỉ Active / Inactive (toggle); tạo mới và clone luôn Inactive.
- `BR-35.3` Policy có năm và campus áp dụng; một campus chỉ thuộc một policy Active trong cùng năm: bật hoặc lưu mà trùng thì bị chặn, báo trùng campus nào với policy nào.
- `BR-35.4` Kiểm tra khi lưu: tỷ lệ self số nguyên 0 - 100; số ngày gia hạn không âm; hạn đánh giá tối đa của L1 bắt buộc; số ngày khóa và số ngày Submit lại ít nhất 1; Submit lại < khóa.
- `BR-35.5` Chu kỳ chốt mã policy lúc kích hoạt (Draft → Active); chưa có policy Active cho campus + năm thì không kích hoạt được (báo Corporate HR); clone chu kỳ không chép policy; chu kỳ chỉ hiện tham số của policy ở dạng chỉ đọc.
- `BR-35.6` Trước khi chu kỳ bắt đầu giao mục tiêu: ngày mở Mid-Year của chu kỳ, số ngày khóa và số ngày Submit lại của policy đã chốt vẫn sửa được.
- `BR-35.7` Khóa theo giai đoạn: campus đã chốt vào chu kỳ khóa ngay (campus đã có chu kỳ chốt policy thì không bỏ ra được); tỷ lệ, số ngày gia hạn, hạn đánh giá tối đa của L1 khóa khi chu kỳ sang Year-End; tên, mô tả luôn sửa được.
- `BR-35.8` Không tắt được khi còn chu kỳ chưa Closed đã chốt; không xóa được policy đã chốt vào chu kỳ.
- `BR-35.11` Mã policy do hệ thống sinh (POL-<năm>, năm đã có thì POL-<năm>-02...); năm đặt một lần lúc tạo, muốn năm khác thì clone. _(v13 (CR-009). Ví dụ clone POL-2026 cho năm 2026 thành POL-2026-02.)_
- `BR-35.9` Mỗi lần lưu tạo một version, bắt buộc lý do; tab History so New / Old; bật / tắt không tạo version, chỉ ghi thành sự kiện.
- `BR-39.3` Cửa sổ điều chỉnh mục tiêu: từ khi chu kỳ giao mục tiêu tới trước ngày khóa; ngày khóa = ngày mở Mid-Year − goal_lock_days của policy (2026: 02/05/2026), hiện ở chu kỳ.

**Rule chỉ có trong docx**

- `DR-02` Nếu ngày khóa rơi vào hoặc trước hạn nộp mục tiêu thì chu kỳ không còn cửa sổ điều chỉnh sau hạn nộp; hệ thống cảnh báo Campus HR lúc kích hoạt.
- `DR-15` Mã policy không trùng (kiểm khi lưu).
- `DR-16` Policy dùng chung cho nhiều campus: chỉ cần một chu kỳ đã chốt tới mốc đó là field bị khóa.
- `DR-21` Mốc 'từ ngày' trong bảng mốc chỉ là mốc kế hoạch; hệ thống chỉ chặn / chuyển giai đoạn ở ngày có trong BR / Data_Dictionary (01/06, 31/07, 01/10, hạn tự đánh giá, 15/12, ngày khóa, 01/12).
- `DR-26@INC-2` Báo Corporate HR bắt đầu chuẩn hóa một lần ngày 01/12; L1 Submit trễ sau ngày đó thì báo có người mới vào pool.
- `DR-33` Danh mục thông báo 8.4: 23 loại mẫu (v19 thêm Nhắc nộp mục tiêu GOAL_SUBMIT_REMINDER và Yêu cầu được duyệt REQUEST_APPROVED, decision 0022 B5; Nhắc Apply template TEMPLATE_APPLY_REMINDER, decision 0023 B2; v29 thêm Có yêu cầu sửa đổi mới và Yêu cầu bị từ chối, BR-41.7, BR-41.8), chỉ lấy từ BR, system task, mốc ngày đã có và quyết định của BA lead (docs/design/05); người nhận cố định theo BR, chỉ xem; loại nhắc hạn có ít nhất 1 mốc nhắc, mỗi mốc trong -30 đến +30 ngày so với hạn; loại đang tắt thì không gửi (v12, dòng 48). Corporate HR bật / tắt, sửa mẫu, lịch nhắc; Campus HR, L1 Manager, Employee chỉ xem 8.4 (v21, CR-024, decision 0025).
- `DR-41` Mỗi campus mỗi năm chỉ chạy một chu kỳ: campus đã có chu kỳ từ Active tới Published (chưa Closed) thì chu kỳ khác cùng năm vẫn tạo được ở Draft nhưng không kích hoạt được; nút Kích hoạt ghi lý do. _(Reviewer G4.2 Q1. Ví dụ CYC-2026 C01 Active thì CYC-2026-02 C01 giữ Draft; C02 vẫn kích hoạt CYC-2026 của mình.)_
- `DR-42` Sửa chu kỳ: Draft sửa tên và các mốc (trong năm của chu kỳ); từ Active chỉ tên và ngày mở Mid-Year, ngày mở Mid-Year sửa được tới khi bắt đầu giao mục tiêu (đã có goal sheet được giao hoặc đã sang Mid-Year) và chỉ dời về sau ngày hiện tại; Closed chỉ xem; các mốc theo đúng thứ tự thời gian. _(INC-5 thêm phần tra goal sheet khi chu kỳ còn Active (services/cycle/stage.py).)_
- `DR-43` Thông báo chưa có policy để kích hoạt chu kỳ và thông báo bắt đầu chuẩn hóa gửi Corporate HR có campus đó trong campus phụ trách; không ai phụ trách thì gửi mọi Corporate HR. _(Ví dụ C01: EMP-003 (Director HR, mọi campus), EMP-004, EMP-005, EMP-006; EMP-011 chỉ phụ trách C04 thì không nhận.)_
- `DR-44` Mọi mã của bản ghi tạo trong PMS do hệ thống sinh khi lưu thành công lần đầu theo quy ước mục 7.1 (POL-<năm>, CYC-<năm> theo campus, KRA-<số>, KPI <tiền tố>-<số>, TPL-<số>, REQ-<số>, GS-<năm>-<số nhân viên>; số tiếp theo = số lớn nhất + 1); không ai nhập hay sửa; mã đã cấp không đổi; năm của policy và chu kỳ đặt một lần lúc tạo. _(INC-2: policy, chu kỳ; INC-3: KRA, KPI, template; INC-4: yêu cầu duyệt; INC-5: goal sheet.)_
- `DR-45` Corporate HR tạo, clone, sửa, kích hoạt chu kỳ của mọi campus (tạo mới thì chọn campus, clone thì theo campus của chu kỳ gốc); Campus HR chỉ campus mình; đóng chu kỳ vẫn chỉ Corporate HR. _(PM-09 Corporate HR C R U mọi campus (Role_Permission v13).)_

**Bước TS**

- `TS-21.1` Campus HR C01 EMP-027 clone CYC-2025 thành CYC-2026 và kích hoạt. → Chốt POL-2026 (30 : 70), không dùng POL-2025; chu kỳ chỉ hiện tham số chỉ đọc.
- `TS-21.2` Thử kích hoạt chu kỳ 2028 (chưa có policy). → Không kích hoạt được; Corporate HR nhận thông báo.
- `TS-21.4` Corporate HR EMP-011 sửa tỷ lệ trước 01/10 và sau 01/10 (đồng hồ demo). → Trước 01/10 sửa được, bắt buộc lý do, lên version mới; sau 01/10 bị khóa.
- `TS-21.5` Thử tắt POL-2026. → Bị chặn (còn chu kỳ chưa Closed đã chốt).
- `TS-23.1` Corporate HR EMP-011 clone POL-2026 rồi bật bản clone; bật POL-2027 và POL-2027-C05; sửa POL-2027 thêm C05 rồi lưu. → Bật bản clone bị chặn (trùng C01 - C05 với POL-2026); POL-2027 và POL-2027-C05 bật được; lưu POL-2027 có C05 bị chặn (trùng POL-2027-C05).
- `TS-30.1` POL-2027: Submit lại = 30 khi khóa = 30; tỷ lệ self 105%; khóa = 0; để trống hạn đánh giá tối đa của L1. → Cả bốn bị chặn khi lưu, mỗi ca báo đúng lý do.

**Chuyển status**

- `TR-appraisal_cycle.create_or_clone_cycle>draft` Appraisal Cycle: - → Draft (create_or_clone_cycle, CAHR, CHR) _(v13 (CR-009, DR-45): Corporate HR cũng tạo / clone cho mọi campus.)_
- `TR-appraisal_cycle.activate_cycle>active` Appraisal Cycle: Draft → Active (activate_cycle, CAHR, CHR)
- `TR-appraisal_cycle.date_my_start>mid_year` Appraisal Cycle: Active → Mid-Year (date_my_start, SYS) _(Job theo mốc ngày mở Mid-Year của chu kỳ (01/06/2026).)_
- `TR-appraisal_cycle.date_ye_start>year_end` Appraisal Cycle: Mid-Year → Year-End (date_ye_start, SYS) _(Job 01/10; đồng thời khóa comment Mid-Year (INC-6 gắn hành vi).)_
- `TR-appraisal_cycle.date_norm_start>normalization` Appraisal Cycle: Year-End → Normalization (date_norm_start, SYS) _(Job 01/12 (Notify Corp HR to start Normalization). Thông báo một lần ngày 01/12 (Q-09 chốt 10/11/2026, DR-26).)_
- `TR-appraisal_policy.create_or_clone_policy>inactive` Appraisal Policy: - → Inactive (create_or_clone_policy, CHR)
- `TR-appraisal_policy.toggle_on>active` Appraisal Policy: Inactive → Active (toggle_on, CHR)
- `TR-appraisal_policy.toggle_off>inactive` Appraisal Policy: Active → Inactive (toggle_off, CHR)
- `TR-appraisal_policy.delete_policy>x_a` Appraisal Policy: Inactive/Active → (xóa) (delete_policy, CHR)

**Quyền (Role_Permission)**

- `PM-09` Tạo / clone / kích hoạt appraisal cycle | SP2 | CHR: CRU/all, CAHR: CRU/campus, SYS: X _(v13 (CR-009): Corporate HR tạo, clone, sửa, kích hoạt chu kỳ của mọi campus (DR-45).)_
- `PM-10` Appraisal Policy: tạo / sửa / clone / bật tắt (menu 8.1) | SP2 | CHR: CRU/all, CAHR: R/campus, L1: R/team, EMP: R/self, SYS: X _(CAHR chỉ thấy policy Active hoặc đã chốt vào chu kỳ của campus mình. Ô L1 và EMP (EMP thấy tỷ lệ ở tab Year-End) test ở INC-7.)_
- `PM-38` Cấu hình thông báo (menu 8.4: loại, mẫu nội dung, lịch nhắc hạn) | Tất cả | CHR: CRU/all, CAHR: R/all, L1: R/all, EMP: R/all _(v21 (CR-024, decision 0025, BA lead 28/11/2026): mọi role xem 8.4 (cả 21 loại, chỉ đọc); chỉ Corporate HR bật / tắt, sửa mẫu nội dung và lịch nhắc.)_

**Ai thấy gì (docx Bảng 3)**

- (không có)

**Menu theo role**

- (không có)

**Dashboard: Overview theo actor và trang D1 - D10 (Menu_Structure)**

- (không có)

<!-- AUTO:END -->

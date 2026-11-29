# G4.1 (làm lại) recheck: CR-002, CR-003, CR-005 (chỉ Blocker / Major)

- Người soát: reviewer PMS (session riêng, Opus), 18/11/2026. Lượt recheck duy nhất được phép. Mọi lệnh chạy trên `pms_review` (`PMS_DB=review`), không đụng `pms_proto`.
- Phạm vi: snapdiff `after-CR-002-005` → `after-G4.1-CR-fixes` (2 file thêm, 25 file sửa; bản hiện tại = `after-G4.1-CR-fixes`). Báo cáo trước: `G4_1_cr002_report.md` (1 Major, 5 Minor, 4 Nit).

## 1. Kết luận

**PASS.** Finding 1 (Major) đã sửa đúng gốc: backend đếm, frontend chỉ hiện. Số trên thẻ giờ giống nhau ở mọi chart, cả sau các thay đổi HRMS. Không có Blocker / Major mới.

## 2. Finding 1 (Major): số direct report trên thẻ, **đã sửa**

- **Brief trước, code sau:** brief INC-01 dòng 24 ghi "API chỉ thêm 1 trường chỉ đọc `direct_report_count`". Có thêm một dòng định nghĩa số này (ví dụ EMP-017 = 7) và dòng panel "Direct report". AC-1, AC-2, AC-8 đã ghi 78 / 62.
- **Backend** (`services/org/org_chart.py`, `_on_chart`): đếm người có Reports To = người này trên toàn tập đoàn, ở mọi department và campus. Chỉ tính người Active, cộng ô "Vị trí trống" (người đã nghỉ mà còn người Active bên dưới, BR-30.1). Model API có thêm trường (`org_models.py`); `schema.d.ts` và `openapi.json` đã sinh lại (`check_all`: api client OK).
- **Frontend** (`PersonCard.tsx`): hiện `direct_report_count`. Nút thu / mở chỉ có khi bên dưới có thẻ đang vẽ, nếu không thì chỉ là nhãn số. Panel có dòng "Direct report". Không còn tự đếm ở frontend.
- **Test chặn được lỗi cũ:**
  - `test_direct_report_count_is_the_same_on_every_chart`: EMP-017 = 7 khi chỉ vẽ 2 thẻ; EMP-055 = 6 khi không vẽ thẻ nào. Cách đếm cũ (`children.length`) sẽ làm test này fail.
  - `test_inc1_hrms.py`: ô trống = 3; EMP-036 = 6; EMP-073 = 3.
  - E2E đọc chữ thật trên trang: "7 direct report" trên thẻ EMP-017 ở C01 › School Leadership & Administration; "6 direct report" (EMP-055); "3 direct report" trên ô trống và trên EMP-073.
- **Tự soát lại trên dữ liệu `pms_review`** (tài khoản EMP-003, so với số tính tay từ bảng Employee):

| Bước | Số chart / thẻ | Thẻ sai | Ví dụ |
|---|---|---|---|
| Seed | 42 / 156 | 0 | Trước khi sửa có 11 thẻ sai; EMP-017 nay = 7 ở mọi chart |
| "EMP-037 nghỉ việc" | 42 / 156 | 0 | Ô trống = 3; EMP-036 vẫn = 6 |
| EMP-038 (giáo viên, không có cấp dưới) nghỉ, qua form HRMS | 42 / 154 | 0 | Ô trống giảm còn 2: người nghỉ không được đếm |
| "Coordinator mới thay EMP-037" | 42 / 154 | 0 | EMP-073 = 2; EMP-036 = 6 |
| "EMP-002 nghỉ việc" | 42 / 154 | 0 | Ô trống ở HQ = 5, không vẽ thẻ nào bên dưới nên không có nút thu / mở; EMP-001 = 3 |

  Campus HR EMP-027 gọi chart C04 thì bị chặn (403), nên con số không lộ ra ngoài phạm vi PM-02.

## 3. Điểm working session tự quyết: ô "Vị trí trống" tính là 1 direct report của cấp trên

- **Xác nhận, không phải finding.**
  - Ô trống là một **vị trí** đang được vẽ dưới cấp trên (BR-30.1), không phải người đã nghỉ, và không nêu tên người đã nghỉ.
  - Tính ô này thì con số khớp với số ô vẽ trên chart cả tập đoàn. Ví dụ: C02, Phạm Văn Toàn (EMP-036) có 6 ô bên dưới, gồm 5 người và 1 ô trống.
  - Số này cũng không đổi khi một L1 nghỉ: EMP-036 ghi 6 cả trước lẫn sau "EMP-037 nghỉ việc". Số chỉ đổi khi HRMS đổi Reports To.
- Câu "chỉ đếm người Active" ở báo cáo trước nghĩa là không đếm người đã nghỉ. Code vẫn giữ đúng ý đó: người nghỉ mà không còn ai bên dưới thì bị bỏ khỏi số (EMP-038 nghỉ thì ô trống từ 3 còn 2).
- Ghi chú, không chặn: vế "người đã nghỉ không tính" của brief chưa có test tự động. Tôi đã kiểm bằng tay ở bảng trên. Muốn giữ lâu dài thì thêm 1 dòng vào `test_inc1_hrms.py`: cho EMP-038 nghỉ, ô trống còn 2.

## 4. Máy kiểm (chạy lại)

- `PMS_DB=review python scripts/check_all.py --gate INC-1` → **CHECK_ALL: OK**:
  - file size (giờ kiểm cả `e2e/`), doctor, drift, briefs;
  - test backend, lint;
  - **E2E 4 / 4** (18.6 s);
  - typecheck, api client, erd, RTM INC-1 23 / 23, changelog.
- `python tools/check_drift.py` → DRIFT OK (332 ref). Các WARN stamp cũ vẫn như lần trước, ngoài phạm vi.
- `pms_review` đã reset về dữ liệu gốc sau khi soát.

## 5. Minor / Nit (2 - 10) và Q1

- Theo luật recheck, tôi không soát lại sâu các finding này.
- Thấy được khi soát E2E và chạy máy kiểm:
  - bài TS-33.1 giờ kiểm giá trị thật của panel: backup "Phan Trọng Nghĩa (EMP-039)", Reports To là ô trống;
  - 3 giáo viên nằm trong nhánh ô trống, sau đó trong nhánh EMP-073;
  - có bài Campus HR EMP-027 (finding 2, 6);
  - `e2e/conftest.py` có rào chặn DB và kiểm cổng (finding 3);
  - tìm "ta bao ngoc" ra EMP-055 (finding 7);
  - `check_all` kiểm số dòng của `e2e/` (finding 9).
- Q1 (màu badge trạng thái trung tính): vẫn chờ BA lead chốt, đã ghi ở CR-005.

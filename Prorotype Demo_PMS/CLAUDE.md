# PMS prototype: quy tắc làm việc (đọc trước mọi việc)

Kế hoạch đầy đủ: `docs/00_SDLC_Plan.md` (v0.5). Trạng thái hiện tại: `docs/PROGRESS.md`. Mốc nộp báo cáo đồ án: **trước 07/12/2026** (BA lead, 29/11/2026; hạn cũ 22/11 đã qua). Prototype là sản phẩm demo chính của nhóm.
Từ 29/11/2026 cả nhóm cùng build trên repo GitHub `LeThuanHieu123/IS6301_T10_PMS_FinalProject` (gốc repo = thư mục cha `2. Đồ án cuối kỳ`); đọc thêm `../AGENTS.md`, `../CONTRIBUTING.md` và luật đã chốt ở `docs/rules/`.
**Session của BA lead** (Opus điều phối ở session chính, Sonnet 5.5 build ở một session con; decision 0027 B1): `../AGENTS.md`, `../CONTRIBUTING.md` và các bước git trong file này chỉ dành cho các thành viên khác của nhóm. Session của BA lead giữ quy trình gốc: không tạo branch, không commit / push / PR khi BA lead chưa bảo; mốc trước / sau dùng `scripts/snapshot.py`; reviewer luôn là session Opus mới mỗi lượt, recheck về đúng session đó.

## Nguồn sự thật (cao xuống thấp)
1. Quyết định của BA lead: `docs/decisions/` (có trích lời gốc).
2. docx / xlsx (bản ghi ở `spec/SOURCE.lock`), chỉ đọc, muốn sửa thì sửa qua `../../_build_scripts` rồi build lại:
   - `../Buiness Docs/PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx`
   - `../Buiness Docs/Master Data_đồ án/PMS_Master_Data_Mau.xlsx`
3. `spec/*.yaml` (chuẩn hóa bằng tay, mỗi mục có `source:` + hash; `spec/SOURCE.lock`).
4. `docs/modules/`, `docs/design/`, OpenAPI.
5. Code.

Hai nguồn mâu thuẫn: ghi vào `docs/PROGRESS.md` mục "Mâu thuẫn chờ chốt" và hỏi BA lead. Không tự chọn.

## Bắt đầu mỗi session
0. (Thành viên nhóm, không áp cho session của BA lead) `git pull`, làm trên branch riêng (không commit vào `main`; `../CONTRIBUTING.md`).
1. Đọc file này, `docs/PROGRESS.md`, `docs/rules/README.md`, module brief đang làm.
2. `python scripts/doctor.py`
3. `python tools/check_drift.py` (từ P1)
4. Chạy toàn bộ test (từ P3). Không làm từ trí nhớ của session trước.

## Luật
- Không rule nào thiếu gốc BR-xx / mục docx. Không màn hình ngoài 8 menu đã chốt và vùng Demo tools.
- Tài liệu trước, code sau. Góp ý của BA lead đi theo quy trình CR (plan mục 10). Không sửa code để "chữa" nghiệp vụ.
- Giao diện theo `docs/design/06_UI_Standard.md` (CR-008); dùng component ở mục 7 (mẫu sống: Demo tools → Design system), skill ở mục 0 (`frontend-design`, `design-critique`, `gsap-*`); tự kiểm checklist mục 10 trước khi giao.
- Logic nghiệp vụ chỉ ở backend. Frontend chỉ ẩn / hiện theo `allowed_actions` backend trả về.
- Mỗi loại logic một chỗ: state machine, scope + quyền, scoring, clock, jobs.
- Tính điểm bằng `Decimal`, làm tròn 6 chữ số rồi half-up.
- Test trước. Mỗi task xong ghi một dòng `docs/CHANGELOG.md` (mã INC / CR / BUG, vế BR / bước TS, ID test, file đã đổi).
- Thành viên nhóm dùng git (BA lead, 29/11/2026, thay cho snapshot zip; session của BA lead vẫn dùng `scripts/snapshot.py`): ở mỗi gate, trước và sau mỗi CR đánh `git tag <tên>` (vd `G4.7`, `before-CR-025`) rồi `git push origin --tags`; xem phần đã đổi bằng `git diff <tag>`. `scripts/snapshot.py` / `tools/snapdiff.py` vẫn chạy được nếu cần.
- Một increment một lượt; BA lead xem demo xong mới sang increment sau.
- Reviewer: định nghĩa ở `reviewer/pms-reviewer.md`. Chạy ở **session riêng song song**, model **Opus**, không chạy như sub-agent trong session đang làm. Mỗi increment 1 lượt sau code + tối đa 1 recheck (chỉ Blocker / Major); lượt trước code chỉ cho INC-7, INC-8 (plan mục 9). Báo cáo ở `docs/reviews/`.
- Mỗi increment một session làm việc mới; không đọc nguyên file lớn, output lệnh chỉ lấy phần cuối.
- Không dữ liệu thật, không tên khách hàng, không nhắc môn học khác. Mật khẩu demo và mật khẩu DB (giả, chỉ chạy local) nằm ở `backend/.env`, đưa lên repo theo lệnh BA lead 29/11/2026 để cả nhóm build và test; không chép chúng vào tài liệu khác.
- Luật giao diện, form, bảng, reviewer, cách báo cáo mà BA lead đã chốt: `docs/rules/` (bổ sung cho file này và `06_UI_Standard.md`).
- Không cài gì vào thư mục temp. Cache ở `D:\DevTools\cache`.

## Tổ chức code (bro chốt 10/11/2026, `check_all` kiểm số dòng)
- Mọi file của prototype và reviewer nằm trong thư mục này (`2. Đồ án cuối kỳ/Prorotype Demo_PMS`). Không để rải rác.
- Viết sao cho người mới đọc hiểu được.
- Frontend: màn hình ở `src/pages`; mảnh dùng chung ở `src/components`; lưu và tải (gọi API, phiên đăng nhập) ở `src/data`; hàm nhỏ ở `src/lib` (xem `frontend/src/README.md`).
- Backend: cửa vào HTTP ở `app/api`; nghiệp vụ ở `app/services/<chức năng>/`; lưu và tải (bảng, db, seed) ở `app/data`; khối lõi dùng chung ở `app/core` (xem `backend/app/README.md`).
- Một file một việc. Không file nào quá 300 dòng (trừ file tự sinh và `components/ui` của shadcn).
- Trước khi viết mới, tìm xem đã có chưa; có thì dùng lại.
- Dọn dẹp thì làm từng thư mục một, không đổi hành vi của app (test + build phải xanh).

## Môi trường
- Runtime ở `D:\DevTools`; máy khác đặt biến môi trường `PMS_DEVTOOLS` trỏ tới thư mục của mình (mọi script đọc biến này). Cài lần đầu: README gốc mục 4 (`scripts/setup-db.ps1` tạo DB).
- Node v24 ở `D:\DevTools\node`; PostgreSQL 18.6 ở `D:\DevTools\pgsql`, dữ liệu `D:\DevTools\pgdata`, `localhost:5432`, user `pms_app`, DB `pms_proto` (demo) / `pms_review` (reviewer) / `pms_test` (test).
- Chạy demo không cần IDE: `Chạy Demo PMS.bat` (`scripts/launcher.py`; tự tắt khi đóng mọi tab localhost). Chạy thử launcher không mở trình duyệt: đặt `PMS_LAUNCHER_NO_BROWSER=1`.
- PATH cho phiên làm việc: `. scripts/env.ps1` (PowerShell) hoặc `source scripts/env.sh` (bash).
- Bật / tắt DB: `scripts/db-start.ps1`, `scripts/db-stop.ps1`. Khi chạy qua công cụ của AI, bật DB bằng `Start-Process` (tách khỏi tiến trình gọi), vì tiến trình gọi bị dừng thì Postgres bị sập theo.
- Snapshot, runtime, cache, dữ liệu DB ở `D:\DevTools` (môi trường, không phải file dự án).
- Playwright (Python) dùng Edge có sẵn của máy: `channel="msedge"`.

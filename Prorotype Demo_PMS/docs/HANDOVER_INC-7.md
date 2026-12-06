# Bàn giao INC-7 (Year-End) cho session mới | 05/12/2026

Session cũ (Opus điều phối, `c8ba1edf…`) đã quá dài. File này đủ để session mới làm tiếp mà không cần đọc lại session cũ. Đọc thêm: `CLAUDE.md`, `docs/PROGRESS.md`, `docs/rules/README.md`, decision 0031 → 0033.

## 1. Bro muốn làm gì tiếp
- Bro xem kỹ INC-7 (Year-End) trên bản web và demo. Khi INC-7 "đã ổn và match expectation", bro mới review kỹ INC-8 (Normalization) và gửi góp ý.
- Lời gốc: "xong những phần đó trước đi gòi tui review kỹ qua INC-8 (Normalization) để feedback sửa tiếp only when INC-7 đã ổn & match my expectation ==> unclear anything thì consult tui ngay"; "make no mistake".
- Vậy việc đầu tiên của session mới: chờ góp ý INC-7 của bro, sửa theo quy trình CR (decision mới 0034, CR-031). Chưa đụng INC-8 khi bro chưa nói.

## 2. Trạng thái code và git
- Gốc repo: `2. Đồ án cuối kỳ` (thư mục cha). Remote `LeThuanHieu123/IS6301_T10_PMS_FinalProject`. Chỉ BA lead cập nhật `main` (ruleset "Protect main").
- `main` = `9014833` = CR-028 + CR-029 + merge PR #3 (INC-7a, 7b, 8). Tag: `after-CR-029` (c682129), `after-merge-PR3` (9014833).
- **CR-030 (decision 0033) đã xong ở thư mục local nhưng CHƯA commit / push.** Chỉ push khi bro bảo. Cách push lần trước: `git fetch`, pull main trước (gặp file trùng thì `git stash` → `git pull --ff-only` → `git stash pop`, gộp tay giữ dòng của cả hai), chạy `check_all`, rồi commit, `git tag after-CR-030`, `git push origin main` và `git push origin <tag>`.
- Không bao giờ đẩy: `_build_scripts`, ảnh `ref_ui`, `frontend/web-demo/out/`, `node_modules`, `.venv`.
- Snapshot (session của BA lead vẫn dùng): `D:\DevTools\snapshots`, mới nhất `after-CR-030`.
- `check_all --gate INC-8` sau CR-030: OK. 479 test backend, 99 / 99 E2E, RTM INC-7 94 / 94, INC-8 62 / 62, drift OK (353 ref). Log `D:\DevTools\runlogs\cr030_check_all_3.log`.

## 3. CR-030 đã làm gì (decision 0033)
- Year-End: tab Tổng kết có bảng mức theo KRA + khối mức tổng (`LevelResultTable`, `LevelResultCard`). Trước publish L1 / HR thấy mức chưa chuẩn hóa, nhân viên chưa thấy; sau publish mọi người thấy Final rating.
- Year-End: Comment / Submit / "Trao đổi với HR" lên dòng tiêu đề (`HeaderSlots`); hàng KPI / Tổng kết dùng `StatusTabs`.
- BR-47.5: Submit Year-End bắt đủ 5 nhận xét tổng kết (ô 5 "Kế hoạch năm tới").
- Thanh hạn + nút "Xem hạn …" cạnh nút chuyển Mid-Year / Year-End: có ở mọi trường hợp (menu 5 và 6, hai tab, chu kỳ đang chạy và chu kỳ cũ), mỗi ý một dòng, thanh Year-End có dòng "Tỷ lệ tính điểm Year-End …" lấy từ policy của chu kỳ (2026 = 30 / 70, 2025 = 20 / 80).
- Nút Lưu (0033 B3, D1): lỗi gốc là ô Mức giữ mức của KPI trước khi bấm Trước / Sau. Giờ ô Mức luôn đúng bản nháp; KPI chưa có mức mà có mức gợi ý thì hiện sẵn mức gợi ý, chỉ "Lưu" mới lưu và tính là đã đánh giá; "Sau" / "Trước" chỉ lưu khi đã sửa gì; "Lưu" luôn bấm được, bản nháp rỗng thì không làm gì. Áp cho 4 drawer (Mid-Year / Year-End × tự đánh giá / L1).
- "Nhận xét tổng kết" thay cho "ô" ở cả hai pha ("5 / 5 nhận xét", "Đã điền đủ Nhận xét tổng kết").
- Chi tiết file: `docs/change_requests/CR-030.md`, CHANGELOG, mục CR-030 trong ghi chú bàn giao của phiên sửa (`C:\Users\Admin\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\local_633a7488-802a-47a7-8eb0-8ac0ccb34b90\CR-028_handover.md`).
- Ảnh thanh hạn đã gửi bro: `../../_build_scripts/ref_ui/cr030_shots/` (chu kỳ 2025, Mid-Year đã đóng, Year-End đang đánh giá).

## 4. Chỗ Opus tự chốt, bro soát khi xem (decision 0033 C)
- C1 chu kỳ cũ: thanh hạn chỉ ghi ngày, không đếm ngược.
- C2 thông báo khác (vd "Mid-Year đã đóng …") đứng dưới thanh hạn.
- C3 tên khối mức tổng Year-End trước / sau publish.

## 5. Lỗi đã thấy, chưa sửa (hỏi bro trước)
1. GS-2025-021 / 022 đã Published nhưng tab Year-End vẫn ghi "Đã đánh giá Year-End … · chờ chuẩn hóa và công bố" (có từ trước CR-030).
2. Sau publish, tab Year-End hiện final rating hai lần: thẻ "Kết quả cuối cùng" của INC-8 và khối "Final rating" mới. Nên chốt cùng góp ý INC-8.
3. Khung các bước Mid-Year: chu kỳ đã đóng (vd 2025, hoặc 2026 sau 31/07) mà bước "Hoàn tất" vẫn ghi "Đang chờ · Đóng 31/07".
- Mục 1, 2 đã ghi ở PROGRESS; mục 3 Opus thấy khi chụp ảnh, chưa ghi.

## 6. Việc còn chờ (thứ tự bro đã chốt)
1. Góp ý INC-7 của bro → sửa → (bro cho) push CR-030 và các bản sửa.
2. Góp ý INC-8 (Normalization).
3. PR #4 `inc-9/dashboard` (Huy): base vẫn là `quochung` (đã merge) → đổi base sang `main` trước khi merge. Decision 0029 / CR-027 bro đã duyệt 03/12. Khi merge: thêm lời gốc của bro vào 0029, rồi đồng bộ BR-27.2 (xlsx) + docx 5.1.1 qua `_build_scripts` và spec / drift (decision 0030 B8).
4. Script demo happy-path, mỗi mốc chu kỳ một script, mỗi script chừa 1 - 2 người để bro làm trực tiếp cho giảng viên (decision 0030 B9). P5 TS-01.1 / TS-02.1 (0 / 2).
5. Sau INC cuối: quét UI cuối (thống nhất Progress / Tiến độ, mọi dải ghi chú thành `NoticeBanner`).
6. CR-025 + CR-026 chưa có lượt review Opus chung (decision 0028 B9); chỉ chạy khi bro bảo.
- Hạn nộp: trước 07/12/2026.

## 7. Cách làm việc (bro đã chốt)
- Opus ở session chính lập kế hoạch / quyết định / soát; Sonnet build ở MỘT phiên sửa dùng lại: `local_1ee3b4b2-3f76-47a7-ad56-260cac8578c1`. **Luôn clear phiên sửa trước khi giao việc mới** (`clear_session`, nếu bị từ chối thì gọi lại đúng với nhãn `session` hook đưa ra). Brief viết từng dòng, đủ nguồn, phiên sửa không dùng git.
- Reviewer: session Opus MỚI mỗi lượt (không dùng lại), recheck về đúng session đó. Lượt review gần nhất: `local_09c4ad99-a54b-4528-baf5-c97b35ff89a2` (G4.6 CR-028 + CR-029, PASS).
- Bro đang làm từ xa (Remote Control, MacBook): gửi mọi file đã sửa bằng SendUserFile; bro không mở được localhost nên phải dựng lại bản web. Tin nhắn cuối là chữ thường, không nhắc thẻ session.
- Hỏi bro bằng lời thường, có ví dụ từ dữ liệu mẫu (tên nhân viên, mã goal sheet, con số); không đưa phương án dự phòng. Gặp chỗ không rõ thì hỏi ngay.
- Không sửa docx / xlsx khi bro chưa chốt; không stamp drift khi chưa được phép, stamp đúng ref, không `--stamp-all`.

## 8. Lệnh hay dùng
- Kiểm: `backend/.venv/Scripts/python.exe scripts/check_all.py --gate INC-8` (PATH có `D:\DevTools\node`, chạy nền, ~25 phút).
- Nạp dữ liệu demo (DB `pms_proto`): trong `backend`, `PYTHONPATH=. .venv/Scripts/python.exe -m alembic upgrade head`, rồi `… -c "import app.main; from app.scenarios.registry import run; run('S-YE2026L1')"`. Hiện `pms_proto` đang nạp S-YE2026L1 (ngày hệ thống 05/11/2026).
- Bản web cho bro (DB `pms_test`): như trên với `PMS_DB=test`, rồi `.venv/Scripts/python.exe ../tools/web_demo/record.py` (~11 phút), rồi trong `frontend`: `npx vite build --config vite.web.config.ts` → `frontend/web-demo/out/dist`. Đăng bằng `publish_files` mode "replace", slug `b53667cb-0855-430b-a098-755bf6df8a67`, link https://claude.ai/artifact/PNrsg5vomAes2resK7Sg2i. Bản mới nhất: xem mục 9.
- Tài liệu docx / xlsx: `../../_build_scripts/patch_vNN.py` → ghép `build_docx.py` / `build_xlsx.py` → build → chép vào `Buiness Docs/`; rồi `tools/extract_raw.py`, sửa spec yaml, `tools/gen_structured.py`, `tools/gen_briefs.py`, `check_drift.py --list-changed`, stamp đúng ref. Bản hiện tại: v26.
- Tài khoản demo: chọn tài khoản ở màn đăng nhập, mật khẩu chung ở `backend/.env` (không chép sang tài liệu khác). EMP-021 = nhân viên C01, EMP-020 = L1 của EMP-021 / EMP-022.

## 9. Bản web
- Bản 24 (05/12): CR-029 vòng 3, dữ liệu S-MY2026.
- Bản 25 (05/12, version `1796486731-df21`): CR-030, dữ liệu S-YE2026L1 (ngày hệ thống 05/11/2026; Year-End 2026 đang đánh giá, chu kỳ 2025 đã publish). Republish lần sau dùng `base_version` này.

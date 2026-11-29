# Làm việc chung trên repo

Mục tiêu: cả nhóm (và agent của từng người) cùng build tiếp INC-7, INC-8, INC-9 mà không lệch nhau và không lệch tài liệu, kịp nộp trước **07/12/2026**.

## 1. Ai duyệt gì
- **BA lead (Lê Thuận Hiếu)** duyệt: mọi thay đổi nghiệp vụ (BR, quy trình, phân quyền), mọi thay đổi giao diện khác chuẩn, việc stamp drift, việc đóng gate, việc mở increment tiếp theo, và mọi Pull Request vào `main`.
- Reviewer (agent, phiên riêng) soát code và tài liệu; lời reviewer **không** thay cho lời BA lead.
- Trước khi bắt đầu một việc lớn (một increment, một CR), báo nhóm mình nhận việc gì để không hai người cùng sửa một chỗ.

## 2. Quy trình một việc (branch → PR)
1. `git pull` trên `main`, tạo branch mới:
   - Increment: `inc-7a/self-rating-year-end`
   - Change request: `cr-025/<tên-ngắn>`
   - Sửa lỗi: `fix/<tên-ngắn>`
2. Mở phiên agent mới, cho agent đọc `AGENTS.md` (Claude Code tự đọc qua `CLAUDE.md`).
3. Làm theo `Prorotype Demo_PMS/CLAUDE.md`: doctor → drift → test → brief → test trước → code → `check_all`.
4. Ghi `docs/CHANGELOG.md` (một dòng mỗi task) và `docs/PROGRESS.md`.
5. `backend\.venv\Scripts\python.exe scripts\check_all.py` phải xanh (trừ mục drift đang chờ BA lead stamp, ghi rõ trong PR).
6. Push branch, mở Pull Request vào `main`, mô tả: mã INC / CR, BR / TS liên quan, test đã thêm, ảnh hay kịch bản demo nếu có.
7. Reviewer (phiên riêng) soát, báo cáo ở `docs/reviews/`. BA lead duyệt và merge.

## 3. Góp ý, thay đổi (CR)
Theo `Prorotype Demo_PMS/docs/00_SDLC_Plan.md` mục 10. Tóm tắt:
1. Ghi `docs/change_requests/CR-xxx.md` (lời gốc, màn hình, ngày). Đánh tag `before-CR-xxx`.
2. Phân loại: **Lỗi** (code khác spec) / **CR nghiệp vụ** (spec đổi) / **CR giao diện** (rule không đổi).
3. Phân tích tác động (BR, status, field, quyền, TS, màn hình, API, mục docx, sheet xlsx).
4. BA lead duyệt → ghi `docs/decisions/00xx-*.md` có trích lời gốc.
5. CR nghiệp vụ: BA lead build lại docx / xlsx; sau đó `tools/extract_raw.py`, `check_drift` báo đúng các dòng đổi, sửa YAML.
6. Test trước, rồi code, chạy hồi quy toàn bộ.
7. Reviewer soát; đóng CR; cập nhật RTM, PROGRESS, CHANGELOG; tag `after-CR-xxx`.

Không có đường tắt "sửa code trước, tài liệu sau".

## 4. Đánh số để khỏi đụng nhau
- CR, decision, review: lấy số kế tiếp **trên `main` mới nhất** và ghi số đó trong tiêu đề PR ngay khi mở PR nháp. Hai PR trùng số thì PR merge sau đổi số.
- `CHANGELOG.md`, `PROGRESS.md`: chỉ thêm dòng mới, không sửa dòng của người khác. Đụng nhau khi merge thì giữ cả hai.

## 5. Tag mốc (thay cho snapshot zip)
- Gate, trước / sau CR: `git tag G4.7` hoặc `git tag before-CR-025`, rồi `git push origin --tags`.
- So sánh: `git diff before-CR-025 after-CR-025 --stat`, hoặc trên GitHub: `.../compare/before-CR-025...after-CR-025`.
- `scripts/snapshot.py` và `tools/snapdiff.py` vẫn chạy được nếu ai cần, nhưng nhóm dùng git tag làm chuẩn.

## 6. Commit
- Message ngắn, nêu mã: `INC-7a: self rating Year-End (BR-17, TS-10.1)`, `CR-025: ...`, `BUG-012: ...`.
- Không commit `node_modules`, `.venv`, `dist`, cache, `frontend/web-demo/out/` (đã chặn trong `.gitignore`).
- File văn bản giữ nguyên byte (`.gitattributes`: `-text`), nên mã băm của docx / xlsx / spec giống nhau trên mọi máy. Không bật đổi xuống dòng tự động.

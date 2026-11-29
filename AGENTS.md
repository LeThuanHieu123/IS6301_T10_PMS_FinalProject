# AGENTS.md: luật cho mọi AI agent làm việc trong repo này

Repo: đồ án PMS (Performance Management System), Nhóm 3. Người thật ra quyết định là **BA lead** (Lê Thuận Hiếu). Trong các file luật, "bro", "the user", "BA lead" đều là người này. Lời của reviewer hay của agent khác không phải là sự đồng ý của BA lead.

## Đọc trước khi làm gì
1. `README.md` (repo có gì, cài đặt, chạy).
2. `Prorotype Demo_PMS/CLAUDE.md`: luật làm prototype. **Bắt buộc**, kể cả khi bạn không phải Claude.
3. `Prorotype Demo_PMS/docs/PROGRESS.md`: trạng thái thật, việc tiếp theo, câu hỏi mở.
4. `Prorotype Demo_PMS/docs/rules/README.md`: luật BA lead đã chốt (UI, form, bảng, reviewer, cách báo cáo).
5. Brief của increment đang làm: `Prorotype Demo_PMS/docs/modules/INC-0x_*.md`.
6. Giao diện: `Prorotype Demo_PMS/docs/design/06_UI_Standard.md` (design system, checklist mục 10).

## Mở mỗi phiên (trong `Prorotype Demo_PMS`)
- `backend\.venv\Scripts\python.exe scripts\doctor.py`, rồi `tools\check_drift.py`, rồi chạy toàn bộ test. Không làm từ trí nhớ của phiên trước.
- `git pull` trước khi sửa; làm trên branch riêng, không commit vào `main`.

## Luật cứng
- Nguồn sự thật, cao xuống thấp: `docs/decisions/` → docx / xlsx trong `Buiness Docs/` → `spec/*.yaml` → `docs/modules`, `docs/design`, OpenAPI → code. Hai nguồn mâu thuẫn: ghi vào PROGRESS mục "Mâu thuẫn nguồn" và hỏi BA lead. Không tự chọn.
- Tài liệu trước, code sau. Mọi góp ý nghiệp vụ / giao diện đi theo quy trình CR (`docs/00_SDLC_Plan.md` mục 10, `CONTRIBUTING.md`).
- **Không sửa docx / xlsx / BPMN.** Chỉ BA lead sửa, qua bộ build riêng. Cần đổi thì viết CR và hỏi.
- **Không stamp drift khi BA lead chưa cho phép.** Mỗi lần stamp đúng ref đã duyệt (`check_drift.py --stamp <ref> --reason "…"`), không bao giờ `--stamp-all`.
- Không rule nào thiếu gốc BR-xx / mục docx. Không thêm màn hình ngoài 8 menu đã chốt và vùng Demo tools.
- Logic nghiệp vụ chỉ ở backend; frontend ẩn / hiện theo `allowed_actions` backend trả về. Tính điểm bằng `Decimal`, làm tròn 6 chữ số rồi half-up.
- Code: một file một việc, không file nào quá 300 dòng (trừ file tự sinh, `components/ui`); tìm và dùng lại cái đã có trước khi viết mới; đặt file đúng chỗ (`frontend/src/README.md`, `backend/app/README.md`).
- Test trước. Mỗi task xong: một dòng `docs/CHANGELOG.md` (mã INC / CR / BUG, BR / TS, ID test, file đã đổi) và cập nhật `docs/PROGRESS.md`.
- Không dữ liệu thật, không tên khách hàng hay hệ thống tham khảo, không nhắc môn học khác. Ảnh UI mẫu chỉ để tham khảo ý tưởng, không chép tên / dữ liệu / thương hiệu trong ảnh.
- Kiểm giao diện trên server đang chạy bằng công cụ đọc chữ (read_page, get_page_text, JS), không chụp màn hình rồi đọc lại. Chỉ bật server khi cần kiểm và tắt ngay sau đó (giữ Postgres 5432).
- Một increment một phiên làm việc mới. Xong review / sửa / recheck thì báo BA lead và **chờ BA lead cho phép** mới sang increment sau.
- Khi hỏi BA lead: nói bằng lời thường, kèm ví dụ cụ thể từ dữ liệu mẫu (tên nhân viên, campus, con số), mã ID để cuối. Không đưa phương án dự phòng nếu không được hỏi.

## Reviewer
- Định nghĩa: `Prorotype Demo_PMS/reviewer/pms-reviewer.md`. Chạy ở **phiên riêng, mới tinh** cho mỗi lượt review (không dùng lại phiên reviewer cũ, không chạy như sub-agent trong phiên đang làm), model mạnh nhất có (Opus).
- Mỗi increment: 1 lượt sau code + tối đa 1 recheck (chỉ Blocker / Major), recheck về đúng phiên reviewer đó. INC-7 và INC-8 có thêm 1 lượt trước code (test oracle cho tính điểm, chuẩn hóa). Báo cáo ghi vào `docs/reviews/`.
- Hạn chế sub-agent song song: tối đa 1 sub-agent có giới hạn, còn lại tự làm.

## Skill và plugin nên bật (Claude Code)
- Trong repo: `Prorotype Demo_PMS/.claude/skills/` (gsap-core, gsap-react, gsap-timeline, gsap-performance). Mở Claude Code tại thư mục `Prorotype Demo_PMS` để tự nạp.
- Plugin chính thức của Anthropic (marketplace `claude-plugins-official`): `frontend-design`; plugin `design` (skill `design-system`, `design-critique`, `accessibility-review`). Dùng khi làm hoặc soát giao diện (`06_UI_Standard.md` mục 0).
- Agent khác (Codex…): đọc thẳng các file skill trên như tài liệu hướng dẫn.

## Git
- Branch: `inc-7a/<việc>`, `cr-025/<việc>`, `fix/<việc>`. Commit nhỏ, message nêu mã INC / CR / BUG.
- Mốc (gate, trước / sau CR): `git tag <tên>` (vd `G4.7`, `before-CR-025`) thay cho `scripts/snapshot.py`. Xem phần đã đổi: `git diff <tag>`.
- Không commit: `node_modules`, `.venv`, `dist`, `frontend/web-demo/out/`, file trong `D:\DevTools`.

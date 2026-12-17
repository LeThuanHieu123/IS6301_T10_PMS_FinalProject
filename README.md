# IS6301_T10_PMS_FinalProject

Đồ án cuối kỳ môn Phân tích thiết kế HTTT nâng cao (Nhóm 10): **PMS (Performance Management System)** cho một tập đoàn giáo dục nhiều cơ sở. Tên giả lập: "VietGrowth Group" (1 HQ + 5 campus). Mọi dữ liệu trong repo là dữ liệu mẫu, không có dữ liệu thật.

- **Mốc nộp báo cáo đồ án:** trước **07/12/2026**.
- **BA lead (người duyệt mọi thay đổi nghiệp vụ và giao diện):** Lê Thuận Hiếu (GitHub `LeThuanHieu123`).
- Repo gồm: tài liệu nghiệp vụ (docx, xlsx master data, BPMN, sơ đồ draw.io), prototype chạy được (FastAPI + React + PostgreSQL), và toàn bộ hồ sơ làm việc (decision, CR, review, progress, changelog, luật làm việc).

---

## 1. Đọc gì trước (theo thứ tự)

| # | File | Để làm gì |
|---|---|---|
| 1 | README này | Hiểu repo có gì, nằm ở đâu |
| 2 | [`AGENTS.md`](AGENTS.md) | Luật ngắn cho AI agent (Claude, Codex…). Người đọc cũng nên xem |
| 3 | [`CONTRIBUTING.md`](CONTRIBUTING.md) | Cách cả nhóm làm chung: branch, PR, CR, review, tag mốc |
| 4 | [`Prorotype Demo_PMS/CLAUDE.md`](Prorotype%20Demo_PMS/CLAUDE.md) | Luật làm prototype (nguồn sự thật, tổ chức code, test, reviewer) |
| 5 | [`Prorotype Demo_PMS/docs/PROGRESS.md`](Prorotype%20Demo_PMS/docs/PROGRESS.md) | Tiến độ thật, việc tiếp theo, câu hỏi đang mở |
| 6 | [`Buiness Docs/PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx`](Buiness%20Docs) | Tài liệu định hướng nghiệp vụ (bản 21): quy trình, BR, menu, phân quyền |
| 7 | [`Prorotype Demo_PMS/docs/modules/`](Prorotype%20Demo_PMS/docs/modules) | Brief của từng increment (INC-01 … INC-09) |

---

## 2. Tiến độ (29/11/2026)

Prototype được build theo 9 increment (INC), mỗi INC là một nhóm menu. Chi tiết: [`docs/00_SDLC_Plan.md`](Prorotype%20Demo_PMS/docs/00_SDLC_Plan.md) mục 7.

| INC | Menu | Nội dung | Trạng thái |
|---|---|---|---|
| INC-1 | 7.1, 7.2, 8.3 | Organization, org chart, Employee Directory, tài khoản và role | Xong (gate G4.1) |
| INC-2 | 8.1, 8.2, 8.4 | Appraisal Policy, Appraisal Cycle, Notification | Xong (G4.2) |
| INC-3 | 2.1, 2.2 (Corporate HR) | KRA - KPI Library, template bản gốc | Xong (G4.3) |
| INC-4 | 2.2 (Campus HR) | Template bản campus, yêu cầu sửa đổi | Xong (G4.4) |
| INC-5 | 3 | Employee Goal Setting | Xong (G4.5) |
| INC-6 | 5, 6 (tab Mid-Year), 3 | Mid-Year: tự đánh giá, L1 chấm, comment | Đã build, reviewer PASS; **chờ BA lead duyệt stamp drift và xem demo** |
| INC-7 | 5, 6 (tab Year-End), 3 | Year-End (7a phía nhân viên, 7b phía L1 + tính điểm) | Chưa làm (brief mới là khung) |
| INC-8 | 4 | Normalization, Calibration Board, publish | Chưa làm (brief mới là khung) |
| INC-9 | 1 | Dashboard theo actor (D1 - D10) | Chưa làm (brief mới là khung) |

Số liệu hiện tại: 326 test backend, 51 test E2E (Playwright), RTM (ma trận truy vết BR / TS → test) ở `docs/RTM.md`.

---

## 3. Sơ đồ thư mục

```
IS6301_T10_PMS_FinalProject/
├── README.md                  ← file này
├── AGENTS.md / CLAUDE.md       ← luật cho AI agent (CLAUDE.md chỉ trỏ sang AGENTS.md)
├── CONTRIBUTING.md            ← quy trình làm việc nhóm
├── PMS_Đồ án cuối kỳ_Final_Ver.bpmn / .svg   ← BPMN tổng thể (BA lead tự sửa)
│
├── Buiness Docs/              ← TÀI LIỆU NGHIỆP VỤ (nguồn sự thật, chỉ BA lead sửa)
│   ├── PMS_Dinh_huong_Do_an_PTTK_HTTT_NC.docx     docx định hướng, bản 21
│   ├── Master Data_đồ án/PMS_Master_Data_Mau.xlsx  27 sheet: BR, TS, dữ liệu mẫu, phân quyền…
│   ├── drawio/                sơ đồ gốc (.drawio), sửa được bằng draw.io
│   └── images/                ảnh PNG xuất từ drawio, đã chèn trong docx
│
└── Prorotype Demo_PMS/        ← PROTOTYPE (tên thư mục giữ nguyên như vậy, kể cả chính tả)
    ├── CLAUDE.md              luật làm prototype
    ├── Chạy Demo PMS.bat      double-click để chạy demo (Windows)
    ├── backend/               FastAPI + SQLAlchemy + Alembic (xem backend/app/README.md)
    │   ├── app/api            cửa vào HTTP
    │   ├── app/services       nghiệp vụ, mỗi chức năng một thư mục
    │   ├── app/data           bảng, DB, dữ liệu seed
    │   ├── app/core           phần lõi dùng chung (quyền, đồng hồ demo, mã tự sinh…)
    │   ├── tests/             test backend (pytest)
    │   └── .env               cấu hình chạy local (DB, mật khẩu demo): dữ liệu giả, dùng chung cả nhóm
    ├── frontend/              React + Vite + TypeScript + shadcn/ui (xem frontend/src/README.md)
    │   └── src/pages, components, data, lib
    ├── e2e/                   test giao diện Playwright (dùng Edge của máy)
    ├── spec/                  nghiệp vụ dạng máy đọc: business_rules.yaml, permissions.yaml, menu.yaml…
    │   └── raw/               bản trích thô từ docx / xlsx (không sửa tay)
    ├── tools/                 check_drift, rtm, gen_*, snapdiff…
    ├── scripts/               doctor, check_all, setup-db, db-start/stop, launcher, reset-demo
    ├── reviewer/              định nghĩa reviewer độc lập (pms-reviewer.md)
    ├── .claude/skills/        skill GSAP cho agent (MIT, nguồn ở SOURCES.md)
    └── docs/
        ├── PROGRESS.md        tiến độ thật (đọc đầu mỗi phiên)
        ├── CHANGELOG.md       log: mỗi task một dòng (mã INC / CR / BUG, BR, test, file)
        ├── RTM.md             ma trận truy vết BR / TS → test
        ├── 00_SDLC_Plan.md    kế hoạch tổng (phase, gate, quy trình CR, reviewer)
        ├── decisions/         quyết định của BA lead (0000 … 0026), có trích lời gốc
        ├── change_requests/   CR-001 … CR-024
        ├── reviews/           báo cáo reviewer của từng gate / CR
        ├── modules/           brief từng increment INC-01 … INC-09
        ├── design/            kiến trúc, data model, API, ERD, **06_UI_Standard.md (design system)**
        ├── rules/             luật làm việc BA lead đã chốt (UI, form, bảng, reviewer…)
        └── demo/              kịch bản demo và ảnh chụp theo từng INC / CR
```

### Nguồn sự thật (cao xuống thấp)
1. Quyết định của BA lead: `docs/decisions/`.
2. docx / xlsx trong `Buiness Docs/` (mã băm ghi ở `spec/SOURCE.lock`).
3. `spec/*.yaml`.
4. `docs/modules/`, `docs/design/`, OpenAPI.
5. Code.

Hai nguồn mâu thuẫn: ghi vào `docs/PROGRESS.md` mục "Mâu thuẫn nguồn" và hỏi BA lead, không tự chọn.

### Không có trong repo (cố ý)
- `_build_scripts` (bộ build docx / xlsx): nằm ở máy BA lead vì chứa ảnh tham khảo của hệ thống thật và file mẫu ngoài đồ án. Cần đổi docx / xlsx thì gửi CR, BA lead build lại.
- Snapshot zip cũ: từ 29/11/2026 lịch sử nằm trong git (commit + tag).
- `node_modules`, `.venv`, `dist`, cache, bản web xem trước `frontend/web-demo/out/` (tự sinh lại được).

---

## 4. Cài đặt lần đầu (Windows)

Dùng Ubuntu thì xem [Chạy demo PMS trên Ubuntu](Prorotype%20Demo_PMS/docs/demo/ubuntu.md). Sau khi cấu hình `.env`, chạy `docker compose up -d --build --wait` để bật toàn bộ demo.

Prototype được dựng và kiểm trên Windows 10/11. Runtime để ở một thư mục riêng, mặc định `D:\DevTools`. Máy không có ổ D thì chọn thư mục khác và đặt biến môi trường `PMS_DEVTOOLS` (ví dụ `C:\DevTools`) cho tài khoản Windows của mình. Mọi script đều đọc biến này.

1. **Cài phần mềm:**
   - Python 3.12 (python.org, tick "Add to PATH").
   - Node.js v24 (bản zip "Windows Binary"), giải nén thành `<DevTools>\node` (trong đó có `node.exe`).
   - PostgreSQL 18 (bản zip "binaries" của EnterpriseDB), giải nén thành `<DevTools>\pgsql` (trong đó có `bin\initdb.exe`).
   - Git, hoặc GitHub Desktop. Microsoft Edge (có sẵn trên Windows, E2E dùng nó).
2. **Clone repo** (GitHub Desktop: File → Clone repository, hoặc):
   ```powershell
   git clone https://github.com/LeThuanHieu123/IS6301_T10_PMS_FinalProject.git
   ```
3. **Cài thư viện** (mở PowerShell trong thư mục `Prorotype Demo_PMS`):
   ```powershell
   py -3.12 -m venv backend\.venv
   backend\.venv\Scripts\python.exe -m pip install -r backend\requirements-dev.txt
   . scripts\env.ps1
   cd frontend; npm ci; cd ..
   ```
4. **Tạo database** (chạy một lần; tạo user `pms_app`, 3 DB `pms_proto` / `pms_review` / `pms_test`, UTF8, ICU vi-VN, giờ Asia/Ho_Chi_Minh, mật khẩu lấy từ `backend\.env`):
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\setup-db.ps1
   ```
5. **Nạp dữ liệu demo và kiểm môi trường:**
   ```powershell
   powershell -ExecutionPolicy Bypass -File scripts\reset-demo.ps1
   backend\.venv\Scripts\python.exe scripts\doctor.py
   ```
   `doctor` phải in `DOCTOR: OK`.

## 5. Chạy demo và test

- **Chạy demo:** double-click `Prorotype Demo_PMS\Chạy Demo PMS.bat`. Nó bật DB, backend (:8000), frontend (:5173), mở trình duyệt; đóng hết tab localhost thì tự tắt.
- **Đăng nhập:** trang đăng nhập có danh sách tài khoản demo để chọn; mật khẩu chung là `DEMO_PASSWORD` trong `backend/.env`.
- **Demo tools** (trong app): đổi ngày hệ thống, chạy scenario dữ liệu mẫu (vd `S-MY2026`), giả lập HRMS. Kịch bản demo từng INC: `docs/demo/INC-x/demo_script.md`.
- **Chạy dev (có reload):** `scripts\db-start.ps1` rồi `scripts\dev.ps1`.
- **Kiểm toàn bộ trước khi mở PR** (trong `Prorotype Demo_PMS`):
  ```powershell
  backend\.venv\Scripts\python.exe scripts\check_all.py
  ```
  Gồm: doctor, drift (spec khớp docx / xlsx), brief, test backend, lint, E2E, type check frontend, RTM, giới hạn 300 dòng mỗi file.
- Chỉ test backend: `cd backend; .venv\Scripts\python.exe -m pytest -q` (tự dùng DB `pms_test`, không đụng dữ liệu demo).

Lưu ý: `check_drift` hiện báo 1 mục chờ duyệt (`spec/physical_overrides.yaml` của INC-6) cho tới khi BA lead cho stamp. Đây là trạng thái đúng, không phải lỗi máy bạn.

---

## 6. Làm việc nhóm

Đọc [`CONTRIBUTING.md`](CONTRIBUTING.md). Tóm tắt:
- Không commit thẳng vào `main`. Mỗi việc một branch (`inc-7a/...`, `cr-025/...`, `fix/...`), mở Pull Request, BA lead duyệt rồi mới merge.
- Đổi nghiệp vụ hay giao diện thì phải có CR và decision trước, code sau.
- Mỗi task xong ghi một dòng `docs/CHANGELOG.md` và cập nhật `docs/PROGRESS.md`.
- Mỗi mốc (gate, trước / sau CR) đánh một git tag thay cho snapshot zip.

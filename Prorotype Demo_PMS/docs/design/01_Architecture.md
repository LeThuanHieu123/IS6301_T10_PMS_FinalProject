# 01. Kiến trúc và quyết định kỹ thuật (P2)

> Nguồn nghiệp vụ: `spec/*.yaml` (chuẩn hóa từ docx / xlsx v9.2). Tài liệu này chỉ nói **cách làm**, không thêm rule nào.

## 1. Sơ đồ tổng thể

```
Trình duyệt (React SPA, :5173)  --REST JSON-->  FastAPI (:8000)  --SQLAlchemy-->  PostgreSQL 18 (:5432, pms_proto / pms_test / pms_review)
        ^ client TS sinh từ OpenAPI                   ^ đọc spec/*.yaml lúc khởi động (status, quyền)
```

## 2. Backend (`backend/app`)

| Khối | Việc | Ghi chú |
|---|---|---|
| `core/config.py` | Đọc `.env`: DATABASE_URL, DEMO_MODE, DEMO_PASSWORD, JWT_SECRET | Không ghi mật khẩu vào tài liệu |
| `data/db.py` | Engine, session, Base, `release()` | SQLAlchemy 2, psycopg 3 |
| `core/spec.py` | Nạp `spec/statuses.yaml`, `permissions.yaml` (cả visibility), `menu_access.yaml`, `milestones.yaml`, `glossary.yaml` | Một nguồn duy nhất cho status, quyền, menu |
| `core/clock.py`, `core/dates.py` | `today()` = ngày hệ thống; `now()` = ngày hệ thống + giờ thật (ADR-10); hàm ngày làm việc, ngày khóa, hạn Submit lại | Mọi so sánh ngày nghiệp vụ đi qua đây; quy ước "từ ngày X" / "tới hết ngày X" ở 04 mục 7 |
| `core/jobs.py` | Chạy job theo từng ngày khi đồng hồ tiến | Thứ tự và điều kiện chạy theo trạng thái ở 04 mục 7; idempotent |
| `core/auth.py` | Đăng nhập demo, JWT (Bearer) | Mỗi request kiểm lại tài khoản và nhân viên còn Active (BR-30.2) |
| `core/roles.py`, `core/menu.py` | Role tính lại mỗi request; menu = hợp `menu_access.yaml` của các role | Quy tắc ở 04 mục 3 |
| `core/scope.py`, `core/visibility.py` | Lọc dòng theo all / campus / team / self (bảng ở 04 mục 4); lọc field theo giai đoạn theo VIS-1 … VIS-8 | Một chỗ duy nhất cho Bảng 3 |
| `core/permissions.py` | Kiểm quyền theo `permissions.yaml` | Mọi router gọi qua đây; test ma trận sinh từ cùng file |
| `core/state_machine.py` | `transition(entity, obj, event, actor)` chỉ theo `statuses.yaml` | Chuyển không có trong bảng thì báo lỗi |
| `core/audit.py` | Ghi mọi thay đổi status, hành động "làm thay", lý do | Người thực sự làm và "làm thay cho" (BR-45) |
| `core/notifications.py` | Hộp chuông, nhật ký gửi | Không gửi email thật |
| `core/errors.py` | 401 AUTH, 403 PM-xx, 409 BR / DR / TR, 422 VALIDATION (04 mục 2) | Thông báo tiếng Việt |
| `api/<tên>.py` | Cửa vào HTTP của một nhóm màn hình: schema vào / ra + route, không chứa rule | Ví dụ `api/auth.py`, `api/demo_clock.py` |
| `services/<chức năng>/<việc>.py` | Nghiệp vụ (rule), một file một việc | Rule chỉ nằm ở đây, có comment `# BR-xx.y` |
| `data/<tên>_tables.py` | Bảng (SQLAlchemy model) và đọc / ghi | `data/all_tables.py` gom mọi bảng cho Alembic |
| `data/seed/` | Nạp dữ liệu từ `spec/raw` (xlsx v9.2) | Không gõ tay dữ liệu |
| `scenarios/` | Dựng trạng thái mẫu ở một ngày bằng service thật | Ví dụ 25/04, 15/03, 05/11, 10/12 |

**Trả quyền cho giao diện:** mọi API chi tiết và từng dòng của API danh sách trả `allowed_actions` (ví dụ `["submit", "comment"]`). Frontend chỉ hiện nút có trong danh sách này.

**Tính điểm:** làm ở INC-7 (`services/scoring/`, một hàm duy nhất); cột `Numeric(12, 6)` (ADR-09); Python `Decimal`; làm tròn 6 chữ số rồi `ROUND_HALF_UP` (BR-21.1).

## 3. Đồng hồ demo và job

- **Bảng `system_clock`** có một dòng: ngày hệ thống. Đồng hồ chỉ chạy tới; muốn lùi thì `reset-demo`.
- **Tiến tới ngày D:** với mỗi ngày từ hôm sau tới D, chạy các job tới hạn theo thứ tự và quy ước ngày ở 04 mục 7 (đổi status chu kỳ → khóa / tự đóng → tự Rejected → nhắc hạn).
- Danh sách job và mốc nằm ở plan mục 4, `spec/milestones.yaml`, các BR có ngày.
- **Ngày bắt đầu sau `reset-demo`:** 01/01/2026.
  - Có sẵn: tổ chức, tài khoản, Appraisal Policy (như sheet Appraisal_Cycle), CYC-2025 của 5 campus (Closed).
  - Chưa có CYC-2026: Campus HR clone và kích hoạt ở TS-21.1, hoặc scenario "02/01/2026" kích hoạt cả 5 bằng service.
  - Library và template nạp theo lớp, có scenario tương ứng; chốt ở brief của INC-3 / INC-4, để demo được cả thao tác tạo lẫn trạng thái mẫu của xlsx.
- **Scenario:** nhảy tới một trạng thái mẫu bằng cách chạy các thao tác thật qua service. Ví dụ "25/04/2026: REQ-005 của C03 đang chờ".

## 4. Frontend (`frontend/`)

- Vite + React + TypeScript; Tailwind v4 + shadcn/ui; React Router; TanStack Query. Wireframe 4 khuôn trang ở `/demo/layouts` (trong vùng Demo tools).
- Client: `openapi-typescript` sinh type từ `/openapi.json`, gọi API bằng `openapi-fetch`. Script `npm run gen:api`; gate kiểm client đã sinh lại.
- 4 khuôn trang: danh sách có bộ lọc, chi tiết theo tab, board, dashboard (`src/layouts`).
- Màu status ở một file `src/lib/status.ts`, sinh từ `spec/statuses.yaml`.
- Nhãn lấy theo `spec/glossary.yaml`.
- Khung: thanh trên (người dùng, role, ngày hệ thống, chuông); menu trái theo role (`spec/menu_access.yaml`, hợp các role); vùng **Demo tools** chỉ hiện khi DEMO_MODE.

## 5. Kiểm thử

| Loại | Công cụ | Chạy trên |
|---|---|---|
| Unit, rule, golden | pytest | `pms_test` (tạo lại schema mỗi lần chạy) |
| API và ma trận quyền | pytest + FastAPI TestClient; test quyền sinh từ `permissions.yaml` | `pms_test` |
| E2E theo TS | Python Playwright, Edge của máy (`channel="msedge"`) | app chạy với `pms_test` |
| Reviewer | như trên | `pms_review` |

- Golden value đọc từ `spec/raw` (giá trị đã được Excel tính lại), so sau khi làm tròn 6 chữ số.
- Marker `@pytest.mark.br("BR-xx.y")`, `@pytest.mark.ts("TS-xx.y")` để `tools/rtm.py` lập RTM.

## 6. Quyết định kỹ thuật (ADR rút gọn)

| # | Quyết định | Lý do |
|---|---|---|
| ADR-01 | Phiên bản cố định, đã phát hành ít nhất 2 tuần (tính tới 08/11/2026). Frontend (`frontend/package.json`, cài và build thử OK ngày 09/11): vite 8.3.5, react / react-dom 19.3.1, **typescript 5.9.3** (openapi-typescript 7.13 chỉ hỗ trợ TypeScript 5), tailwindcss + @tailwindcss/vite 4.3.3, shadcn 4.22.1 (style radix-nova, radix-ui 1.8.1, cn 0.5.0, class-variance-authority 0.7.1, tw-animate-css 1.4.0, next-themes 0.4.6, @fontsource-variable/geist 5.3.0 có bộ chữ tiếng Việt), @vitejs/plugin-react 6.1.2, @types/node 24.19.2, @types/react 19.3.0, @types/react-dom 19.3.0, react-router 8.5.0, @tanstack/react-query 5.104.5, openapi-typescript 7.13.0, openapi-fetch 0.17.0, lucide-react 1.61.0, recharts 3.10.1, sonner 2.0.8. Backend (`backend/requirements*.txt`, đã kiểm ngày trên PyPI, cài thử OK ngày 09/11): fastapi 0.162.0, uvicorn 0.54.0, sqlalchemy 2.1.6, alembic 1.20.1, psycopg[binary] 3.3.6, pydantic 2.14.1, pydantic-settings 2.16.1, pyjwt 2.15.1, pyyaml 6.0.3; dev: pytest 9.1.1, httpx 0.28.1, playwright 1.64.1 (Edge 157 của máy) | Tránh lỗi của bản quá mới |
| ADR-02 | Đăng nhập demo bằng JWT Bearer, mật khẩu demo chung (đã duyệt câu 4) | Đơn giản, không phải bảo mật production |
| ADR-03 | Status và quyền đọc từ `spec/*.yaml` lúc chạy; test so enum DB với YAML | Một nguồn, không lệch |
| ADR-04 | Ngày nghiệp vụ chỉ lấy từ `clock.today()`; thời điểm nghiệp vụ = ngày hệ thống + giờ thật (ADR-10); giờ thật thuần chỉ để gỡ lỗi | Demo nhảy ngày được; test ngày ổn định |
| ADR-05 | Alembic quản migration; `reset-demo` = DROP SCHEMA → upgrade head → seed (không dùng downgrade) | Lặp lại được, nhanh; prototype không cần lùi migration |
| ADR-06 | `goal_sheet.l1_emp_code` chỉ đổi qua một hàm, đồng bộ khi HRMS đổi Reports To và chỉ với goal sheet chưa Published (Q-17); phạm vi team tính từ `employee.reports_to` + quy tắc backup | BR-29.2: luôn theo L1 hiện tại; không viết lại lịch sử |
| ADR-07 | Không git; snapshot + `CHANGELOG.md` (plan 3.6) | Bro chốt câu 3 |
| ADR-08 | E2E bằng Python Playwright với Edge có sẵn | Không tải trình duyệt; dùng chung Python |
| ADR-09 | Điểm lưu `Numeric(12,6)` thay vì `Decimal(6,4)` của Data_Dictionary; hiển thị 4 chữ số lẻ | Giữ số lẻ xuyên suốt (BR-21.1), tránh làm tròn trung gian đổi mức ở ranh giới |
| ADR-10 | Thời điểm nghiệp vụ = ngày hệ thống + giờ thật | Số ngày chờ, thứ tự lịch sử đúng khi nhảy đồng hồ |
| ADR-12 | Không dùng eslint; frontend kiểm bằng `tsc` strict (app và vite.config) trong `check_all`; backend dùng ruff | Đủ bắt lỗi kiểu cho prototype, đỡ một bộ công cụ phải cấu hình (reviewer G3 chấp nhận) |
| ADR-11 | Rubric riêng của campus chỉ lưu ở `rubric_line` (scope = mã campus); `override_lines` chỉ trỏ tới | Một chỗ lưu (02 mục 3) |

# Frontend: đọc ở đâu?

| Thư mục | Chứa gì | Ví dụ |
|---|---|---|
| `pages/` | Mỗi file là một màn hình (một menu, hoặc một trang của Demo tools) | `Login.tsx`, `DemoTools.tsx` |
| `components/` | Mảnh giao diện dùng chung cho nhiều màn hình | `AppShell.tsx` (khung trang: thanh trên, menu trái); `ui/` = nút, bảng, hộp thoại của shadcn/ui |
| `data/` | Lưu và tải dữ liệu: gọi API backend, giữ phiên đăng nhập | `api.ts`, `auth.tsx`, `schema.d.ts` (tự sinh từ OpenAPI, không sửa tay) |
| `lib/` | Hàm nhỏ không có giao diện: định dạng ngày, danh sách menu, màu status, tên role | `format.ts`, `menu.ts`, `status.ts` |

- `main.tsx`: điểm bắt đầu, khai báo đường dẫn (route) → màn hình.
- Luật: một file một việc, không quá 300 dòng (trừ file tự sinh); có sẵn thì dùng lại, không viết mới.
- Frontend không tự tính điểm, không tự quyết quyền: chỉ hiện nút theo `allowed_actions` backend trả về.

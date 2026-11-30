# Chạy demo PMS trên Ubuntu

Cài [Docker Engine và plugin Compose](https://docs.docker.com/engine/install/ubuntu/). Compose chạy PostgreSQL 18, FastAPI và bản build React trên cùng máy.

Trong thư mục `Prorotype Demo_PMS`, chuẩn bị `.env` một lần. Với bản clone mới, sao chép `.env.example` thành `.env` và đặt quyền `chmod 600 .env`. Nếu đã có file, giữ nguyên cấu hình PostgreSQL đang dùng và bổ sung hai biến `PMS_DEMO_PASSWORD` và `PMS_JWT_SECRET`.

| Biến | Giá trị |
|---|---|
| `PMS_DB_PASSWORD` | Mật khẩu của `pms_app` trong `DATABASE_URL` ở `backend/.env`. |
| `PMS_POSTGRES_ADMIN_PASSWORD` | Mật khẩu riêng cho quản trị PostgreSQL. Tạo bằng `openssl rand -hex 24`. |
| `PMS_DEMO_PASSWORD` | Mật khẩu đăng nhập riêng cho bản demo Ubuntu. Tạo bằng `openssl rand -hex 16` và chỉ chia sẻ với người được mời. |
| `PMS_JWT_SECRET` | Khóa ký JWT riêng cho bản demo Ubuntu. Tạo riêng bằng `openssl rand -hex 32` và giữ trong `.env`. |

Nếu mật khẩu `pms_app` có ký tự đặc biệt trong URL, lưu mật khẩu gốc ở `PMS_DB_PASSWORD` và điền dạng mã hóa URL vào `PMS_DB_URL_PASSWORD`.

Chạy demo bằng một lệnh trong cùng thư mục:

```bash
docker compose up -d --build --wait
```

Compose chờ PostgreSQL sẵn sàng, chạy service `prestart` để migrate và nạp dữ liệu mẫu lần đầu, rồi bật FastAPI và giao diện web. Dữ liệu được giữ trong volume PostgreSQL. Lần đầu cần mạng để tải image và thư viện.

Nếu tài khoản của bạn quản trị Docker qua `sudo`, dùng `sudo docker compose up -d --build --wait`.

Mở [http://127.0.0.1:5173](http://127.0.0.1:5173). Nếu dùng tunnel, trỏ tunnel đến **`http://127.0.0.1:5173`**. Caddy phục vụ giao diện và chuyển `/api/*` đến FastAPI qua cùng cổng. PostgreSQL và Uvicorn chạy trong mạng Compose. [Caddy cho SPA kèm API](https://caddyserver.com/docs/caddyfile/patterns)

Chọn tài khoản mẫu trên trang đăng nhập và dùng `PMS_DEMO_PASSWORD` trong `.env` của Compose. Chạy lại Compose khi đổi hai biến đăng nhập. Đổi khóa JWT sẽ yêu cầu mọi người đăng nhập lại. Muốn demo giữa năm, vào **Demo tools** và chạy scenario `S-MY2026`. [Kịch bản Mid-Year](INC-6/demo_script.md)

Nếu cổng `5173` đang bận, đặt `PMS_DEMO_PORT=5180` trong `.env` rồi dùng cổng đó cho tunnel.

Xem log khởi tạo database bằng `docker compose logs prestart`. Kiểm tra demo qua `curl -fsS http://127.0.0.1:5173/api/health`, thay cổng nếu đã đổi. Dừng demo bằng `docker compose stop`. Lệnh dừng giữ lại volume dữ liệu.

## Tự cập nhật từ origin/main

Timer kiểm tra `origin/main` mỗi ba phút. Nó dùng checkout riêng, chỉ cập nhật theo fast-forward và ghi nhận commit sau khi Compose chạy thành công và `/api/health` trên cổng web đang publish trả `{"ok":true}`. Cổng mặc định là `5173`. Để đổi cổng ở lượt deploy tiếp theo, đặt `PMS_DEMO_PORT` trong file env của deploy tại `~/.config/pms-demo-compose.env`. Nếu deploy lỗi, lượt sau thử lại commit đó. [Tài liệu systemd timer](https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html)

Trước khi bật timer, merge cấu hình Compose vào `main` và dùng tài khoản có quyền chạy Docker trực tiếp. Nếu dùng Docker rootless, dùng daemon chạy lâu dài và đặt `DOCKER_HOST` đúng socket trong `~/.config/pms-demo-deploy.env`. Dùng cùng daemon Docker với demo đang chạy để giữ volume PostgreSQL. Nếu chuyển sang daemon khác, dừng stack cũ trước để giải phóng cổng web và chuyển dữ liệu demo nếu cần giữ.

Từ thư mục `Prorotype Demo_PMS` trong checkout có script deploy, chạy một lần:

```bash
git clone --branch main --single-branch "$(git remote get-url origin)" "$HOME/.local/share/pms-demo/checkout"
install -D -m 600 .env "$HOME/.config/pms-demo-compose.env"
install -D -m 700 scripts/deploy/deploy.sh "$HOME/.local/lib/pms-demo/deploy.sh"
install -D -m 644 scripts/deploy/pms-demo-deploy.service "$HOME/.config/systemd/user/pms-demo-deploy.service"
install -D -m 644 scripts/deploy/pms-demo-deploy.timer "$HOME/.config/systemd/user/pms-demo-deploy.timer"
systemctl --user daemon-reload
systemctl --user start pms-demo-deploy.service
systemctl --user enable --now pms-demo-deploy.timer
```

`systemctl --user start pms-demo-deploy.service` kiểm tra và deploy ngay. Xem log bằng `journalctl --user -u pms-demo-deploy.service -n 50 --no-pager`. Tắt tự cập nhật bằng `systemctl --user disable --now pms-demo-deploy.timer`. Nếu cần timer hoạt động sau khi đăng xuất hoặc ngay sau khởi động máy, bật linger cho tài khoản deploy bằng `loginctl enable-linger "$USER"`.

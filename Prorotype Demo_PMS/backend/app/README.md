# Backend: đọc ở đâu?

| Thư mục | Chứa gì | Ví dụ |
|---|---|---|
| `api/` | Cửa vào HTTP: mỗi file một nhóm màn hình, chỉ nhận / trả dữ liệu, không chứa rule | `auth.py` (đăng nhập), `demo_clock.py` (đồng hồ demo) |
| `services/` | Nghiệp vụ theo từng chức năng, một file một việc, mỗi rule có comment `# BR-xx.y` | `org/org_chart.py` (BR-30.1), `access/lock.py` (BR-30.3), `hrms_mock/changesets.py` (TS-33) |
| `data/` | Lưu và tải: kết nối DB, bảng, nạp dữ liệu mẫu | `db.py`, `org_tables.py`, `seed/` |
| `core/` | Khối lõi dùng chung cho mọi chức năng | `clock.py` (ngày hệ thống), `permissions.py`, `scope.py`, `state_machine.py`, `jobs.py` |
| `scenarios/` | Dựng sẵn trạng thái ở một ngày để demo / test | `registry.py` |

- `main.py`: điểm bắt đầu, gắn các file trong `api/`.
- Luật: một file một việc, không quá 300 dòng; có sẵn thì dùng lại.

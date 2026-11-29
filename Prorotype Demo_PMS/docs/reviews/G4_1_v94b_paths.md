# G4.1 v9.4b: xác nhận đổi tên thư mục tài liệu | 10/11/2026 | Thẩm định viên PMS (Opus)

Phạm vi: `_build_scripts/patch_v94b_paths.py`; so **mọi chuỗi** trong `spec/raw/*.json` của snapshot `G4.1` với `spec/raw` hiện tại (bỏ qua `hash`); `python tools/check_drift.py --list-changed`. Không chạy test, không sửa file nào khác, không stamp.

## 1. Kết luận

**PASS.** Mọi thay đổi trong docx / xlsx đều thuộc đúng 3 nhóm được báo, không có thay đổi nào khác.
- Không có file raw nào bị thêm hay mất.
- 4 file raw có đổi: `docx_sections`, `docx_tables`, `xlsx_Org_Unit`, `xlsx_README`.

## 2. Đối chiếu

| Nhóm | Thay đổi tìm thấy trong `spec/raw` | Ref drift |
|---|---|---|
| 1. Tên thư mục | Có 14 chú thích hình đổi "File gốc: docs/drawio/…" thành "Buiness Docs/drawio/…": docx 3.2 - 3.6 (Hình 1 - 5) và 4.2 - 4.10 (Hình 7 - 15). Phụ lục B có 2 dòng đổi (`Buiness Docs/drawio/*.drawio`, `Buiness Docs/images/*.png`). Ở sheet Org_Unit, dòng "Hình: Buiness Docs/images/ORG1_Structure.png" đổi cả ô và key. Trong `spec/raw` không còn chuỗi `docs/drawio` hay `docs/images` nào. Thư mục `Buiness Docs/drawio`, `Buiness Docs/images` (16 png) và `Buiness Docs/Master Data_đồ án/PMS_Master_Data_Mau.xlsx` có thật. | 14 section docx 3.2 - 3.6 và 4.2 - 4.10; `docx_table::45` (Phụ lục B); `sheet::Org_Unit` |
| 2. Nit 1, 2 của G4_1_recheck | Mục 8 dòng 34 thêm "có role trong PMS" và ": direct report ở đơn vị khác xem ở Employee Directory và panel người". Câu mới khớp DR-32 và chỗ tự diễn giải 9; ngoài 2 vế này, nghĩa của dòng không đổi. | `docx_table::43` |
| 3. Phiên bản 9.4b | Đầu docx: "Phiên bản 9.4b, ngày 10/11/2026 (sửa tên thư mục tài liệu): …". README: "Phiên bản 9.4b - 10/11/2026 - sửa tên thư mục tài liệu; …". | `docx_section::(đầu tài liệu)`, `sheet::README` |

- Tổng cộng 15 ref docx_section, 2 ref docx_table và 2 ref sheet, đúng 19 ref.
- Patch có đổi đường dẫn `D` trong `render_sp.py`. Đó là đường dẫn trong script build, không phải chữ trong docx / xlsx, nên không sinh ref nào.

## 3. Ghi chú (không chặn)

- "Buiness" giữ đúng như BA lead đặt tên thư mục. Đây là chính tả có chủ ý, không phải lỗi.

**Đồng ý stamp: CÓ** (cả 19 ref).

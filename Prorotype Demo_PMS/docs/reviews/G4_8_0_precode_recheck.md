# G4.8 lượt 0 recheck: Blocker / Major của báo cáo trước code INC-8

- Reviewer: cùng phiên Opus của `G4_8_0_precode_report.md` (01/12/2026), chỉ đọc. Phạm vi: `git diff 2c89c81 e40360c` (branch `quochung`): 2 file oracle, `tools/rtm.py`, brief INC-08, PROGRESS, RTM.md.
- Máy: `rtm.py --check` (không ghi file): RTM.md đúng; `--gate INC-1` … `INC-7` **đều OK**; `--gate INC-8` FAIL đúng nghĩa (**INC-8 0 / 62**). Working tree sạch sau khi chạy.
- **DB:** lúc recheck Postgres localhost:5432 **không chạy** (không có tiến trình `postgres`, dịch vụ `postgresql-x64-16` Stopped, cổng 5432 đóng). Tôi không tự khởi động. Chạy 2 file oracle trên `pms_review` vẫn ra 29 "x" vì lỗi kết nối ở fixture `reset_demo` cũng bị tính là xfail, nên lần chạy này **không phải bằng chứng**. F1 - F3 không cần DB (kiểm bằng `rtm` + đọc diff); file công thức chỉ đổi đúng 1 dòng marker nên kết quả lượt 0 (24 / 24 XPASS với `calc` tham chiếu, 5 pool khớp golden) vẫn giữ.

## 1. Kết luận
**PASS: cho code pha 2.** F1, F2, F3 đã đóng. Khi chạy test pha 2, phiên code cần bật lại Postgres trước.

## 2. Major của lượt 0
| # | Trạng thái | Bằng chứng |
|---|---|---|
| F1 marker BR-34.2 làm mọi gate đỏ | **Đóng** | `test_self_missing_5b_score_counts_in_pool_mean` chỉ còn `br('BR-26.2')`; `rtm --check --gate INC-7` → `GATE INC-7 RTM OK` (INC-1 … INC-6 cũng OK); RTM.md không còn dòng "Marker nằm ngoài file của owner" |
| F2 oracle ép mở `/pools` cho Campus HR | **Đóng** | `cid` lấy bằng `h_chr`; với Campus HR (`CAHR_C01`) và L1 (`L1_020`, import có trong `inc5_helpers`): `GET /api/pools`, `GET /board`, `POST /preview`, `POST /level`, `POST /goal-sheets/{GS_022}/norm-level` đều mong 403; không còn helper `pools()` bị gọi bằng token Campus HR / L1 |
| F3 RTM tính marker của test xfail → gate xanh giả | **Đóng** | `rtm.py` bỏ qua file có `^pytestmark\s*=\s*pytest\.mark\.xfail` → INC-8 0 / 62 (số thật); PROGRESS ghi rõ lý do. Hết pha 2, khi bỏ mark thì marker mới được tính, và test fail thì pytest đỏ |

- **Còn lại (Nit, không chặn):** regex chỉ bắt dạng `pytestmark = pytest.mark.xfail(...)` ở đầu file. Nếu sau này có xfail dạng list (`pytestmark = [pytest.mark.xfail(...)]`) hoặc decorator trên từng test (`@pytest.mark.xfail`), marker của test đó vẫn được tính. Hiện repo không có xfail nào khác (đã grep `backend/tests`, `e2e`). Đề xuất: ghi quy ước này vào CLAUDE.md / plan, hoặc thêm `--runxfail` ở bước test khi chạy `check_all --gate`.
- **Bài học từ lần chạy hôm nay:** lỗi setup (DB tắt) cũng làm test strict-xfail ra "x" và exit 0. Đây là lý do thêm để RTM không tính file xfail như F3 đã làm.

## 3. Minor / Nit (chỉ ghi nhận)
- **F4:** brief có mục "Phủ RTM" liệt kê các vế phải có test API ở pha 2 (BR-25.1 / TS-13.1 lọc category, BR-27.1 cảnh báo theo pool, BR-24.1 công bố, BR-28.1). Đã nhận.
- **F5:** giữ ↑ ↓ trên Final Rating theo docx Bảng 41 (mỗi lần bấm mở drawer lý do); phần bỏ dẫn "Ngoài phạm vi" của Bảng 41 + Bảng 10; thẻ mức có % lệch. Đã sửa.
- **F6:** AC-n2 thêm BR-13.4; AC-n5 thêm người nhận theo DR-43; AC-n9 thêm BR-39.9 (Published chưa Closed vẫn chặn Apply / gửi duyệt). **Còn hở:** thân brief và AC vẫn chưa có DR-31 (publish chốt `l1_emp_code`, đổi Reports To sau publish không đổi L1 của goal sheet); DR-31 chỉ có ở phần AUTO. Pha 2 phải có test cho DR-31, nếu không gate INC-8 vẫn thiếu mục này.
- **F7:** docstring EMP-023 đã sửa.
- **F8:** pool 0 người publish được. Đã ghi ở "Publish pool" và "Chỗ tự diễn giải".
- **F9:** guideline lưu phân số, nhập %; AC-n8 chặn tỷ lệ ngoài 0 … 100%, dung sai âm. Đã sửa.
- **F10:** người Pre-Normalized có `pct` / `post_*` = null bất kể `resolve`; đưa vào AC-n5. Đã sửa.
- **Q1 - Q4:** đã ghi vào PROGRESS và "Chỗ tự diễn giải", chờ BA lead xác nhận khi xem demo.

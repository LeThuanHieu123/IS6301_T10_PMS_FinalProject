# INC-9 Dashboard · rà UI/UX trước và sau (07/12/2026)

Phạm vi: menu 1 Dashboard (Overview theo vai trò + 10 báo cáo D1–D10). Không đổi nghiệp vụ, không đổi API: mọi số trên biểu đồ lấy từ đúng bảng mà `/api/dashboard/overview` và `/api/dashboard/reports/{id}` đã trả. Cách rà: skill `design:design-critique`, `design:accessibility-review`, `dataviz` (đọc trước khi viết biểu đồ, màu chạy qua `validate_palette.js`). Ảnh chụp ở khổ 1440 px, scenario S-YELATE2026 và S-PUB2026, 4 vai trò: Corporate HR EMP-004, Campus HR EMP-041, L1 EMP-020, Employee EMP-022. Ảnh mẫu: thư mục `INC-09_dashboard_ux/`.

## 1. Vấn đề của bản trước

| # | Vấn đề | Mức | Nguồn |
|---|---|---|---|
| 1 | Overview Corporate HR dài ~5.700 px: 17 thẻ số giống hệt nhau, trộn 5 thẻ giai đoạn (lặp lại), % từng bước và số đếm HR; không có thứ bậc | Nặng | critique · hierarchy |
| 2 | Chữ trạng thái ("Đang mở", "Chưa bắt đầu") in to màu Indigo như một con số | Vừa | critique · consistency |
| 3 | Biểu đồ tiến độ: 3 cột dày mỗi campus, không nhãn giá trị, phải hover mới biết số | Nặng | dataviz · marks |
| 4 | Overview đổ nguyên bảng thô của báo cáo (bảng người, bảng nhóm) ngay dưới thẻ | Vừa | critique · usability |
| 5 | Cột "Năm" hiện "2.026" (định dạng số có dấu chấm nghìn) | Nặng (sai số liệu hiển thị) | đúng data |
| 6 | Chú thích biểu đồ tô chữ theo màu đường; lưới nét đứt đậm | Nhẹ | dataviz · anti-pattern |
| 7 | Bell curve: Actual Emerald – Final Rose ΔE 3,2 với mù màu đỏ–lục (deutan) → không phân biệt được | Nặng | dataviz · validator |
| 8 | Bộ lọc báo cáo là lưới 4 ô select, khác FilterBar ("Bộ lọc" + chip) của các menu khác; chọn chu kỳ không ở góc phải như menu 3, 4 | Vừa | consistency · 06_UI_Standard |
| 9 | Tab "Của tôi" lặp mã, tên, campus của chính mình trên mọi dòng | Nhẹ | critique |
| 10 | Thẻ số bấm được dùng `aria-pressed` (nút bật/tắt) để chuyển trang | Vừa | a11y 4.1.2 |
| 11 | "Tất cả báo cáo" chỉ là dãy chữ nhỏ, không mô tả | Nhẹ | critique |

## 2. Đã sửa gì

**Overview theo vai trò** (`OverviewTab.tsx`, `EmployeeTab.tsx`): hàng giai đoạn theo campus dùng `StatusBadge`; "Tiến độ chu kỳ" là danh sách thanh % có số và "x/y nhân viên" cạnh khối "Việc cần làm"; một hàng thẻ số theo vai trò (thẻ là link thật, bỏ `aria-pressed`); heatmap campus × bước có công tắc nhóm; nhóm có nhân viên trễ hạn xếp hạng (6 nhóm đầu + "Còn N nhóm khác ở báo cáo D1"); bell curve + dải cảnh báo; bảng người để cuối. Overview Corporate HR còn ~4.600 px. Tab nhân viên: thẻ goal sheet, thanh KRA và trọng số, thẻ kết quả, bảng lịch sử bỏ cột mã / tên / campus của chính mình.

**Trang báo cáo** (`DashboardReport.tsx`): "Chu kỳ" và (D7) "So sánh với chu kỳ" là `HeaderSelect` góc phải như menu 3, 4; bộ lọc chuyển sang `FilterBar`; "Xuất Excel" giữ nguyên (cùng bộ lọc). Mỗi bảng: biểu đồ ở trên, bảng số đầy đủ ở dưới (06_UI_Standard mục 6 D).

| Báo cáo | Biểu đồ | Nguồn số (bảng API) |
|---|---|---|
| D1 | Phễu thanh % + "x/y nhân viên"; heatmap nhóm × bước; thanh xếp hạng nhóm trễ hạn; thẻ ngoại lệ | Phễu tiến độ · Tiến độ theo nhóm (%) · Nhóm có nhân viên trễ hạn · Ngoại lệ đánh giá |
| D2, D4 | Thẻ tổng | Tổng hợp theo chức danh · Tình trạng tự đánh giá Year-End |
| D3 | Thẻ trạng thái bản gốc; heatmap campus × trạng thái | Trạng thái bản gốc hiện tại · Số template / Số yêu cầu theo trạng thái |
| D5 | Thanh chênh lệch theo nhóm; KPI chênh nhiều nhất | Chênh lệch trung bình theo nhóm · KPI chênh lệch nhiều nhất |
| D6 | Dot plot điểm L1 so với campus; heatmap L1 × mức | Xu hướng theo L1 và campus |
| D7 | Bell curve Ideal (Standard) · Actual (Pre Norm) · Final (Post Norm); dải cảnh báo | Phân bố YYYY · Cảnh báo lệch guideline |
| D8 | Heatmap KPI / KRA × campus (điểm 4 chữ số) | Điểm KPI / KRA theo campus |
| D9 | Thẻ Final rating / điểm (một nhân viên); thanh điểm KRA | Kết quả theo chu kỳ · Điểm KRA |
| D10 | Thẻ lên / xuống mức; thanh hai chiều theo campus | Mức áp dụng và tác động |

**Màu và dấu** (dataviz): Ideal = Emerald nét đứt chấm rỗng (đường mục tiêu), Actual = Indigo, Final = Rose; cặp liền kề qua kiểm mù màu (ΔE ≥ 13,8). Heatmap một màu Indigo 5 bậc (`color-mix` từ `--chart-1`), chữ tối ở bậc 1–3, chữ trắng ở bậc 4–5 (tương phản ≥ 4,7:1). Đường thẳng giữa các mức (mức là bậc rời, không nội suy cong). Chữ chú thích, giá trị dùng màu chữ, không tô theo series. Animation tắt khi người dùng bật giảm chuyển động. Số nguyên không còn dấu chấm nghìn (`numText`), số lẻ tối đa 2 chữ số, điểm 4 chữ số (ADR-09).

**Truy cập** (WCAG 2.1 AA): heatmap là `<table>` thật có caption ẩn, `rowheader`; danh sách thanh / dot / diverging là `<ul>` có `aria-label`, mỗi dòng đọc được số; bell curve có `role="img"` + bảng số bên dưới; chú thích là danh sách có tên; thẻ điều hướng là link.

**Từ ngữ**: "nhân viên", "campus", "đánh giá"; không "MY" / "YE" trên màn hình.

## 3. Test số liệu

`e2e/test_inc9_dashboard_ux.py` (3 test, TS-20.1, BR-36.6, BR-27.2, DR-14): mỗi biểu đồ được so với đúng endpoint trang đọc (cùng token) và thêm mốc của scenario: S-YELATE2026 "Tự đánh giá Mid-Year" 93,02% · 40/43 nhân viên, heatmap C01 bước 3 = 89,47%, cảnh báo "mức 2B: lệch +18,95 điểm %", chưa publish thì không có đường Final; S-PUB2026 "Công bố" 97,67% · 42/43, D6 từng dòng điểm L1 / campus, D10 tổng lên / xuống và từng thanh, Campus HR thấy Final sau publish, tab nhân viên EMP-022 KRA Teaching Quality 30%, Final rating 2B, Điểm Self 8.0800, "Chu kỳ 2026" (không "2.026"). Test cũ `e2e/test_inc9_dashboard.py` giữ nguyên, vẫn qua.

## 4. Đề xuất còn lại (không làm ở lượt này)

1. Menu 4 `BellCurve.tsx` vẫn dùng Ideal Indigo · Actual Emerald · Final Rose (cặp Emerald–Rose không qua kiểm mù màu): nên đổi theo cách gán ở D7 để hai nơi cùng một nghĩa màu.
2. Indigo `--chart-1` hơi tối so với dải sáng khuyến nghị của dataviz (L 0,398); là màu thương hiệu bắt buộc, tương phản vẫn đạt, chỉ ghi nhận.
3. D8 cột "1A (%)", "5B (%)", "Đổi mức gợi ý (%)" chỉ có trong bảng; D2 / D3 có thể thêm thanh xếp chồng theo chức danh / campus nếu BA lead muốn.
4. Cột "Số nhân viên lệch so với chuẩn" có số lẻ do backend tính kỳ vọng; nếu muốn số nguyên cần sửa ở `distribution.py` (ngoài phạm vi UI).
5. Chưa kiểm bằng trình đọc màn hình thật (NVDA); mới kiểm bằng cây accessibility (E2E tìm phần tử theo role và tên), chưa kiểm riêng thứ tự phím Tab.

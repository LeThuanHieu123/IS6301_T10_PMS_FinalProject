# 0017 - Scenario ghi tên người đóng vai; Mô tả chu kỳ sửa được trừ khi Closed | 20/11/2026 | Đã chốt

Bối cảnh: reviewer CR-015 + CR-016 (`docs/reviews/G4_3_cr015_cr016_report.md` mục 4) hỏi 2 câu. BA lead trả lời ngày 20/11/2026.

## A. Lời gốc của BA lead (20/11/2026)

| # | Câu hỏi | Lời gốc | Nơi ghi |
|---|---|---|---|
| A1 | Q1: bản ghi do scenario Demo tools tạo / sửa ghi tên ai ở Tạo / Cập nhật? | > "Q1: ghi tên người đóng vai - actor" | B1; CR-017 |
| A2 | Q2: Mô tả của chu kỳ sửa được sau khi kích hoạt không? | > "Q2: mô tả của chu kỳ vẫn sửa unless chu kỳ đã Closed" | B2 |

## B. Quyết định

- **B1 (A1): scenario ghi tên người nó đóng vai.** Mỗi bước của scenario làm thay một người (cùng người ghi ở History và ở TS). Người / thời gian tạo, cập nhật của bản ghi ghi đúng người đó, lúc ngày hệ thống của bước đó.
  - Ví dụ: `S-CYC2026` (02/01/2026): CYC-2026 C01 ghi Tạo và Cập nhật = Campus HR C01 (EMP-027), như dòng clone ở History.
  - Ví dụ: `S-TPL2026` (05/01/2026): 8 template ghi Cập nhật = Phạm Đức Long (EMP-004) 05/01/2026, như dòng Publish. Tạo giữ 15/12/2025 · Bùi Thị Thảo (dữ liệu nạp).
  - Vẫn ghi "Hệ thống" / không đổi "cập nhật": reset demo, job chạy theo ngày (kể cả job chạy khi đẩy ngày), đồng bộ HRMS (kể cả gói thay đổi HRMS trong scenario), nút đẩy ngày.
  - Thay phần "mọi lệnh của Demo tools (kể cả scenario) là việc của hệ thống" ở decision 0015 B3 / CR-015 mục 3.
- **B2 (A2): giữ như hiện tại.** Mô tả của chu kỳ sửa được ở mọi status, trừ Closed (chu kỳ Closed không sửa được gì). Là field prototype ngoài DR-42; không đổi docx / xlsx.

## C. Không đổi

- docx / xlsx, spec: không đổi. Đây là cách prototype ghi người / thời gian (field prototype của CR-015).

# feedback-record-stamps-description

> Every PMS record shows người / thời gian tạo, cập nhật (list columns + filters + read-only form fields + detail rows) and has an optional rich-text Mô tả / Ghi chú; detail pages have a ← back button; multi-pick add flows may be a big centred popup

Rules the BA lead set 20/11/2026 (CR-015, decision 0015), for every record a PMS user creates (KRA, KPI, template, policy, cycle, account; 8.4 only "cập nhật"):
- **Người / thời gian tạo, cập nhật** are written by the system on a successful save, "like the code field": list columns Tạo / Cập nhật, four filters (Người tạo, Tháng tạo, Người cập nhật, Tháng cập nhật), four disabled form fields with "Hệ thống tự ghi khi lưu", rows on the detail Thông tin tab and "Cập nhật lần cuối" in the header line. Backend: `app/core/stamps.py` (before_flush hook). Reset, jobs, HRMS sync, demo clock = "Hệ thống"; a Demo tools scenario step stamps the person it plays via `stamps.acting` (decision 0017 B1, 20/11: "ghi tên người đóng vai - actor"). Cycle Mô tả editable unless Closed (0017 B2). Frontend: `components/ds/Stamps.tsx`, `lib/useStampFilter.ts`.
- **Mô tả / Ghi chú** on every record, optional unless Data_Dictionary says required, with a rich text editor (`RichTextEditor`, Tiptap; backend `app/core/rich_text.py` keeps only p/br/strong/em/u/ul/ol/li, counts letters). Missing it was called "sai sót basic".
- **← back button** (`PageHeader back`) on every detail page, back to the previous page; meta line "mã | Version | Cập nhật lần cuối". No breadcrumb on detail pages.
- Adding many items straight from a detail tab (KRA & KPI of a template) = **big centred popup, 2 steps** (pick with checkboxes → weights), the one exception to "every form is a drawer".
- Fields the user wants back in tables must not cause horizontal scroll at 1280 px: fold minor info into the line under the name instead of dropping it.

**Why:** "nên mang lại cột thời gian tạo / cập nhật và người tạo / cập nhật ... vẫn mang lại value cho user (make it consistent across form & table / list)"; "bro vẫn thiếu field data cho mô tả / ghi chú --> cái này là sai sót basic luôn"; "luôn cần cái icon button back như sample UI"; "popup bự chứ ko phải side drawer".

**How to apply:** every new entity in INC-4+ (campus request, goal sheet…) gets the stamp columns, the Mô tả / Ghi chú editor and a detail page with ←, from day one. Related: [feedback-ui-list-drawer](feedback-ui-list-drawer.md), [feedback-form-consistency](feedback-form-consistency.md), [feedback-no-business-doc-change-for-ui](feedback-no-business-doc-change-for-ui.md).

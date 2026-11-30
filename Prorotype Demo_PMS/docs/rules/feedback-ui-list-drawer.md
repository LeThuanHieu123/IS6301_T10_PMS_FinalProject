# feedback-ui-list-drawer

> PMS UI must look like the BA lead's sample UI everywhere - list panel with status tabs, ⋮ row menu, status badges, every form in a right drawer, plain action words; consistency across ALL screens

Every PMS screen follows one frame (CR-013, decision 0013, UI standard sections 6, 9, 11):
- List = white `ListPanel`: status tabs with counts (records with a life cycle), toolbar (search + Bộ lọc + create button), `DataTable` (`#`, fixed column widths, same padding header/cells, page foot "Hiển thị 1 - 10 / N"), chips for multi values.
- Row / card / detail-header actions = only a ⋮ (`RowActions`) opening a menu of words with icons; Xóa / Khóa red, last. No loose buttons in rows.
- Every list row and card that has a detail also opens it on **double-click** (decision 0027 B4, CR-025): `DataTable onOpen` / `openOnDouble`, same place as Xem chi tiết; ignored on a link, button, input or ⋮.
- Status = `StatusBadge` everywhere (bare dot `StatusDot` was removed).
- Every create / edit / clone form = `FormDrawer` sliding from the right; no popup form, no separate /new or /edit page. Confirm boxes before irreversible actions stay small centred dialogs (my interpretation, told the user).
- Action words: Xem chi tiết, Tạo …, Sửa, Clone, Xóa, Kích hoạt / Hủy kích hoạt, Publish / Revoke, Khóa / Mở khóa. Never "Đổi tên", "Ngưng dùng", "Sửa role".
- Little text: one short sentence under a page title; no second lines in cells except the code under a name.
- On / off (Kích hoạt / Hủy kích hoạt) of KRA and KPI is normal management, not a rule (CR-014, decision 0014).
- Title vs content must be obvious (CR-014): labels grey `text-muted-foreground` weight 400; values ink, 15 px `text-value` outside tables; inputs / buttons 40 px; red * on required fields (`FormField required`); `CountedTextarea` "0 / max"; `MultiSelect` chips with × and "+N"; repeated rows and parameter groups in a grey box (`rounded-xl border bg-muted/60 p-4`), same grid per row, trash icon button, outline "+ Thêm …" under the rows.

**Why:** BA lead 19/11/2026 was angry ("quá tệ", "ngáo") after INC-3: lists unlike the sample UI they sent, buttons in rows, popups vs pages vs drawers ("vấn đề consistent này tui nhắc rất nhiều lần rồi"), crammed text, uneven tables, status without badge, odd verbs, KPI could not be reactivated. Sample images live in `_build_scripts/ref_ui/` style references (never copy them, never name their source).

**How to apply:** build every new screen (INC-4+) only from these components; check at 1280 px and 1440 px with JS (no horizontal scroll, name column not squeezed); mirror the sample layout when the user sends one. Related: [feedback-form-consistency](feedback-form-consistency.md), [feedback-ui-verification](feedback-ui-verification.md), [feedback-prototype-code-rules](feedback-prototype-code-rules.md).

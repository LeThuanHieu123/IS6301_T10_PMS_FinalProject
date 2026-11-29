# feedback-count-badges-critical-buttons

> PMS UI - every count next to a tab or section title is a badge (never "(5)" in text); business-action buttons are never plain white outline

Every count shown next to a tab name or section heading in the PMS prototype is a small round badge (shared `CountBadge`), never "(n)" written in the label. Business-action buttons in page headers are coloured: main action solid Rose (e.g. Đề xuất thay đổi), revoke / reject / withdraw use `destructive` (light red + red text); outline only for secondary actions (Hủy, Bộ lọc).

**Why:** BA lead 24/11/2026 (decision 0019): "phải consistent across entire system nha bro, tui nhắc nhiều lần gòi" about tab "Campus (5)"; and revoke / đề xuất thay đổi "là critical action … đừng để thuần trắng".

**How to apply:** before shipping any screen, grep for `({...length})` in TabsTrigger / headings and for `variant="outline"` on header actions. Related: [feedback-ui-list-drawer](feedback-ui-list-drawer.md), [feedback-null-dash-and-change-colour](feedback-null-dash-and-change-colour.md).

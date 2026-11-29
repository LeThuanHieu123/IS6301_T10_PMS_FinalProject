# feedback-null-dash-and-change-colour

> Empty values show only "—" (no cue text like "Chưa gắn"); highlight colours must come from the existing palette (changed items = tertiary indigo), checked with the installed UI/UX skills

Rules the BA lead set 23/11/2026 (CR-018, decision 0018 B4, B6):
- A list / table cell, a value on a detail page or card with no data shows only **"—"** (muted). No cue text such as "Chưa gắn", "Chưa có mô tả", "Chưa Apply", "Chưa publish", "Không có", "Chưa có role". Backend returns `null`, never a sentence. Empty-state blocks (`EmptyState`) keep their guidance sentence; dropdown "no option" texts are not cells.
- A new highlight colour must come from the current palette; orange was refused ("màu đó ko có trong bộ màu hiện tại"). For "changed, needs approval" use tertiary **indigo #3730A3** (frame + chip "Có thay đổi" + dot on tabs), not rose (actions / selection), emerald (brand only) or amber (status Waiting Approval). Before choosing a colour, check the installed UI/UX skills (design:design-system, design-critique, accessibility-review).

**Why:** "UI của list / table khi thể null thì chỉ cần "—" ... make it consistent across system"; "phần đổi bro ko thể để khung cam được vì màu đó ko có trong bộ màu hiện tại ... nhớ check lại các installed skills liên quan UI/UX".

**How to apply:** `ChipList`, `RichText`, `FieldList` render "—" themselves (no `empty` prop); recorded in `docs/design/06_UI_Standard.md` mục 2, 8. Related: [feedback-ui-list-drawer](feedback-ui-list-drawer.md), [feedback-table-columns](feedback-table-columns.md), [feedback-record-stamps-description](feedback-record-stamps-description.md).

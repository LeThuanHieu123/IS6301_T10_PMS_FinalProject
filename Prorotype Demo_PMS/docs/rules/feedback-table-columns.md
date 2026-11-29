# feedback-table-columns

> PMS tables: last column titled Thao tác (switch then ⋮), order … Tạo → Cập nhật → Status → Thao tác, short values never wrap while there is room, too many columns → frame scrolls sideways with # + name locked left and Thao tác locked right (CR-016)

Rules the BA lead set 20/11/2026 (CR-016, decision 0016) for every table / list:
- The on/off column is not "Bật": one last column titled **Thao tác** holds the Bật / Tắt switch (if any) then ⋮.
- Column order: `#` → name → data → Tạo → Cập nhật → **Status** → **Thao tác** (no Thao tác: Status last; no Status: Thao tác last). Also small tables in detail tabs (tab Campus, cycle History).
- While the table has room, nothing short wraps: chips "C01 C02 +2", ratio "40 : 60", dates, codes, column titles stay on one line (his screenshot of 8.1 showed "+2" and "40 :" / "60" pushed down).
- Too many columns → the table frame (not the page) scrolls sideways; `#` and the name column stay locked on the left (2.1 / tab KRA & KPI lock up to Tên KRA), Thao tác locked on the right (keeps CR008_1 Q3: ⋮ reachable without scrolling).
- Implementation: `components/ds/DataTable.tsx` (auto layout, `width` = least width, `wrap`, `lock`), `lib/useStickyColumns.ts`, `.cell-lock` / `.cell-name` in `index.css`; E2E `e2e/test_cr016_tables.py`.

**Why:** "cột bật đổi term thành cột thao tác"; "status gòi đến thao tác là 2 cột tận cùng bên phải"; "còn nhiều space thì đừng để lệch xuống dòng"; "quá nhiều cột thì allow scroll ngang ... lock 2 cột đầu để user vẫn track được tên".

**How to apply:** every new list in INC-4+ uses `DataTable` with this order; never add a column after Status except Thao tác; don't fight horizontal scroll at 1280 px by squeezing or wrapping short values. Layout checks of hidden-pane iframes are unreliable (ResizeObserver does not fire off-screen): verify with Playwright. Related: [feedback-ui-list-drawer](feedback-ui-list-drawer.md), [feedback-record-stamps-description](feedback-record-stamps-description.md), [feedback-ui-verification](feedback-ui-verification.md).

# feedback-no-business-doc-change-for-ui

> Don't turn a normal behaviour (on/off, reactivate) into a "new rule" or edit the BA's docx/xlsx for it; check Data_Dictionary required flags against sample data; answer "where is X" questions instead of re-adding X

- A normal management action the BA lead expects (KRA / KPI Kích hoạt ↔ Hủy kích hoạt, turning something back on) is **not a new business rule**. Do it in the prototype (spec `note` citing the decision), never add a BR part or bump the docx / xlsx version for it.
- The docx / xlsx ("docx định hướng", master data) change only when the BA lead decides a business change. When unsure, ask before touching them.
- Sample data can contradict Data_Dictionary (KPI_Library left Target blank for ACA-06 / COM-04 although target is required). Follow the rule, fill the demo data in the seed with a loud check, and tell the BA lead; do not build UI around the hole ("Nhập target trước khi kích hoạt"). The BA lead then chose to fix the xlsx sample itself (20/11, xlsx 16.1): ask whether to fix the sample, and when they say yes change only those cells via `_build_scripts`, compare every cell with the old build.
- When the BA lead asks where a function / field went, answer what it is and where it lives (screen → tab / drawer); don't put it back on screen unless asked.

**Why:** 19/11/2026 the BA lead was angry: "làm gì có rule nào mà cũ hay mới ở đây thế", "bro còn sửa cả docx định hướng và file xlsx nữa chứ", "ko thể nào trống target được khi cái field đó là mandatory", "ko phải Bring back ... mà là remind lại cho tui". Docs went back to v16 (CR-014, decision 0014).

**How to apply:** before any CR that touches `_build_scripts`, ask "is this a business change the BA lead decided?"; before using sample data, compare each required field of Data_Dictionary. Related: [feedback-ui-list-drawer](feedback-ui-list-drawer.md), [project-final-assignment](../PROGRESS.md).

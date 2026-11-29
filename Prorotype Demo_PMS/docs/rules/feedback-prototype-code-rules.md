# feedback-prototype-code-rules

> User's rules (2026-11-10) for where prototype files live and how the code is organised: one folder, pages/components/data, one job per file, max 300 lines, reuse first

Rules the user set on 2026-11-10 for the PMS prototype:
- Every file of prototype development, plus the reviewer definition and its reports ("reviewer memory"), lives in one folder: `C:\Users\Admin\Downloads\Advanced BA course\2. Đồ án cuối kỳ\Prorotype Demo_PMS` (folder name spelled exactly like that, created by the user). Nothing scattered elsewhere. Runtimes, DB data, caches and snapshots stay in D:\DevTools (environment, not project files); `_build_scripts` stays outside because it references the other course's template.
- Keep the app organised so a beginner can read it.
- Screens go in `pages`; shared pieces go in `components`; saving and loading goes in `data`.
- One job per file. No file over 300 lines (generated files such as the OpenAPI types are the only exception; say so when asked).
- Before writing anything new, check whether it already exists and reuse it.
- When cleaning up, do one folder at a time and never change what the app does (tests + build must stay green).

**Why:** the user wants the prototype tidy and readable for teammates (Huy will take the code later) and not scattered across the course folder.
**How to apply:** enforce in pms-prototype CLAUDE.md and in check_all (line limit). Related: [project-final-assignment](../PROGRESS.md), [feedback-reviewer-agent](feedback-reviewer-agent.md).

# feedback-ui-verification

> Verify UI on a running server (preview / artifact) with text tools, never by taking screenshots and reading them back (token cost)

To check the prototype UI, start the dev server myself (preview_start `pms-backend` / `pms-frontend` from `.claude/launch.json`; the backend has no --reload, so restart it after backend changes) or publish an artifact, then check directly with text tools: read_page / get_page_text / find, javascript_tool for computed colours and sizes. Do not take Playwright screenshots and Read the PNGs to review.

Screenshots only when the user must look at something (e.g. colour approval): take them, send with SendUserFile, and do not Read them back (check that same state with text tools instead).

**Why:** the user said on 2026-11-18 that reviewing by capturing screenshots costs a lot of tokens; they want me to deploy the server or an artifact and review it directly. Repeated on 2026-11-28 ("check trực tiếp trên localhost chứ đừng capture") after I took one small screenshot: zero screenshots, not even "just a glance" — also no browser `computer` screenshot action.
**How to apply:** every UI check in the main session and in increment sessions; put this rule in the briefs of new increment sessions. The reviewer already uses page text only ([feedback-reviewer-agent](feedback-reviewer-agent.md)). Related: `feedback-remote-delivery`, [feedback-subagent-token-budget](feedback-subagent-token-budget.md).

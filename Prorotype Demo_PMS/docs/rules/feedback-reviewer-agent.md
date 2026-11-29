# feedback-reviewer-agent

> Strict independent PMS reviewer: Opus, runs in its own parallel session (not a sub-agent), narrow scope, 1 review + max 1 recheck per increment

The user asked (2026-11-08) for a strict, independent PMS domain reviewer for every output. On 2026-11-10 they changed how it runs, to save usage limit:
- Model stays **Opus** ("tui không tin sonnet").
- Run it as a **separate parallel session** (start_session), never as a sub-agent inside the working session, so its reading does not inflate the main context. It writes its report to `docs/reviews/` in the prototype folder; the main session reads only the findings table.
- Scope: module brief of the increment + the relevant spec YAML + the diff (`tools/snapdiff.py`). Do not re-read the whole docx / xlsx (check_drift already guarantees spec = source), except when the docx / xlsx itself changed.
- **Every new review starts a fresh reviewer session** (start_session, context fresh); never reuse an earlier reviewer session for a new review (user, 23/11/2026: "reviewer ở 1 fresh nested session chứ ko reuse existing nested session"). Only the recheck of that same review goes back to its session.
- One review after code per increment, at most one recheck limited to Blocker / Major. The recheck goes to the **same nested reviewer session** (SendMessage to its local_ id), never done in the working session; always list "review" and "recheck in the nested reviewer session" as steps of the task list (user reminded 2026-11-18 when the recheck step was missing from the plan). Pre-code test oracle only for INC-7 and INC-8 (scoring, normalization). No background reviews after every 3-5 tasks.
- Priority: (a) scoring / normalization vs Sample_Calculation, (b) status transitions, locks, dates, (c) permissions and data scope, (d) every BR has a test, (e) UI follows allowed_actions, (f) wording last.
- No screenshots (use page text); report max about one page.

**Why:** measured on 2026-11-10: reviewers were about 35% of usage (Opus, 300-500k context each, 3 rounds per gate); the main session context reaching 964k was about 65%.
**How to apply:** definition file in the prototype folder (`reviewer/pms-reviewer.md`). Also start a new working session per increment. Its words are not user approval. Related: [project-final-assignment](../PROGRESS.md), [feedback-prototype-code-rules](feedback-prototype-code-rules.md).

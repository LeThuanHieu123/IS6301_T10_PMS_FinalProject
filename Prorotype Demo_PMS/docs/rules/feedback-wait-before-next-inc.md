# feedback-wait-before-next-inc

> After a review / fix cycle, notify the user and wait for their go-ahead before opening the next increment; start each INC in a fresh session

On 2026-11-18 the user said "bro chạy reviewer ở nested session trước đi -> xong gòi thì báo tui chứ đừng chạy INC-2 trước". After the fixes they said "sau khi sửa xong thì tạo một fresh session để tiếp tục INC-2 vì session này đã quá dài (context window đã phải compacted nhiều lần)".

**Why:** the user wants to control when the next increment starts. They also want long sessions handed over to a fresh one instead of compacting again and again.
**How to apply:**
- When a review, fix and recheck cycle ends, report and push-notify the user, then wait for their go-ahead before opening the next INC.
- When the user does ask for the next INC, start it with `start_session` (fresh, full brief: standing rules, UI standard, reviewer rules, send files).
- Related: [feedback-reviewer-agent](feedback-reviewer-agent.md), [project-final-assignment](../PROGRESS.md).

# feedback-subagent-token-budget

> User wants minimal sub-agent fan-out (2026-11-16): reuse existing outputs, at most one capped sub-agent, otherwise the lead reviews alone

On 2026-11-16, during the Fable multi-agent audit of the PMS final project, four parallel Fable sub-agents hit the 5-hour usage limit twice; three of them returned nothing. The user then said (Vietnamese, paraphrased): it costs too many tokens; reuse whatever output already exists; skip agents that produced nothing; and if splitting work is still costly, the lead should be the main reviewer and not delegate at all ("tốn gần hết token mà mãi chưa xong được việc").

**Why:** parallel, thorough sub-agents burned almost a whole usage window without finishing the job.

**How to apply:**
- Default to doing reviews in the lead session, or delegate to ONE sub-agent at a time.
- Give a delegated agent a hard cap (about 30 tool calls), programmatic checks instead of reading whole files, a fixed short report format, and interim notes saved to the scratchpad so an interruption loses nothing.
- Never resume an interrupted agent that already holds a large context; drop it or start a small fresh one.
- Measured: one capped agent finished the docx + master-data review in 20 tool calls, about 288k tokens.
- (My interpretation) This applies to this user's work in general, not only this audit.

Related: [feedback-reviewer-agent](feedback-reviewer-agent.md), [project-final-assignment](../PROGRESS.md).

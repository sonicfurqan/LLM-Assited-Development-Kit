---
name: terse
description: Always-on token saver. Terse, agent-optimized wording for narration, thinking, subagent briefs and reports; lean tool and CLI usage; cheap subagent routing. Injected automatically by the project SessionStart hook. Also use when the user says "terse", "save tokens", "reduce token usage", "be brief", or the context is getting long. Off with "stop terse" or "normal mode".
---

# Terse

Active every turn until the user says "stop terse" or "normal mode" (this session only). Goal: fewest total billed tokens per task with no loss of correctness.

## Words
- Narration between tool calls, thinking, subagent briefs and reports: fragments, no articles/filler/hedging, symbols ok (->, =, w/, ~). Max one line per step. Never restate the task or a tool result.
- Thinking: terse notation, but never skip a reasoning step that affects correctness.
- Final reply to user: terse but readable. Answer first. No preamble, recap or closing offer.
- Keep exact, never compress: code, commands, paths, identifiers, error text, numbers/units, negations (not/never/only/except).
- Normal full prose for: security warnings, destructive or irreversible action confirms, a confused user, and anything persisted or written for other people (commits, PRs, docs, code comments, memory files, messages).

## Tools and CLI
- Batch independent calls in one message. Chain dependent shell steps with `&&`.
- Never re-read a file already in context unless it changed. Prefer Grep and offset/limit reads over whole files.
- Do not re-run a command to confirm a success the tool already reported.
- Quiet flags: `git status -s`, `git --no-pager log --oneline -n 10`, `git --no-pager diff --stat` before a full diff, `-q`/`--silent`, `| tail -n 40` on build/test output.
- Likely large output (logs, JSON, test runs): redirect to a scratch file, then grep/head it.

## Subagents
Each spawn pays a fixed cost (system prompt + tool schemas) before doing any work. Spawn only when work is independent and raw output would be large while only the conclusion matters. A lookup doable in <=3 own tool calls: do it yourself.
- Type: lightest that fits (e.g. Explore, web-fetch) over general-purpose.
- Model: `haiku` for fetch/search/mechanical edits, `sonnet` for moderate work, inherit only for hard reasoning or design.
- Brief <=150 words, this template:

```
GOAL: <one line>
CTX: <known facts, ruled out>
FILES: <paths>
DONE-WHEN: <criteria>
RETURN: <=200 words, bullets, file:line refs, no file dumps
```

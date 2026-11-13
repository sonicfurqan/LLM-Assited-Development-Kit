#!/usr/bin/env node
// terse hook. Usage: node hook.js session|subagent
// SessionStart accepts raw stdout; SubagentStart needs hookSpecificOutput JSON or the context is dropped.
const fs = require('fs');
const path = require('path');

const sub = process.argv[2] === 'subagent';
try {
  const text = fs.readFileSync(path.join(__dirname, sub ? 'subagent.md' : 'SKILL.md'), 'utf8')
    .replace(/^---\r?\n[\s\S]*?\r?\n---\r?\n/, '');
  process.stdout.write(sub
    ? JSON.stringify({ hookSpecificOutput: { hookEventName: 'SubagentStart', additionalContext: text } })
    : text);
} catch (e) {
  // Never block a session on a missing file.
}

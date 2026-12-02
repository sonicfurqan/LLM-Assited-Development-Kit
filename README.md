
# Development Template

This template lists two bundled skills and several optional extensions. Each entry explains what it does, when it is useful, and how to add or invoke it. Optional external projects are not installed automatically.

## Skills

### Token Savers



#### terse

- **What it does:** Cuts token usage: terse narration, thinking, subagent briefs and reports; lean tool and CLI usage; cheap subagent routing. Code, commands, paths, errors, and anything written for people (commits, PRs, docs, comments) stay exact and in normal prose.
- **Use it when:** You want lower token cost per task, or the context is getting long.
- **Setup:** The skill is already in `.claude/skills/terse/`. To make it always on, add the hooks below to `.claude/settings.json`. `hook.js` injects `SKILL.md` at session start and `subagent.md` into every subagent. Requires Node.js.

	```json
	{
	  "hooks": {
	    "SessionStart": [
	      { "hooks": [{ "type": "command", "command": "node \"$CLAUDE_PROJECT_DIR/.claude/skills/terse/hook.js\" session" }] }
	    ],
	    "SubagentStart": [
	      { "hooks": [{ "type": "command", "command": "node \"$CLAUDE_PROJECT_DIR/.claude/skills/terse/hook.js\" subagent" }] }
	    ]
	  }
	}
	```

- **Use it:** Without the hooks, invoke `/terse` or say "save tokens" / "be brief". Turn it off for the session with "stop terse" or "normal mode".
- **Source:** [`SKILL.md`](.claude/skills/terse/SKILL.md), [`subagent.md`](.claude/skills/terse/subagent.md), [`hook.js`](.claude/skills/terse/hook.js)


#### Caveman 

- **What it does:** Provides a concise-response skill. The full Caveman install offers additional agent integrations; the command below installs only the skill.
- **Use it when:** You prefer shorter conversational responses while keeping code, commands, paths, and errors exact.
- **Setup:** Run this in a terminal with Node.js available:

	```sh
	npx skills add JuliusBrussee/caveman -g
	```

- **Use it:** Invoke `/caveman` in Claude Code. See the [installation guide](https://github.com/JuliusBrussee/caveman/blob/main/INSTALL.md) for the full installer and other clients.
- **Source:** [Caveman repository](https://github.com/juliusbrussee/caveman)

### Code Helpers

### generate-code-comments  

- **What it does:** Adds or refreshes documentation comments in Salesforce Apex and Lightning Web Components, following this repository's conventions.
- **Use it when:** You want Apex classes, triggers, or LWC JavaScript/HTML documented. It does not create test classes or external documentation pages.
- **Setup and use:** The skill is already in `.claude/skills/generate-code-comments/`. With this repository open in Claude Code, invoke `/generate-code-comments` or ask for documentation comments. To use it in another project, copy the skill folder into that project's `.claude/skills/` directory.
- **Source:** [`SKILL.md`](.claude/skills/generate-code-comments/SKILL.md)

### Ponytail 

- **What it does:** Applies a minimal implementation approach and includes review and audit commands.
- **Use it when:** You want to avoid unnecessary code or ask for a focused review for defects, risks, and simplification.
- **Setup:** In Claude Code, add the marketplace and install the plugin:

	```text
	/plugin marketplace add DietrichGebert/ponytail
	/plugin install ponytail@ponytail
	```

- **Use it:** Start a task with `/ponytail`; use `/ponytail-review` or `/ponytail-audit` for reviews.
- **Source:** [Ponytail repository](https://github.com/dietrichgebert/ponytail)

### Salesforce Skills 

- **What it does:** Provides a collection of skills for Salesforce development, including Apex, Lightning, Flow, and related workflows.
- **Use it when:** You need Salesforce-specific development guidance beyond the bundled comment-writing skill.
- **Setup:** From the target project, run this in a terminal with Node.js available:

	```sh
	npx skills add forcedotcom/sf-skills
	```

	Follow the installer to choose the skills and installation scope. For the Salesforce Development plugin and its additional tools, use the [plugin setup guide](https://github.com/forcedotcom/sf-skills/tree/main/plugins/builder/salesforce-development).
- **Use it:** Invoke the installed skill by its name in the Claude Code skill menu, or describe a matching Salesforce task.
- **Source:** [Salesforce Skills repository](https://github.com/forcedotcom/sf-skills)

### Utilitys

### Prompt Master 

- **What it does:** Creates or improves prompts for a specified AI tool.
- **Use it when:** Writing or adapting a prompt is the task. For ordinary implementation work, use your coding agent directly.
- **Setup:** In PowerShell, install it as a personal Claude Code skill:

	```powershell
	New-Item -ItemType Directory -Force "$HOME/.claude/skills" | Out-Null
	git clone https://github.com/nidhinjs/prompt-master.git "$HOME/.claude/skills/prompt-master"
	```

- **Use it:** Invoke `/prompt-master`, then describe the target AI tool and the prompt you need.
- **Source:** [Prompt Master repository](https://github.com/nidhinjs/prompt-master)

## Plugins

### sf-org-guard

- **What it does:** Checks every `sf`/`sfdx` write command (deploy, delete, data load, anonymous Apex, package install) against your own org tier map before it runs. `free` orgs run, `confirm` orgs ask first, `blocked` orgs are refused, and any org not in the map is refused as if it were production. Reads such as `sf org list`, `sf project retrieve` and `sf data query` are not gated. Covers both the Bash and PowerShell tools.
- **Use it when:** Claude Code works in a Salesforce project with client sandboxes or production authenticated on the same machine.
- **Setup:** Needs `python3` on PATH (on Windows, the python.org installer gives `python` and `py` but not `python3`; see the plugin README). In Claude Code, with this repository cloned:

	```text
	/plugin marketplace add /path/to/this-repo/plugins/sf-org-guard
	/plugin install sf-org-guard@sf-org-guard
	```

	Then run `/sf-org-guard:init` to build `~/.claude/sf-org-tiers.json`. Until that file exists, every `sf` write is refused.
- **Use it:** Runs automatically on every shell command. To check it, run `python3 plugins/sf-org-guard/hooks/sf-org-guard.py --selftest`, then follow the canary step in the plugin README.
- **Author:** Ram Prasad Bommaganty
- **Source:** [`plugins/sf-org-guard`](plugins/sf-org-guard/README.md)

## MCP Server

### Codebase Memory 

- **What it does:** Adds local codebase search and graph tools for finding symbols, tracing calls and dependencies, and checking index coverage.
- **Use it when:** You need structural codebase discovery or impact analysis across files, beyond text search.
- **Setup:** Install the server as a Claude Code plugin from a terminal:

	```sh
	claude plugin marketplace add DeusData/codebase-memory-mcp
	claude plugin install codebase-memory@codebase-memory
	```

	Restart the Claude Code session, then check `/mcp` for the server. Ask Claude to index the current project to begin using it. This plugin adds the MCP server only; see the [project installation guide](https://github.com/DeusData/codebase-memory-mcp#quick-start) for the full installer, which can also add skills and other agent integrations.
- **Source:** [Codebase Memory MCP repository](https://github.com/DeusData/codebase-memory-mcp)
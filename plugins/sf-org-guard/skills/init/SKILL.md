---
description: Set up or extend your sf-org-guard tier map (~/.claude/sf-org-tiers.json) from your authenticated Salesforce orgs.
disable-model-invocation: true
---

# sf-org-guard: set up the org tier map

Walk the user through creating `~/.claude/sf-org-tiers.json`. Work through these steps in
order and do not skip step 1 or step 5.

## 1. Verify the guard can actually run

Run `python3 --version`.

If it fails, **stop here** and tell the user plainly: the guard is a Python script, so
without `python3` on PATH the hook cannot start — and a hook that cannot start does **not**
block anything. Their deploys are currently unguarded. Fixes:

- macOS: `xcode-select --install`
- Windows: install Python from the Microsoft Store (it provides a `python3` command), or
  from python.org with "Add python.exe to PATH" ticked. Note that the python.org installer
  gives you `python` and `py` but **not** `python3`, which is the name the hook calls.

Then run `python3 "${CLAUDE_PLUGIN_ROOT}/hooks/sf-org-guard.py" --selftest`. It must print
`all passed`.

## 2. Read the current state

Run `sf org list --json` to get every authenticated org (alias + username).

Check whether `~/.claude/sf-org-tiers.json` already exists.

- **If it does not exist**: you are creating it fresh (step 3).
- **If it exists**: you are only *appending orgs that are missing from it*. Never rewrite,
  reorder, or re-tier an entry the user already classified. Show them what you added.

## 3. Write the map, everything blocked

Create `~/.claude/sf-org-tiers.json` with every org placed under `blocked`, keyed by **both
its alias and its username** — the guard indexes on both, and an org listed under only one
key is unguarded when a command addresses it by the other.

Shape (see `${CLAUDE_PLUGIN_ROOT}/sf-org-tiers.example.json`):

```json
{
  "free":    { "<alias>": "<note>", "<username>": "<alias>" },
  "confirm": { },
  "blocked": { }
}
```

Starting everything in `blocked` is deliberate, not laziness: the user opens access
deliberately, one org at a time, instead of discovering production was reachable. Say this
out loud so it does not look like a bug.

## 4. Help them sort the orgs

Show the org list and the tier meanings, then ask which orgs move where. Guidance to give:

| Tier | What belongs here | Effect |
|---|---|---|
| `free` | Orgs **they** own with no client data: personal Dev Editions, Trailhead playgrounds, scratch orgs | Writes run without asking |
| `confirm` | Client sandboxes with real data they *are* allowed to deploy to: dev, QA, staging, partial/full copies | Asks first, every time, including `--dry-run` |
| `blocked` | Anything **production**; orgs where policy routes deploys through a release process instead; orgs for projects they are off | Refused, no bypass |

Rules to apply while editing:

- **When they are unsure, leave it in `blocked`.** A wrong `blocked` costs one manual
  command; a wrong `free` costs a client incident.
- Any org with `prod` in the alias stays `blocked` unless the user explicitly overrides.
- If they mention a stale or typo'd alias spelling for a production org, add that spelling to
  `blocked` too, so a mistyped command hits a refusal instead of falling through as unknown.
- Keep the `_doc` key if present; the loader ignores keys starting with `_`.

## 5. Prove it works

This is the step that distinguishes "installed" from "protecting me". Run:

```
sf project deploy start -o not-a-real-org-xyz
```

The guard must **refuse** it as unclassified. If that command instead runs, or only prompts
for normal permission, the hook is not firing — send the user back to step 1 and have them
check `/plugin` for load errors.

Then confirm one of their `confirm` orgs prompts before running. Use `--dry-run` for that
check so an approval cannot ship metadata by accident.

Finish by showing the final tier counts (how many free / confirm / blocked).

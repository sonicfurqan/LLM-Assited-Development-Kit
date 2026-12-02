# sf-org-guard

Stops Claude Code from deploying to the wrong Salesforce org.

Every `sf`/`sfdx` **write** command is checked against your own list of orgs before it runs:

| Tier | Effect |
|---|---|
| `free` | Runs without asking |
| `confirm` | Asks you first, every time — including `--dry-run` |
| `blocked` | Refused. No bypass flag |
| *not listed* | **Refused** — anything unclassified is treated as production |

That last row is the point. A newly authenticated client org is safe on day one, before
you have thought about it. Reads (`sf org list`, `sf project retrieve`, `sf data query`)
are never gated — only writes.

## Prerequisites

- **python3 on PATH** — the guard is a Python script (stdlib only, no pip installs)
- **Salesforce CLI (`sf`)**
- **Claude Code**

You do **not** need any other plugin for this to work.

---

## Setup

### Step 0 — check python3

```
python3 --version
```

If that errors, fix it before going further. **Nothing below protects you until this works**,
because a hook whose interpreter is missing does not block anything — it just doesn't run.

- **macOS**: `xcode-select --install`
- **Windows**: install Python from the Microsoft Store (gives you a `python3` command), or
  from python.org with **"Add python.exe to PATH"** ticked. Careful: the python.org installer
  provides `python` and `py` but *not* `python3`, which is the name the hook calls.

### Step 1 — install

In Claude Code:

```
/plugin marketplace add /path/to/sf-org-guard
/plugin install sf-org-guard@sf-org-guard
```

If the install summary says `Run /reload-plugins to activate`, run it.

### Step 2 — build your org map

```
/sf-org-guard:init
```

This lists your authenticated orgs and writes `~/.claude/sf-org-tiers.json` with **every org
in `blocked`**. That is intentional — you open things up deliberately, one org at a time,
rather than finding out later that production was reachable.

Until you do this, every `sf` write is refused with "cannot read tier map". That is expected
on a fresh install, not a broken one.

### Step 3 — sort your orgs into buckets

Work down the list and move each org to the tier that fits:

| Tier | What goes here |
|---|---|
| `free` | Orgs **you** own with no client data: personal Dev Editions, Trailhead playgrounds, scratch orgs |
| `confirm` | Client sandboxes with real data you *are* allowed to deploy to: dev, QA, staging, partial/full copies |
| `blocked` | Anything **production**; orgs where policy routes deploys through a release process instead; orgs for projects you are off |

**When in doubt, leave it in `blocked`.** A wrong `blocked` costs you one manual command. A
wrong `free` costs a client incident.

Two rules that matter when you edit the file by hand:

- **Key every org by BOTH alias and username.** The guard indexes on both, and `sf` may
  resolve either depending on how the command is written. An org listed under only one key is
  unguarded when addressed by the other.
- **Keep stale alias spellings in `blocked`.** If you once had a typo'd or renamed alias for a
  production org, leave that spelling in `blocked` too, so a mistyped command hits a refusal
  instead of falling through as "unknown".

See `sf-org-tiers.example.json` for the file shape.

### Step 4 — prove it works

Ask Claude to run:

```
sf project deploy start -o not-a-real-org-xyz
```

It must **refuse**. If it runs, or only asks for normal permission, the guard is not active —
go back to Step 0 and check `/plugin` for load errors.

Then ask it to deploy to one of your `confirm` orgs and check that it asks first. Use
`--dry-run` for that test, so saying yes cannot ship metadata by accident.

---

## Day-to-day

**You authenticate a new org.** It is refused automatically — anything unlisted is treated as
production. Add it to the right bucket (by alias *and* username). Re-running
`/sf-org-guard:init` appends newly authed orgs without touching your existing classifications.

**The guard blocks something you genuinely need.** There is deliberately no override flag.
Run it yourself in your terminal with `!<command>`.

**Checking it's still alive.** This matters more than it sounds. A hook whose interpreter has
gone missing does not block anything — it just doesn't run, and *nothing announces that*. A
guard that never ran looks exactly like a guard that approved.

There is a self-test wired to session start, but do not rely on it alone: its failure notice
is an interactive-session signal and is not guaranteed to surface. **The Step 4 canary is the
authoritative check.** Re-run it:

- after any change to your Python install or PATH
- after an OS upgrade
- any time you are about to do something you would hate to get wrong

```
sf project deploy start -o not-a-real-org-xyz     # must be REFUSED
```

Re-running `/sf-org-guard:init` also re-verifies the whole setup, and is safe — it only
appends orgs missing from your map and never re-tiers what you already classified.

## Updating

```
/plugin marketplace update
/plugin update sf-org-guard@sf-org-guard
```

Your `~/.claude/sf-org-tiers.json` lives outside the plugin folder, so updates never touch
your org classifications.

## What it covers

Gated write verbs: `project deploy`, `project delete`, `org delete/create/assign/refresh`,
`data create/update/delete/import/upsert/resume`, `apex run`, `package install/create/version`,
and the `sfdx force:*` equivalents. Chained commands (`a && b`) are inspected per segment. A
deploy with no `-o` flag and no configured default org is refused rather than being allowed to
hit whatever the default happens to be.

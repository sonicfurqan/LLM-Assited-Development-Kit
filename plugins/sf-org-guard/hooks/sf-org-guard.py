#!/usr/bin/env python3
"""PreToolUse(Bash) guard: gate sf/sfdx *write* commands by org blast radius.

free    -> allow          (own Dev Edition / playground orgs)
confirm -> ask            (client sandboxes with real data)
blocked -> deny           (client production)
unknown -> deny           (fail closed: a newly authed client org is safe on day one)

Reads ~/.claude/sf-org-tiers.json. No bypass flag by design -- when this denies
something you legitimately need, run it yourself with `!<command>`.

Self-check: python3 sf-org-guard.py --selftest
            python3 sf-org-guard.py --health     (same checks, silent when they pass)

--health is what the SessionStart hook runs: same checks, silent when they pass.

Caveat, measured not assumed: a hook whose interpreter is missing cannot run, and a
hook that cannot run does NOT block the tool call. Its failure notice was observed to
be absent in headless (-p) sessions, so treat the SessionStart check as a hint, never
as proof. The authoritative check is the canary in the README: attempt a write to an
unclassified org and confirm it is refused. A guard that never ran is indistinguishable
from a guard that approved.
"""
import json
import os
import re
import sys
from pathlib import Path

TIERS_FILE = Path.home() / ".claude" / "sf-org-tiers.json"

# ponytail: regex over shell text, not a real parser. Segment-splitting below
# handles &&/||/;/| chains. The fail-closed org lookup covers what it misses --
# an unparsed target resolves to None, which denies. Upgrade to bashlex only if
# a real command ever slips through.
WRITE_VERBS = re.compile(
    r"""\b(?:
        project\s+deploy | project\s+delete
      | org\s+delete | org\s+create | org\s+assign | org\s+refresh
      | data\s+(?:create|update|delete|import|upsert|resume)
      | apex\s+run
      | package\s+(?:install|create|version)
      | force:source:(?:deploy|delete|push)
      | force:mdapi:deploy
      | force:apex:execute
      | force:data:(?:bulk|record|tree)
    )\b""",
    re.X,
)

TARGET_FLAG = re.compile(
    r"(?:^|\s)(?:-o|-u|--target-org|--targetusername|--target-dev-hub|-v)(?:[=\s]+)"
    r"(?P<org>[^\s'\"]+)"
)

SEGMENT_SPLIT = re.compile(r"&&|\|\||;|\||\n")

SETUP_HINT = "Run /sf-org-guard:init to set up your org map."


def load_tiers():
    data = json.loads(TIERS_FILE.read_text())
    return {
        name: tier
        for tier in ("free", "confirm", "blocked")
        for name in data.get(tier, {})
        if not name.startswith("_")
    }


def default_org(cwd):
    """Resolve the effective default target org: local config, then env, then global."""
    for base in (Path(cwd), Path.home()):
        for rel, key in ((".sf/config.json", "target-org"),
                         (".sfdx/sfdx-config.json", "defaultusername")):
            try:
                val = json.loads((base / rel).read_text()).get(key)
            except (OSError, ValueError):
                continue
            if val:
                return val
        # env sits between local and global precedence, matching sf's own order
        if base == Path(cwd):
            for var in ("SF_TARGET_ORG", "SFDX_DEFAULTUSERNAME"):
                if os.environ.get(var):
                    return os.environ[var]
    return None


def assess(command, cwd, tiers):
    """-> (decision, reason) where decision is allow | ask | deny."""
    for seg in SEGMENT_SPLIT.split(command):
        if not re.search(r"\b(?:sf|sfdx)\b", seg) or not WRITE_VERBS.search(seg):
            continue
        m = TARGET_FLAG.search(seg)
        org = m.group("org") if m else default_org(cwd)
        verb = WRITE_VERBS.search(seg).group(0).strip()

        if org is None:
            return "deny", (
                f"Blocked: `{verb}` writes to an org, but no target org is set and "
                f"no -o/--target-org was given. It would hit whatever the default org "
                f"happens to be. Re-run with an explicit -o <alias>."
            )
        tier = tiers.get(org)
        if tier == "free":
            continue
        if tier == "confirm":
            return "ask", (
                f"`{verb}` targets **{org}** -- a client sandbox with real data. "
                f"Confirm before this runs."
            )
        if tier == "blocked":
            return "deny", (
                f"Blocked: **{org}** is client PRODUCTION. There is no bypass. "
                f"If this is genuinely intended, run it yourself: !<command>"
            )
        return "deny", (
            f"Blocked: org **{org}** is not classified in ~/.claude/sf-org-tiers.json, "
            f"so it is treated as production. Add it there under free/confirm/blocked "
            f"-- by alias AND username -- to proceed. {SETUP_HINT}"
        )
    return "allow", ""


def main():
    payload = json.load(sys.stdin)
    command = payload.get("tool_input", {}).get("command", "")
    cwd = payload.get("cwd") or os.getcwd()

    try:
        tiers = load_tiers()
    except (OSError, ValueError) as e:
        decision, reason = "deny", (
            f"sf-org-guard: cannot read tier map ({e}). Failing closed. "
            f"If you just installed this plugin the file does not exist yet, which is "
            f"expected. {SETUP_HINT}"
        )
    else:
        decision, reason = assess(command, cwd, tiers)

    if decision == "allow":
        sys.exit(0)

    print(json.dumps({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": decision,
            "permissionDecisionReason": reason,
        }
    }))


def selftest(quiet=False):
    tiers = {"my-dev-ed": "free", "acme-dev": "confirm", "acme-prod": "blocked"}
    cwd = "/nonexistent"  # no local config -> default_org falls through to None

    def d(cmd):
        return assess(cmd, cwd, tiers)[0]

    # reads are never gated
    assert d("sf project retrieve start -o acme-prod") == "allow"
    assert d("sf org list") == "allow"
    assert d("sf data query -q 'SELECT Id FROM Account' -o acme-prod") == "allow"
    # tiers
    assert d("sf project deploy start -o my-dev-ed") == "allow"
    assert d("sf project deploy start -o acme-dev") == "ask"
    assert d("sf project deploy start -o acme-prod") == "deny"
    assert d("sf project deploy start -o some-new-client") == "deny", "unknown must fail closed"
    # a validate-only run still authenticates to the org, so it is gated like any write
    assert d("sf project deploy start --dry-run -o acme-dev") == "ask"
    assert d("sf project deploy start --dry-run -o acme-prod") == "deny"
    # the case string-matching deny rules miss: no alias in the command at all
    assert d("sf project deploy start") == "deny"
    # anonymous apex is arbitrary DML
    assert d("sf apex run -f evil.apex -o acme-prod") == "deny"
    # chained commands are inspected per segment
    assert d("cd proj && sf project deploy start -o acme-prod") == "deny"
    assert d("sf org list && sf project deploy start -o acme-dev") == "ask"
    # flag spellings
    assert d("sf project deploy start --target-org=acme-prod") == "deny"
    assert d("sfdx force:source:deploy -u acme-prod -p force-app") == "deny"
    # a benign command that merely mentions a blocked org name
    assert d("echo acme-prod") == "allow"
    if not quiet:
        print("sf-org-guard selftest: all passed")


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        selftest()
    elif "--health" in sys.argv:
        selftest(quiet=True)
    else:
        main()

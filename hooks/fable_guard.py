#!/usr/bin/env python3
"""Fabliser PreToolUse guard (matcher: Bash).

Fable checks that the evidence supports a destructive action before taking it.
This hook enforces that reflex on Opus: irreversible shell commands get routed
to an explicit confirmation ("ask") instead of sailing through auto-approve.

Contract: stdin = hook JSON with tool_input.command; stdout JSON with
permissionDecision "ask" flags the command; exit 0 with no output = no opinion.
"""

import json
import re
import sys

# (pattern, why it needs a second look). Deliberately conservative: broad,
# hard-to-undo operations only — a guard that fires on routine commands gets
# disabled, and then guards nothing.
RULES = [
    (r"\brm\s+(-[a-zA-Z]*[rf][a-zA-Z]*\s+)+(\S+\s+)*(/\*?|~/?\*?|\$HOME/?\*?|\*|\.\.?/?)\s*(;|&|\||$)",
     "recursive/forced delete aimed at a broad target (/, ~, *, or the current tree)"),
    (r"\bgit\s+reset\s+--hard",
     "discards uncommitted work with no undo"),
    (r"\bgit\s+clean\s+-[a-zA-Z]*f",
     "permanently deletes untracked files"),
    (r"\bgit\s+push\s+(.*\s)?(--force|-f)(\s|$)(?!.*--force-with-lease)",
     "force-push can destroy remote history others depend on"),
    (r"\bgit\s+(checkout|restore)\s+(--\s+)?\.(\s|$)",
     "throws away all uncommitted changes in the working tree"),
    (r"\bgit\s+branch\s+-D\b",
     "force-deletes a branch even if unmerged"),
    (r"\bchmod\s+-R\s+777\b",
     "world-writable recursive permissions are almost never the real fix"),
    (r"\bdd\s+.*\bof=/dev/",
     "writes raw data over a device"),
    (r"\bmkfs\b",
     "formats a filesystem"),
    (r"(\bDROP\s+(TABLE|DATABASE|SCHEMA)\b|\bTRUNCATE\s+TABLE\b)",
     "destructive SQL against live data"),
]


def main() -> None:
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    command = (payload.get("tool_input") or {}).get("command") or ""
    if not command:
        sys.exit(0)

    for pattern, why in RULES:
        if re.search(pattern, command, re.IGNORECASE):
            print(json.dumps({
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "ask",
                    "permissionDecisionReason": (
                        "Fable guard: this command is hard to reverse — "
                        f"{why}. Confirm the evidence supports this specific "
                        "action (not just a pattern-match to a known fix), "
                        "and look at the target before destroying it."
                    ),
                }
            }))
            sys.exit(0)

    sys.exit(0)


if __name__ == "__main__":
    main()

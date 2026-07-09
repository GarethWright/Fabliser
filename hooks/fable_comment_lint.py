#!/usr/bin/env python3
"""Fabliser PostToolUse comment lint (matcher: Edit|Write|MultiEdit).

Fable writes comments that state constraints, never comments that narrate the
change or address the reviewer ("fixed the bug", "updated to use X", "as
requested"). Those read as diligence but rot the moment the diff merges. This
hook scans text just written by an edit and, when it finds change-marker
comments, feeds a rewrite instruction back to the model.

Contract: stdin = hook JSON with tool_input; exit 2 sends stderr back to the
model as feedback (the edit itself has already been applied); exit 0 = clean.
"""

import json
import re
import sys

COMMENT_PREFIXES = ("//", "#", "*", "/*", "--", "<!--", ";", "'")

# Change-narration and reviewer-directed phrasings. Anchored to comment lines
# only, and kept unambiguous — a linter that flags real constraint comments
# would teach the model to ignore it.
NARRATION_RE = re.compile(
    r"(\bfix(ed|es)?\s+(the\s+)?(bug|issue|problem|error)\b|"
    r"\bbug\s*fix\b|"
    r"\b(updated?|changed?|modified)\s+(to|from|this)\b|"
    r"\bnow\s+(we|it|this)\s+\w+|"
    r"\bthis\s+(change|fix|update|edit)\s+(ensures|makes|fixes|adds|improves)|"
    r"\bas\s+(requested|per\s+the\s+request|discussed)\b|"
    r"\bper\s+(the\s+)?(user|reviewer|request|instructions)\b|"
    r"\bpreviously\s+(this|it|we)\b|"
    r"^\s*(NEW|CHANGED|UPDATED|ADDED|MODIFIED|FIX)\s*:)",
    re.IGNORECASE,
)

PROSE_SUFFIXES = (".md", ".markdown", ".txt", ".rst", ".adoc")


def added_text(tool_name, tool_input):
    if tool_name == "Write":
        return tool_input.get("content") or ""
    if tool_name == "Edit":
        return tool_input.get("new_string") or ""
    if tool_name == "MultiEdit":
        return "\n".join(
            (e or {}).get("new_string") or "" for e in tool_input.get("edits") or []
        )
    return ""


def comment_lines(text):
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith(COMMENT_PREFIXES):
            yield stripped
        else:
            # Trailing comments; the extra space requirement keeps URLs
            # (http://...) and shebangs out.
            match = re.search(r"\s(//|#)\s(.+)$", line)
            if match:
                yield match.group(1) + " " + match.group(2)


def main():
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    tool_name = payload.get("tool_name") or ""
    tool_input = payload.get("tool_input") or {}
    path = (tool_input.get("file_path") or "").lower()
    if path.endswith(PROSE_SUFFIXES):
        sys.exit(0)

    flagged = [
        line for line in comment_lines(added_text(tool_name, tool_input))
        if NARRATION_RE.search(line)
    ]
    if not flagged:
        sys.exit(0)

    sample = flagged[0][:120]
    sys.stderr.write(
        "Fable comment lint: the edit you just made contains a comment that "
        f"narrates the change instead of stating a constraint: \"{sample}\". "
        "Comments are for the next maintainer, not the reviewer — they should "
        "state invariants, units, or why the obvious approach fails. The edit "
        "was applied; remove or rewrite that comment now (and any similar "
        "ones), keeping the code change itself.\n"
    )
    sys.exit(2)


if __name__ == "__main__":
    main()

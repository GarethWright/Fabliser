#!/usr/bin/env python3
"""Fabliser Stop gate.

Fable never reports "done" without running something to prove it. This hook
enforces that on Opus: if the session edited code but no verification command
ran after the last edit, the first attempt to stop is blocked with an
instruction to verify (or to state explicitly that verification isn't
possible). It blocks at most once per stop (stop_hook_active) and stands down
when the assistant has already declared the work unverified.

Contract: stdin = hook JSON with transcript_path + stop_hook_active; emitting
{"decision": "block", "reason": ...} keeps the turn alive; exit 0 allows stop.
"""

import json
import re
import sys

EDIT_TOOLS = {"Edit", "Write", "MultiEdit", "NotebookEdit"}

# Files whose edits don't demand an executable check.
PROSE_SUFFIXES = (".md", ".markdown", ".txt", ".rst", ".adoc", ".csv", ".svg")

# Commands that count as verification. Broad on purpose: executing anything
# that exercises the change is better evidence than nothing.
VERIFY_RE = re.compile(
    r"(\b(pytest|jest|vitest|mocha|rspec|phpunit|tsc|eslint|ruff|mypy|flake8|"
    r"pylint|black\s+--check|gofmt|golangci-lint|shellcheck|luacheck|"
    r"cargo\s+(test|check|build|clippy|run)|go\s+(test|build|vet|run)|"
    r"npm\s+(test|run\s+\S+)|npx\s+\S+|yarn\s+(test|run\s+\S+)|pnpm\s+(test|run\s+\S+)|"
    r"bun\s+(test|run)|make\b|mvn\b|gradle\b|gradlew\b|dotnet\s+(test|build|run)|"
    r"python3?\s+(-m\s+\S+|\S+\.py)|node\s+\S+\.(js|mjs|cjs|ts)|ruby\s+\S+\.rb|"
    r"php\s+\S+\.php|swift\s+(test|build|run)|terraform\s+(plan|validate)|"
    r"docker\s+(build|compose)|curl\b|http\b|deno\s+(test|run|check))\b)",
    re.IGNORECASE,
)

# If the assistant already told the user the work is unverified, honesty has
# been preserved — don't nag.
ADMISSION_RE = re.compile(
    r"(not (yet )?(been )?verif|unverified|could(n't| not) (run|verify|test)|"
    r"have(n't| not) (run|tested|verified)|no way to (run|test|verify)|"
    r"unable to (run|test|verify)|without (running|verifying|testing))",
    re.IGNORECASE,
)


def is_code_edit(name, tool_input):
    if name not in EDIT_TOOLS:
        return False
    path = (tool_input or {}).get("file_path") or (tool_input or {}).get("notebook_path") or ""
    return not path.lower().endswith(PROSE_SUFFIXES)


def scan_transcript(path):
    """Return (last_code_edit_line, last_verify_line, last_assistant_text)."""
    last_edit = -1
    last_verify = -1
    last_text = ""
    try:
        with open(path, encoding="utf-8") as fh:
            for lineno, raw in enumerate(fh):
                try:
                    entry = json.loads(raw)
                except (json.JSONDecodeError, ValueError):
                    continue
                message = entry.get("message") or {}
                content = message.get("content")
                if not isinstance(content, list):
                    continue
                texts = []
                for block in content:
                    if not isinstance(block, dict):
                        continue
                    btype = block.get("type")
                    if btype == "tool_use":
                        name = block.get("name") or ""
                        tool_input = block.get("input") or {}
                        if is_code_edit(name, tool_input):
                            last_edit = lineno
                        elif name == "Bash" and VERIFY_RE.search(tool_input.get("command") or ""):
                            last_verify = lineno
                    elif btype == "text" and entry.get("type") == "assistant":
                        texts.append(block.get("text") or "")
                if texts:
                    last_text = "\n".join(texts)
    except OSError:
        pass
    return last_edit, last_verify, last_text


def main():
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        sys.exit(0)

    # Never loop: if we already blocked this stop once, let it through.
    if payload.get("stop_hook_active"):
        sys.exit(0)

    transcript = payload.get("transcript_path") or ""
    if not transcript:
        sys.exit(0)

    last_edit, last_verify, transcript_text = scan_transcript(transcript)

    if last_edit < 0 or last_verify > last_edit:
        sys.exit(0)

    last_message = payload.get("last_assistant_message") or transcript_text
    if ADMISSION_RE.search(last_message):
        sys.exit(0)

    reason = (
        "Fable verify gate: code files were edited this session, but no "
        "command was run afterward to check them. Before finishing, run the "
        "narrowest relevant check (the specific test file, a type-check, the "
        "build, or execute the changed script) and report its actual result. "
        "If verification is genuinely impossible here, finish by stating "
        "explicitly what remains unverified and why — never report unproven "
        "work as done."
    )
    print(json.dumps({
        "decision": "block",
        "reason": reason,
        "hookSpecificOutput": {
            "hookEventName": "Stop",
            "decision": "block",
            "additionalContext": reason,
        },
    }))
    sys.exit(0)


if __name__ == "__main__":
    main()

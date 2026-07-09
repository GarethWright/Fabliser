#!/usr/bin/env bash
# Fabliser uninstaller — removes everything install.sh added and nothing else.
set -euo pipefail

CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
FABLE_DIR="$CLAUDE_DIR/fable"
SETTINGS="$CLAUDE_DIR/settings.json"
CLAUDE_MD="$CLAUDE_DIR/CLAUDE.md"

echo "Removing Fabliser from $CLAUDE_DIR"

rm -rf "$FABLE_DIR"
for name in fable-think fable-code fable-debug fable-research fable-review fable-verify; do
  rm -rf "$CLAUDE_DIR/skills/$name"
done
rm -f "$CLAUDE_DIR/output-styles/fable.md"
echo "  removed instructions, hooks, skills, output style"

if [ -f "$CLAUDE_MD" ]; then
  python3 - "$CLAUDE_MD" <<'PY'
import re
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as fh:
    text = fh.read()
cleaned = re.sub(r"\n?<!-- fabliser:begin -->.*?<!-- fabliser:end -->\n?", "\n", text, flags=re.S)
cleaned = re.sub(r"^.*fable/FABLE\.md.*$", "", cleaned, flags=re.M)
if cleaned != text:
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(cleaned)
    print("  import line removed from CLAUDE.md")
PY
fi

if [ -f "$SETTINGS" ]; then
  python3 - "$SETTINGS" <<'PY'
import json
import sys

path = sys.argv[1]
with open(path, encoding="utf-8") as fh:
    settings = json.load(fh)

hooks = settings.get("hooks", {})
changed = False
for event in list(hooks):
    entries = []
    for entry in hooks[event]:
        kept = [h for h in entry.get("hooks", [])
                if "fable/hooks/" not in (h.get("command") or "")]
        if len(kept) != len(entry.get("hooks", [])):
            changed = True
        if kept:
            entry["hooks"] = kept
            entries.append(entry)
    if entries:
        hooks[event] = entries
    else:
        del hooks[event]
        changed = True
if not hooks and "hooks" in settings:
    del settings["hooks"]
if settings.get("outputStyle") == "Fable":
    del settings["outputStyle"]
    changed = True

if changed:
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(settings, fh, indent=2)
        fh.write("\n")
    print("  hook registrations removed from settings.json")
PY
fi

echo "Fabliser uninstalled. Restart any open Claude Code sessions."

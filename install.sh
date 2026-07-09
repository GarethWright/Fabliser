#!/usr/bin/env bash
# Fabliser installer — installs the Fable discipline suite into the user-level
# Claude configuration (~/.claude), which is shared by Claude Code CLI, the
# Claude Code desktop app, and IDE extensions. Safe to re-run: re-installing
# upgrades in place without duplicating anything.
set -euo pipefail

SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CLAUDE_DIR="${CLAUDE_CONFIG_DIR:-$HOME/.claude}"
FABLE_DIR="$CLAUDE_DIR/fable"
SETTINGS="$CLAUDE_DIR/settings.json"
CLAUDE_MD="$CLAUDE_DIR/CLAUDE.md"

if ! command -v python3 >/dev/null 2>&1; then
  echo "error: python3 is required (the Fabliser hooks are Python scripts)" >&2
  exit 1
fi

echo "Installing Fabliser into $CLAUDE_DIR"

# --- 1. Core instructions + hook scripts -----------------------------------
mkdir -p "$FABLE_DIR/hooks" "$CLAUDE_DIR/skills" "$CLAUDE_DIR/output-styles"
cp "$SRC/instructions/FABLE.md" "$FABLE_DIR/FABLE.md"
cp "$SRC"/hooks/*.py "$FABLE_DIR/hooks/"
chmod +x "$FABLE_DIR"/hooks/*.py
echo "  instructions + hooks -> $FABLE_DIR"

# --- 2. Skills ---------------------------------------------------------------
for skill_dir in "$SRC"/skills/*/; do
  name="$(basename "$skill_dir")"
  mkdir -p "$CLAUDE_DIR/skills/$name"
  cp "$skill_dir/SKILL.md" "$CLAUDE_DIR/skills/$name/SKILL.md"
done
echo "  skills -> $CLAUDE_DIR/skills/ ($(ls -d "$SRC"/skills/*/ | wc -l | tr -d ' ') installed)"

# --- 3. Output style ---------------------------------------------------------
cp "$SRC/output-styles/fable.md" "$CLAUDE_DIR/output-styles/fable.md"
echo "  output style -> $CLAUDE_DIR/output-styles/fable.md"

# --- 4. Global CLAUDE.md import ---------------------------------------------
# Prefer the tilde form so the line survives home-directory moves.
IMPORT_PATH="$FABLE_DIR/FABLE.md"
case "$FABLE_DIR" in
  "$HOME"/*) IMPORT_PATH="~${FABLE_DIR#"$HOME"}/FABLE.md" ;;
esac
touch "$CLAUDE_MD"
if grep -qF "fable/FABLE.md" "$CLAUDE_MD"; then
  echo "  CLAUDE.md import already present"
else
  printf '\n<!-- fabliser:begin -->\n@%s\n<!-- fabliser:end -->\n' "$IMPORT_PATH" >> "$CLAUDE_MD"
  echo "  import line added to $CLAUDE_MD"
fi

# --- 5. Hook registration in settings.json ----------------------------------
python3 - "$SETTINGS" "$FABLE_DIR" <<'PY'
import json
import os
import sys

settings_path, fable_dir = sys.argv[1], sys.argv[2]

settings = {}
if os.path.exists(settings_path):
    with open(settings_path, encoding="utf-8") as fh:
        raw = fh.read()
    if raw.strip():
        try:
            settings = json.loads(raw)
        except json.JSONDecodeError as exc:
            sys.exit(f"error: {settings_path} is not valid JSON ({exc}); fix it and re-run")
        with open(settings_path + ".fabliser-backup", "w", encoding="utf-8") as fh:
            fh.write(raw)

# Reference hooks via $HOME so the settings file stays portable across machines.
home = os.path.expanduser("~")
cmd_dir = fable_dir.replace(home, "$HOME", 1) if fable_dir.startswith(home) else fable_dir

DESIRED = [
    ("PreToolUse", "Bash", "fable_guard.py", 10),
    ("PostToolUse", "Edit|Write|MultiEdit", "fable_comment_lint.py", 10),
    ("Stop", None, "fable_verify_gate.py", 30),
]

hooks = settings.setdefault("hooks", {})
for event, matcher, script, timeout in DESIRED:
    entries = []
    for entry in hooks.get(event, []):
        kept = [h for h in entry.get("hooks", [])
                if "fable/hooks/" not in (h.get("command") or "")]
        if kept:
            entry["hooks"] = kept
            entries.append(entry)
    new_entry = {
        "hooks": [{
            "type": "command",
            "command": f'python3 "{cmd_dir}/hooks/{script}"',
            "timeout": timeout,
        }]
    }
    if matcher is not None:
        new_entry["matcher"] = matcher
    entries.append(new_entry)
    hooks[event] = entries

with open(settings_path, "w", encoding="utf-8") as fh:
    json.dump(settings, fh, indent=2)
    fh.write("\n")
print(f"  hooks registered in {settings_path} (backup: {settings_path}.fabliser-backup)")
PY

echo ""
echo "Fabliser installed. Start a new Claude Code session to pick it up."
echo "  - Fable principles load globally via $CLAUDE_MD"
echo "  - Skills: /fable-think /fable-code /fable-debug /fable-research /fable-review /fable-verify"
echo "  - Hooks: destructive-command guard, verify-before-stop gate, comment lint"
echo "  - Optional: set \"outputStyle\": \"Fable\" in settings.json (or via /config) for the communication style"

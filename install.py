#!/usr/bin/env python3
"""Fabliser installer — cross-platform engine, invoked by install.bat on Windows.

Behaves identically to install.sh: installs into the user-level Claude config
directory (shared by CLI, desktop app, and IDE extensions), safe to re-run.
On Windows the registered hook commands use the `py -3` launcher when
available (survives Python upgrades), else the running interpreter's path.
"""

import json
import os
import shutil
import sys
from pathlib import Path

SRC = Path(__file__).resolve().parent
CLAUDE_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))
FABLE_DIR = CLAUDE_DIR / "fable"
SETTINGS = CLAUDE_DIR / "settings.json"
CLAUDE_MD = CLAUDE_DIR / "CLAUDE.md"

HOOK_SPECS = [
    ("PreToolUse", "Bash", "fable_guard.py", 10),
    ("PostToolUse", "Edit|Write|MultiEdit", "fable_comment_lint.py", 10),
    ("Stop", None, "fable_verify_gate.py", 30),
]


def is_fable_hook(command):
    return "fable/hooks/" in (command or "").replace("\\", "/")


def hook_command(script):
    """Build the settings.json command string for one hook script."""
    if os.name == "nt":
        script_path = str(FABLE_DIR / "hooks" / script)
        if shutil.which("py"):
            return f'py -3 "{script_path}"'
        return f'"{sys.executable}" "{script_path}"'
    # POSIX: keep parity with install.sh — $HOME keeps the file portable.
    home = str(Path.home())
    cmd_dir = str(FABLE_DIR)
    if cmd_dir.startswith(home):
        cmd_dir = "$HOME" + cmd_dir[len(home):]
    return f'python3 "{cmd_dir}/hooks/{script}"'


def import_line():
    """The @import path for CLAUDE.md, tilde-form when under the home dir."""
    target = FABLE_DIR / "FABLE.md"
    try:
        return "@~/" + target.relative_to(Path.home()).as_posix()
    except ValueError:
        return "@" + target.as_posix()


def install_files():
    (FABLE_DIR / "hooks").mkdir(parents=True, exist_ok=True)
    (CLAUDE_DIR / "skills").mkdir(parents=True, exist_ok=True)
    (CLAUDE_DIR / "output-styles").mkdir(parents=True, exist_ok=True)

    shutil.copy(SRC / "instructions" / "FABLE.md", FABLE_DIR / "FABLE.md")
    for hook in (SRC / "hooks").glob("*.py"):
        dest = FABLE_DIR / "hooks" / hook.name
        shutil.copy(hook, dest)
        if os.name != "nt":
            dest.chmod(0o755)
    print(f"  instructions + hooks -> {FABLE_DIR}")

    count = 0
    for skill_dir in sorted((SRC / "skills").iterdir()):
        skill_md = skill_dir / "SKILL.md"
        if skill_md.is_file():
            dest = CLAUDE_DIR / "skills" / skill_dir.name
            dest.mkdir(parents=True, exist_ok=True)
            shutil.copy(skill_md, dest / "SKILL.md")
            count += 1
    print(f"  skills -> {CLAUDE_DIR / 'skills'} ({count} installed)")

    shutil.copy(SRC / "output-styles" / "fable.md",
                CLAUDE_DIR / "output-styles" / "fable.md")
    print(f"  output style -> {CLAUDE_DIR / 'output-styles' / 'fable.md'}")


def install_import():
    existing = CLAUDE_MD.read_text(encoding="utf-8") if CLAUDE_MD.exists() else ""
    if "fable/FABLE.md" in existing:
        print("  CLAUDE.md import already present")
        return
    block = f"\n<!-- fabliser:begin -->\n{import_line()}\n<!-- fabliser:end -->\n"
    CLAUDE_MD.write_text(existing + block, encoding="utf-8")
    print(f"  import line added to {CLAUDE_MD}")


def install_hooks():
    settings = {}
    if SETTINGS.exists():
        raw = SETTINGS.read_text(encoding="utf-8")
        if raw.strip():
            try:
                settings = json.loads(raw)
            except json.JSONDecodeError as exc:
                sys.exit(f"error: {SETTINGS} is not valid JSON ({exc}); fix it and re-run")
            SETTINGS.with_suffix(".json.fabliser-backup").write_text(raw, encoding="utf-8")

    hooks = settings.setdefault("hooks", {})
    for event, matcher, script, timeout in HOOK_SPECS:
        entries = []
        for entry in hooks.get(event, []):
            kept = [h for h in entry.get("hooks", []) if not is_fable_hook(h.get("command"))]
            if kept:
                entry["hooks"] = kept
                entries.append(entry)
        new_entry = {
            "hooks": [{
                "type": "command",
                "command": hook_command(script),
                "timeout": timeout,
            }]
        }
        if matcher is not None:
            new_entry["matcher"] = matcher
        entries.append(new_entry)
        hooks[event] = entries

    SETTINGS.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
    print(f"  hooks registered in {SETTINGS} (backup: {SETTINGS}.fabliser-backup)")


def main():
    if sys.version_info < (3, 7):
        sys.exit("error: Python 3.7+ is required")
    print(f"Installing Fabliser into {CLAUDE_DIR}")
    install_files()
    install_import()
    install_hooks()
    print()
    print("Fabliser installed. Start a new Claude Code session to pick it up.")
    print(f"  - Fable principles load globally via {CLAUDE_MD}")
    print("  - Skills: /fable-think /fable-code /fable-debug /fable-research /fable-review /fable-verify")
    print("  - Hooks: destructive-command guard, verify-before-stop gate, comment lint")
    print('  - Optional: set "outputStyle": "Fable" in settings.json (or via /config) for the communication style')


if __name__ == "__main__":
    main()

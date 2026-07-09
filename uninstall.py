#!/usr/bin/env python3
"""Fabliser uninstaller — cross-platform engine, invoked by uninstall.bat on
Windows. Removes exactly what install.py/install.sh added and nothing else."""

import json
import os
import re
import shutil
from pathlib import Path

CLAUDE_DIR = Path(os.environ.get("CLAUDE_CONFIG_DIR") or (Path.home() / ".claude"))
FABLE_DIR = CLAUDE_DIR / "fable"
SETTINGS = CLAUDE_DIR / "settings.json"
CLAUDE_MD = CLAUDE_DIR / "CLAUDE.md"

SKILLS = ["fable-think", "fable-code", "fable-debug",
          "fable-research", "fable-review", "fable-verify"]


def is_fable_hook(command):
    return "fable/hooks/" in (command or "").replace("\\", "/")


def remove_files():
    shutil.rmtree(FABLE_DIR, ignore_errors=True)
    for name in SKILLS:
        shutil.rmtree(CLAUDE_DIR / "skills" / name, ignore_errors=True)
    style = CLAUDE_DIR / "output-styles" / "fable.md"
    if style.exists():
        style.unlink()
    print("  removed instructions, hooks, skills, output style")


def remove_import():
    if not CLAUDE_MD.exists():
        return
    text = CLAUDE_MD.read_text(encoding="utf-8")
    cleaned = re.sub(r"\n?<!-- fabliser:begin -->.*?<!-- fabliser:end -->\n?",
                     "\n", text, flags=re.S)
    cleaned = re.sub(r"^.*fable/FABLE\.md.*$", "", cleaned, flags=re.M)
    if cleaned != text:
        CLAUDE_MD.write_text(cleaned, encoding="utf-8")
        print("  import line removed from CLAUDE.md")


def remove_hooks():
    if not SETTINGS.exists():
        return
    settings = json.loads(SETTINGS.read_text(encoding="utf-8"))
    hooks = settings.get("hooks", {})
    changed = False
    for event in list(hooks):
        entries = []
        for entry in hooks[event]:
            kept = [h for h in entry.get("hooks", []) if not is_fable_hook(h.get("command"))]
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
        SETTINGS.write_text(json.dumps(settings, indent=2) + "\n", encoding="utf-8")
        print("  hook registrations removed from settings.json")


def main():
    print(f"Removing Fabliser from {CLAUDE_DIR}")
    remove_files()
    remove_import()
    remove_hooks()
    print("Fabliser uninstalled. Restart any open Claude Code sessions.")


if __name__ == "__main__":
    main()

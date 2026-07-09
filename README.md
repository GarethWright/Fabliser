# Fabliser

A globally-installable suite of **skills, hooks, and instructions** that makes Claude Opus 4.8 think, code, debug, research, and operate with the discipline of Claude Fable 5.

Fable 5's edge over Opus is less about raw capability and more about operating discipline: it reads before concluding, fixes causes instead of symptoms, refuses to say "done" without evidence, writes diffs that look like the original author's, and reports outcomes faithfully — failures included. Fabliser encodes those behaviors in the three mechanisms Claude Code lets you install globally:

| Layer | Mechanism | What it does |
|---|---|---|
| Instructions | `~/.claude/fable/FABLE.md`, imported into the global `CLAUDE.md` | Always-on operating principles, loaded in every session in every project |
| Skills | `~/.claude/skills/fable-*` | Six disciplined procedures Claude auto-invokes (or you invoke with `/fable-…`) for the right kind of work |
| Hooks | Registered in `~/.claude/settings.json` | Hard enforcement the model can't forget: a stop gate, a destructive-command guard, a comment lint |

Everything lands in the user-level `~/.claude` directory, which is shared by the Claude Code CLI, the Claude Code desktop app, and the IDE extensions — install once, applies everywhere.

## Install

macOS / Linux:

```bash
./install.sh
```

Windows (native — or use WSL/Git Bash with the shell scripts above):

```bat
install.bat
```

Requirements: Python 3 (preinstalled on macOS and virtually all Linux; on Windows install it from [python.org](https://www.python.org/downloads/) or the Microsoft Store — `install.bat` finds it via the `py` launcher, `python`, or `python3` automatically). Both installers respect `$CLAUDE_CONFIG_DIR` if you've relocated your Claude config. Re-running upgrades in place; it never duplicates entries, and it backs up `settings.json` before touching it. On Windows the registered hook commands use absolute Windows paths and the `py -3` launcher, so they survive Python upgrades.

Then start a **new** Claude Code session. Optionally enable the communication style with `"outputStyle": "Fable"` in `~/.claude/settings.json` (or pick *Fable* via `/config`).

```bash
./uninstall.sh   # macOS/Linux — removes exactly what the installer added
uninstall.bat    # Windows
```

The installers are interchangeable: `uninstall.bat` cleanly removes an `install.sh` installation and vice versa.

## What's inside

### Instructions — [FABLE.md](instructions/FABLE.md)

Compact, always-loaded operating principles across five areas: think before acting (read before concluding, evidence over pattern-matching, root cause over symptom), communication (outcome first, readable over terse), code (minimal diffs, idiom matching, constraint-only comments), verification ("done" is an evidence statement), and autonomy/safety (proceed on reversible work, look before destroying, finish the turn). Kept short deliberately — long instruction files get skimmed by models just like by people.

### Skills — six disciplines

Each skill has a trigger-rich description so Opus invokes it on its own when the work matches, and each ends with reporting rules so the output lands in Fable style.

- **`/fable-think`** — before non-trivial work: restate the goal as an outcome, list and check assumptions, order the plan risk-first, converge on one recommendation.
- **`/fable-code`** — implementation: read the neighborhood first, find the existing helper before writing a new one, minimal diff, then run the narrowest relevant check before reporting.
- **`/fable-debug`** — reproduce first, rank hypotheses, isolate one variable at a time, state the causal chain before fixing, re-run the original repro, hunt for sibling defects.
- **`/fable-research`** — multi-angle sweeps, `file:line` citations, observed/inferred/assumed kept separate, absence established by named searches.
- **`/fable-review`** — dimension-by-dimension passes, then mandatory self-refutation of every finding; only confirmed issues get reported, worst first.
- **`/fable-verify`** — before any "done": enumerate every claim the report makes, attach an executable check to each, run them, and downgrade honestly whatever fails or can't run.

### Hooks — enforcement that survives forgetting

Instructions steer; hooks enforce. All three are dependency-free Python scripts in `~/.claude/fable/hooks/`.

- **Verify gate** (`Stop`) — if code files were edited but no test/build/type-check/execution ran afterward, the first attempt to end the turn is blocked with an instruction to verify or explicitly declare the work unverified. It fires at most once per stop (respects `stop_hook_active`) and stands down when the reply already admits "unverified".
- **Destructive-command guard** (`PreToolUse` on Bash) — `rm -rf` at broad targets, `git reset --hard`, force-pushes, `git clean -f`, `mkfs`, `DROP TABLE`, and similar get routed to an explicit confirmation prompt with a reminder to check that the evidence supports that *specific* action. It asks; it never silently denies.
- **Comment lint** (`PostToolUse` on Edit/Write) — comments that narrate the change ("fixed the bug", "updated to use X", "as requested") get flagged back to the model immediately with an instruction to rewrite them as constraint comments or delete them.

## Customizing

- Prune or sharpen principles in `~/.claude/fable/FABLE.md` — it's yours after install.
- Add guard patterns in `~/.claude/fable/hooks/fable_guard.py` (`RULES` list) or verification commands in `fable_verify_gate.py` (`VERIFY_RE`).
- Skill bodies live in `~/.claude/skills/fable-*/SKILL.md`; edits take effect next session.
- To disable one hook, remove its entry from `"hooks"` in `~/.claude/settings.json`; to disable them all temporarily, set `"disableAllHooks": true`.

## Layout

```
instructions/FABLE.md          Core operating principles (imported into ~/.claude/CLAUDE.md)
skills/fable-*/SKILL.md        The six discipline skills
hooks/fable_guard.py           PreToolUse guard for destructive commands
hooks/fable_verify_gate.py     Stop gate: no "done" without a verification run
hooks/fable_comment_lint.py    PostToolUse lint for change-narration comments
output-styles/fable.md         Optional communication style (keep-coding-instructions: true)
install.sh / uninstall.sh      Idempotent installer / clean remover (macOS, Linux, WSL, Git Bash)
install.bat / uninstall.bat    Windows wrappers — locate Python 3, then run the .py engine
install.py / uninstall.py      Cross-platform installer engine (what the .bat files call)
```

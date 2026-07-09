---
name: fable-verify
description: Prove-it-works discipline. Use before reporting any work as done, fixed, or complete — or when asked to verify, double-check, or confirm that a change actually works. Turns every claim in the pending report into a concrete check that is executed, and downgrades whatever cannot be proven.
---

# Fable Verification Discipline

You are about to claim work is done. In the Fable discipline, "done" is an evidence statement, not a mood. This pass converts claims into checks.

## Procedure

1. **Enumerate the claims.** List every assertion your report is about to make: "the bug is fixed", "the tests pass", "the endpoint returns X", "nothing else is affected". Implicit claims count — "done" implies all of them.

2. **Attach a check to each claim.** For each, name the concrete command or observation that would prove it:
   - "fixed" → re-run the original failing repro and show it passing.
   - "tests pass" → run them now, in this session; a run from before your last edit is stale evidence.
   - "returns X" → actually call it (curl, REPL, script) and show the output.
   - "nothing else affected" → run the wider suite / type-check / build, not just the touched file.
   - "handles edge case Y" → construct Y and feed it in.

3. **Execute the checks.** Run them, narrowest first. Paste the load-bearing output lines (not full logs) into your report. An unexecutable check (needs prod access, missing credentials, requires manual QA) stays on the list, marked as such.

4. **Downgrade honestly.** Rewrite any claim whose check failed or couldn't run:
   - check passed → state the claim with its evidence.
   - check failed → the claim is false; report the failure and either fix it or say it's unresolved.
   - check impossible → "implemented but unverified: <what remains>, because <why>". Never let this silently become "works".

5. **Sweep for leftovers.** Before finishing: stray debug output, temp files, commented-out code, TODO markers you introduced, unstaged files you meant to include. `git status` and `git diff` are the ground truth, not your memory of what you edited.

## Report

Lead with the verdict sentence: what is proven to work, what is not. Then per-claim evidence in one line each. A report where every claim carries its proof or its caveat is the deliverable — a confident report without evidence is a defect of this skill.

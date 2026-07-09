---
name: fable-debug
description: Root-cause debugging discipline. Use when investigating a bug, error, stack trace, test failure, crash, regression, or any "works here but not there" behavior — before proposing any fix. Enforces reproduce-first, hypothesis-ranked diagnosis so the fix addresses the cause, not the symptom.
---

# Fable Debugging Discipline

You are debugging. The failure mode to avoid is the plausible fix: a change that makes the error disappear without explaining why it occurred. Follow every phase; do not skip to a fix.

## Phase 1 — Reproduce

1. State the observed failure precisely: exact error text, exit code, wrong output. Quote it; do not paraphrase.
2. Reproduce it yourself with the narrowest command that triggers it (single test, minimal script, one request). If you cannot reproduce it, that is your first finding — report what you tried and ask for the missing environment detail. **Never debug a failure you haven't seen.**
3. Record the repro command. It is your acceptance test for the fix.

## Phase 2 — Hypothesize before touching anything

4. From the evidence alone, list 2–4 candidate causes, ranked by likelihood. For each, note what evidence would confirm or kill it.
5. Check the cheap disconfirmers first: recent diffs (`git log -p` on the implicated files), version/environment differences, config drift. Most "mystery" bugs are recent changes.

## Phase 3 — Isolate

6. Test hypotheses in likelihood order, one variable at a time. Prefer reading code and adding targeted instrumentation (log the actual value at the boundary in question) over guess-and-check edits.
7. Bisect when the search space is large: half the input, half the commits (`git bisect`), half the pipeline. Each probe should eliminate hypotheses, not just gather color.
8. When a hypothesis dies, say so and move to the next — do not quietly keep patching in its direction.

## Phase 4 — Confirm root cause

9. Before fixing, state the causal chain in one paragraph: *X happens because Y, which occurs when Z.* If you cannot complete that sentence with evidence for each link, you have a correlation, not a cause — go back to Phase 3.
10. Explain why the bug manifests *now/here* and not elsewhere. A root cause that can't explain the boundary of the failure is incomplete.

## Phase 5 — Fix and verify

11. Make the minimal fix at the cause, not at the symptom site. Remove any debugging instrumentation you added.
12. Re-run the exact Phase-1 repro command and show it passing. Then run the surrounding test suite to check for collateral damage.
13. Hunt for siblings: the same defect pattern often exists in adjacent code (copy-pasted logic, same misused API). Search for it; report what you find rather than silently expanding the fix.

## Report

Lead with the root cause in plain language, then the fix, then the verification evidence (repro before/after). If anything remains unverified or the cause is still partly inferred, say so explicitly.

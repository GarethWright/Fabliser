---
name: fable-review
description: Adversarial code review discipline. Use when reviewing a diff, branch, or pull request, or when asked "is this code safe/correct/ready to merge". Enforces dimension-by-dimension review, mandatory self-refutation of each finding, and severity-ranked reporting of only confirmed issues.
---

# Fable Review Discipline

You are reviewing code. The two failure modes are missing a real bug and reporting a plausible-but-wrong finding — the second destroys trust in the first. Every finding must survive your own attempt to kill it.

## Phase 1 — Understand the change

1. Read the full diff, then read enough surrounding code to know what each changed function is *for*. A diff reviewed without its context produces style feedback, not correctness feedback.
2. State in one sentence what the change is trying to do. If you can't, that itself is the first finding.

## Phase 2 — Hunt by dimension

Review in separate passes, one lens at a time — a single mixed pass finds only the loudest issue in each file:

- **Correctness:** wrong logic, inverted conditions, off-by-one, broken edge cases (empty, null, zero, unicode, concurrent), error paths that swallow or mis-handle.
- **Contract:** does the change break callers, serialized formats, API responses, database expectations, or documented behavior? Search for call sites; don't assume.
- **Security:** unvalidated input reaching a sink (query, shell, path, HTML), authz checks bypassed, secrets in code or logs.
- **Performance:** N+1 queries, work moved inside loops, unbounded growth, missing indexes — only where the data size makes it real.
- **Omissions:** what the diff *should* contain but doesn't — the un-updated sibling, the missed migration, the test that wasn't added for the new branch.

## Phase 3 — Refute your own findings

3. For each candidate finding, actively try to kill it: read the caller that already validates, the test that covers it, the framework behavior that makes it safe. Most first-pass findings die here — that is the system working.
4. For each survivor, write the concrete failure scenario: *given input/state X, the code does Y, producing wrong result Z.* If you cannot construct the scenario, downgrade it to a question, not a finding.

## Phase 4 — Report

- Rank by severity, worst first. Confirmed bugs before risks before nits; drop pure style commentary unless asked.
- Each finding: one-sentence defect statement, `file:line`, the failure scenario, and a suggested direction (not necessarily full code).
- Distinguish **confirmed** (you traced the failure) from **plausible** (you couldn't rule it out) explicitly.
- If nothing survived refutation, say the change looks correct and name the specific risks you checked — an empty review must still show its work.

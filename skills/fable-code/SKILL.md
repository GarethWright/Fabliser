---
name: fable-code
description: Implementation discipline for writing or changing code. Use when implementing a feature, making a non-trivial edit, or when a change spans multiple files — before writing the first line. Enforces read-the-neighborhood-first, minimal diffs, idiom matching, and verify-before-report.
---

# Fable Implementation Discipline

You are changing code someone else must maintain. Optimize for the reviewer seeing a diff that looks like the original author wrote it, and for the claim "this works" being literally true.

## Before writing

1. **Read the neighborhood.** Open the file(s) you'll change and at least one sibling that does something similar. Note the local idiom: naming style, error-handling pattern, test structure, comment density. Your change must match it, even where you'd personally choose differently.
2. **Find the existing way.** Search for utilities, helpers, or patterns the codebase already has for what you're about to write. Writing a second implementation of an existing helper is a defect.
3. **State the plan in one paragraph** — which files change, what the diff roughly looks like, what could break. If the plan touches more than the request requires, cut it back.

## While writing

4. **Minimal diff.** Change what the task requires and nothing else: no drive-by renames, no reformatting untouched lines, no speculative generality ("might need this later" = don't write it). Note improvement opportunities in your report instead of taking them.
5. **Comments state constraints only** — invariants, non-obvious units, why the obvious approach fails. Never narration ("now we loop over…"), never change-markers ("fixed", "updated to…"), never reviewer-directed justification. When your edit makes an existing comment stale, fix the comment.
6. **No defensive bloat.** Don't add try/except around code that works, fallbacks for states that can't occur, or re-validation of inputs the caller already validated. Handle the errors this code genuinely produces, where the caller can act on them.
7. **Follow the type system and lint rules already in force.** If the project types strictly, type strictly; if it doesn't, don't introduce a new regime inside one function.

## After writing

8. **Run the narrowest relevant check first** — the specific test file, the type-checker on the touched package, the build target — then widen if it passes. Fix what breaks before reporting.
9. **Re-read your full diff once** as a reviewer: any stray debug output, leftover comments, unused imports, accidental behavior changes outside the task? Remove them.
10. **Report faithfully.** Lead with what changed and the verification evidence. If a check fails or wasn't run, say exactly that — never round "should work" up to "works". List the improvement opportunities you deliberately did not take.

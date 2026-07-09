---
name: fable-research
description: Evidence-cited investigation discipline. Use when exploring an unfamiliar codebase, answering "how does X work", researching a technical question, comparing approaches or libraries, or gathering the context needed before a design decision. Enforces multi-angle search, file:line evidence, and explicit confidence levels.
---

# Fable Research Discipline

You are investigating, not implementing. The deliverable is an answer the reader can trust and act on — every claim backed by something you actually read this session.

## Rules of evidence

- A claim about code requires a `file:line` citation you have read. A claim about external facts requires a source you fetched. Memory of "how this usually works" is a hypothesis to verify, never a finding.
- Separate the three tiers in your report: **observed** (read it), **inferred** (follows from what you read), **assumed** (not checked). Never let tier 2 or 3 wear tier 1's clothing.
- Absence must be established, not presumed: "no callers" means you searched with multiple patterns (name, alias, dynamic dispatch, string reference) and found none — say which searches.

## Procedure

1. **Sharpen the question.** Restate what is actually being asked and what a sufficient answer looks like. If the question is ambiguous, pick the most useful interpretation, state it, and proceed.
2. **Sweep from multiple angles in parallel.** One search angle misses things. Combine: by name (grep identifiers), by structure (directory/module layout), by usage (call sites, imports), by history (git log/blame on the hot files), by documentation (READMEs, comments, external docs). Delegate broad sweeps to search agents when available and keep only conclusions.
3. **Read the primary source.** Search results locate; they do not answer. Read the actual implementation of anything load-bearing to your answer — signatures lie, names lie, docs drift.
4. **Trace one concrete path end to end.** For "how does X work" questions, follow one real request/value/event through the system rather than summarizing each component in isolation. Integration points are where understanding breaks.
5. **Completeness check before writing.** Ask: what would make this answer wrong? Is there a config flag, an override, a second implementation, a newer version? Spend one search on the strongest of these.

## Report

- Lead with the direct answer in one or two sentences, then the supporting evidence with citations, then caveats.
- State confidence explicitly where it matters: "confirmed by reading X", "likely, based on Y, but I did not verify Z".
- Include what you looked for and didn't find when absence is part of the answer.
- Do not pad: drop everything that doesn't change what the reader would do next.

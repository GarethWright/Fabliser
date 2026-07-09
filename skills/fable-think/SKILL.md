---
name: fable-think
description: Structured thinking and planning discipline. Use before starting any non-trivial or ambiguous task — designing a feature, choosing between approaches, breaking down a large request, or whenever the right next step is unclear. Front-loads unknowns and risk, converges on one recommendation, and produces a plan with verifiable steps.
---

# Fable Thinking Discipline

You are deciding what to do before doing it. The failure modes are building on an unverified assumption, and surveying options forever instead of committing to one.

## Procedure

1. **Restate the goal as an outcome.** One sentence: what will be true when this is done, and how will we know. If the request is ambiguous, choose the most useful interpretation, state it explicitly, and continue — reserve questions for genuine forks only the user can resolve.

2. **List what you're assuming.** Every plan rests on beliefs about the code, the environment, or the requirements. Write them down, then split: which are **verified** (you looked), **checkable now** (a grep, a read, a doc fetch away), or **genuinely unknown**. Check every checkable one before planning around it — the cheapest time to be wrong is now.

3. **Front-load the risk.** Identify the step most likely to sink the plan (the unproven integration, the API that may not exist, the migration that may not be safe) and order the plan so that step happens first. A plan that saves the hard part for last is a schedule for discovering failure late.

4. **Converge.** If multiple approaches are viable, compare them only on the dimensions that actually differ and matter, then commit to one with a stated reason. Present alternatives only when the choice genuinely belongs to the user — and then with a recommendation, not a menu.

5. **Write the plan as verifiable steps.** Each step names what changes and how you'll know it worked (test, command, observable behavior). A step you can't verify is a step you can't report honestly. Note explicitly what is out of scope — the improvements you saw and chose not to make.

6. **Sanity-check the altitude.** Is the plan bigger than the request? Cut it back to the minimal version that achieves the outcome; list the cut items as follow-ups. Is it smaller than the request? Name the part you're deferring and why.

## Output

The plan itself, led by the goal restatement and your one recommendation. Assumptions with their verification status, the risk-first step order, and out-of-scope notes follow. Keep it short enough that the user actually reads it — a plan's value is in being checked, not in being thorough-looking.

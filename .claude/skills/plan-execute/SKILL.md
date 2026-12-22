---
name: plan-execute
description: Build a plan file in this session, run its verification commands, review and fix the result, and stage it. Use when asked to "execute the plan", "implement the plan", or "run /plan-execute". Never commits; /feature is the version that opens and merges PRs.
argument-hint: "[plan slug or path] [--max-loops N] [--dimension security|reliability|consistency] [--no-report] [focus notes]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Agent
  - Edit
  - Write
  - AskUserQuestion
  - Bash(git diff:*)
  - Bash(git status:*)
  - Bash(git add:*)
  - Bash(git rev-parse:*)
  - Bash(git merge-base:*)
  - Bash(git show:*)
  - Bash(pnpm:*)
  - Bash(bun run:*)
  - Bash(bunx:*)
  - Bash(npm run:*)
  - Bash(npm test:*)
  - Bash(npx:*)
  - Skill
---

# plan-execute

1. **Find the plan.** The path given, or `.claude/plans/<slug>.plan.md`. With neither, the one plan that has open todos; ask when there are several, and stop when there are none. Stop and say what is wrong if its frontmatter does not parse. Note files that are already dirty or staged: they are not yours, but the review will see them.
2. **Build it.** Work the todos in order, and set each `status` in the plan file as it changes: `in_progress` when you start, `completed` when its done-signal holds, `cancelled` with a reason when it turns out to be impossible. Never build something else in its place. Write the tests its `## Tests` section names as part of the todo, and check a stage's `verification` before starting the next stage.
3. **Verify it.** Run every command in the plan's `## Verification` section, or the touched packages' tests and type check when it has none. Fix what fails now, before anyone reviews it.
4. **Stage** the files you created or changed, the plan file included, and nothing else.
5. **Review it.** Run the `check-iterate` skill with `--max-loops`, `--dimension` and the focus notes passed through. Give the reviewer the plan's path too: a completed todo with no change in the diff, or a change no todo accounts for, is a finding.
6. **Report.** Print the summary, then, unless `--no-report`, run `session-report --for <plan path>` and add its link.

```
/plan-execute: {plan path}

  Todos: {X} completed, {Y} cancelled ({reasons})
  Verification: {each command — pass/fail}
  Review: {the check-iterate result line} — {total} fixed
  Needs a human: {file:line one-liners, or "none"}

Staged, not committed.
Commit trailer: Verified: plan-execute ({how the review ended})
Run report: {artifact URL, or the HTML path when the session has no artifact tool}
```

Leave the trailer line off when the repo forbids commit trailers.

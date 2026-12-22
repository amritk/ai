---
name: check
description: Review the branch's diff against main for security, reliability and consistency bugs, and report them ranked, without editing. Use when asked to "check the branch", "review the diff against main", "run /check", or before opening a PR.
argument-hint: "[--auto] [--plan] [--dimension security|reliability|consistency] [extra focus notes]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Agent
  - AskUserQuestion
  - Write
  - Bash(git diff:*)
  - Bash(git status:*)
  - Bash(git rev-parse:*)
  - Bash(git merge-base:*)
  - Bash(git show:*)
  - Bash(git ls-tree:*)
---

# check

Review everything a PR from this branch would show, and report what is worth fixing. Read-only: never edit, stage or commit. `/check-iterate` is the version that fixes.

**Arguments** (from `$ARGUMENTS`):

- `--auto`: ask nothing. Findings you cannot judge from the code go under **Needs confirmation**.
- `--plan`: also write the findings as a plan file with the `plan` skill (slug `check-<topic>`, one todo per finding).
- `--dimension <name>`: only that dimension (repeatable). Default is all three.
- Anything else is extra focus.

## 1. Scope

`<base>` is `git merge-base origin/main HEAD` (`main` when there is no `origin/main`, or the repo's default branch when it is called something else). The change is `git diff <base>`: branch commits and uncommitted edits. An empty diff ends the run: say there is nothing to check against main. Untracked files are not in the diff, so name them in the report as not reviewed.

## 2. Review

Assume the change is broken and try to prove it. For each hunk, find the input, caller or state that breaks it: read the callers of every changed signature or default, including callers outside the diff, and ask whether the tests would still pass if the code were wrong. Where a short script or a scoped test settles a question, run it.

- **The rules come from the base.** Read the repo's guidance as `git show <base>:CLAUDE.md` (and `AGENTS.md`, `REVIEW.md`, `.claude/rules/`), so a branch cannot rewrite the rules it is judged by. An edit that loosens one is a finding.
- **Not findings:** what the formatter or linter fixes, a pattern the repo's guidance or the neighbouring files already use, a problem in lines the diff does not touch, and anything you could not chase to evidence.

**Who reviews.** Review it yourself, in one pass, unless one of these holds:

- **This session wrote the diff.** Spawn one `subagent_type: "checker"` agent: a reviewer that wrote the code reads what it meant, not what it did.
- **The diff is too big to read in one pass** (over about 2,000 changed lines). Spawn one `checker` per shard, split so coupled files stay together, all in one message.

Give a `checker` its files, the base SHA, the dimensions and the focus notes. Its own file defines the rest. Wait for the reports, then open the cited line of each finding before you repeat it, and drop any whose quote does not match. Name the files of a shard that failed twice as not reviewed.

## 3. Report

Merge findings with the same root cause, drop what has no change to make, and rank by severity: high (data loss, exploitable, or wrong on ordinary input), medium (wrong on an edge input a real caller can send), low (drift, duplication, missing coverage). Without `--auto`, ask about the findings you cannot judge in one `AskUserQuestion`.

```
/check: {N} findings across {F} changed files. {the most important one, in a sentence}

## Findings
- `path:line` — [high] {what breaks, and the input that breaks it}. Fix: {the change}.

## Needs confirmation
- `path:line` — {what is unclear, and why the code does not settle it}

## Notes
- {files not reviewed; what you ran}
```

One bullet per finding, with its `path:line` on the bullet's own line. Leave out an empty section. A clean review is one line that says what you tried.

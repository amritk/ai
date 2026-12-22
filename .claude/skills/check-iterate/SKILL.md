---
name: check-iterate
description: Review the branch's diff against main and fix what is confirmed, with a regression test per bug, until a pass comes back clean. Use when asked to "check and fix until clean", "iterate on the branch", or "run /check-iterate". Stages the fixes, never commits.
argument-hint: "[--max-loops N] [--dimension security|reliability|consistency] [focus notes]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Agent
  - Edit
  - Write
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
---

# check-iterate

`/check`, then fix, then a fresh look at the fixes. The branch's history is never touched: fixes are staged for the user to commit.

**Arguments** (from `$ARGUMENTS`): `--max-loops N` caps the passes (default **2**); `--dimension` and focus notes go to every pass. Nothing is asked mid-run: a finding that needs a human goes in the summary.

## Before the first pass

Resolve `<base>` as `/check` does. An empty diff ends the run. Run the touched packages' lint, type check and quick scoped tests with the repo's own commands, and fix what they report in the changed files: a reviewer should not spend a pass on what a tool finds for free.

## A pass

1. **Review.** Pass 1 is `/check` steps 1 and 2 over the whole diff, with its rule for who reviews. Every later pass goes to one fresh `subagent_type: "checker"` agent, because by then the diff holds code this session wrote. Give it the files the last fixes touched and the finding each fix was meant to resolve, and ask whether each fix holds, what it broke, and whether the same mistake sits in a sibling case. Give it the whole diff again when a fix changed a signature other files use. Drop anything an earlier pass already refuted or set aside.
2. **Prove it.** Reproducing the failure is the verification. For a bug with a test suite in reach, write the regression test first and see it fail for the finding's own reason: not an import error, not a typo. A finding you cannot make fail is not confirmed. Where no test can reach it, trace the input through the code yourself; if that leaves doubt and the fix is not small, spawn one `subagent_type: "verifier"` agent on it. Refuted: drop it. Undecided: it is for a human.
3. **Fix** the root cause, in the change set, and nothing else. A caller broken by a changed contract is fixed at the caller or by restoring the contract, whichever leaves the callers outside this diff working. A fix that needs a redesign goes to a human instead of a patch over the symptom.
4. **Validate and stage.** Format the touched files with the repo's formatter, run their scoped tests and type check, and `git add` exactly the files you edited or created. Undo a fix that leaves a test red, and hand its finding to a human.

**Stop** when a pass confirms nothing or lands no fix, when it confirms the same findings as the pass before, or at `--max-loops`. The last fixes are then staged and tested but not re-reviewed: say so.

## Summary

```
/check-iterate: {clean after N passes | stopped at the cap of N | stopped: the fixes are not converging}

  Fixed: {count}, {T} with a regression test
    {file:line — one line each}
  Dropped as not reproducible: {count}
  Needs a human: {file:line — one line each, or "none"}
  {when the last fixes had no pass after them: "Not re-reviewed: {files}"}

Staged, not committed.
Commit trailer: Verified: check-iterate ({how it ended})
```

Leave the trailer line off when the repo forbids commit trailers. When the same kind of mistake was confirmed in two or more places, add the lint rule, hook or `CLAUDE.md` line that would catch it, ready to paste.

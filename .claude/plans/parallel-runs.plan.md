---
name: Many runs in one repo without collisions
overview: The feature skill checks file overlap with other live runs when it claims work, but not when it starts a worker, and widening a worker's files means throwing away its session. This plan closes both gaps and makes the rules for goldens, CI approvals, the clock and adding more runs explicit.
stages:
  - id: r1-live-overlap
    title: Check overlap with every live run before each worker
    goal: No worker starts on a file that a worker in another live run still owns
    verification: python3 -m unittest discover -s tests && python3 scripts/validate.py
    todos:
      - id: r1-script
        content: Write owns-overlap.py, which reads every open run's ledger and prints each clash with the run and stage that holds the file — see Check overlap with every live run before each worker
        status: pending
      - id: r1-spawn
        content: Add the claimed state and run the script between claiming and spawning, for every way a run can start — see Check overlap with every live run before each worker
        status: pending
      - id: r1-tests
        content: Test globs, new files, pending and merged rows, both sides of a claim race, shared files and an unreadable ledger — see Check overlap with every live run before each worker
        status: pending
  - id: r2-widen-in-place
    title: Widen a worker's files without replacing it
    goal: A worker blocked on one more file continues in the same session once the ledger lists that file
    verification: python3 -m unittest discover -s tests && python3 scripts/validate.py && python3 evals/run.py --self-test
    todos:
      - id: r2-rule
        content: Change standing rule 3 and every other copy of it, and forbid a worker to edit the tracking issue — see Widen a worker's files without replacing it
        status: pending
      - id: r2-procedure
        content: Rewrite the amendment steps in fan-out.md, keeping the respawn for a worker that cannot be reached — see Widen a worker's files without replacing it
        status: pending
      - id: r2-ledger
        content: Update the spawn guard, the log lines and the run block in ledger.md to match — see Widen a worker's files without replacing it
        status: pending
      - id: r2-generated
        content: Record the generated globs in the run block and pass them to the gate and the reviewers — see Widen a worker's files without replacing it
        status: pending
      - id: r2-tests
        content: Add test_run_rules.py, which fails while any copy of the old rule is left — see Widen a worker's files without replacing it
        status: pending
  - id: r3-running-many
    title: Rules for running many leads at once
    goal: A plan asks for its CI approvals up front, waiting for a queue does not use up a run's deadline, and there is a rule for adding runs
    verification: python3 -m unittest discover -s tests && python3 scripts/validate.py && python3 evals/run.py --self-test
    todos:
      - id: r3-approvals
        content: Make the plan skill ask about every CI and config edit a stage names, one question per plan — see Rules for running many leads at once
        status: pending
      - id: r3-clock
        content: Stop the deadline, up to 24 hours in total, while everything a run has open waits on a CI queue or the owner — see Rules for running many leads at once
        status: pending
      - id: r3-ramp
        content: Write the owner's guide to adding runs in README.md, and report each run's CI wait — see Rules for running many leads at once
        status: pending
---

# Many runs in one repo without collisions

## Context

In `amritk/nish`, from 21 to 28 December, 46% of the pairs of pull requests open at the same time shared a file. Two runs collided in one source file, and two stages were given the same diagnostic code. The owner wants ten times as many agents there.

What the skills do now:

- [issue-mode.md](../skills/feature/references/issue-mode.md) step 1 compares a parent's files with other live runs, but only for `--next`, and only when the parent is claimed. Nothing repeats the check when a worker starts, which can be a day later.
- [fan-out.md](../skills/feature/references/fan-out.md) → "Amending a slice's Owns" archives the worker and starts a new one. The new worker loses the old one's context.
- Standing rule 3 allows regenerating `{generated globs}`, but merge gate condition 6 does not mention them, so a regenerated golden can look like a file outside the slice.
- "Merges approved in advance" exists in [merge-gate.md](../skills/feature/references/merge-gate.md), but a CI edit the plan did not ask about still stops the run.

The matching work in the nish repo is its plan `ci-by-output`.

## Approach

The ledger on the tracking issue stays the only authority. Scripts and workers read it; a message only tells someone to look. The three stages run one after the other, because all of them edit `SKILL.md`.

## Check overlap with every live run before each worker

**Depends on:** nothing.

**Owns:** `.claude/skills/feature/scripts/owns-overlap.py` (new), `tests/test_owns_overlap.py` (new), `.claude/skills/feature/SKILL.md`, `.claude/skills/feature/references/issue-mode.md`, `.claude/skills/feature/references/fan-out.md`, `.claude/skills/feature/references/ledger.md`

**Which rows hold files.** A row holds its `owns` from the moment it is claimed until it is `merged` or `aborted`. A `pending` row holds nothing. If it did, two runs that both plan to edit one file would wait for each other forever.

**Claiming.** Add the state `claimed` between `pending` and `running`. The lead:

1. Sets the row to `claimed` and logs `claimed <stage>` with the time.
2. Runs the script. It reads every other run's ledger after the claim is written, so of two runs that claim at once, at least one sees the other.
3. Acts on the answer:
   - **Clash with a row past `claimed`:** put the row back to `pending`, log `held: <file> by #<issue>/<stage>` once, and try again on the next wake.
   - **Clash with another `claimed` row:** the run with the higher tracking-issue number goes back to `pending`. The lower one waits a minute and runs the script again, until the other row is `running` (then it goes back to `pending`) or `pending` (then it goes on).
   - **No clash:** spawn, and set the row to `running`.
4. Spawns only within 10 minutes of the claim. Later than that, it claims again. The script therefore ignores a claim older than 30 minutes.

**The script.** `owns-overlap.py --repo <owner/repo> --issue <this run's tracking issue> --stage <id>` lists the open issues labelled `feature-run` and reads each body by number. It exits 0 with no clash, 1 with clashes (one line each: file, issue, stage, state), and 2 when it cannot tell.

- `owns` cells hold globs in backticks, separated by commas. Write that format into `ledger.md`.
- Two globs clash when a tracked file matches both (`git ls-files`). When either matches no tracked file, they also clash if the fixed part before the first wildcard of one is the start of the other's.
- A file is exempt only when both ledgers list it on their `shared (append-only)` line.
- Only issues whose author is trusted under `pickup` → "Whose comments count" are read.
- **It fails closed.** A trusted run's ledger that cannot be parsed exits 2 and names the issue, and the stage is held.

**Stale runs hold their files too,** because their branches are still unmerged. When the run that holds a file is stale by `issue-mode.md`'s takeover rule, the lead asks the owner once whether to take that run over or close it, and goes on with its other stages.

Add `Bash(python3:*)` to `SKILL.md`'s `allowed-tools`, as [decide](../skills/decide/SKILL.md) has it, so that the script does not stop at a permission prompt.

## Widen a worker's files without replacing it

**Depends on:** r1-live-overlap.

**Owns:** `.claude/skills/feature/SKILL.md`, `.claude/skills/feature/references/fan-out.md`, `.claude/skills/feature/references/ledger.md`, `.claude/skills/feature/references/merge-gate.md`, `.claude/skills/feature/references/review-loop.md`, `.claude/agents/run-reconciler.md`, `.claude/agents/pr-adversary.md`, `tests/test_run_rules.py` (new)

**The rule.** Standing rule 3 now ends "Only a respawn widens this list, never a message." Replace it: only the worker's own row in the run's ledger widens the list. A message may tell the worker to read the row again; the worker then follows the row, not the message. Add to the same rule: a worker never edits the tracking issue. The other copies of the old rule are in `SKILL.md` (Phase 4, `Blocked:`) and in `fan-out.md` (the existence check, "When a worker dies" and the amendment section).

**What this does not protect against.** Workers write with the owner's account, so a worker that breaks the rule could edit its own row. That is already so today, because the merge gate reads the same row. To notice it, the lead compares the row with the plan's `Owns` plus the logged amendments before every merge, and escalates when they differ. Sensitive paths (merge gate condition 7) need the owner whatever the row says.

**The amendment:**

1. Check the new globs against this run's other live rows, and against other runs with `owns-overlap.py`.
2. No clash: log the added globs and the reason, then update the row.
3. Send the worker one fixed message: its row changed, read it and continue.
4. **Clash with a live row of this run:** the worker waits for that row to merge, as now.
5. **Clash with another run:** do not wait while holding files, because the other run may be waiting for this one. Archive the worker, keep its branch, put the row back to `pending` with the wider `owns`, and let the claim procedure start it again.
6. **A worker that cannot be reached, or stays silent past its row's existing limit** (90 minutes, 180 while `working`), follows "When a worker dies". No new limit is added.

**Generated files.** Add a line to the ledger's `## Run` block: ``generated: `<glob>` ← `<command that checks it>` · …``, or "none". The lead fills it from the repo's guidance, goldens included, and uses it for every `{generated globs}`. Merge gate condition 6 lets such a file through when that command is part of a required check that is green. With no command that checks it, the file counts as outside `Owns`. `run-reconciler` in gate mode and `pr-adversary` are given the line, and list those files apart from the ones outside `Owns`.

**Test.** `tests/test_run_rules.py` fails when "never a message" or "Only a respawn widens" is still in any skill or agent, when the `## Run` block has no `generated:` line, and when an agent that takes `Shared (append-only)` does not name the generated globs.

## Rules for running many leads at once

**Depends on:** r2-widen-in-place.

**Owns:** `.claude/skills/plan/references/questions.md`, `.claude/skills/feature/SKILL.md`, `.claude/skills/feature/references/ledger.md`, `.claude/skills/feature/references/close-out.md`, `.claude/agents/run-reconciler.md`, `README.md`, `tests/test_run_rules.py`

- **Approvals up front.** The "Sensitive files" question in `questions.md` covers every CI workflow, CI script, and lint or test config that a stage names under `Owns`. Ask once per plan, listing the exact changes. What can never be approved in advance does not change, and the question says which pull requests will still wait.
- **The clock.** "Check the clock" in `SKILL.md` leaves out time lost to the account's usage limit. It will also leave out the time between two consecutive wakes when both find all of these: at least one pull request is open, no worker session is `working`, and each open pull request has either only `queued` check runs left or only the owner's approval left. Log `paused <minutes>` and move the deadline by that much, up to **24 hours in total**, so a run always ends. `run-reconciler` reports `queued` apart from `running` for this.
- **Adding runs.** A section in `README.md`, for the owner, because the number of runs is the owner's call and `--max-runs` keeps no default. Go from 2 live leads to 4, then 8. Take each step only after a day in which 90% of CI jobs started within 10 minutes, and go back one step when a day misses that. The figure comes from the repo's own command where it has one. Otherwise it comes from the line each run's final report will now carry: the share of its pull requests' jobs whose `started_at` is within 10 minutes of `created_at`.
- **Decisions.** The same section says to keep one `/decide --watch` session open once two leads are live. It changes no skill.

**Test.** Extend `tests/test_run_rules.py`: the clock rule names its 24-hour cap, and `run-reconciler` lists `queued`.

## Decisions

- **Separate plan:** the owner chose to keep these changes out of the nish plan.
- **Every pull request here waits for the owner.** The skills are what the agents are made of, and that can never be approved in advance.
- **Assumed:** the ledger table keeps its present columns, and gains one state, `claimed`.
- **Assumed:** every run in a repo uses this version of the skill. A run started on the older one never writes `claimed`, but its `running` rows are still seen.
- **Run:** one stage at a time · deadline 12h

**Approved:** by the owner, 2026-12-28, against main @ 94f728b92861e9662fa65d8ad2a131f7e34bc2e0

## Acceptance

- Two runs never work on one file at once, and never wait for each other forever. Tests cover both orders of a simultaneous claim.
- A worker's file list can grow without its session being replaced, and never because of a message alone.
- A regenerated golden passes condition 6 without a `Registered in:` line, and only when a required check covers it.

## Out of scope

- Any change to `amritk/nish`.
- A default for `--max-runs`.
- Any change to what can never be approved in advance.

## Tests

`tests/test_owns_overlap.py` follows [tests/test_plan_issues.py](../../tests/test_plan_issues.py). `tests/test_every_script_is_tested.py` requires a test for the new script. `tests/test_run_rules.py` checks the wording that the last two stages change.

## Verification

```bash
python3 scripts/validate.py
python3 evals/run.py --self-test
python3 -m unittest discover -s tests
```

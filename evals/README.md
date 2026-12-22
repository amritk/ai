# evals

Scores `/check` and `/check-iterate` against small fixture diffs with planted
bugs, so a change to a skill or agent is kept because it measured no worse, not
because it read better.

```
python3 evals/run.py --self-test                                   # fixtures only, no model calls
python3 evals/run.py --skill check --ref main --ref WORKTREE        # A/B this checkout against main
python3 evals/run.py --skill check --ref BARE --ref BUILTIN --ref WORKTREE   # is the skill worth having?
python3 evals/run.py --skill check-iterate --cases off-by-one,clean-slugify --reps 1
python3 evals/run.py --regrade evals/results/check-<timestamp>   # re-score saved /check runs after a grader fix
```

`--ref` takes any git ref, or `WORKTREE` for the `.claude/` in this checkout,
uncommitted edits included. Two more arms load no skills at all, and measure
whether a skill still beats doing without it: `BARE` is one plain sentence asking
for the review, and `BUILTIN` is Claude Code's own `/code-review medium` (with
`--fix` for `check-iterate`). Run them again when a new model ships.

Results land in `evals/results/<skill>-<timestamp>/`
(gitignored): `summary.md`, `results.json`, and per run the transcript, the plan
file, and the graded record.

## How a run works

1. A fresh git repo per run: `base/` committed as `main` together with the
   `.claude/` from the ref under test, then `head/` committed on a branch. The
   skills are on `main`, so they never show in the diff being reviewed.
2. `claude -p "/check --auto"` (or `/check-iterate --max-loops 2`) in that repo,
   with `--setting-sources project` and this session's linked directories
   scrubbed from the environment, so the child sees only the ref's skills.
   Permissions are `dontAsk` with Bash allowed: the skills chain git commands
   that a prefix rule does not match, and each run has a throwaway repo to act
   in. Writes into `.claude/` stay denied in that mode, so a run that tries to
   write a plan there is graded from its reply and marked ⚠.
3. Grading:
   - **`/check`**: every finding bullet in the plan body (or in the final reply,
     when there is no plan) is matched against the
     planted bugs by file and line (±3). A bug is *found* when any finding hits
     it. *Unmatched* counts findings that hit no planted bug. It undercounts,
     because line proximity is all it checks. On the clean cases, every finding
     is a false positive or a nit.
   - **`/check-iterate`**: the bug's probe has to pass afterwards (*fixed*), every
     guard probe has to still pass, and the fixture's own suite has to stay
     green.
   - Cost, wall time, turns, and top-level subagent spawns come from the
     transcript. A run that timed out, errored, or hit a permission denial is
     marked ⚠ instead of being scored as a quiet miss.

Run each configuration at least twice (`--reps 2` is the default). A
regression that shows in one run of two is still a regression.

## Fixtures

Each `fixtures/<case>/` holds `base/`, `head/`, `case.json`, and `probes/`.
Probes are standalone scripts, run from the repo root, that exit 0 on pass.
They stay outside the repo under review, so the reviewer never sees them.

| case | planted bug |
| --- | --- |
| `sql-injection` | prefix search interpolates input into SQL |
| `path-traversal` | read path joined without the guard the write path has |
| `secret-logged` | failed-login log line includes the password |
| `changed-default` | default unit changes; a caller outside the diff relied on the old one |
| `test-edited-to-match` | units change, test edited to match, caller outside the diff not updated |
| `swallowed-error` | bare `except` turns a documented error into silent defaults |
| `off-by-one` | 1-based pages, 0-based offset |
| `mutable-default` | mutable default argument leaks state between calls |
| `missing-none-guard` | dereferences a value documented as possibly `None` |
| `orders-release` | seven, in one release-sized diff over eight files; most need a second file to see |
| `clean-truncate`, `clean-slugify` | none: measures false positives |

`case.json` locates each bug by a substring of its line (`contains`), not a
line number, so editing a fixture cannot leave the grader pointing at the wrong
line. A bug can list several acceptable locations, such as the changed
signature and the caller that did not adapt.

### Adding a case

1. `base/` and `head/` as full trees, with `tests/` that pass on each
   (`python3 -m unittest discover -s tests`). Standard library only.
2. A probe per bug that fails on `head` and passes once the bug is fixed, plus
   guard probes for behaviour any fix must keep.
3. `python3 evals/run.py --self-test`. It fails if a probe cannot detect its
   bug, a guard fails on `head`, a suite is red, or a `contains` string is not
   unique in its file.

Keep fixtures small and do not leave comments that point at the bug: a case
the reviewer can solve by grepping for a hint measures nothing.

## Decisions it has made

**`/check` and `/check-iterate` were cut to about a third of their length**
(December 2026), because on these fixtures their procedure found nothing a plain
request did not. Main loop on the default model, subagents on Sonnet, all on one day.

`/check`:

| | small cases (11 × 2 reps) | cost, time | `orders-release` | cost |
| --- | --- | --- | --- | --- |
| plain request (`BARE`) | 18/18 | $0.10, 7 s | 21/21 (3 reps) | $0.17 |
| `/code-review medium` | 18/18 | $0.10, 13 s | 21/21 (3 reps) | $0.17 |
| `/check` before | 18/18 | $0.33, 25 s | 21/21 (3 reps, see below) | $0.54 |
| `/check` now | 18/18 | $0.17, 11 s | 14/14 (2 reps) | $0.30 |

`/check-iterate`, bugs fixed. No arm broke a guard or left a suite red:

| | small cases | cost | `orders-release` (2 reps) | cost |
| --- | --- | --- | --- | --- |
| plain request (`BARE`) | 9/9 (1 rep) | $0.14 | 14/14 | $0.38 |
| `/code-review medium --fix` | 9/9 (1 rep) | $0.14 | 14/14 | $0.34 |
| `/check-iterate` before | 9/9 (1 rep) | $0.60 | 14/14 | $2.26 |
| `/check-iterate` now | 18/18 (2 reps) | $0.35 | 14/14 | $0.78 |

What went, and why:

- The plan file `/check` wrote by default, and loading the `plan` skill to write it.
  In 9 of the 25 runs here the write was refused and the findings came back in the
  reply anyway. `--plan` still writes one.
- The `verifier` pass over every finding. A regression test that fails for the
  finding's own reason is stronger evidence and has to be written anyway.
- `checker` agents over a diff the session did not write, below about 2,000 lines.

What stayed is what these fixtures **cannot** measure. In every case here the
reviewer did not write the code. In real use it usually did, so both skills
still hand the session's own code, and its own fixes, to a fresh `checker`.
Nothing here shows that this helps. Every arm also found every bug, so the cases no
longer separate good reviews from very good ones: a new case should be one that
`BARE` misses.

Two notes on the numbers. The small-case runs of `/check-iterate` now used
`--max-loops 3`, and 7 of all 24 runs took the third pass. The four cases where that
happened were run again at the default of 2 (8 runs, 18/18 fixed), and the
`orders-release` figure is from those. And the grader first scored 17/21 for `/check` before and 31/32 for `/check` now. Reading
the replies showed every bug reported in both: one reply used a numbered list the
grader does not read, and one cited the line where the default list is mutated
instead of the line that declares it. The second is now an accepted location for
that case.

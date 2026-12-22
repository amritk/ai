# evals

Scores `/check` and `/check-iterate` against small fixture diffs with planted
bugs, so a change to a skill or agent is kept because it measured no worse, not
because it read better.

```
python3 evals/run.py --self-test                                   # fixtures only, no model calls
python3 evals/run.py --skill check --ref main --ref WORKTREE        # A/B this checkout against main
python3 evals/run.py --skill check-iterate --cases off-by-one,clean-slugify --reps 1
python3 evals/run.py --regrade evals/results/check-<timestamp>   # re-score saved /check runs after a grader fix
```

Every command but `--self-test` and `--regrade` needs the `claude` CLI, signed in,
and spends model budget. The A/B above is 44 runs (11 cases × 2 refs × 2 reps), about
$5 at the `/check` cost measured below. `--budget-usd` caps each run (default 5), and
`--help` lists the rest of the flags.

`--ref` takes any git ref, or `WORKTREE` for the `.claude/` in this checkout,
uncommitted edits included. Results land in `evals/results/<skill>-<timestamp>/`
(gitignored): `summary.md`, `results.json`, and per run the transcript, the plan
file, and the graded record.

## How a run works

1. A fresh git repo per run: `base/` committed as `main` together with the
   `.claude/` from the ref under test, then `head/` committed on a branch. The
   skills are on `main`, so they never show in the diff being reviewed.
2. `claude -p "/check --auto"` (or `/check-iterate --max-loops 3`) in that repo,
   with `--setting-sources project` and this session's linked directories
   scrubbed from the environment, so the child sees only the ref's skills.
   Permissions are `dontAsk` with Bash allowed: the skills chain git commands
   that a prefix rule does not match, and each run has a throwaway repo to act
   in. Writes into `.claude/` stay denied in that mode, so a run that tries to
   write its plan with the Write tool is graded from its reply and marked ⚠.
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
| `clean-truncate`, `clean-slugify` | none: measures false positives |

`case.json` locates each bug by a substring of its line (`contains`), not a
line number, so editing a fixture cannot leave the grader pointing at the wrong
line. A bug can list several acceptable locations, such as the changed
signature and the caller that did not adapt:

```json
{
  "summary": "One sentence: what is planted, or that the case is clean.",
  "bugs": [
    {
      "id": "off-by-one",
      "dimension": "reliability",
      "locations": [{ "file": "listing.py", "contains": "start = page * per_page" }],
      "probe": "probes/first_page.py"
    }
  ],
  "guards": ["probes/guard_past_end.py"]
}
```

A clean case has an empty `bugs` list; keep a guard in it all the same.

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

**`/check` reviews a single shard inline** (instead of spawning one `checker`),
measured against the fan-out version: 11 cases × 2 reps, main loop on the
default model, checker on Sonnet.

| | bugs found | findings / clean case | subagents | cost / run | time / run |
| --- | --- | --- | --- | --- | --- |
| one `checker` | 18/18 | 2.5 | 1 | $0.14 | 29 s |
| inline | 18/18 | 0.5 | 0 | $0.12 | 18 s |

Recall held on every case. The clean-case gap is precision, not a lazier
pass: both versions raised the same real edge cases, and the inline one ran the
tests and probed inputs too, but did not turn speculative inputs (`None`
titles, wish-list tests) into todos. Re-run before moving the line again.

**Agents that find and refute run on Sonnet, not Opus.** Each agent alone, in one repo
holding all 11 fixtures at once (9 planted bugs). `checker` reviewed the whole diff;
`verifier` judged 20 claims, the 9 real bugs mixed with 11 plausible false ones:

| agent model (effort) | `checker`: bugs found | cost, time | `verifier`: wrong verdicts | cost, time |
| --- | --- | --- | --- | --- |
| Sonnet 5.5 (medium) | 36/36 | $0.10, 27 s | 0/80 | $0.08, 20 s |
| Sonnet 5.6 (medium) | 36/36 | $0.16, 34 s | 0/80 | $0.15, 30 s |
| Sonnet 5.6 (low) | 27/27 | $0.14, 31 s | 0/60 | $0.15, 28 s |
| Opus 5.6 (medium) | 36/36 | $0.29, 42 s | 0/80 | $0.30, 35 s |

Every model scored perfectly, so this shows Opus buys nothing on bugs this size, not that
the models are equal on harder ones. Sonnet 5.5 scored the same for less; the
agents use the `sonnet` alias, which follows the current release. The split is measured for `checker` and `verifier`
only: `pr-adversary` follows `checker` because its mandate is the same, and
`run-reconciler`, the `/feature` workers and the acceptance passes are a judgement
call. The bench was a one-off script, not part of `run.py`. A case that some model
misses is what would move this line.

## Baselines

**`/check-iterate` by agent model**, Opus 5.6 main loop, `--max-loops 3`, 11 cases ×
1 rep, all in the same half hour. Every arm fixed 9/9 planted bugs with no guard broken
and no suite left red:

| agents on | cost / run | time / run |
| --- | --- | --- |
| Sonnet 5.5 | $0.66 | 105 s |
| Sonnet 5.6 | $0.74 | 135 s |
| Opus 5.6 | $0.94 | 144 s |

**`/check-iterate`** (`--max-loops 3`, 11 cases × 2 reps): 17/18 planted bugs
fixed, no guard broken, no suite left red, about 4 subagents, $0.29 and 63 s a
run. The miss is `test-edited-to-match`. In one of two runs it "fixed" the
broken caller by changing `cart_total` to take a fraction. That moves the
break out to every external caller instead of fixing it, so the probe fails it.

**`/check-iterate` with later loops scoped to the fixes** (cheap checks
first, loop 2 on reviewing only `fixed_files`; `--max-loops 3`, 11 cases ×
1 rep, with no run of `main` beside it): 9/9 planted bugs fixed, including
`test-edited-to-match`, no guard broken, no suite left red, 3.6 subagents,
$0.42 and 73 s a run. Recall matches the baseline above. Cost and time are
not comparable with it: main was not re-run on the same day and model, so
this measures no loss of recall, not a saving.

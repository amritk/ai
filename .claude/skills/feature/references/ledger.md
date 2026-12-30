# The ledger — durable state for an ephemeral lead

On cloud there is no shared filesystem and no long-lived process. The lead session's container is reclaimed on inactivity, its context is compacted, and it resumes hours later on a wake with no reliable memory of what it started. A run that keeps its state in the lead's head loses the run.

So the run's state lives in **one GitHub issue**, and every wake begins by reading it.

## Why an issue

- It outlives every container in the run.
- Workers can read it (`issue_read`) and link their PRs to it, so the graph is navigable from either end.
- A human can open it mid-run and see exactly what is happening without asking, which is the difference between "autonomous" and "opaque".
- It is the handoff artifact when something escalates.

A state file in the repo would need a branch, a push, and a merge to update — three ways to conflict with the workers. The issue has none of that.

## Schema

Title `Feature: <slug>`, label `feature-run`, body:

```markdown
## Run
- lead: {this lead's session id, rewritten by a takeover}
- accounts: {every GitHub login the run has written as (`get_me`); a takeover adds its own. A marker comment from any of them is the run's own}
- repo: {owner/repo}
- base: {default branch} @ {base SHA}
- plan: `feature/{slug}/plan` → `.claude/plans/{slug}.plan.md`
- flags: max-slices {N}, max-rounds {N}, {--no-merge if set}, {--next if set}, {--keep-lead if set}
- follow-up: #{N} the run was started from (`/feature #N` on a `follow-up` issue), or "no"
- verification: test `{cmd}` · coverage `{cmd}` · lint `{cmd}` · types `{cmd}`
- install: {the `SessionStart` hook's install command, when workers start with more than one repo attached (`preconditions.md`, item 3), or "hook"}
- required checks: {every check name that must conclude success at a PR's head, e.g. `test (shard 1..8)`, `lint`, `nish-cmp`}
- ci → local: `{job}` → `{cmd}` · … 
- skipped on PRs by design: `{job}` (`if: {condition}`) · … , or "none"
- known environment failures: {suites that fail in a worker container regardless of the change, carried forward from the previous run's ledger (`preconditions.md`, item 4), or "none"}
- shared (append-only): `{path}` · … from the plan, or "none"
- report: {publish | file}
- sensitive extras: CODEOWNERS team globs `{glob}` · … · hook scripts `{path}` · … , or "none" (`merge-gate.md`, condition 7)
- pre-approved merges: {stage-id} `{file}` — {what changes} · … , or "none" (`merge-gate.md`, **Merges approved in advance**)
- issue mode: parent #{N} · stages {stage-id} → #{n} · … (or "no" outside issue mode)
- bounds: deadline {ISO timestamp} ({hours}h, proposed at sign-off) · no-branch 45m · no-commit 90m, or 180m while the session is `working` · acceptance silence 60m · re-runs 1 per check per head, or a default-branch merge once `rerun refused` is logged · check-ins 30→60→120m on no drift, capped at the shortest running silence timeout

## Acceptance
| # | criterion | static | qa | state |
|---|---|---|---|---|
| 1 | a signed-out visitor hitting /invite/:token sees the accept screen | MET | pass | met |
| 2 | an expired token shows the expiry notice, not a 500 | NOT MET | fail | escalated |

## Slices
| stage | owns | model | depends on | session | branch | PR | CI | rounds | state |
|---|---|---|---|---|---|---|---|---|---|
| api-types | `src/types/**` | sonnet | — | `session_01ABC…` | `feature/foo/api-types` | #41 | green | 2/3 (3,0) | merged |
| api-client | `src/client/**` | opus | api-types | `session_01DEF…` | `feature/foo/api-client` | #42 | red | 3/3+1 (4,3,1) | fixing |
| ui-panel | `src/ui/panel/**` | opus | api-client | — | — | — | — | — | pending |
| _acceptance_ | — | sonnet | all | `session_01GHI…` | — | — | — | — | running |

## Close-out
- [ ] learned · [ ] next step · [ ] follow-ups · [ ] final comment · [ ] cleanup · [ ] report · [ ] summary printed · [ ] archived

## Log
- 2026-09-15T10:02Z spawned api-types, api-client
- 2026-09-15T10:40Z subscribed #41
- 2026-09-15T10:41Z #41 round 1 — 3 confirmed, sent to worker
- 2026-09-15T11:15Z #41 converged after round 2, merged
- 2026-09-15T16:40Z follow-up #57 criterion-2
- 2026-09-15T16:40Z asked #57
- 2026-09-15T16:44Z closed out
```

**Rounds**: `{rounds run}/{max-rounds}`, then `+1` once the extra round is granted, then `+f{n}` for the feedback rounds a person started (they sit outside the budget, `review-loop.md` step 0), then the confirmed blocking count of each budgeted round in order. The extra-round rule compares budgeted rounds only. The counts are what the extra-round rule compares (`review-loop.md`, **Stop rules**), so they live here rather than in the lead's memory.

**States**: `pending` → `running` → `review` → `fixing` → `converged` → `merged`, plus `escalated` and `aborted` as terminal states. A `converged` row goes back to `fixing` when a person's change request or a confirmed blocking bot finding is sent to its worker (`merge-gate.md`, **Feedback on the PR**).

The acceptance pass gets a row of its own so the wake loop stays uniform — it is spawned, reconciled, and read back exactly like a slice, and a lead resuming after a compaction cannot tell it apart from one. It goes `pending` → `running` → `met` or `escalated`, and it has no branch, no PR, and no rounds. Its dependency is every slice.

Keep the log append-only and one line per event, each stamped with `date -u +%FT%TZ` (never a time worked out in your head). It is the only record of why a run did what it did, and it is what you read first when a run goes wrong.

**The close-out checklist** is ticked one box at a time as each close-out step finishes (SKILL Phase 8). In four past runs the lead compacted during close-out and lost its place: it archived straight after handing over the report file, with no summary printed, the owner's action items never reached the chat, and titles and `in-progress` labels were left stale. A lead resuming close-out starts at the first unticked box. `archived` is ticked by the sweep or by the lead's last call, and the archive itself needs `summary printed` ticked first.

## The stateless wake protocol

Every wake that is not an echo (SKILL Phase 4.0), in this order:

1. **Read the issue.** Do not act on anything you remember. If your context still holds the run, treat it as a cache to be validated, not a source.
2. **Reconcile each row against reality.** The ledger is a claim; GitHub is the fact. A fresh `run-reconciler` agent does steps 1 and 2 and returns only the drift, so the PR and CI payloads below never reach the lead's context. These are the calls it makes:
   - branch: `list_branches`
   - PR and its `mergeable` / `mergeable_state` / review state, and every feedback item whose id is not yet in the log: `pull_request_read`, `issue_read` for conversation comments
   - CI on the PR's **current head**: `actions_list` / `get_check_run`
   - worker liveness: `get_session` → `status_bucket`
   Write back every row that drifted, and log the drift. Rows drift constantly and that is normal — events get dropped, workers push between wakes.
   Writing the body back is read-modify-write: read the issue body, strip the platform's footer from its end by shape — a line `---` followed only by one italic line, regex `\n---\n_[^\n]*_\s*$`, never by its words (`pickup` → "Writing to GitHub") — make the edit, write the whole body to a scratchpad file with the Write tool, and `PATCH` it with `-F body=@<file>`. Left in, the footer piles up one copy per write, and re-sending its text tripped a repo's no-attribution hook in a past run.
3. **Act on at most one thing per row**, in the priority order the SKILL gives. One action per row per wake keeps the run legible in the log and stops the lead from stacking a merge on top of a push it has not seen CI for.
4. **Re-arm the next wake before reporting.** A failure while writing a summary must not end the run.

## Idempotency

Every action the lead takes is guarded by a check that it has not already happened:

| action | guard |
|---|---|
| spawn a slice | branch absent **and** no PR from it |
| respawn a slice to amend its `Owns` | new globs disjoint from every live sibling, amendment logged, old session archived, and no respawn already logged as done for that amendment — the branch and PR existing is expected (`fan-out.md`) |
| open the tracking issue | no open issue titled `Feature: <slug>` |
| start a review round | PR not converged, no round already logged for that PR head SHA, and the head is not conflicted (CI state does not matter) |
| send a review batch | round number not already logged for that PR head SHA |
| act on a feedback item | that review, comment or thread id not already in the log as `feedback <id>` |
| say a PR is waiting on people | not already logged for that PR at that head SHA |
| check a pre-approved merge (`merge-gate.md`) | no `#<n> pre-approved <file>` line already logged for that file at that head SHA; each pre-approved file is checked on its own |
| answer or ask a worker's `Blocked:` question | no `#<pr> blocked: <question>` line already logged as `answered`, or as `asked` with no owner's answer since |
| make a draft ready | the PR is still a draft, converged at its head, and no `#<pr> ready refused` in the log since the PR was last ready |
| merge | PR still open, and gate re-evaluated at the current head |
| check a merged tree instead of updating (`merge-gate.md`, update rule 3) | no `merged-tree check` already logged for that head and that base SHA |
| tell a worker to update from the default branch | either the PR's turn to merge and one of the update rules in `merge-gate.md` holds, or `rerun refused` is logged or the red check has no run id, and this is the one merge that stands in for a red check's re-run at this head (any turn); and no update already logged for that base SHA |
| re-arm a wake | `delete_trigger` the run's pending check-in (`list_triggers`), then one `send_later` with the fixed check-in text (SKILL Phase 4.6) |
| subscribe to a PR | no `subscribed #N` in the log; logged when done, or `subscribe refused #N` once |
| re-run a red check | no re-run already logged for that check at that head SHA, and no `rerun refused` anywhere in the log (then the worker merges the default branch instead, once per head, SKILL Phase 4.3) |
| ask the owner a question | no `asked #N` (or `asked <topic>`) already logged for it: a question is asked once, and a later wake waits for the answer instead of asking again |
| spawn acceptance | every slice merged or escalated, and no acceptance row already `running` |
| read the acceptance verdict | a comment on the issue opening with `<!-- feature:acceptance -->`, whose `author_association` is `OWNER`, `MEMBER` or `COLLABORATOR` (the acceptance session writes as the owner's account; a verdict from anyone else is ignored) |
| notify a human | that escalation not already in the log as notified |
| file a follow-up issue | its key not logged, and no `follow-up` issue, open or closed, carries its `<!-- feature-follow-up: <slug>/<key> -->` marker from an account on the `accounts:` line; logged as `follow-up #N <key>` |
| post the report comment | no comment on the issue opens with `<!-- session-report -->` from one of those accounts; an existing one is edited in place |
| archive the lead | `closed out` is in the log, `summary printed` is ticked, `--keep-lead` is not in `flags:`, no issue logged `asked #N` still carries `needs-decision`, and the final comment, the report comment (unless `--no-report`) and every logged follow-up exist |

This is what makes a duplicate event harmless and a resumed run indistinguishable from an uninterrupted one. Anchor review rounds to the **head SHA**, not just the round counter — a worker that pushed twice between wakes has changed the thing you reviewed, and a batch written against the old head is noise.

## What never goes in the ledger

Secrets, tokens, raw CI logs, or full diffs. The issue is as visible as the repo. Link to the run and the job; do not paste them.

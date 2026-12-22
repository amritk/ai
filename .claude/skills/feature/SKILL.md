---
name: feature
description: Drive work from requirements to merged pull requests autonomously on Claude Code cloud — plan it, fan the plan's stages out to one cloud session per PR, review each PR with fresh-context adversarial rounds, merge once the gate passes, and check the merged result against the acceptance criteria before calling it done. Use when asked to "build this feature", "ship this", "run /feature", "build and merge this autonomously", to take an accepted plan all the way to main without supervision, or to build a GitHub parent issue whose sub-issues are its stages ("/feature #123", "/feature --next" to claim the next plan from the Roadmap issue, approving it with the owner first if it is still in the backlog). Spawns sibling cloud sessions and merges PRs, so it stops for plan acceptance first, unless the plan was already approved.
argument-hint: "[requirements | plan slug | #issue | --next] [--max-runs N] [--dry-run] [--max-slices N] [--max-rounds N] [--deadline <duration>] [--no-merge] [--no-qa] [--no-report] [--keep-lead] [--status <slug>] [--abort <slug>]"
allowed-tools:
  - Read
  - Write
  - Edit
  - Grep
  - Glob
  - Agent
  - AskUserQuestion
  - PushNotification
  - ToolSearch
  - ListAgents
  - SendMessage
  - Skill
  - Bash(gh api:*)
  - Bash(date -u:*)
  - mcp__Claude_Code_Remote__create_session
  - mcp__claude-code-remote__create_session
  - mcp__Claude_Code_Remote__get_session
  - mcp__claude-code-remote__get_session
  - mcp__Claude_Code_Remote__list_environments
  - mcp__claude-code-remote__list_environments
  - mcp__Claude_Code_Remote__add_repo
  - mcp__claude-code-remote__add_repo
  - mcp__Claude_Code_Remote__set_session_tags
  - mcp__claude-code-remote__set_session_tags
  - mcp__Claude_Code_Remote__set_session_title
  - mcp__claude-code-remote__set_session_title
  - mcp__Claude_Code_Remote__interrupt_session
  - mcp__claude-code-remote__interrupt_session
  - mcp__Claude_Code_Remote__archive_session
  - mcp__claude-code-remote__archive_session
  - mcp__Claude_Code_Remote__unarchive_session
  - mcp__claude-code-remote__unarchive_session
  - mcp__Claude_Code_Remote__send_later
  - mcp__claude-code-remote__send_later
  - mcp__Claude_Code_Remote__create_trigger
  - mcp__claude-code-remote__create_trigger
  - mcp__Claude_Code_Remote__list_triggers
  - mcp__claude-code-remote__list_triggers
  - mcp__Claude_Code_Remote__delete_trigger
  - mcp__claude-code-remote__delete_trigger
  - mcp__Claude_Code_Remote__update_trigger
  - mcp__claude-code-remote__update_trigger
  - mcp__Claude_Code_Remote__subscribe_pr_activity
  - mcp__claude-code-remote__subscribe_pr_activity
  - mcp__Claude_Code_Remote__unsubscribe_pr_activity
  - mcp__claude-code-remote__unsubscribe_pr_activity
  - mcp__Claude_Code_Remote__send_message
  - mcp__claude-code-remote__send_message
  - Bash(git status:*)
  - Bash(git diff:*)
  - Bash(git log:*)
  - Bash(git show:*)
  - Bash(git add:*)
  - Bash(git commit:*)
  - Bash(git push:*)
  - Bash(git fetch:*)
  - Bash(git checkout:*)
  - Bash(git rev-parse:*)
  - Bash(git merge-base:*)
  - Bash(git remote:*)
---

# feature

Requirements in, merged PRs out, on **Claude Code cloud**. One lead session plans the work and never writes code; each stage of the plan becomes one sibling cloud session, one branch, one PR; each PR is reviewed by fresh-context adversarial rounds and merged by the lead when the gate passes. Then the run checks whether what merged is what was asked for.

Invoke with `/feature [requirements | plan slug | #issue | --next] [flags]`.

**Arguments** (from `$ARGUMENTS`):

- First non-flag token: a plan slug/path (`.claude/plans/<slug>.plan.md`) to execute, a parent issue (`#123` or its URL) to build in **issue mode**, or free-text requirements to plan from. Free text means Phase 1 runs; a slug means it is skipped; an issue runs Phase 1 in issue mode (see **Issue mode**).
- `--next`: claim the next parent issue from the Roadmap issue, `ready` or backlog, and run it in issue mode; a backlog parent is approved with the owner first. With nothing to take, report what is waiting and stop.
- `--max-runs N`: optional, no default. With `--next`, report and stop without claiming when N parents already have a **live** run (`references/issue-mode.md`, step 1). Without it, `--next` claims however many runs are in flight: how many to run is the owner's call.
- `--dry-run`: plan, slice, and print the fan-out table — spawn nothing, open nothing, merge nothing.
- `--max-slices N`: concurrent cloud sessions (default **4**).
- `--max-rounds N`: adversarial review rounds per PR (default **3**). Only blocking findings open a round, so a PR still finding blocking problems after three is one a human should look at. One extra round is allowed, once per PR, when the last round confirmed fewer blocking findings than the round before it (`references/review-loop.md`).
- `--deadline <duration>`: wall-clock ceiling for the whole run. Without it, sign-off proposes one from the critical path (Phase 1.6). At the deadline the lead stops spawning, finishes the rounds already in flight, merges what has converged and passes its gate, escalates the rest, and closes out. A run with no deadline does not fail, it just never admits it has.
- `--no-merge`: run everything up to the merge gate, then stop with PRs green and report. Acceptance does not run — nothing merged — and the report says the criteria were never checked. Use this the first few times against a new repo.
- `--no-qa`: skip the dynamic half of acceptance. The static pass still runs, and the report says the feature was never exercised. Use it for a repo with nothing to run, not to save time.
- `--no-report`: skip the `session-report` write-up at close-out. The tracking issue and the terminal summary are still written. Whether a report is *published* or only handed over as a file is asked once, at sign-off.
- `--keep-lead`: do not archive the lead at the end of close-out. Everything the run knows is on GitHub either way; keep the lead only to go on talking to it.
- `--status <slug>`: read the ledger for an existing run and report; change nothing.
- `--abort <slug>`: stop a run — see **Aborting**.

**Adopting existing work.** `/feature this`, or a slug, on a branch or PR this session already built: write a one-stage plan of what it does, with criteria, and take sign-off as Phase 1 says. The existing branch and PR become that stage's ledger row (its branch column names the existing branch), so the run reviews, gates, merges and accepts it like any other. Spawn a worker on it — `source_revision` and `outcome_branch` that branch — only when a round confirms something to fix.

## What this skill assumes

- **Cloud, not a laptop.** Every worker is a separate session with its own container and its own fresh clone. There is no shared filesystem and no worktree; the lead cannot see a worker's files and a worker cannot see the lead's. Everything that has to cross that boundary crosses through **git and GitHub** — see `references/ledger.md`.
- **GitHub is `gh api`.** The GitHub MCP tools are not there in cloud. Operation names in this skill (`issue_read`, `pull_request_read`, `list_branches`, …) name the REST calls in `references/github-api.md`; the general rules are `pickup` → "Writing to GitHub".
- **The lead does not write code.** It plans, spawns, reviews, merges, and reports. If the lead finds itself editing a source file, the slicing was wrong — respawn the slice instead.
- **Autonomous merge is the default outcome, not a licence.** The only human gate is plan acceptance in Phase 1. Everything after it must be gated by machine-checkable facts, which is what `references/merge-gate.md` exists to enumerate.
- **Agent types.** If the plugin's `run-reconciler`, `pr-adversary` or `verifier` agent type is missing, spawn `general-purpose` with `model: "sonnet"` and that agent file's body as the prompt, read from `.claude/agents/<name>.md` in the amritk/ai checkout (`add_repo` it if the session has none).

## Which file to read when

SKILL.md is the core, and every wake loads it. Read a reference only in the phase that needs it. **After a compaction, re-read SKILL.md and only the reference for the current phase** (the ledger's rows and close-out checklist say which): leads that reloaded everything compacted again within minutes and lost their close-out.

| when | read |
|---|---|
| any GitHub call | `references/github-api.md` |
| Phase 0, before anything else | `references/preconditions.md` |
| `#N`, `--next`, a takeover, the sweep, asking the owner | `references/issue-mode.md` |
| Phase 1 slicing and pre-flight; Phase 3 spawning; messaging a worker; a dead worker; amending `Owns` | `references/fan-out.md` |
| opening or writing the ledger; any idempotency guard | `references/ledger.md` |
| naming a session | `references/session-titles.md` |
| Phase 5, a review round | `references/review-loop.md` |
| Phase 6, the gate, feedback on a PR, escalating | `references/merge-gate.md` |
| Phase 1 criteria; Phase 7 | `references/acceptance.md` |
| Phase 8 and the final summary | `references/close-out.md` |
| why the skill is shaped this way | `references/design-notes.md` |

---

## Issue mode

A parent issue labelled `plan` whose sub-issues are the stages is built as one run (`/feature #N`, or `--next` to take the next one from the `roadmap` issue). The claim, the stages, how a backlog parent is approved with the owner as this run's sign-off while a `ready` parent runs without the stop, the status comment, assignees, the issue-mode close-out, how a stale run is taken over, how a question is put to the owner, and the sweep of finished runs are all in `references/issue-mode.md`. Read it before Phase 0 in issue mode.

---

## Phase 0: Preconditions

Check every item in `references/preconditions.md` before touching anything ("Phase 0.N" elsewhere means its item N); any failure stops the run with its remedy, never "proceed anyway". What they establish goes into the ledger: the repo, the accounts, who may merge, the sensitive extras, the verification commands and the CI job → local command table, the generated globs, the jobs a PR never runs, the known environment failures (carried forward from the previous run and checked on the base SHA), the permission mode, the skills and agent types available, that no run is already in flight, and how acceptance will exercise the result.

---

## Phase 1: Plan, and stop for sign-off

Skip if a plan slug was given and its file already exists; a run that skips sign-off without `--deadline` takes the deadline sign-off would have proposed (about 2–3h per stage on the critical path, never below 8h), so no run is unbounded. In issue mode, a `ready` parent runs the refinement and skips the stop, and a backlog parent's approval with the owner is the stop.

1. Draft the plan with the **`plan` skill**, into `.claude/plans/<slug>.plan.md`, in the **staged** frontmatter schema. **One stage = one worker = one branch = one PR**, so the stage boundaries *are* the PR boundaries.
2. Slice for parallelism and against conflict (`references/fan-out.md` → **Slicing rules**). Every stage needs a `goal`, a `verification` line that is a runnable command, and an `Owns:` line of file globs; concurrent stages have disjoint `Owns`. Files every stage only appends to go on one plan-level `Shared (append-only):` list. A purely mechanical stage may carry `Model: sonnet`.
3. Order stages by dependency. A stage that must land before another is a **merge-order edge**; it blocks the merge, not necessarily the development.
4. **Pre-flight the slicing** (`references/fan-out.md` → **Pre-flight**): complete stages, resolving globs, disjoint concurrent stages, every needed file owned, every file that pins or enumerates an owned file owned with it, an acyclic graph. Fix failures in the plan and re-run it. Flag at sign-off, next to the stage (in issue mode, in the refined stage-table comment), every stage whose `Owns` matches a sensitive path (`references/merge-gate.md`, condition 7): it ends as a reviewed PR escalated with `sensitive paths: awaiting human merge`, the expected outcome, not a failure. Flag shared numbered registries too. Then review the plan as the `plan` skill's **Review the draft** says, with the requirements as the brief, and re-run the pre-flight if the fixes touched a stage's `Owns`. The review runs here, once the plan is sliced, not when the `plan` skill drafts it in step 1.
5. **Write the acceptance criteria** — numbered, observable, derived from the requirements and not from the stages, with a screenshot quality bar for visual work (`references/acceptance.md`). Written now, before any code exists, so they cannot be written to match what was built.
6. Present the plan **and the criteria** and **stop**. This is the one human gate in the run: `AskUserQuestion` for sign-off, an edit, or a cancel. In the same call ask whether merging needs a human (Phase 0), whether the report is published as an artifact or handed over as a file (default: file), and propose the deadline: about 2–3 hours per stage on the critical path (the longest chain of merge-order edges), never below 8 hours, instead of a flat figure. Record the answers in the ledger. Spawn nothing until the plan is accepted.

With `--dry-run`, print the fan-out table (slice, branch, owns, model, depends-on, verification command), the pre-flight result, and the criteria — then stop here.

---

## Phase 2: Publish the plan and open the ledger

Workers clone the default branch into empty containers, so the plan must exist on the remote before anyone spawns.

1. Commit the plan file and push it to `feature/<slug>/plan`. Do not merge it and do not push to the default branch. Every commit, comment, review and message the run writes follows `pickup` → "Writing to GitHub": the repo's `CLAUDE.md` decides attribution (where it forbids it, none at all, and never the footer's text in a command), and bodies go through a file with `-F body=@<file>`.
2. Open the tracking issue — title `Feature: <slug>`, label `feature-run` — with the ledger from `references/ledger.md`, one row per slice, all `pending`. Lock it (`pickup` → "Locked issues"). **The issue is the run's only durable state.**
3. Record in it everything `references/ledger.md` → **Schema** lists: Phase 0's findings, the sign-off answers, the flags, the budgets, the bounds, the shared files, the accounts, the close-out checklist, and the acceptance criteria as their own table.
4. **Rename the lead session** with the run tag, the section of work and its stages (`references/session-titles.md`).

---

## Phase 3: Fan out

Follow `references/fan-out.md` exactly. In summary: take the next slices whose dependencies do not block development, up to `--max-slices`; **check first, spawn second** (an existing branch or PR means the slice already runs); `create_session` per slice with the brief as `prompt` and the standing rules as `append_system_prompt`, both rendered from the templates, never freehand, plus `source_url`, `source_revision`, `outcome_branch` `feature/<slug>/<stage-id>`, `model`, the title and tags; write each session id into the ledger before the next spawn; subscribe to each PR when it appears and log it; arm the first check-in at 30 minutes.

---

## Phase 4: The wake loop

Every wake — a PR event, a scheduled check-in, a worker message, a failure notice — runs the same stateless cycle. **Never trust context; re-derive.** Every wake also re-reads the lead's whole context, so a wake that changes nothing still costs a full read; the cycle keeps those to one short call.

0. **Drop echoes first.** When every event in the wake is the lead's own action coming back — `review_comment.created` or `review.submitted` for a review the lead just posted, `subscription.created`, `pr.closed` for a PR the lead just merged, a CI run starting, a worker's `pushed <sha>` for a head that already has a round logged — end the turn with one line. Do not reconcile, reply or re-arm. Only an event someone else caused runs the cycle below.

   **Red results wait for the head's check suites to complete.** A PR's checks fail one at a time, each its own event, and every wake re-reads the lead's whole context. A red result on a head whose check suites are still running is an echo; act once, when they complete, with every failure in one batch. Any CI event on a head that is no longer the PR's head is an echo too.

1. **Collect state.** Spawn one fresh `subagent_type: "run-reconciler"` agent with `owner/repo` and the issue number — and, when one PR's event caused the wake, that PR's stage id, so it checks only that row. A scheduled check-in checks every row, and also lists the run's open PRs with no `subscribed` line in the log: subscribe to each it names, whatever any worker did or did not say. Act on its table, not raw API reads: PR and CI payloads in the lead's context are paid for on every later wake. The gate's read before a merge is the reconciler too, in `gate` mode. Fetch a raw payload yourself only when the action needs it (job logs for a worker, into a file). Anything reported `unknown` gets a direct read, never a guess.
2. **Write back** every drifted row to the ledger and log the drift, each line stamped with `date -u +%FT%TZ`. Writing the body is read-modify-write with the platform footer stripped (`references/ledger.md`). The ledger, not memory, is the state.
3. **Act on exactly one thing per row**, in this priority order:
   - Worker `failed`, or silent past a timeout in `references/fan-out.md` (a session `get_session` cannot find is not working) → respawn once, escalate on the second failure.
   - PR body opens `Blocked:` (a file outside its `Owns`) → amend-respawn (`references/fan-out.md` → **Amending a slice's Owns**). Never a message: a message cannot widen standing rule 3.
   - PR conflicted → hand it back to the worker with the update template. The lead never resolves conflicts and never pushes to a worker's branch.
   - Feedback from people not yet in the log, or a bot's on a converged PR → as `references/merge-gate.md` → **Feedback on the PR** says: people's change requests go to the worker together, a person's question or hold escalates the slice, a bot's comment is verified first. A bot's comment on a PR still in review waits for the next round.
   - PR not converged, and no round logged for its head → start the next round now, whatever CI says (`references/review-loop.md`). Review and CI run at the same time.
   - PR converged, and its new head changes non-generated source with no delta pass logged → one delta `pr-adversary` + `verifier` pass, outside the round budget (`references/review-loop.md`, step 0). Never merge such a head on your own reading.
   - PR red, its suites complete → read the job logs. A check's first failure at this head that the log does not tie to code the slice changes is re-run; every other failure goes to the worker with the logs, in the round's batch if a round on this head is running, else in the red-CI template. Never skip, disable or quarantine a test, and never relax a coverage threshold; a diff that edits coverage config is a blocking finding. "Flake" is a policy, not a hunch: **one** re-run per failing check per head SHA, logged; a check that fails twice at one head is real and goes to the worker. Re-run it yourself, without asking (`pickup` → "Writing to GitHub", rule 6), and log each check the call covers. A check from an app with no run id is not re-run but gets the replacement below directly. If a re-run is refused for lack of permission, log `rerun refused` once, name the missing permission in the close-out action items, and from then on every re-run is replaced by the worker merging the default branch once (the update template; that push is the re-run). That merge is allowed at any place in the merge order, because it stands in for a re-run, not for an update before merging. If the branch already holds the default branch's head, the merge pushes nothing and CI does not run: log it, and the check goes to the owner as an action item ("re-run <check> on #<n>") instead. A check red on the default branch too is not this slice's: log it, file its follow-up (`references/merge-gate.md`), and let the gate hold the PR until the default branch goes green on it, which is itself a reason to update.
   - PR converged and CI pending → nothing to do; the CI result wakes the lead.
   - PR converged and green → evaluate the merge gate (`references/merge-gate.md`). Non-blocking findings held at convergence never cause a push of their own: a push cancels the CI the head already passed.

   The lead sends a worker only the templates in `references/fan-out.md` → **Messages to a worker**, each ending "No reply needed: your push is the signal." It never asks a worker for a message standing rule 5 does not list. A failed send is logged once and not retried (`pickup` → "Other sessions"). A question the run already asked the owner (logged `asked`) is never asked again on a later wake.
4. **Advance the fan-out** — spawn any slice a merge just unblocked, within `--max-slices`. If a stage merged or escalated, rewrite the lead's title with its new mark (`references/session-titles.md`).
5. **Check the clock.** Past the deadline, stop spawning and stop starting new rounds: let the rounds in flight finish, merge whatever passes its gate, escalate every row that is not `merged`, and close out. The deadline bounds the run, not the work already done — it never abandons an open PR without escalating it, and it never rushes a merge. A converged PR may still finish an update-before-merge and merge on its gate, because the instruction to merge on green still stands; the updated head opens no round. One that has not converged is escalated. Under `--no-merge` nothing merges either way. The acceptance spawn is exempt (`references/acceptance.md`). Log the decision, with the deadline and the PR's state.
6. **Re-arm** the next wake, before reporting, so a failure in reporting cannot end the run: `delete_trigger` the run's pending check-in, then one `send_later` with the same fixed text every time — `Check-in for /feature run <slug>, tracking issue #<n> on <owner/repo>: run the Phase 4 wake cycle.` — never a prompt written for the moment. PR events and worker messages wake the lead on their own, so the check-in is only a safety net for silence, and it backs off: **30 → 60 → 120 minutes** across check-ins whose reconcile found no drift, back to 30 on any drift, capped at the shortest silence timeout still running, and held at 30 while any PR's subscription was refused. One check-in pending at a time.
7. **End the wake with one line** naming what the run now waits on: `waiting on: #41 CI, #42 round 2 (worker), acceptance verdict`.

The loop ends when every slice is merged or escalated and the acceptance row has resolved. Then close out.

---

## Phase 5: Review

Per `references/review-loop.md`, with the split `/check-iterate` uses: `pr-adversary` collects, `verifier` refutes. A round starts as soon as a new head appears, while CI runs; each round is a **new** `pr-adversary` reading a diff file the lead wrote once (from round 2, the delta since the last reviewed head plus the blocking findings the worker was asked to fix); every finding has to survive a `verifier`; confirmed findings go over as **one batch per round**. **Only blocking findings open a round.** Non-blocking ones ride with a blocking batch or a message the head needs anyway, else wait for the close-out follow-ups. The platform's footer and a renumbered shared id are never findings. Zero confirmed blocking findings is convergence; `--max-rounds` exhausted with blocking findings open (and no extra round earned) is an escalation, never a merge.

---

## Phase 6: Merge

Per `references/merge-gate.md`: in dependency order, one at a time, re-checking the gate at each PR's current head. A converged PR merges at its head on the CI that ran there; it updates from the default branch first only when an update rule holds (GitHub requires it, a dependency merged after its base, it changes a generated file, or the default branch has since gone green on a check red here). Never update a PR ahead of its turn. If CI on the default branch goes red after one of this run's merges, merge nothing more and escalate. A conflicted PR goes back to its worker whatever its place in the order.

---

## Phase 7: Acceptance

Per `references/acceptance.md`, once every slice is merged or escalated and **before anything is reported as finished**: a **static** pass (one fresh `Agent` rules MET, PARTIAL or NOT MET on each criterion from the merged code, NOT MET without evidence) and a **dynamic** pass (the acceptance session, on Sonnet, exercises the merged default branch — with `/qa` in a browser, or with small programs and the repo's commands where there is no browser surface — and posts one verdict comment behind `<!-- feature:acceptance -->`). A criterion is MET only when both passes say so. All met and SHIP ends the run; anything else becomes `follow-up` + `needs-decision` issues, one per criterion. Never revert, never open a repair slice, never re-plan. Criteria of an escalated slice are marked `escalated`, not checked.

---

## Phase 8: Close out

Per `references/close-out.md` → **The steps**, ticking the ledger's `## Close-out` checklist as each finishes: propose what the run learned; write the next step and file every leftover as a `follow-up` issue; post the final comment; clean up subscriptions, check-ins and worker sessions; close the tracking issue only if everything merged and every criterion was met; notify; write the run report last; list what needs a human; **print the final summary** and offer the picks; then `The End`, and archive the lead unless `--keep-lead`, an open question, or an unticked `summary printed` keeps it.

---

## Aborting

`/feature --abort <slug>`: interrupt and archive every worker session in the ledger, unsubscribe from the PRs, delete the run's triggers, comment the abort reason on the tracking issue, and leave the branches and PRs exactly as they are. **Aborting never closes PRs and never deletes branches** — the work is the user's to keep or discard.

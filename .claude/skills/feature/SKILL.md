---
name: feature
description: 'Take requirements, a plan or a GitHub parent issue to merged PRs on Claude Code cloud, one session per stage, reviewed and gated. Use for "build this feature", "ship this", "/feature #123", "/feature --next", or "build and merge this autonomously". Stops once, for plan approval, unless the plan was approved already.'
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
  - Bash(git ls-remote:*)
  - Bash(git worktree:*)
  - Bash(git remote:*)
---

# feature

Requirements in, merged PRs out, on **Claude Code cloud**. One lead session plans the work and never writes code; each stage of the plan becomes one sibling cloud session, one branch, one PR; each PR is reviewed by fresh-context adversarial rounds and merged by the lead when the gate passes. Then the run checks whether what merged is what was asked for.

Invoke with `/feature [requirements | plan slug | #issue | --next] [flags]`.

**Arguments** (from `$ARGUMENTS`):

- First non-flag token: a plan slug or path to execute, a parent issue (`#123` or its URL) to build in **issue mode**, or free-text requirements. Free text runs Phase 1; a slug whose file exists skips it; an issue runs it in issue mode.
- `--next`: claim the next parent issue from the Roadmap issue, `ready` or backlog, and run it in issue mode. With nothing to take, report what is waiting and stop. `--max-runs N` (no default) stops it when N parents already have a live run.
- `--dry-run`: plan, slice, print the fan-out table, and do nothing else.
- `--max-slices N`: concurrent cloud sessions (default **4**).
- `--max-rounds N`: review rounds per PR (default **3**, and one extra while blocking findings are going down). Only a blocking finding opens a round.
- `--deadline <duration>`: wall-clock ceiling. Without it, one is proposed at sign-off (Phase 1.6).
- `--no-merge`: stop at the merge gate with PRs green. Acceptance does not run, and the report says so. Use it the first few times against a new repo.
- `--no-qa`: skip the dynamic half of acceptance, and say so in the report. For a repo with nothing to run.
- `--no-report`: skip the `session-report` write-up at close-out.
- `--keep-lead`: do not archive the lead at the end.
- `--status <slug>`: read an existing run's ledger and report; change nothing.
- `--abort <slug>`: stop a run (**Aborting**, below).

**Adopting existing work.** `/feature this`, or a slug, on a branch or PR this session already built: write a one-stage plan of what it does, with criteria, and take sign-off as Phase 1 says. The existing branch and PR become that stage's ledger row, so the run reviews, gates, merges and accepts it like any other. Spawn a worker on it (`source_revision` and `outcome_branch` that branch) only when a round confirms something to fix.

## What this skill assumes

- **Everything crosses through git and GitHub.** Every worker has its own container and its own clone. The lead cannot see a worker's files, and a worker cannot see the lead's. The run's only durable state is its tracking issue, the **ledger**.
- **GitHub is `gh api`.** Operation names here (`issue_read`, `list_branches`, …) are the REST calls in `references/github-api.md`; the general rules are `pickup` → "Writing to GitHub".
- **The lead does not write code.** If it finds itself editing a source file, the slicing was wrong: respawn the slice.
- **Plan acceptance is the only human gate.** Everything after it is gated by facts a machine can check (`references/merge-gate.md`).
- **The plan answers first.** Before anything goes to the owner, look for the answer in the plan's `## Decisions` and the trusted decision comments. Where they are silent, decide it yourself and log `decided <topic>: <choice> — <why>` when the choice is cheap to undo and changes no goal, scope, criterion or recorded decision. Ask only about the rest. This never stands in for a condition of the merge gate.
- **Missing agent types.** Without the plugin's `run-reconciler`, `pr-adversary` or `verifier`, spawn `general-purpose` with `model: "sonnet"` and that agent file's body as the prompt, from `.claude/agents/<name>.md` in amritk/ai (`add_repo` it).

## Which file to read when

Read a reference only in the phase that needs it. **After a compaction this file is already back in your context: do not read it again.** Spawn the reconciler, let the ledger say which phase the run is in, and read that phase's one reference. Leads that reloaded everything compacted again within minutes and lost their close-out.

| when | read |
|---|---|
| any GitHub call | `references/github-api.md` |
| Phase 0 | `references/preconditions.md` |
| `#N`, `--next`, a takeover, the sweep, asking the owner | `references/issue-mode.md` |
| slicing, pre-flight, spawning, messaging a worker, a dead worker, amending `Owns` | `references/fan-out.md` |
| opening or writing the ledger; any idempotency guard | `references/ledger.md` |
| naming a session | `references/session-titles.md` |
| Phase 5, a review round | `references/review-loop.md` |
| Phase 6, the gate, feedback on a PR, escalating | `references/merge-gate.md` |
| Phase 1 criteria; Phase 7 | `references/acceptance.md` |
| Phase 8 and the final summary | `references/close-out.md` |
| why the skill is shaped this way | `references/design-notes.md` |

## Phase 0: Preconditions

In issue mode, read `references/issue-mode.md` first: it says how the parent is claimed, approved and closed. Then check every item in `references/preconditions.md` ("Phase 0.N" elsewhere means its item N). Any failure stops the run with its remedy. What they establish goes into the ledger.

## Phase 1: Plan, and stop for sign-off

Skipped when a plan slug was given and the plan is approved: its `## Decisions` has an `**Approved:**` line, or its parent issue is `ready`. That run takes the plan's `Run:` line. A plan with a `## Decisions` section and no approval was kept back, so it gets steps 2–6, sign-off included. An older plan with no such section runs because the owner named it, on step 6's defaults and with no merges approved in advance. If a stage lacks an `Owns` line or the plan lacks criteria, do steps 2–5 first. In issue mode a `ready` parent runs the refinement and skips the stop, and a backlog parent's approval is the stop.

1. Write the plan with the **`plan` skill**, in the staged schema: its research, its questions, the draft, and its review. Every question the run could raise is asked here, before the sign-off. Steps 2–5 are what that skill does for a staged plan; check that each was done. **One stage = one worker = one branch = one PR.**
2. Slice it (`references/fan-out.md` → **Slicing rules**). Every stage has a `goal`, a `verification` that is a runnable command, and an `Owns:` line of file globs; concurrent stages have disjoint `Owns`. Files every stage only appends to go on one plan-level `Shared (append-only):` list. A purely mechanical stage may carry `Model: sonnet`.
3. Order stages by dependency. A **merge-order edge** blocks the merge, not necessarily the development.
4. **Pre-flight the slicing** (`references/fan-out.md` → **Pre-flight**), fix the plan until it passes, and flag for sign-off every stage whose `Owns` matches a sensitive path (`references/merge-gate.md`, condition 7: its PR waits for the owner's yes, unless the merge is approved in advance) and every shared numbered registry. The `plan` skill's **Review the draft** comes after this, once: do not repeat a review step 1 already ran on this slicing.
5. **Write the acceptance criteria**: numbered, observable, derived from the requirements and not from the stages (`references/acceptance.md`).
6. Present the plan **and the criteria** and **stop**: the `plan` skill's approval prompt (`plan` → `references/questions.md`, step 5) is the sign-off. It states how the run merges, that the report is handed over as a file, and the deadline (2–3 hours per stage on the critical path, never below 8), so approving it settles all three. Record them in the ledger, with the merges approved in advance. Spawn nothing until the plan is accepted.

With `--dry-run`, print the fan-out table (slice, branch, owns, model, depends-on, verification), the pre-flight result and the criteria, then stop.

## Phase 2: Publish the plan and open the ledger

1. Commit the plan file and push it to `feature/<slug>/plan`. Never merge it, and never push to the default branch.
2. Open the tracking issue, titled `Feature: <slug>`, labelled `feature-run`, with the ledger from `references/ledger.md` and one `pending` row per slice. Record everything its **Schema** lists, the criteria included. Lock it (`pickup` → "Locked issues").
3. Rename the lead session (`references/session-titles.md`).

## Phase 3: Fan out

Follow `references/fan-out.md` exactly. Take the next slices whose dependencies do not block development, up to `--max-slices`. **Check first, spawn second**: an existing branch or PR means the slice already runs. The brief and the standing rules are rendered from their templates, never written freehand, and `model` is always set. Write each session id into the ledger before the next spawn, subscribe to each PR when it appears, and arm the first check-in at 30 minutes.

## Phase 4: The wake loop

Every wake runs the same stateless cycle. **Never trust context; re-derive.** A wake re-reads the lead's whole context, so one that changes nothing should cost one short call.

0. **Drop echoes.** End the turn in one line when every event is the lead's own action coming back (its review, its merge, a CI run starting, a `pushed <sha>` for a head that has a round logged), when it concerns a head the PR has moved past, or when it is a red check on a head whose suites are still running: checks fail one at a time, so act once, when they complete.
1. **Collect state.** Spawn one fresh `subagent_type: "run-reconciler"` agent with `owner/repo`, the issue number and whether the repo has the draft rule (`pickup` → "Writing to GitHub", rule 7), plus the stage id when one PR's event caused the wake. A check-in covers every row, and names open PRs with no `subscribed` line: subscribe to each. Act on its table, not on raw API reads. Fetch a raw payload only when the action needs it, into a file. An `unknown` gets a direct read, never a guess.
2. **Write back** every drifted row and log the drift, each line stamped with `date -u +%FT%TZ` (`references/ledger.md`).
3. **Act on one thing per row**, the first that applies:
   - Worker `failed`, or silent past a timeout (`references/fan-out.md`) → respawn once; escalate on the second failure.
   - PR body opens `Blocked:` on a file outside its `Owns` → amend-respawn (`references/fan-out.md` → **Amending a slice's Owns**), never a message. On anything else → answer it as "The plan answers first" says and send the answer template, or, when only the owner can, escalate with the question as a decision request (`references/merge-gate.md`, **Escalation**). Act once per question: log `#<pr> blocked: <question> answered | asked`, and leave a logged one alone until the worker pushes or the owner answers. No review round starts while the line is there.
   - PR conflicted → the worker gets the update template. The lead never resolves conflicts or pushes to a worker's branch.
   - Feedback not yet in the log, from people, or from a bot on a converged PR → `references/merge-gate.md` → **Feedback on the PR**.
   - Not converged, and no round logged for its head → start the next round now, whatever CI says.
   - Converged, and its new head changes non-generated source → one delta pass (`references/review-loop.md`, step 0). Never merge such a head on your own reading.
   - Red, suites complete → read the job logs. (An aggregate gate that is red only because the PR is a draft, under the repo's draft rule, is not red: go on to the next line that applies.) A check's first failure at this head that the log does not tie to code the slice changes is re-run, by you and without asking (`pickup` → "Writing to GitHub", rule 6). Every other failure goes to the worker with the logs, inside the round's batch when one is running. Never skip, disable or quarantine a test, and never relax a threshold. **One** re-run per failing check per head, logged for each check the call covers; a check that fails twice at one head is real. When a re-run is refused for lack of permission, log `rerun refused` once and name the missing permission in the close-out action items. From then on, and for any check with no run id, the worker merging the default branch once stands in for the re-run, whatever the merge order; if that merge pushes nothing, the check is an action item for the owner. A check that is red on the default branch too is not this slice's: log it, file its follow-up (`references/merge-gate.md`), and wait for the default branch.
   - Converged and still a draft under the repo's draft rule (`pickup` → "Writing to GitHub", rule 7), its cheap jobs green → make it ready, and log `#<pr> made ready @ <sha>`. The full run's result wakes the lead. If the call is refused, log `#<pr> ready refused` and do once what `pickup` → `references/drafts.md`, step 6 says; a later wake that finds that line for this PR, and has not seen it ready since, neither calls nor asks again.
   - Converged, CI pending → nothing; the result wakes the lead.
   - Converged and green → the merge gate. Non-blocking findings never cause a push of their own.

   Send a worker only the templates in `references/fan-out.md` → **Messages to a worker**. A failed send is logged once and not retried. A question logged `asked` is never asked again.
4. **Advance the fan-out**: spawn any slice a merge unblocked. Rewrite the lead's title when a stage merged or escalated.
5. **Check the clock.** Past the deadline, spawn nothing and start no new round: finish the rounds in flight, merge what passes its gate (an update before merging included), escalate the rest, and close out. Log the decision. Time when no session could run because the account's usage limit was reached does not count: log it and move the deadline by as much. The acceptance spawn is exempt.
6. **Re-arm** before reporting: `delete_trigger` the pending check-in, then one `send_later` with the same text every time: `Check-in for /feature run <slug>, tracking issue #<n> on <owner/repo>: run the Phase 4 wake cycle.` It backs off **30 → 60 → 120 minutes** while nothing drifts and returns to 30 on any drift, capped at the shortest silence timeout running, and held at 30 while any PR's subscription was refused. One pending at a time.
7. **End with one line** naming what the run waits on: `waiting on: #41 CI, #42 round 2 (worker), acceptance verdict`.

The loop ends when every slice is merged or escalated and acceptance has resolved.

## Phase 5: Review

Per `references/review-loop.md`: a fresh `pr-adversary` collects, `verifier` tries to refute every **blocking** finding, and what survives goes to the worker as one batch. A round starts when a new head appears, while CI runs. From round 2 on it reads what the worker changed. No confirmed blocking finding is convergence. Rounds used up with blocking findings open is an escalation, never a merge.

## Phase 6: Merge

Per `references/merge-gate.md`: in dependency order, one at a time, with the gate re-read at each PR's current head. A converged PR merges on the CI that ran there, and updates from the default branch first only when an update rule holds. If the default branch goes red after one of this run's merges, merge nothing more and escalate.

## Phase 7: Acceptance

Per `references/acceptance.md`, once every slice is merged or escalated and **before anything is reported as finished**: a fresh `Agent` rules on each criterion from the merged code, and the acceptance session exercises the merged default branch. A criterion is MET only when both say so. The criteria of an escalated slice are marked `escalated`, not checked. Anything else becomes a `follow-up` + `needs-decision` issue. Never revert, open a repair slice, or re-plan.

## Phase 8: Close out

Per `references/close-out.md` → **The steps**, ticking the ledger's `## Close-out` checklist as each finishes. A lead that resumes here starts at the first unticked box. The summary is printed before the lead archives itself.

## Aborting

`/feature --abort <slug>`: interrupt and archive every worker session in the ledger, unsubscribe from the PRs, delete the run's triggers, comment the reason on the tracking issue, and leave the branches and PRs exactly as they are. Aborting never closes a PR and never deletes a branch.

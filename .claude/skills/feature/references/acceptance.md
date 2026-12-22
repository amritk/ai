# Acceptance — was the feature built, or just the diff

Every gate before this one reads the diff: the tests pass, coverage holds, the review converged, GitHub says mergeable. None of them has run the software and none of them has looked at what was asked for. A run that stops at the last merge is reporting success on evidence that cannot tell a working feature from a well-tested wrong one.

So the run does not end at the merge. It ends when the thing that was asked for has been checked against what is on the default branch.

## The criteria

Written in **Phase 1**, from the requirements, before any code exists — criteria written afterwards are written to match what got built.

- Numbered, one outcome each, phrased so that something other than reading the diff can settle it: a screen a user reaches, a command that exits zero, an API that answers.
- **Criteria are not the stages' todos.** A todo is work assigned to a worker; a criterion is a result the person who asked would check. Per-PR review already covers plan fidelity (`review-loop.md`), so restating the todos here re-checks the same thing twice and still misses the requirement nobody sliced.
- If a criterion can only be verified by reading code, it is not a criterion yet — restate it as the observable consequence, or drop it.
- **It can be settled the moment the last PR merges.** A criterion that waits for a nightly job, a release, a week of traffic or a machine the acceptance session cannot reach came back FAIL in a past run although nothing was wrong. Restate it as something a command shows on the merged default branch, or list it at close-out as a check for later.
- **Visual work gets a quality bar.** Where the feature is something people look at (a page, a chart, a rendered demo), one criterion says what a screenshot of it must show to pass: what is on screen, legible at what width, with nothing clipped, overlapping or unstyled. "It renders" passes a blank page.
- Where the run started from a plan slug rather than free text, derive the criteria from the plan's goals and stages and **say in the report that they were derived**, not given. Derived criteria cannot catch a requirement the plan itself missed, and a report that hides that overstates the run.

They live in the tracking issue under `## Acceptance`, one row each, because the lead that evaluates them is not the lead that wrote them.

## Two passes, after the last merge

### 1. Static — does the merged code do what was asked

One fresh in-process `Agent` (`general-purpose`, `model: "opus"`), reading the merged result with read-only git in the lead's clone (`git fetch origin {default branch}`, then `git show origin/{default branch}:<path>`) and `gh api -X GET`, the same way `pr-adversary` does. Give it the original requirements verbatim, the numbered criteria, and the merged PR numbers.

```
The following requirements were implemented across PRs {#n, #n, …}, all merged
to {default branch}. For each acceptance criterion below, decide independently
whether the merged code satisfies it. Read the merged files themselves — the PR
descriptions are claims, not evidence.

Requirements, as given:
{original requirements verbatim}

Criteria:
{numbered criteria}

Return, per criterion: MET, PARTIAL, or NOT MET, one line of evidence
(file:line + quote) for the verdict, and nothing else. No fixes, no plan.
Default to NOT MET when you cannot find the evidence — "I could not check it"
is not "it passed".
```

This pass is cheap and it catches the one failure per-PR review is structurally blind to: every stage was faithful to its todos, and the todos as a set did not add up to the feature.

### 2. Dynamic — does it actually run

One cloud session against the merged default branch — the **acceptance session**. It is the only session in the run that is not a slice: no `outcome_branch`, no PR, nothing to push.

| field | value |
|---|---|
| `prompt` | the acceptance prompt below, fully rendered, in the variant that fits the repo. All five past acceptance prompts were written freehand because the one template assumed `/qa` and a browser, and the freehand ones broke in every way the rules below now name |
| `append_system_prompt` | the standing rules from `fan-out.md`, rendered with the acceptance case |
| `source_url` | `https://github.com/<owner>/<repo>` |
| `source_revision` | the default branch |
| `title` | `{tag} ↳ acceptance` (`session-titles.md`) |
| `tags` | `["feature:<slug>", "feature-acceptance"]` |
| `outcome_branch` | omitted — this session writes no code |
| `model` | `sonnet` — it executes and reports, and browser driving is the heaviest token use in the run. The static pass above runs on Opus: it is one call, and it is the judgement |

```
Check whether the feature described below, just merged to {default branch} of
{owner/repo}, works. Nothing else is asked of you.

Acceptance criteria:
{numbered criteria}

The plan, for context only:
  git fetch origin feature/{slug}/plan
  git show origin/feature/{slug}/plan:.claude/plans/{slug}.plan.md
It is not on {default branch}; read it from there.

Read the repo's CLAUDE.md first; its rules win over this prompt. Your standing
rules are at the end of your system prompt{browser: ", and they still hold while
/qa runs"}.

Run anything long (a build, a benchmark, a full suite) with the Bash tool's
run_in_background and its output in a file, then end your turn: you are woken
when it exits. Never nohup or a trailing &, never sleep or until loops.

1. Check out {default branch} at {merge SHA} and install dependencies.
2. {browser: "Run the qa skill (/qa) with those criteria as the checklist,
   against the app running locally ({the URL or command from Phase 0}). If it is
   not available in your session, drive the feature by hand in a browser and
   hold yourself to the same bar: one check at a time, evidence for every
   claim, a screenshot for every visual criterion."
   | no browser surface: "For each criterion, write the smallest program or
   input that exercises it (in $TMPDIR, never in the checkout), run it with
   the repo's own commands ({the commands from Phase 0}), and keep the exact
   command and the lines of output that settle the criterion."}
   Reproduce every failure before you report it.
3. Also run `{test command}` and `{lint command}` on {default branch} as merged.
   Do not wait for CI on {default branch}: if it has not finished, cite it as
   pending with its run link.
4. Post ONE comment on issue #{issue number}, beginning with the exact line
   <!-- feature:acceptance --> and containing: a verdict line (SHIP or FAIL), a
   table of criterion → pass/fail → evidence (the command and output, or the
   screenshot), the QA report link if one was published, and what you could not
   exercise and why — including, by name, the CI jobs that never run on a PR:
   {jobs skipped on PRs by design, or "none"}. Their checks first run at
   release. Write the body to a file and post it with
   gh api -X POST repos/{owner/repo}/issues/{issue number}/comments -F body=@<file>.
   This comment is the report: it is the only place the run reads it from.

Do not fix anything. If the feature is broken, the comment saying so precisely
is the whole job.
```

The dynamic pass runs as a session rather than in the lead because it needs a checkout and a running program — that is a worker's shape, and the lead stays a reader. It reports the way every other worker does: **observable state, not a reply.** A message to the lead would be gone after the lead's next compaction (`fan-out.md`), so the marker line is what makes the verdict findable on a wake hours later, and what tells "spawned, not finished" apart from "never spawned". Never tell it not to comment, and never ask it for a message: past acceptance sessions told either one reported where the run never looked.

**Bounds.** The spawn is exempt from the deadline: acceptance runs after the last merge however late that is, because a run that skips it reports an unchecked feature as done. Its row has its own silence clock: no verdict comment 60 minutes after spawn, with the session not `working`, → respawn once; a second silence, or a spawn that is refused (the auto-mode classifier refused one), → the run is static-only, and the report says so in as many words.

**When there is nothing to run** — `--no-qa`, or no command or surface that exercises the feature at all — the dynamic pass narrows to the plan's verification commands run against the merged branch by the same session, and the report says that the feature was never exercised. A static-only acceptance must never read as a full one.

## Verdicts

**How the passes combine.** A criterion is MET only when both passes say so. One says met and the other does not → PARTIAL, with a follow-up naming the disagreement. A static-only run's criteria rest on the static pass alone, marked as such in the table.

- **Every criterion MET and the QA verdict is SHIP** → the run succeeded. That sentence is worth something now, which is the point of the phase.
- **Anything NOT MET or PARTIAL, or a QA failure** → **escalate** (`merge-gate.md`). File one follow-up issue per criterion naming it, the evidence, and the PR that was supposed to satisfy it, labelled `follow-up` and `needs-decision` with a decision request whose options include accepting it as is (`close-out.md` → **Follow-up issues**); link it from the tracking issue; leave the tracking issue open; notify.

Do not revert, do not open a repair slice, do not re-plan. The code is on the default branch and passed every gate that was agreed in advance; whether an unmet criterion is a bug, a misread requirement, or acceptable is the decision a human is owed. An acceptance failure after a clean merge is not a contradiction — the gates prove the diff was sound, acceptance proves whether it was the right diff, and a run that can only ever conclude the first thing is not worth automating.

## What the run learned

Review rounds are the cheapest source of repo conventions nobody wrote down, and they are thrown away at the end of every run.

At close-out, group the run's confirmed and refuted findings by root cause across all slices, and pick out:

- a root cause **confirmed in two or more slices' PRs** — several independent workers made the same mistake, so the repo never told them not to;
- a root cause **refuted three or more times** — the collectors keep flagging something this repo does deliberately, and every round spent on it is budget burnt.

For each, write the `CLAUDE.md` line you would add, verbatim and ready to paste, with the PRs that motivated it, into the close-out comment and the report.

**Propose; never commit.** A run that edits the repo's standing instructions on its own authority has walked around the single human gate this whole skill is built on.

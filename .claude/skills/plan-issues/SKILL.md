---
name: plan-issues
description: Turn plan files into GitHub issues — one parent issue per `.claude/plans/{slug}.plan.md`, one sub-issue per open stage, existing issues reused instead of duplicated, every parent hung under one ordered Roadmap issue — and record the issue numbers back into the plans. Use for "/plan-issues", "file these plans as issues", "sync the plans to GitHub", "make issues from the roadmap", after adding a stage to a plan, or to reopen a finished plan with new work. Idempotent; rerunning creates only what is missing.
argument-hint: "[plan paths...] [--dry-run] [--no-root] [--no-match]"
allowed-tools:
  - Read
  - Edit
  - Agent
  - ToolSearch
  - Bash(python3:*)
  - Bash(git status:*)
  - Bash(git diff:*)
  - Bash(git remote:*)
  - Write
  - Bash(gh api:*)
  - mcp__Claude_Code_Remote__get_session
  - mcp__claude-code-remote__get_session
---

# plan-issues

Plans say **what** to build. Issues say **where it stands**. This skill files each plan as issues so agents can claim, track and close the work on GitHub, and writes each issue's number back into its plan, so the next run knows the issue exists.

| Plan file | GitHub |
| --- | --- |
| the plan | a **parent issue**, label `plan` plus the plan's `labels` |
| an open stage (not `completed`/`cancelled`) | a **sub-issue** of the parent, in stage order, with the stage's `labels` |
| a stage's `issue: N` | that existing issue, attached as the sub-issue instead of a new one |
| a stage's `related: [N, ...]` | existing issues attached as sub-issues **of the stage's issue** |
| `priority` | the parent's place under the **Roadmap** issue (lower first) |

## The labels and the state

The labels these issues carry, and how agents claim, checkpoint, hand off and take them over, are the `pickup` skill's. This skill only applies them.

**Issues hold the state.** Once a stage has an issue, its open or closed state is the truth, and the stage's `status:` in the plan is not kept up to date. A PR closes a stage with `Fixes #N`. Whoever lands the last stage, a `/feature` run or `/pickup`, closes the parent.

## Plan fields this skill adds

These are optional fields on top of the `plan` skill's staged schema. The script rejects a plan where they are malformed.

```yaml
roadmap: docs/roadmap/wp49.md   # a human-facing page, linked from the parent
spec: docs/wp49.md              # the design note, linked from the parent
priority: 10                    # Roadmap order; a plan with neither priority nor issue is not filed
labels: [deferred]              # parent: needs-decision | deferred; new plans leave it off (backlog)
issue: 1900                     # written by this skill
stages:
  - id: s6-gate
    title: WP49 S6 — ...        # the sub-issue's title: make it self-contained
    issue: 1637                 # an existing issue that IS this stage, or written by this skill
    related: [1402, 1468]       # existing issues this stage's PR also resolves
    labels: [needs-decision]    # needs-decision | deferred
```

Each stage's body section (`## <stage title>`) is copied into its sub-issue, so write it to stand alone. A stage that needs a decision has a `### Decision needed` subsection with the question, the options and a recommendation. It is asked when the plan is picked up and approved (`pickup` → "Approving a backlog plan"), and `/decide` reads it once the stage is labelled `needs-decision`.

A plan is filed as backlog: leave `ready` off. `ready` is added on GitHub when the owner approves the plan at pickup, so a plan file never carries it. The script still accepts `ready` for plans written before this rule.

## Procedure

Use `<skill dir>/scripts/plan-issues.py` for everything except the GitHub calls. Those are `gh api` REST calls, as `pickup` → "Writing to GitHub" maps them, with every body sent from a file (`-F body=@<file>`). Below, `<r>` is `repos/<owner/repo>`.

1. **Check.** `python3 <skill dir>/scripts/plan-issues.py check [plans...]`. Fix every error before going on. A plan that fails here would file a broken issue.
2. **Match existing issues first.** Skip this step only with `--no-match`. A stage with no `issue` may already be someone's open issue. Filing a new one would leave the old one orphaned and the work counted twice.
   - **Candidates:** every open issue (`gh api -X GET '<r>/issues?state=open&per_page=100&page=N'`, keeping `number`, `title`, `labels`), minus:
     - the numbers `python3 <skill dir>/scripts/plan-issues.py used` prints (already in a plan);
     - issues labelled `plan`, `roadmap` or `feature-run`;
     - pull requests (entries with a `pull_request` key).

     `used` skips a plan it cannot parse with a warning on stderr; name that file in the report, since its issues are not excluded.
   - **Judging:** give the candidate list (number, title, labels) and each unfiled stage (its title, goal, todos and `## <title>` section) to one `subagent_type: "general-purpose"` agent with `model: "sonnet"`. It reads the body of every candidate whose title could plausibly fit, and returns for each stage at most one `issue` and any number of `related`, each with one line of evidence:
     - **`issue`**: the candidate asks for exactly this stage's deliverable, so the stage's PR closing it is the right outcome.
     - **`related`**: the candidate reports a symptom the stage fixes, or a part of its work, so the same PR resolves it too.
     - **neither**: anything less. When unsure, leave it out. A wrong match closes someone's issue with a PR that did not address it, which is worse than a duplicate.
     - Each candidate goes to at most one stage across all the plans.
   - **Record:** drop any match that already has a parent (`gh api -X GET <r>/issues/<N>/parent` answers instead of 404). Then write the rest into the plans with `python3 <skill dir>/scripts/plan-issues.py record <file> --stage <id>=<N>` and `--related <id>=<N>[,<N>...]`, before anything is filed. The plan stays the record of what each issue is for.
   - **Dry run:** with `--dry-run`, print the matches with their evidence and record nothing.

   Step 5 then treats a matched stage like any stage with an existing issue: it attaches the issue as a sub-issue, adds the stage's labels, and comments the link, without rewriting the issue's title or body. A stage with no match is the only kind that gets a new issue.
3. **Render.** `python3 <skill dir>/scripts/plan-issues.py render --repo <owner/repo> --bodies <scratch>/bodies [plans...] > <scratch>/issues.json`. `owner/repo` comes from `git remote get-url origin`. This JSON is the exact title, body and labels of every issue, and each body is also in the file its `body_file` names. Do not write issue text by hand. With `--dry-run`, print a table (plan, parent title, new or existing, stage count, labels) from it and stop.
4. **The Roadmap issue.** Unless `--no-root` is passed, find the open issue labelled `roadmap` (`gh api -X GET '<r>/issues?state=open&labels=roadmap'`). If none exists, create one titled `Roadmap`, labelled `roadmap`, with a body saying its sub-issues are the plans in pickup order and that reordering them reorders the work. Either way, lock it (`pickup` → "Locked issues").
5. **Execute.** Go through the plans in the rendered order, and keep a list of the issues this run creates: step 6 needs it. Lock every issue this step creates or attaches, new or existing, right after its write, with no `lock_reason` (`pickup` → "Locked issues"; a reason such as `resolved` tells readers the work is done): agents read their comments, and a lock keeps strangers from writing any. With more than about 10 issues to write, give this step to one `subagent_type: "general-purpose"` agent with `model: "sonnet"`, passing it the JSON path, these rules and the record command. It returns counts, the numbers it created, and failures. The writes stay out of the lead's context.
   - **Parent, `issue` null.** First guard against a run that created the issue but died before recording it: `gh api -X GET search/issues -f q='repo:<owner/repo> is:issue in:body "plan: <file>"'` (without `is:issue` the search answers HTTP 422). If a match exists, record that number and skip creating. Otherwise create it: `gh api -X POST <r>/issues -f title=<title> -F body=@<body_file> -f 'labels[]=<label>'`, one `labels[]` per label. Then immediately run `python3 <skill dir>/scripts/plan-issues.py record <file> --parent <N>`. Recording after every write is what makes a rerun safe.
   - **Parent, `issue` set.** Leave the title and body alone. If the parent is closed and the plan has an open stage with no issue, reopen it (`gh api -X PATCH <r>/issues/<N> -f state=open`): new work moves it out of done.
   - **Roadmap order.** Sub-issue calls take an issue's `id`, not its number: `gh api -X GET <r>/issues/<N> --jq .id`. Unless the parent is already under the Roadmap issue (`gh api -X GET '<r>/issues/<roadmap>/sub_issues?per_page=100'`), add it (`gh api -X POST <r>/issues/<roadmap>/sub_issues -F sub_issue_id=<id>`) and place it by priority. Among the parents already there, find the last one whose plan has a `priority` no higher than this plan's: the plans give each parent's number, and the sub-issue list gives their ids. Move the new parent after it (`gh api -X PATCH <r>/issues/<roadmap>/sub_issues/priority -F sub_issue_id=<id> -F after_id=<id>`), or before the first parent (`before_id`) if there is none. A parent that was already under the Roadmap issue is never moved, because the owner may have reordered it by hand.
   - **Stage, `issue` null.** Create it with the same `POST <r>/issues` call as a parent, from the stage's own `body_file`. The parent's search guard does not apply: it matches the parent issue itself, and recording that number as the stage's breaks the plan file. Then immediately run `record <file> --stage <id>=<N>`, then attach it under the parent (`POST <r>/issues/<parent>/sub_issues`).
   - **Stage, `issue` set.** Read it (`GET <r>/issues/<N>` for its labels, state and `id`, and `GET <r>/issues/<N>/parent`). Add the stage's labels with `gh api -X POST <r>/issues/<N>/labels -f 'labels[]=<label>'`, which keeps the ones it has. Attach it under the parent, unless it is already a sub-issue there. If it is attached to another parent, report it and leave it. Post one comment linking the plan stage, opening with `<!-- plan-stage: <file>#<id> -->`, unless such a comment from a trusted author is already there (`pickup` → "Whose comments count"). Never rewrite an existing issue's title or body: someone wrote it, and it may be cited.
   - **Related.** Attach each one under the stage's issue the same way, with one linking comment.

Make every write with `gh api`. A label's first use creates it. Two agents that use a new label at the same moment can race, and one write fails; retry it once.
6. **Refresh and verify.** The bodies were rendered before this run's last `record`, so one that cites a sibling's issue number (a stage section naming another stage's `#N`) can be missing or wrong. Run `render --bodies` again. For each issue on this run's created list whose body, with the platform's footer stripped (`pickup` → "Writing to GitHub"), differs from its new render, send the new one: `gh api -X PATCH <r>/issues/<N> -F body=@<body_file>`. Only those: an issue that existed before this run keeps its body. To cite a sibling issue, write its `#N` into the plan section and refresh here; never hand-edit an issue body. Then check: every plan and every open stage has an `issue`, every issue this run created or attached reads `locked: true`, and each parent's sub-issues (`GET <r>/issues/<N>/sub_issues`) list its stages in plan order. Reorder with `PATCH <r>/issues/<N>/sub_issues/priority` where they are out of order.
7. **Open the PR.** The plan files now carry issue numbers, and the issues link to those files on the default branch, so the files have to get there. Commit them under the repo's own rules (branch, commit format, and the attribution rule in `pickup` → "Writing to GitHub"), push, and open a pull request that holds only the plan changes (`gh api -X POST <r>/pulls`, body from a file). When the repo has a PR template (`.github/pull_request_template.md` or one under `.github/PULL_REQUEST_TEMPLATE/`), the body is that template with every section filled in, not a summary of your own. Running this skill is the request for that PR. If the branch already has an open PR, push to it and do not open a second one. Do not merge the PR or wait for CI: landing it is a separate step for the owner, or `/pr-land`.
8. **Hand back.** When `/plan` ran this skill, return to `/plan` now with the PR link and what was filed, and do not stop: `/plan` reports and ends the session as its own last step. Otherwise, report the PR link, what was matched (with the evidence), what was created, what was reused, and what was skipped and why, with links to the Roadmap issue and each parent. End by saying that this session is done and the PR is the only step left, then stop.

## Adding work later

To add work to a plan, add a stage to the plan file in a PR and run this skill. It looks for an open issue that already is that work, then attaches it or creates the new sub-issue and reopens the parent if it was closed. To retire a stage, close its issue with `not_planned`. Do not delete the stage from the plan: its `issue:` is the record.

## What this skill never does

- It never closes or unlocks an issue, never edits the title or body of an issue the same run did not create, and never removes a label it did not add.
- It never files a completed stage as a closed issue. History stays in the plan and the repo.
- It never creates an issue without recording its number before the next write.

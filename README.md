# ai

Shared Claude Code skills, gathered from working across different projects so
they live in one place instead of being copied between them.

## How it works

An idea becomes merged code in five steps. You decide what to build and answer the questions only you can, up front, while the plan is written. Agents do the rest, and come back only for what nobody could foresee.

```mermaid
flowchart TD
    idea(["An idea"]) --> plan["<b>/plan</b><br/>researches the repo, asks you every<br/>question the build could raise,<br/>drafts the stages; you approve"]
    plan --> issues["<b>/plan-issues</b><br/>one parent issue, one sub-issue<br/>per stage, under the Roadmap issue;<br/>opens a PR with the plan file"]
    issues -- "approved: ready" --> lead
    issues -- "not approved" --> backlog["<b>Backlog</b><br/>waits until someone<br/>picks it up"]
    backlog --> approve["<b>Approve at pickup</b><br/>/feature or /pickup re-reads the plan<br/>against today's code; you answer what<br/>is still open, then approve"]
    approve -- "ready" --> lead
    lead -.->|"a question mid-build:<br/>needs-decision"| decide["<b>/decide</b><br/>you answer, up to four questions<br/>per prompt"]
    decide -.-> lead

    subgraph run ["/feature --next or /feature #N"]
        lead["<b>Lead session</b><br/>claims the parent issue,<br/>gives each stage its files,<br/>keeps a ledger"]
        lead --> worker["<b>One cloud session per stage</b><br/>writes the code and tests<br/>on its own branch"]
        worker --> pr["<b>Pull request</b>"]
        pr --> review["<b>Review round</b><br/>pr-adversary finds problems,<br/>verifier tries to refute<br/>each blocking one"]
        pr --> ci["<b>CI</b>"]
        review -- "blocking findings" --> worker
        ci -- "red" --> worker
        comments["People's change requests,<br/>bot findings that survive a verifier"] -.-> worker
        review -- "clean" --> gate
        ci -- "green" --> gate
        gate{"<b>Merge gate</b><br/>facts read at the PR's head"}
        gate -- "pass" --> merged["<b>Merged</b><br/>stage issue closed"]
        gate -- "a hold, a sensitive file you did not<br/>approve in advance, or review<br/>rounds used up" --> escalated["<b>Escalated</b><br/>PR left open for you"]
        merged --> accept
        escalated --> accept
        accept["<b>Acceptance</b>, once every stage is done<br/>criteria checked against the merged code,<br/>/qa in a browser where there is a UI"]
    end

    accept --> close["<b>Close-out</b><br/>report on the tracking issue; parent closed if everything passed,<br/>follow-up issues for what did not; lead archived<br/>once its questions are answered"]
    close --> you(["<b>You</b><br/>pick merges, answer what is left"])
```

1. **Plan.** `/plan` researches the repo, then asks you everything the build could raise: behaviour, scope, names, dependencies, access, fallbacks, and which sensitive files a run may merge without asking again. What the repo already answers is not asked, and small choices are listed as assumptions. It writes the plan file (the goal, the stages, each one PR, and how each is checked), has a fresh agent look for anything that would still stop a builder, and asks you to approve it. With `--explore` it first helps you settle on a direction.
2. **File.** In a repo that tracks plans as issues, `/plan` then runs `/plan-issues`. That files one parent issue and one sub-issue per stage, queues the parent under the Roadmap issue where you said, and opens a PR with the plan file for you to merge. A plan you approved is labelled `ready`. One you did not goes into the backlog.
3. **Build.** `/feature --next` takes the next parent on the Roadmap (`/feature #N` a chosen one, `/pickup` a single stage). A `ready` parent runs without stopping: the lead checks what changed in the code since you approved, adjusts the plan itself where your goal, scope, criteria and answers still hold, and asks only where one of them has to change. A backlog parent is settled and approved with you first. A lead session gives each stage the files it owns and the acceptance criteria to meet, then starts one cloud session per stage. Each writes its stage on its own branch and opens a pull request. A small choice nobody foresaw is made by the run and listed at close-out. (`/pickup` lets one session, or a person, work a single stage by hand instead.)
4. **Review and merge.** A PR gets a review round when it opens and again after each push that answers blocking findings, up to three rounds, plus one more if blocking findings are still going down. Fresh agents run each round: one finds problems, another tries to disprove each blocking one, and what survives goes back to the author, with the smaller points marked as unverified. A person's change request goes back to the author too; a person's question or hold stops the merge and comes to you; a review bot's comment is checked by a verifier first. A PR merges only when the review is clean, CI is green, nobody has an open request or hold, it stayed inside its stage's files, the stages it depends on have merged, and GitHub says it can merge. A PR that touches CI, dependencies or security code waits for you, unless you approved that change while planning and a fresh agent confirms the PR does only that. One that touches the agents' own files always waits, as does one still failing after its last round.
5. **Accept and report.** Once every stage has merged or escalated, the result is checked against the acceptance criteria: by reading the merged code, and by running it in a browser with `/qa` when there is something to drive. A clean run closes the parent issue. Anything unmet or escalated leaves it open. Whatever is left becomes a `follow-up` issue, never `ready`, and one that needs your answer is labelled `needs-decision` so `/decide` asks it. The run report goes on the tracking issue as a comment, and the lead session archives itself once nothing it asked you is still open, so the issues are the whole record.

## Using them

Four ways, depending on where the session runs.

**As a plugin.** This repo is a plugin marketplace (`.claude-plugin/marketplace.json`, named `amritk`) holding one plugin, `ai`, whose manifest (`.claude-plugin/plugin.json`) points at `.claude/skills/` and `.claude/agents/`, so nothing moves:

```
/plugin marketplace add amritk/ai
/plugin install ai@amritk
```

A repo can offer it to everyone who opens it by listing it in its `.claude/settings.json`. Each person still installs it once on their own machine; until then the entry loads nothing:

```json
{
  "extraKnownMarketplaces": { "amritk": { "source": { "source": "github", "repo": "amritk/ai" } } },
  "enabledPlugins": { "ai@amritk": true }
}
```

Plugin skills and agents are namespaced (`/ai:feature`, `ai:checker`). Updates arrive only when you run `/plugin` → update, unless you turn on the marketplace's auto-update. Pin a `ref` or `sha` on the marketplace source to make them deliberate.

**On your claude.ai account (your own cloud sessions).** Add the plugin at `claude.ai/customize/plugins` and start a new session. Cloud sessions download the plugins your account has turned on, and the names are namespaced as above. This follows you, not the repo: someone else's session on the same repo does not get it.

**Copied into a repo (everyone's cloud sessions).** An Anthropic-hosted cloud session does not add the marketplaces a repo's settings list, so the `settings.json` block above does not work there, and neither does a plugin you installed on your own computer. What is committed under the repo's own `.claude/skills/` and `.claude/agents/` does load. A repo whose agents run in the cloud, as `feature` runs do, commits copies of the skills it uses, pinned to a commit of this repo, with a script that refreshes them and fails on a hand edit. Fix a skill here, then sync, never in the copy. `steward` always needs a copy, because the cloud platform reads it from the PR's own branch.

**Linked into a session.** Claude Code loads a linked repo's `.claude/skills/` and `.claude/agents/`, so linking this repo next to the one you work on (a second repo in a cloud session, or `--add-dir` locally) makes everything below available as `/<skill-name>`, with no install step. The cost in a cloud session: with more than one repo attached, no repo's `.claude/settings.json` hooks run, so a `SessionStart` hook that installs dependencies does not either.

The layout is the same for all four:

```
.claude/skills/<name>/SKILL.md    # one directory per skill
.claude/agents/<name>.md          # subagents the workflow skills fan out to
.claude-plugin/                   # the marketplace and plugin manifests
```

### Watch for name collisions

Several of these skills may also exist in the repo they came from. Link this
repo next to one that carries its own `check`, `plan`, `typescript`, or `tests`
skill and you have two of each. Claude Code keeps both and prefixes the linked
directory's copy (`/ai:check`), as it does for the plugin's, so the bare name
runs the other repo's version. Two agents with the same name are not worth
guessing at.

So this is most useful linked next to a repo that does *not* already carry
these. To get the clean version everywhere, the duplicates eventually have to
come out of the source repos; nothing here requires that first.

### There is deliberately no CLAUDE.md

A linked repo's `CLAUDE.md` can load too (whenever
`CLAUDE_CODE_ADDITIONAL_DIRECTORIES_CLAUDE_MD=1` is set; it is off by default),
and this one has no business telling another repo how to build. Keeping it absent means linking this repo adds
skills and nothing else.

## Skills

**Workflow**

| Skill | What it does |
| --- | --- |
| `check` | Reviews the branch's diff against main and reports ranked findings, in one pass. A fresh `checker` does the reading when the session wrote the code itself, and several do when the diff is too big for one pass. `--plan` writes the findings as a plan file. |
| `check-iterate` | Does that, then fixes: each bug is reproduced with a failing test first, which is also what confirms it, and a fresh `checker` looks at the fixes. Two passes by default. |
| `plan` | Writes plan files in the `.claude/plans/<slug>.plan.md` stages schema. It researches the request in the repo, then asks every question the build could raise, up to four per prompt, so a `/feature` run rarely has to come back. A fresh-context agent reviews every draft, looking also for anything that would still stop a builder, and then you approve the plan. In a repo with an open `roadmap` issue, it files the plan with `plan-issues`, marks an approved one `ready`, and opens a PR with the plan file, which it leaves for you or `pr-land` to merge. `--explore` (typed with or without `/plan`) first narrows a direction down with you. |
| `plan-execute` | Builds a plan file in the current session: works the todos, runs the plan's verification commands, stages, runs `check-iterate`, and publishes the run through `session-report`. |
| `feature` | Takes requirements to merged PRs on Claude Code cloud — plans the work, gives each stage its own cloud session, branch, and PR, reviews each PR with fresh-context adversarial rounds (three, plus one while blocking findings are still going down; later rounds review only what the worker changed since), and merges when the gate passes. A PR still failing after that is escalated to you, never merged. Stops once, to ask its questions and get the plan accepted — or, in issue mode (`/feature #N`, `/feature --next`), builds a parent issue whose sub-issues are its stages, closing the issues as the PRs merge. A `ready` parent was approved in `/plan` and runs without stopping; a backlog parent is approved with you first, and that is its stop. The repo needs a `SessionStart` hook that installs its dependencies and a coverage command with thresholds; without either, the run stops before it starts and says which is missing. |
| `plan-issues` | Files plan files as GitHub issues: one parent per plan, one sub-issue per open stage, existing issues reused rather than duplicated, every parent ordered under one Roadmap issue, and the issue numbers recorded back into the plans. Idempotent. |
| `pickup` | How one agent picks up, works, hands off or takes over one issue in a repo that tracks plans as issues: the labels, which issue to take, approving a plan that `/plan` left unapproved, the claim and its one status comment, when to push, `Fixes` lines, asking the owner, stopping, and the 24-hour takeover rule. `feature`, `plan-issues` and `decide` all defer to it. |
| `decide` | Gathers every issue labelled `needs-decision`, asks the owner each one as a selection prompt with options and a recommendation, records the answer on the issue, and relabels it so agents can build it. `--watch` makes the session the standing place those questions arrive: it registers itself on the Roadmap issue, agents message it the moment they ask, and an hourly check catches anything a message missed. The agent that asked also asks in its own session, so you can answer there or in `/decide`; whichever you answer first is recorded, the other place is told, and you are not asked twice. |
| `session-report` | Publishes what the session did as a linked Claude artifact: what was asked, what changed, what was verified, every finding with its verdict and fix, and what needs a human. Leaves the link on the PR when there is one. |
| `pr-review` | Reviews one PR (or the current branch, with `--branch`) against a prompt you supply. Posts line-anchored comments, capped at a `COMMENT` review. |
| `pr-triage` | Reads the whole open PR queue and publishes one page rating every PR Low → Critical, with a "start here" list. |
| `sessions` | Answers "what needs me?" across every cloud session: which are waiting on you and for what, which are stuck, and which are finished, each with a link. `--archive` offers to archive the finished ones after checking for open PRs and unpushed work; `--claims` releases issue claims whose session is gone. |
| `async-daily` | Writes an async standup grouped by pull request — what merged, what is still open, plus local work that is not a PR yet. Covers every repo you touched, not just the ones checked out. |
| `debug` | Reproduce, localise, hypothesise, fix, prove: root-causes a bug or flaky test and leaves a regression test behind. `--no-fix` stops at the diagnosis. |
| `pr-land` | Drives one PR (or a short list) to merged: optional review through `pr-review`, then watches it, fixes red CI, conflicts and reviewers' change requests on branches you own, and merges on green at the exact head it verified. The per-PR half of `feature`, for work that was not planned as a run. |
| `pr-merge` | Ships this session's work with no arguments: commits and pushes the branch, opens a PR (or reuses the open one), then runs `pr-land --review --archive` to review it, fix red CI and conflicts, merge, and archive the session. `--no-review` skips the review; `--keep` keeps the session. |
| `steward` | The short rule set for a session watching a PR: skip counts compared with the default branch before calling it green, one re-run per check per head, one push per batch of fixes, no closing, reopening or merging a bot or release PR on its own, merges only at the verified head with the PR description as the squash body, and no polling. The cloud platform tells a watching session to read it from the PR's own head branch, so a repo that wants it copies this file to its own `.claude/skills/steward/SKILL.md`. It is repository content and widens no access. |
| `perf` | Makes something measurably faster or shows it cannot be: names the metric and the hardware the result is judged on, takes an interleaved baseline with a noise band, profiles before changing code, checks output against the baseline, and ends in a PR or a "no change, here is the data" page. Applies the repo's perf rules, or by default: a real improvement rather than a benchmark trick, and no system tuning. `--from <url>` maps an article's or another project's ideas onto what the repo already has, and credits what it borrows. |
| `qa` | Runs a QA pass on a feature in a real browser — Claude in Chrome where the session has it, a Playwright fallback where it does not — reproduces every failure before reporting it, and publishes a report with a verdict, findings, evidence, and what was not covered. |

`check` only reads, unless `--plan` asks it for a plan file. `check-iterate` and `plan-execute` stage their work; neither commits.
`debug` edits but never stages or commits. `sessions` changes nothing unless you pick what to archive or release. `async-daily`, `pr-triage`, `session-report`, and `qa` are read-only in the repo; `pr-triage`, `session-report` and `qa` each publish an artifact, and `session-report` may comment its link on the branch's PR. `qa` is the only skill here that acts on a running app, so it confirms the target with you before it starts and refuses destructive checks against production.
`steward`, `pr-land` and `feature` re-run a failed CI job without asking, once per check per head. `perf` edits and may open a PR for a measured win. `pr-review` posts one `COMMENT` review and changes no code; `--dry-run` and `--branch` post nothing. `pr-land` pushes fixes only to a
branch you own or asked it to drive, and merges only the PRs you named — asking it is
the approval.
`pr-merge` commits, pushes, and opens a PR for this session's branch, then hands it to `pr-land`;
typing it is the approval to merge that PR and archive the session.
`plan-issues` writes issues and the plan files' `issue:` fields, then commits the plan files and opens a PR for them that it never merges. It never closes an issue, and never rewrites one that existed before the run; it only refreshes the bodies of the issues it just created, once their sibling numbers exist. It, `feature` and `pickup` lock every issue they file or claim, so only people with write access can comment on the issues agents read. `decide` comments and relabels, and only on an answer the owner gave; it closes an issue, or starts a session to merge or run something, only when that answer says to. `pickup` commits, pushes and opens the PR for the one stage it claimed, and leaves the merge to you or `pr-land`.
`feature` is the exception to all of it — it plans, commits, pushes, opens PRs, and merges
them on its own, which is why it stops for an explicit human approval of the plan
before it builds anything, unless you approved the plan earlier (a `ready` parent) or
handed it an approved plan file by name. A plan you kept back in `/plan` still gets
that stop.

**Agents**

| Agent | Role |
| --- | --- |
| `checker` | Read-only collector. Assumes the branch's diff is broken and hunts for evidence: a concrete input, a caller that did not adapt, a test that would still pass if the code were wrong. Grounds itself in the repo's own agent guidance first, read at the diff base so the branch cannot rewrite its own rules, so a settled convention is never a finding. |
| `pr-adversary` | Read-only reviewer for one `feature` review round. Same mandate as `checker`, but it reads a pull request's fetched head at a fixed SHA, from the diff file the lead wrote and read-only git, rather than a working tree, and it also polices the things only a fan-out run can get wrong: files outside the slice's lane, drift from the plan, and edits that weaken the very gates the run merges on. |
| `verifier` | Read-only refuter. Takes another reviewer's findings and tries to refute each one, confirming only what it can trace itself and marking what it cannot settle `UNDECIDED`. The two agents have opposite mandates on purpose. `feature` sends it every blocking finding, and `check-iterate` only one that no test can settle. |
| `run-reconciler` | Read-only state collector for one `feature` wake. Checks every ledger row (or just the one whose PR caused the wake) against GitHub and the worker sessions and returns only the rows that drifted; in `gate` mode it returns the merge gate's facts for one PR at its head. Either way, raw PR and CI payloads never fill the long-lived lead's context. |

All four run on Sonnet (the `sonnet` alias, so a new release reaches them without an edit here), the reviewers at medium effort and `run-reconciler` at low. `/feature` runs the workers that write code, and the static acceptance pass, on Opus. Finding and refuting stay on Sonnet because Opus did them no better [when measured](evals/README.md#decisions-it-has-made), at about twice the cost.

**Conventions**

| Skill | What it covers |
| --- | --- |
| `typescript` | `type` over `interface`, `Result` for fallible functions, ESM paths, `.catch` over try/catch assignment. |
| `tests` | Vitest and Playwright rules, running suites scoped, seeing each test fail once, property tests, and where defects slip past. |
| `comments` | Why-not-what comments and JSDoc, and never narrating the change. |
| `vue-components` | Composition API structure, typed props and emits, Tailwind, accessibility. |

## Working from issues

`plan-issues`, `feature`, `pickup` and `decide` together run a roadmap kept as GitHub issues. Each plan file in `.claude/plans/` is a parent issue labelled `plan`, and each of its stages is a sub-issue, one PR each. Every parent sits under one issue labelled `roadmap`, whose sub-issue order is the order work is picked up in. The plan file holds the spec, and the issues hold the state.

| Command | What it does |
| --- | --- |
| `/plan <what to build>` | Research the request in the repo, ask every question the build could raise (each skippable, up to four per prompt), write the plan, have a fresh-context agent review it, and ask you to approve it. Where a `roadmap` issue exists, it also asks where the plan goes in the queue and files it: `ready` if you approved it, backlog if not. |
| `/plan <what to build> --explore` | The same, for a direction rather than a spec: it first says what it found and the ways it could go, and after the questions restates the goal and scope for you to confirm before drafting. |
| `/plan-issues [plans…]` | File plans as issues, or file what is new in them. An open issue that already is a stage's work is attached as that stage instead of a duplicate being filed, and one the stage also fixes is attached under it; records each issue number back in the plan. Rerunning creates only what is missing. |
| `/plan-issues --dry-run` | Print what would be filed, and file nothing. |
| `/plan-issues --no-root` | File without creating or using a `roadmap` issue. |
| `/plan-issues --no-match` | Skip matching. By default every new stage is first matched against the repo's open issues, and an issue that is that stage's work is attached instead of a new one being filed. |
| `/feature #N` | Build parent issue N: a session and a PR per open stage, review, merge, close the issues. A parent labelled `ready` runs without stopping; a backlog one is settled and approved with you first. |
| `/feature --next` | Claim the first parent under the `roadmap` issue that nobody holds and nothing blocks, `ready` or backlog, and build it, approving a backlog one with you first. Only one backlog parent waits for your approval at a time. First archives the lead sessions of earlier `--next` runs that finished cleanly (tracking issue closed, session idle), once each; escalated runs keep theirs. |
| `/feature --next --max-runs N` | The same, unless N parents already have a live run (a lead still working, or a ledger updated within its own bounds). There is no cap without the flag: how many runs go at once is yours to decide. Fit for a recurring scheduled task: approved parents build unattended, and a backlog one waits in its session for you to approve it. |
| `/feature --status <slug>` | Report a run from its tracking issue; change nothing. |
| `/feature --abort <slug>` | Stop a run; keep its branches and PRs. |
| `/pickup #N` | Work one stage by hand: approve its plan with you first if it is still backlog, claim it (the `in-progress` label, you as assignee, and you added to the parent's assignees), keep its status comment current, push at checkpoints, and close it with the PR's `Fixes` line. |
| `/pickup next` | The same, for the first buildable stage of the first parent nobody holds, `ready` or backlog. |
| `/decide` | Ask the owner every `needs-decision` question, up to four per prompt: each stands alone, with at most three options (recommended first) plus **Skip for now**; answering one under Other discusses it first. Records each answer on its issue and relabels it (skipping any you already answered in the asking session, and messaging that session when you answer here). It never approves plans: that happens in `/plan`, or when one is picked up. Once every question has been asked, it runs `/sessions --archive`, which asks before archiving anything. |
| `/decide #N …` | Only those issues, with no `/sessions` at the end. |
| `/decide --watch` | Make this session the decisions session: it registers on the `roadmap` issue, agents message it when they ask, and an hourly check catches the rest. It never runs `/sessions`. |
| `/decide --unwatch` | Stop being the decisions session. |

The labels: `ready` (approved by you, in `/plan` or when it was picked up, so agents build it without asking), backlog (a `plan` parent with none of `ready`, `needs-decision` or `deferred`: filed without your approval, waiting for someone to pick it up), `needs-decision` (waits on the owner), `deferred` (wanted, not scheduled), `in-progress` (claimed), `plan` (a parent issue), `roadmap` (the ordering issue), `follow-up` (something a `/feature` run left behind; nobody builds it until you answer it or run `/feature #N` on it) and `feature-run` (a run's tracking issue, which holds its ledger). [`pickup`](.claude/skills/pickup/SKILL.md) defines them, along with the claim, checkpoint and 24-hour takeover rules every agent follows, and the assignee rule: a stage is assigned to whoever is building it, and its parent to everyone building or who built one of its stages.

## Evals

`evals/` scores `/check` and `/check-iterate` against fixture diffs with planted
bugs. It compares any two refs, so a change to a skill or agent ships because it
measured no worse, not because it read better, and it compares a skill with no
skill at all (`--ref BARE`) or with the built-in `/code-review` (`--ref BUILTIN`),
which is the test of whether the skill is still worth having. Run that comparison
when a new model ships:

```
python3 evals/run.py --skill check --ref main --ref WORKTREE
```

See [`evals/README.md`](evals/README.md) for what it grades and how to add a case.

## Tests

Every script in the repo has tests in `tests/`: the skills' bundled scripts,
`scripts/validate.py` and `evals/run.py`. They use only the standard library's
`unittest` (`plan-issues.py` itself needs PyYAML) and never call a model or the
network. CI runs them on every pull request, after the validator and the eval
fixture self-test:

```
python3 -m unittest discover -s tests -t .
```

`tests/test_every_script_is_tested.py` fails when a script has no test file that
names its path, so a new script cannot land untested.

Two more checks run on every pull request. The title has to be a conventional
commit (`feat(plan): …`, `fix(skills): …`), because it becomes the squash commit's
subject, and CodeQL scans the Python and the workflow files.

## Where these came from

These grew out of working across different projects and out of reading how
engineering teams at other companies run their day-to-day — how they review,
plan, report status, and land changes — rather than being lifted from any one
codebase. A habit that kept paying off in more than one project became a skill;
a process described well in an article was adapted until it worked for an agent.
`typescript` and `tests` had drifted into several versions across projects — the
richest of each was kept and its project-specific commands generalised.

Repo-specific paths, package names, and task-runner commands are either removed
or stated with the condition under which they apply. `pr-review` resolves the
repository from `origin` rather than assuming one, and reads whatever agent
guidance the repo has instead of a fixed list of files.

## What is deliberately not here

Skills that only work inside one repo stay there — anything tied to a specific
layout, fixture set, or toolchain. `session-report` replaced one such
repo-specific `report` skill with a rewrite that depends only on git and the
Artifact tool, and is renamed so it never collides with the original. The bar
for adding something here is that it would work unchanged in a repo that has
never seen it.

## Adding a skill

1. `.claude/skills/<name>/SKILL.md`, with any references and scripts beside it.
2. Write the `description` for triggering — what it does *and* when to reach
   for it, in the words someone would actually use.
3. Leave out what the model already does unprompted. Write the house rule, the
   constraint it cannot see, or the failure that made the rule necessary.
4. Strip repo-specific paths, package names, and commands, or state the
   condition under which they apply.
5. Add it to the [Skills](#skills) table above, and a workflow skill to the plugin
   description in `.claude-plugin/marketplace.json`. Nothing checks either list.
6. `python3 scripts/validate.py`.
7. A bundled script gets `tests/test_<skill>_<script>.py`, which runs it the way
   the skill does (see [Tests](#tests)).
8. If it changes how `check`, `check-iterate`, or their agents behave, run the
   eval (`evals/`) against `main` before merging.

The validator checks each skill's frontmatter `name` matches its directory, that
it has a description within Claude Code's listing limit that says `Use when` or `Use for`
within its first 200 characters and has no unquoted `: ` or ` #`, that its body fits in what
Claude Code keeps after a compaction (about 5,000 tokens), that no file pins a model
version instead of an alias, that every
`<skill dir>/…` pointer and relative Markdown link resolves, that no Cursor
`mdc:` links survived the move, that `allowed-tools` names the subagent tool as
`Agent` (its old name, `Task`, is only kept as an alias), that
every `subagent_type` a skill spawns has an agent file, and that no bundled file
sits there unreferenced. Agents get the same treatment against the fields the
sub-agent docs define (`model`, `effort`, `color`), and every agent that rates
findings `high | medium | low` must carry the same severity rubric word for word —
an agent file cannot point at a shared reference, so the copies are compared instead.

## Adding an agent

1. `.claude/agents/<name>.md` with `name`, `description`, `tools`, and a model.
2. Give it one mandate and state it in the first paragraph. `checker` assumes the
   code is broken; `verifier` assumes the finding is. An agent that hedges
   between two stances does neither job well.
3. Define its output format in the file, so the skill that spawns it can parse
   the result without restating the schema in every prompt.
4. List it under `agents` in `.claude-plugin/plugin.json`, or plugin installs do not
   get it, and add it to the Agents table above. Nothing checks either list.
5. `python3 scripts/validate.py`.
6. If it changes how `check`, `check-iterate`, or their agents behave, run the
   eval (`evals/`) against `main` before merging.

## License

[MIT](LICENSE).

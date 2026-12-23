---
name: plan
description: Write or update a plan file, .claude/plans/{slug}.plan.md, asking every question the build could raise up front, then reviewed and approved. Use whenever a plan is asked for, including from plan mode, or a message starts with `--explore`, instead of giving the plan in chat. Files it as issues where the repo tracks plans that way.
argument-hint: "<what to build> [--explore]"
---

# Writing plans

Write plans as plan files: `.claude/plans/<slug>.plan.md` — YAML frontmatter, then a Markdown body. This is our own **stages** schema (below), rendered by the plan-preview extension; it is **not** the `.md` **rules** schema in `.claude/rules/`.

A plan is a **checklist of deliverables in the frontmatter** plus **narrative detail in the body**. Small work is a flat `todos` list; larger work is broken into **stages**, each a mini-plan with its own goal, todos, and exit criteria.

A plan without a populated `todos` list (flat, or inside every stage) is incomplete — never hand back a plan with an empty or missing todos array.

## Invocation

Invoke as `/plan <what to build> [--explore]`.

The aim is a plan that can be built without coming back to the user, so every question the build could raise is asked here. The steps, with or without the flag:

1. **Research** (below).
2. **Ask.** Read `<skill dir>/references/questions.md` and follow it: find every point where a builder would have to stop or guess, settle what the repo answers, and ask the rest, up to four questions a prompt.
3. **Draft,** as the rest of this skill says. A staged plan is also sliced and pre-flighted (**Stages a run can build**).
4. **Review the draft** (below). No plan skips it. Ask any question it turns up.
5. **Approve.** One prompt, as `questions.md` says. An approved plan is built by `/feature` without another stop.
6. **File it,** where the repo tracks plans as issues.

**`--explore`** is for a request that is a direction rather than a spec. Before step 2, say in a few lines of chat what exists now, what the request seems to mean against it, and the two or three ways it could go, so a wrong premise is corrected cheaply. After the questions, restate the goal, what is in and out of scope, and how done will be judged, then ask once: **Looks right (Recommended)** or **Change something**. The confirmed statement becomes `## Context`, `## Out of scope` and `## Acceptance`.

With no one there to answer, ignore `--explore`, ask nothing, and say so.

A message that starts with `--explore` but no `/plan` is this skill with the flag. In a repo with `.claude/plans/`, a plan made in the harness plan mode is still a plan file: write it to `.claude/plans/{slug}.plan.md` in this schema, not only to `~/.claude/plans/`, where one past run's plan landed and the repo never saw it.

## Research first

Before drafting any plan, read what bears on the request: the code it touches, the plans in `.claude/plans/` (one may already cover it, or the new one may depend on or collide with it), related open issues, and recent history in the area. For broad reading, spawn an `Explore` agent with `model: "sonnet"` and keep its conclusions, not the files. Scale it to the request: a one-file change needs that file and its callers, not a survey. What the research settles goes into the plan as fact, and a question the repo answers is never put to the user.

## Stages a run can build

In a staged plan, **one stage is one worker, one branch and one PR**. Slice it by `feature` → `references/fan-out.md` → **Slicing rules**, give each stage's body section its `**Owns:**` line and make its `verification` a command, then run that file's **Pre-flight** and fix the plan until it passes. Done here, it cannot surface later as a change to a plan the user already approved.

## Review the draft

Every plan is reviewed with fresh eyes once it is drafted and its frontmatter parses, before it is handed back or filed with `plan-issues`. The agent that wrote the plan is already sure it works, so the review comes from one that has not seen how it was reached.

1. **Spawn one reviewer.** One `general-purpose` agent with `model: "sonnet"`. Give it the plan file's path, the brief, and the repo; not your reasoning, your research notes or the options you rejected. The brief is the request as the user gave it, word for word, plus the answers they gave (and in `--explore`, the confirmed statement).
2. **Ask it to find what would make the plan fail,** each finding with the plan line and the file or command that shows it:
   - a deliverable the brief asks for that no stage or todo covers, or a stage that does work the brief did not ask for;
   - a todo with no done-signal, or one too big to check;
   - a wrong dependency order: a stage or todo that needs something a later one makes;
   - a file, symbol or caller the work must change that no todo names, or a path or symbol the plan names that does not exist;
   - `verification` or `## Verification` commands that cannot run as written in this repo;
   - a claim in the body that the code contradicts;
   - a collision with another plan in `.claude/plans/`;
   - for each stage, read as the agent that has to build it alone: a point where it would have to stop, guess, or wait for a person, and that the plan does not settle.
   It reads the code to check each one and reports only what it can show. It does not rewrite the plan or suggest style edits.
3. **Act on every finding.** Check it against the code yourself, since a reviewer can be wrong. Fix what has a factual answer in the plan. Ask what only the user can decide (`questions.md`, step 4); unanswered with no safe assumption, it becomes a `### Decision needed` in its stage. Drop what does not hold up, and keep the reason. Re-validate the frontmatter after the fixes, and re-run the pre-flight if one touched an `Owns`.
4. **Review once more only if the fixes changed the stages:** a stage added, removed, split or reordered. Give a fresh reviewer the new file and the same brief. Stop after two reviews; anything still open goes in `## Approach` as a known risk.
5. **Say what the review changed** when handing back: the findings fixed, any that became decisions, and any dropped with the reason. Do not add a review section to the plan file itself.

When updating a plan that already exists, review the stages and todos the update added or changed. A status flip or a typo fix needs no review.

## Frontmatter — flat (small plans)

```yaml
---
name: <Short title>
overview: <1–2 sentences — what changes and why. The only summary a reader sees before opening the plan.>
todos:
  - id: <kebab-case-slug>       # stable + unique across the file
    content: <one-line actionable pointer — see rules below>
    status: pending             # pending | in_progress | completed | cancelled
---
```

## Frontmatter — staged (larger plans)

Use `stages` when the work has distinct phases that land and verify independently. Each stage is a self-contained mini-plan; the reader can see its goal, its todos, and how it's judged done without opening the body.

```yaml
---
name: <Short title>
overview: <1–2 sentences — what changes and why.>
stages:
  - id: <kebab, unique across the file>
    title: <stage name>
    goal: <one line — what this stage achieves>
    verification: <one line — the exit criteria / how you know it's done>
    status: pending             # optional; otherwise derived from its todos
    todos:
      - id: <kebab, unique across the file>
        content: <verb-first, names the file/symbol — see body>
        status: pending         # pending | in_progress | completed | cancelled
  - id: <next stage…>
    # …
---
```

- **`id`s are unique across the whole file** (stage ids and todo ids alike) — status toggling and progress tracking key off them.
- Order stages, and todos within a stage, **by dependency** (earliest first).
- A stage's `status` is derived from its todos unless set explicitly (use explicit to mark the active/cancelled stage).

## Plans filed as issues

In a repo that tracks plans as GitHub issues (the `plan-issues` skill), a plan may also carry `roadmap`, `spec`, `priority` and `labels` at the top level, and `issue`, `related` and `labels` on a stage. `plan-issues` documents them and writes `issue:` itself. Once a stage has an issue, the issue's open or closed state is its status, so do not keep that stage's `status:` in sync by hand. Write each stage's `## <title>` body section so it stands alone: it becomes the sub-issue's body.

### Filing the plan: the last step

In such a repo, a plan this skill writes is filed as issues before the skill hands back, so the work can be picked up at once. Skip this step when `/feature` is drafting the plan in its Phase 1: a run that wants issues uses issue mode. In a repo with no such issues, the plan file is the record. Only if the user picked **Approve**, add `**Approved:** by the owner, YYYY-MM-DD, against <default branch> @ <sha>` to `## Decisions`, and say that `/feature <slug>` builds it.

1. **Does the repo track plans as issues?** Take `owner/repo` from `git remote get-url origin` and look for an open issue labelled `roadmap` (`gh api -X GET 'repos/<owner/repo>/issues?state=open&labels=roadmap'`, `pickup` → "Writing to GitHub"). If there is none, stop here: the plan stays a file.
2. **Where it goes in the queue** is asked in the approval call, unless the user already said. The options are the end of the queue (the highest `priority:` among the plans in `.claude/plans/` plus 10), next, or a named place, each named by what the neighbouring plans do ("before the search rewrite"), not by their ids. The answer becomes its `priority:`, set against the other plans'. A dismissed prompt means the end of the queue. If a stage still has a `### Decision needed`, add `labels: [needs-decision]` to it, but only when the plan was approved: in a backlog plan it stays unlabelled, and is asked at pickup.
3. **File it.** Run the `plan-issues` skill on this one file (`/plan-issues .claude/plans/<slug>.plan.md`). It matches each stage against the open issues first, files the parent and its stages, places the parent under the `roadmap` issue by priority, and records every number in the plan. The same applies when this skill adds stages to a plan that is already filed (it has `issue:`): `plan-issues` files only what is new, and reopens the parent if it was closed.
4. **Open the PR.** Once the issues are filed and their numbers are recorded in the plan, `plan-issues` commits the plan file, pushes it and opens a pull request that holds only the plan change (`plan-issues` → Procedure, step 7). Running `/plan` is the request for that PR. The issues link to the plan file on the default branch, so they show the old plan, or none, until this PR merges. Do not merge it or wait for CI here: landing it is a separate step for the owner, or `/pr-land`.
5. **Record the approval,** only if the user approved the plan. Do it last, because it lets a run start: post the approval comment on the parent and add `ready`, as `pickup` → `references/approving.md` → **Recording an approval** says. Each stage labelled `needs-decision` gets its decision request (`decide` → "Asking for a decision"). Otherwise the parent stays backlog. An update to a plan that is already approved gets the same prompt, and an approval posts a new comment. Without one, file each new stage with `labels: [needs-decision]`, because the parent's `ready` would otherwise let a run build it, and post its decision request: whether to build this stage as written in the plan at that commit, with its assumptions and any `**Pre-approved:**` line quoted. That answer is the stage's approval.
6. **Report and finish.** Report the PR link, the parent issue, whether it is approved or waits in the backlog (with the open decisions that will be asked at pickup), the stages created, the open issues matched, where the plan sits in the queue, and anything under **Before the run**. End by saying that this session is done: the plan is filed, the PR is open, and merging the PR is the only step left. An approved plan can be built before it merges, with `/feature #<parent>`. Then stop. Do not start building a stage in the same session.

## Todos — a checklist of deliverables, not the spec

- **Always populate this list.** Every plan has at least one todo; break multi-file or multi-step work into one todo per independently-shippable deliverable.
- **Verb-first and specific.** Name the primary file/symbol touched, e.g. `"Add backup config schema + parser — see Config file format"`, not `"Config handling"`.
- **Independently checkable.** A reader can tell when each is done. If you can't state a done-signal, the todo is too big — split it.
- **Point to the body, don't restate it.** End `content` with `— see <Section>`; the full detail lives in that section and is never duplicated into the todo.
- **Keep `id` stable** once work starts.

## Executing a plan — keep the status live

A plan is not a write-once artifact. While you execute it, the plan file is the live progress tracker, so keep the frontmatter `status` fields in sync with reality:

- Flip a todo to `in_progress` when you start it and to `completed` the moment its work lands — one item at a time, not batched at the end. Use `cancelled` for a todo you drop, with the reason in the body.
- A stage's `status` derives from its todos unless set explicitly; set it explicitly to mark the stage you are actively working (`in_progress`) or one you are skipping (`cancelled`).
- Keep every edited scalar YAML-parseable (see the rules below) — appending a status note to a `content:` value is the most common way to break the render.

This keeps the plan-preview extension showing accurate progress and leaves an honest record if work is paused and resumed.

## Frontmatter is YAML — keep every scalar parseable

The frontmatter between the `---` fences is parsed as YAML. A single malformed scalar makes the **whole plan fail to render** in the Plan Preview extension — and the failure is silent (no error in the file itself). The free-text fields (`overview`, `content`, `goal`, `verification`, stage `title`) are where this breaks, because they hold prose that often contains YAML metacharacters. This bites most often when *appending status notes* to a `content:` value after work lands.

Rules for any unquoted free-text scalar:

- **No `: ` (colon-space) inside the value.** YAML reads it as a nested mapping and errors with `mapping values are not allowed here`. This is the #1 breaker. Reword — use ` — ` (em-dash) or `—` instead of `: ` (e.g. `raw_bind_parameter idiom — fs_uid binds once`, not `raw_bind_parameter idiom: fs_uid binds once`). A colon with **no** following space is fine (`state.rs:1672`, `ratio 3:1`).
- **No leading indicator char.** A value starting with `` ` `` `#` `&` `*` `!` `%` `@` `|` `>` `[` `{` `,` `?` `-` must be quoted or reworded. In particular a leading backtick (```` `foo` returns… ````) breaks parsing — lead with a word instead (``the `foo` accessor returns…``).
- **No unescaped `#` after a space** — YAML treats ` #` as a comment. Reword or quote.
- **If you must keep a metacharacter,** wrap the whole value in single quotes and double any internal single-quote (`content: 'uses ''foo'': bar'`). Prefer rewording over quoting so the file stays visually uniform.

**Before saving any plan, validate the frontmatter parses.** Extract the block between the first two `---` and run it through a YAML parser, e.g.:

```bash
sed -n '/^---$/,/^---$/p' <plan>.plan.md | sed '1d;$d' | python3 -c 'import sys,yaml; yaml.safe_load(sys.stdin); print("YAML OK")'
```

A non-zero exit or anything but `YAML OK` means the plan will not render — fix the offending scalar before handing back the plan.

## Body — concise but concrete

The body is where problem-specific detail lives — keep the *prose* tight, not the *substance*. Prefer short declarative sentences, tables, and code/interface sketches over paragraphs. Every claim should be checkable against a real file, type, or command — no vague hand-waving ("handle edge cases appropriately").

Cut anything a reader can already infer from the codebase (file layout, existing conventions) unless this plan changes it. State only what's new, different, or a real decision.

Soft-wrap prose: one line per paragraph/bullet, no manual hard-wraps — they render as cramped, ragged columns in the plan view (code blocks and tables are exempt). Link every file mention as a clickable path.

Recommended sections, in order — drop any that don't apply (a one-file change can be three short sections). For a staged plan, mirror the stages: one `## <Stage title>` section per stage holding its deliverable-level detail.

1. `## Context` / `## Problem` — what exists now and why the change is needed. A few sentences, not a narrative.
2. `## Approach` — key decisions and their rationale; include only when there's a real choice to justify (naming, algorithm, layout). Skip for mechanical work.
3. One `## <section>` per deliverable (or per stage) — the actual work: what to do, which files, a short code/interface sketch. Every todo traces to one of these.
4. `## Decisions` and `## Acceptance` — for a staged plan, as `questions.md` → **What goes in the plan** shows.
5. `## Out of scope` — what this deliberately does **not** change. Guards against scope creep.
6. `## Tests` — what to cover; name the existing test files to mirror.
7. `## Verification` — the exact commands to run before it's done (e.g. the scoped unit-test, type-check, and format commands for the packages the plan touches).

Use tables for file→role maps, fenced blocks for interfaces/config, and `mermaid` for non-trivial flows. If a section is trending long, ask whether it's actually two deliverables that should split into two todos (or two stages).

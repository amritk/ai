---
name: session-report
description: Publish what was done in this session as a linked Claude artifact — a run report the person who was not watching, or the PR reviewer, can read once: what was asked, what changed, what was verified, what was found and fixed, and what still needs a human. Use for "/session-report", "write up what you did", "publish a report", "send me a summary I can share", when handing work over, and at the end of /plan-execute and /feature. Reads the session's own record and git; never invents progress.
argument-hint: "[title] [--for <plan path | pr number | branch>] [--issue <owner/repo#N>] [--no-publish]"
allowed-tools:
  - Read
  - Grep
  - Glob
  - Write
  - Artifact
  - ToolSearch
  - Bash(git status:*)
  - Bash(git diff:*)
  - Bash(git log:*)
  - Bash(git remote:*)
  - Bash(git rev-parse:*)
  - Bash(git merge-base:*)
  - Bash(gh api:*)
---

# session-report

Turn the work this session did into one page with a link. The reader was not here: they are picking the work up, reviewing it, or deciding whether it is done. The page has to let them do that without the transcript.

Invoke with `/session-report [title] [--for <what>] [--issue <owner/repo#N>] [--no-publish]`.

**Arguments** (from `$ARGUMENTS`):

- Free text: the report's title. Default: the plan name, the PR title, or the branch name, in that order of availability.
- `--for <plan path | pr number | branch>`: what the report is about, when it is not obvious from the session. A plan path pulls in the plan's todos and verification; a PR number pulls in its title and links; a branch sets the diff scope.
- `--issue <owner/repo#N>`: also put the whole report on that issue as one markdown comment (Phase 3, **On an issue**), so it can be found from the issue long after the session and its file are gone. `/feature` passes its tracking issue.
- `--no-publish`: write the HTML file and hand it over instead of publishing. The default is to publish; a report nobody can link to is a transcript.

**Facts only.** Every line on the page is something the reader can check against the branch, the plan file, or a command's output. Write from the ledgers, plan statuses, test output, and `git` — not from memory of what you meant to do. If something was not verified, the page says so. If nothing changed, the page says that too, rather than being padded.

---

## Phase 1: Gather

Collect what exists; skip what does not.

1. **Scope.** `git rev-parse --abbrev-ref HEAD`, the `origin` remote as `owner/repo`, and the merge-base with `origin/main` (fall back to `main`). `git diff --numstat <base>` over the working tree is the change set; `git status --porcelain` adds untracked files. If HEAD is main and the tree is clean, the report is about something other than code (a review, a triage, a debugging diagnosis) and the diff sections are left out.
2. **The ask.** What the user asked for, in one or two sentences, in their words where possible.
3. **The plan**, when one was executed (`--for` a plan path, or the plan `/plan-execute` ran): every todo with its final status, grouped by stage with the stage goal; the reason beside each cancelled todo; the commands from its `## Verification` section with their results.
4. **The review loop**, when `/check-iterate` or `/plan-execute` ran: the ledger, one row per loop (found, confirmed, refuted, undecided, fixed, regression tests added), and every finding that reached verification with title, `file:line`, dimension, severity, the verifier's verdict, the collector's claim, and either the refutation or the fix in one sentence plus the regression test as `path::name`.
5. **Verification outside a plan**: any test, type-check, lint, or build command run this session and how it came out, including the ones that failed and were fixed.
6. **Open items**: the `skipped` ledger, findings still open when a loop ended, questions the user has not answered, anything you could not verify — each with `file:line` where it applies and what would settle it.
7. **Links**: the repo (`https://github.com/<owner>/<repo>`), the branch (`.../compare/main...<branch>`), and the pull request if one exists for the branch (`gh api -X GET "repos/<owner>/<repo>/pulls?head=<owner>:<branch>&state=all"`, its `html_url`, `title` and `number`; `pickup` → "Writing to GitHub"). Only link what you derived; never guess a URL.

## Phase 2: Write the page

Read the design guidance the session offers, the `artifact-design` skill or the artifact server's `guide` tool (topic `design`), and follow it. This is a utilitarian document: real typographic hierarchy, a palette, considered spacing, no hero. Light and dark themes, phone width.

Sections, in this order, leaving out any that are empty:

1. **Header** — the title, the repo and branch (linked), the base SHA, the date, and the outcome in one phrase: consensus after N loops, loop cap hit, plan complete with N cancelled, diagnosis only, and so on.
2. **At a glance** — a short row of numbers: todos completed of total, verification passed of total, loops, confirmed findings fixed of confirmed, files changed, items needing a human. Numbers only; detail lives below.
3. **What was asked** — the ask, and any scope decision made along the way (what was deliberately left out and why).
4. **Plan** — the todo checklist by stage, with cancellation reasons.
5. **Verification** — command, result, one-line note.
6. **Check loop** — the ledger table, then the findings grouped by loop. Refuted findings stay on the page, visually quieter: they are the evidence the loop did its job.
7. **Needs a human call** — the section the reader acts on; make it stand out.
8. **Files changed** — one row per path with additions and deletions.
9. **Notes** — coverage gaps, untracked files, commands that could not run, anything a reviewer should know before reading the diff.

No praise, no narrative of how the session went, no "might be worth checking". A reader should be able to stop after the header and the at-a-glance row and know whether to open the diff.

Write the file to the session's scratchpad (or `$TMPDIR` where there is none), never anywhere inside the repo: an untracked report file in the working tree trips the repo's stop hooks and can be committed by the next `git add`.

## Phase 3: Publish

**On an issue**, with `--issue`, first and before any publish: post the report as one markdown comment on that issue. It needs no prompt, so it lands even when the publish below waits on one or is declined. The page's sections, in the same order and with the same facts, as GitHub markdown: the header as a heading plus one outcome line, the at-a-glance numbers as one line, tables for verification, the ledger and files changed, and "Needs a human call" as a checklist. Every finding, refuted ones included, goes inside a `<details>` block per loop or per PR, so the comment opens short. The first line is `<!-- session-report -->`; the header line after the title names where the page is (the artifact URL once published, or the file name) and is edited in once Phase 3 knows it. GitHub caps a comment at 65,536 characters: if the report is longer, keep the header, the at-a-glance row, "Needs a human call" and verification whole, and shorten the longest tables to their first rows with a line saying how many rows were cut and where the full page is. Re-running in the same session, or on an issue that already holds a `<!-- session-report -->` comment written by this account, edits that comment (`update_issue_comment`) instead of adding another. The comment follows the attribution rule below.

Publish with the session's artifact tool: `Artifact`, or an artifact server's `publish_files` (find it with ToolSearch). Give it the icon it asks for (a favicon `📋`, or the word `report`), description "Run report for {title} on {branch}: what changed, what was verified, findings and fixes, and what needs a human." Keep the same file path when re-running in one session so the URL is stable.

The report is a Claude artifact with a link, not a file: this phase is not done until the tool has returned a URL. Only where the session has neither tool, `--no-publish` was passed, or the user declined the publish, hand the HTML file to the user (`SendUserFile` where the session has it) and say so. A declined publish is an answer: do not ask again in the same session.

A session that changed no code still gets a page. An investigation, a benchmark, or a comparison that ended in "no change" is finished work too, and the page says what was measured, what was decided, and why there is no PR.

When the branch has a pull request, add one comment on it with the link so reviewers find the report where they are looking. Every comment's body goes from a file with `-F body=@<file>`. End it with the attribution footer below, unless the repo's `CLAUDE.md` forbids tool attribution, in which case the repo wins and the comment carries none (`pickup` → "Writing to GitHub"):

```
---
_Generated by [Claude Code](https://claude.ai/code)_
```

Do not comment on a PR you did not open or drive unless the user asked for the link to go there.

## Phase 4: Terminal line

One line: the URL (and the issue comment's, with `--issue`), and the at-a-glance numbers after it. The page is the report; do not restate it in chat.

---

## Design notes

- **A prompt, not a pipeline.** The lead already holds every fact the page needs, so it writes the page directly; a schema and a build script would only add a second place for the format to drift.
- **Publishing is the deliverable.** The point is a link someone else can open. Writing the file and stopping is the failure mode this skill exists to prevent.
- **Refuted findings stay.** A report that shows only what was fixed cannot be told apart from one where nothing was checked. The ledger is the proof of work.
- **One skill owns the format.** `/plan-execute` and `/feature` end by invoking this skill rather than describing their own report, so a plan run, an autonomous feature run, and a hand-written `/session-report` produce the same page.

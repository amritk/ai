---
name: session-report
description: Write up what was done in this session as a run report the person who was not watching, or the PR reviewer, can read once — what was asked, what changed, what was verified, what was found and fixed, and what still needs a human — and put it where the work is tracked: a comment on the issue (or PR) the session worked, or a linked Claude artifact when there is none. With --close it also ends the session — files what is left as follow-up issues and archives the session unless it still has something to ask or act on. Use for "/session-report", "write up what you did", "publish a report", "send me a summary I can share", "close out this session", when handing work over, and at the end of /pickup, /pr-land, /pr-merge, /plan-execute and /feature. Reads the session's own record and git; never invents progress.
argument-hint: "[title] [--for <plan path | pr number | branch>] [--issue <owner/repo#N>] [--publish | --no-publish] [--close] [--keep]"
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
  - Bash(gh pr view:*)
  - Bash(gh pr list:*)
  - Bash(gh api -X GET repos/*/issues/*)
  - Bash(gh api -X PUT repos/*/issues/*/lock)
  - mcp__github__list_pull_requests
  - mcp__github__pull_request_read
  - mcp__github__add_issue_comment
  - mcp__github__update_issue_comment
  - mcp__github__issue_read
  - mcp__github__issue_write
  - mcp__github__get_me
  - mcp__Claude_Code_Remote__get_session
  - mcp__claude-code-remote__get_session
  - mcp__Claude_Code_Remote__archive_session
  - mcp__claude-code-remote__archive_session
  - mcp__Claude_Code_Remote__send_message
  - mcp__claude-code-remote__send_message
---

# session-report

Turn the work this session did into one report, kept where the work is tracked. The reader was not here: they are picking the work up, reviewing it, or deciding whether it is done. The report has to let them do that without the transcript, and it has to outlive the session, so its home is the issue the session worked, not the session's chat.

Invoke with `/session-report [title] [--for <what>] [--issue <owner/repo#N>] [--publish | --no-publish] [--close] [--keep]`.

**Arguments** (from `$ARGUMENTS`):

- Free text: the report's title. Default: the plan name, the PR title, or the branch name, in that order of availability.
- `--for <plan path | pr number | branch>`: what the report is about, when it is not obvious from the session. A plan path pulls in the plan's todos and verification; a PR number pulls in its title and links; a branch sets the diff scope.
- `--issue <owner/repo#N>`: the issue the report goes on. Without it, the home is worked out in Phase 3 (**Where it goes**). `/feature` passes its tracking issue.
- `--publish`: also publish the page as a Claude artifact when the report has a home on GitHub. Without a home, publishing is the default.
- `--no-publish`: never publish; with no home on GitHub, write the HTML file and hand it over instead.
- `--close`: after the report, end the session (Phase 5): file what is left as follow-up issues, then archive the session unless it still has something to ask or act on. `/pickup`, `/pr-land` and `/pr-merge` end with it.
- `--keep`: with `--close`, do everything but the archive.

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
7. **Links**: the repo (`https://github.com/<owner>/<repo>`), the branch (`.../compare/main...<branch>`), and the pull request if one exists for the branch (`gh pr view --json url,title,number`, or `mcp__github__list_pull_requests` with `head`; load it with ToolSearch). Only link what you derived; never guess a URL.

## Phase 2: Write the page

Load the `artifact-design` skill and follow it. This is a utilitarian document: real typographic hierarchy, a palette, considered spacing, no hero. Light and dark themes, phone width.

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

Write the file to the scratchpad, never into the repo.

## Phase 3: Where it goes

**The home.** The first of these that exists:

1. The issue named by `--issue`.
2. The issue this session worked: the one whose trusted `<!-- status -->` comment names this session (`pickup` → "Claim"), the `issue:` field of the plan `--for` names, or the first issue the branch's pull request closes (a `Fixes`, `Closes` or `Resolves #N` line in its body).
3. The branch's pull request.

With a home, **the comment is the report**: no artifact and no file in the session, unless `--publish` was passed or the user asked for a page. With no home, the report is the page (below), as before.

**The comment.** Post the report as one markdown comment on the home. It needs no prompt, so it lands even when a publish waits on one or is declined. The page's sections, in the same order and with the same facts, as GitHub markdown: the header as a heading plus one outcome line, the at-a-glance numbers as one line, tables for verification, the ledger and files changed, and "Needs a human call" as a checklist (with `--close`, each item links the follow-up issue that holds it once Phase 5 has filed it). Every finding, refuted ones included, goes inside a `<details>` block per loop or per PR, so the comment opens short. The first line is `<!-- session-report -->`; when a page is also published, the header line after the title links it, edited in once it exists. GitHub caps a comment at 65,536 characters: if the report is longer, keep the header, the at-a-glance row, "Needs a human call" and verification whole, and shorten the longest tables to their first rows with a line saying how many rows were cut. Re-running in the same session, or on a home that already holds a `<!-- session-report -->` comment written by this account, edits that comment (`update_issue_comment`) instead of adding another. When the home is an issue and the branch has a pull request, add one line on the PR linking the report comment, so reviewers find it where they are looking. Do not comment on a PR you did not open or drive unless the user asked for the link to go there.

**The page**, when there is no home, or with `--publish`: publish with the Artifact tool, favicon `📋`, description "Run report for {title} on {branch}: what changed, what was verified, findings and fixes, and what needs a human." Keep the same file path when re-running in one session so the URL is stable. Without a home, this phase is not done until the tool has returned a URL: a report nobody can link to is a transcript. Only where the Artifact tool is genuinely absent from the session, `--no-publish` was passed, or the user declined the publish, hand the HTML file to the user (`SendUserFile` where the session has it) and say so. A declined publish is an answer: do not ask again in the same session.

A session that changed no code still gets a report. An investigation, a benchmark, or a comparison that ended in "no change" is finished work too, and the report says what was measured, what was decided, and why there is no PR.

Every comment ends with the attribution footer below, unless the repo's `CLAUDE.md` forbids tool attribution, in which case the repo wins and the comment carries none:

```
---
_Generated by [Claude Code](https://claude.ai/code)_
```

## Phase 4: Terminal line

One line: the report comment's URL (and the page's, when one was published), and the at-a-glance numbers after it. The report is on GitHub; do not restate it in chat.

## Phase 5: Close the session (`--close`)

A session that finished its work leaves nothing behind but GitHub: the report is a comment, everything left over is an issue, and the session is archived. It stays open only when it still has something to say to the user or something to act on. `/feature` closes its lead the same way, with more steps (`feature` → Phase 8).

1. **File the follow-ups.** Every item in "Needs a human call", and anything else the session leaves undone, becomes one GitHub issue, unless an issue already holds it: the issue the session worked keeps its own unfinished work (its `<!-- status -->` comment names the next step), and an item someone already filed is linked, not filed again. Each new issue is labelled `follow-up` and never `ready`, so no agent builds it until the owner says so (`pickup` → "The labels"). One that asks the owner a question also gets `needs-decision` and a decision request in the shape `decide` → "Asking for a decision" gives, with `**Session:**` this session's id, so `/decide` asks it; message the decisions session once for all of them if the `roadmap` issue names one. The body: first line `<!-- follow-up: <owner/repo>#<home>/<key> -->` (the key names the item: `next`, `finding-<n>`, `report-<n>`), then a title-worthy first sentence, the evidence with links (PR, job, `file:line`), a link to the report comment, and how to pick it up (`Build it with /feature #<this issue>` or `Answered in /decide`). Before filing, skip any item whose marker is already on an issue labelled `follow-up`, open or closed, written by this account, so a re-run files only what is missing. Lock each one as soon as it is filed (`pickup` → "Locked issues"). Then edit the report comment so each item links its issue. With no home on GitHub, file nothing: the items stay in the page, and the session stays open (step 2).
2. **Archive or keep.** Archive the session unless one of these holds. Each is a reason the session is still the only place something lives, or still has something to do:
   - **Work only this container has.** `git status --porcelain` shows uncommitted changes, or `git log @{u}..HEAD` shows unpushed commits. Archiving would lose them: say so, and keep it.
   - **The record did not land.** The report comment or a follow-up issue failed to post, or there was no home on GitHub at all. This session is then the only copy.
   - **A question is open.** An issue this session labelled `needs-decision` still carries it. Ask the questions in chat as the last thing in the turn (`decide` → "Ask in the session too"), so the owner can answer here or in `/decide`.
   - **Something is still in flight.** A pull request this session was driving has not merged or closed, or a check-in it scheduled is still pending. The skill driving it (`pr-land`) closes out again when it ends.
   - **Not started for this.** The command that led here ran inside a longer conversation (the session's first message is something else), and the user did not ask to archive. Archiving would end a conversation they are still having: say in one line that the session can be archived, and keep it. `--archive` on `/pr-land`, or typing `/pr-merge`, is the user asking.
   - **`--keep`** was passed.

   A session another agent or a schedule started, or whose first message is the command that led here, counts as started for this.
3. **Last message.** One line with the outcome, the report comment's link and the follow-up issues filed, or, when keeping the session, which reason above holds. Then, when archiving, make `archive_session` on this session (`get_session` with no id gives its id) the very last tool call. Nothing is lost by it: the report comment and the follow-ups hold everything, and `unarchive_session` brings the session back. If the archive is refused, say so in one line and do not retry.
4. **When an open question is answered**, in this session (record it as `decide` → "An answer in the session" says) or by a message from `/decide`: re-read the issues it asked on. While any still carries `needs-decision`, end the turn in one line. Once none does, run steps 2 and 3 again: with nothing else holding it, the session archives itself.

---

## Design notes

- **A prompt, not a pipeline.** The lead already holds every fact the page needs, so it writes the page directly; a schema and a build script would only add a second place for the format to drift.
- **The report lives where the work is tracked.** The point is something someone else can open after the session is gone. An issue comment is found from the issue, by the next session, by `/pickup`'s takeover and by a person scanning the list; a page or a file in the session is found only by whoever was there. Writing the file and stopping is the failure mode this skill exists to prevent.
- **Close by default, keep for a reason.** A finished session is clutter in the session list and a second place to look. Once the report and the follow-ups are on GitHub, the session holds nothing that is not also there, so it archives itself. Each reason to keep it names something only the session has: work not yet pushed, a record that failed to post, a question the owner may answer there, a PR it is still driving.
- **Refuted findings stay.** A report that shows only what was fixed cannot be told apart from one where nothing was checked. The ledger is the proof of work.
- **One skill owns the format and the close.** `/plan-execute`, `/pickup`, `/pr-land` and `/feature` end by invoking this skill rather than describing their own report or archive rule, so every session reports the same way and archives for the same reasons.

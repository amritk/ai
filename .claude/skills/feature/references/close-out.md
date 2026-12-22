# Close-out — the steps, follow-up issues, acting on the action items, chaining the next run, and the final summary

## The steps

Everything that tells the human how the run went comes first; anything that might wait on a permission prompt comes last. In every past run that reached close-out, the report publish waited on a prompt for between ten minutes and ten hours and was then declined, and the final comment, the cleanup and the notification all sat behind it.

Each step ticks its box in the ledger's `## Close-out` checklist when it finishes (`ledger.md`). Four past leads compacted during close-out and lost their place; a lead that resumes here starts at the first unticked box and re-reads only this file.

1. **Propose what the run learned** (`learned`). Group the review findings by root cause across slices: a mistake several workers made independently, or a false positive the collectors kept raising, is a repo convention nobody wrote down. Put the `CLAUDE.md` line you would add — verbatim and ready to paste, with the PRs that motivated it — in the closing comment and the report. Propose it; never commit it (`acceptance.md` → **What the run learned**).
2. **Write the next step** (`next step`). If the plan, a follow-up issue, or an escalation leaves work undone, write the `/feature` prompt that would pick it up — requirements, what is already on the default branch with PR numbers, and what this run learned — in one fenced block, ready to paste. Under it, list the run's **prerequisites**, each a line the lead can check by machine (**Chaining the next run**). Users asked for this by hand after most past runs.

   Then **file the follow-ups** (`follow-ups`). Everything the run leaves for later becomes a GitHub issue now, not a line in chat: the next step, each unmet criterion, each escalated slice outside issue mode, each proposed convention, the non-blocking findings held at convergence, red CI on the default branch. Each is labelled `follow-up` and never `ready`; one that asks the owner a question also gets `needs-decision` and a decision request, so `/decide` asks it. An item that already has an issue is not filed twice (**Follow-up issues**). Once filed, the next-step prompt is `/feature #<follow-up>`, which builds it from the issue.
3. **Final comment** on the tracking issue (`final comment`): the outcome table, what merged, the acceptance result, the CI jobs skipped on PRs by design named as never exercised (whether or not acceptance ran), what escalated and why, the proposed conventions, the next-step prompt and its prerequisites, every follow-up issue filed in step 2, and any branches left behind.
4. **Cleanup** (`cleanup`). `unsubscribe_pr_activity` for every PR; `delete_trigger` for the run's check-ins (a chained next-run watcher set up in step 9 is not a check-in, and stays); archive the worker sessions, acceptance included. The lead itself is archived last of all (step 10). If a cleanup step is refused (deleting a branch or archiving a session can be), do not retry it: list what is left, with the command to remove it, in the final comment.
5. **Close the issue** only if every slice merged **and** every criterion was met, and close the `follow-up` issue the run was started from with it (`completed`); otherwise drop its `in-progress`. In issue mode, run the parent's close-out (`issue-mode.md`, step 6). An escalation leaves the tracking issue open — that is the handoff. Rewrite the lead's title with the final marks (`session-titles.md`). The `✅` waits until after step 9, because the picks decide whether anything is left (**When the run is done**). A merge picked there can still complete an escalated run.
6. **Notify**: `PushNotification` the one-line outcome. The run started because nobody wanted to watch it; it ends by telling them how it went.
7. **The run report** (`report`). Unless `--no-report` was passed, write the run through the **`session-report` skill** with `--issue <owner/repo>#<tracking issue>`, with the ledger as its source — what was asked, what each slice changed, what was verified, every finding with its verdict, the acceptance table, and what escalated. `--issue` puts the whole report on the tracking issue as one markdown comment, before any publish prompt, so the run can be looked up later from the issue alone. Publish it as an artifact only if the human said yes to that at sign-off (SKILL Phase 1.6); otherwise run it with `--no-publish` and hand the file over with `SendUserFile`. If publishing is declined anyway, fall back to the file and do not ask again; the issue comment stands either way. Add the artifact link or file name to the report comment's header. In issue mode, the parent's status comment links the report comment. A report item in "Needs a human call" that no follow-up issue covers yet gets one now, as step 2 files them. Handing over the file is not the end of close-out: steps 8 to 10 still run.
8. **List what needs a human.** Gather every item that still needs someone to act or decide into one list. Sources: escalated slices and their reasons, criteria that were PARTIAL or NOT MET, follow-up issues opened, PRs left open, red CI on the default branch (with the out-of-plan fix session as an item the lead can start, `merge-gate.md`), the proposed `CLAUDE.md` line (add it or not), the next-step `/feature` prompt (run it or not), cleanup that was refused and what is left behind, and every item in the report's "Needs a human call" section. Each item is one line: the action or decision, then the link or the command. An item with a follow-up issue links that issue, so ticking it off later is closing the issue. Leave out anything already done. Merge duplicates. If nothing needs action, write `Action items: none`.
9. **Print the summary, then let the human act by picking** (`summary printed`). Print the **Final summary** below, action items last, and tick `summary printed` — the owner's action items reach the chat only here, and four past leads archived without it. Then ask with `AskUserQuestion` about the items the lead can carry out itself, one decision per question (**The selection prompt**). The next-step run always gets its own question. Do what was picked and nothing more; a picked merge still goes through the merge gate. A pick that has to wait for CI or a review round goes to a fresh session running `/pr-land`, because nothing wakes this lead after cleanup. Then print the list again with what was done ticked, and post it to the tracking issue. If a prompt is dismissed, act on nothing from it and ask nothing more. Skip the prompt if nothing can be offered.
10. **`The End`, then archive** (`archived`). Type `The End` as the very last line of the final message. It is the unambiguous signal that the run is over and no wake will act on it again (an answer to one of its questions only gets recorded), so it belongs only here, after every step above, including the picks from step 9. A chained next run does not delay it: the watcher is its own scheduled task. Just before printing it, append `closed out` to the ledger's log. Then **archive the lead**, done or escalated alike, unless `--keep-lead` was passed, `summary printed` is not ticked, or **questions are still open**: an issue the run logged as `asked #N` still carries `needs-decision`. Archiving: make `archive_session` on this session (`get_session` with no id gives its id) the very last tool call, after `The End`, and tick `archived` just before it. Nothing is lost by it — the ledger, the final comment, the report comment and the follow-up issues hold everything the run knows, and `unarchive_session` brings the session back.

    **With questions open**, the lead stays, titled with `❓` (`session-titles.md`), because it is where the owner can answer them: its final message asks them, once, just before `The End`, as `decide` → "Ask in the session too" says. An answer then wakes it, in its own session (recorded as `decide` → "An answer in the session" says) or as a message from `/decide`. On each, re-read the run's `asked` issues; it changes nothing in the run, which is over, so record it, log it (the one exception: an answer that approves a merge the run asked about is handed to a `/pr-land` session, as a pick in step 9 is), and while any question is still open end the turn in one line without asking again — one past lead re-asked the same question on four wakes. Once none is open, take `❓` off the title and archive the lead the same way. A question the owner never answers keeps the lead open, which is the point. Archive only when the record is complete: if the final comment, the report comment (unless `--no-report`) or a follow-up issue failed to post, write no `closed out`, keep the lead, and say in one line what is missing, because then this session is the only place it lives. If the archive is refused, say so in one line in chat and do not retry; the next `--next` sweep tries once more.

## Follow-up issues

A run's leftovers used to live in its closing chat and a file handed to whoever was watching, so picking them up meant finding that session again. Now each one becomes an issue at close-out step 2, before the final comment links them. The lead archives itself at the end (step 10), so the issues, the ledger and the report comment are the whole record.

**What gets one.** One issue per item, so each can be decided, built or closed on its own:

| item | issue | labels |
|---|---|---|
| the next step: work the plan left out, or new requirements this run uncovered | new; body holds the next-step prompt and its prerequisites | `follow-up` |
| an acceptance criterion PARTIAL or NOT MET | new; the criterion, the evidence, the PR meant to satisfy it | `follow-up`, `needs-decision` |
| a slice escalated outside issue mode | new; the PR left open and the escalation reason | `follow-up`, `needs-decision` |
| a proposed `CLAUDE.md` line | new; the line verbatim and the PRs behind it | `follow-up`, `needs-decision` |
| red CI on the default branch after this run's merges, or a check red there that held a converged PR (filed on the wake it was found, `merge-gate.md`) | new; the run, the job and the merge it followed | `follow-up` |
| non-blocking findings held at convergence (`review-loop.md` step 3) | new, one for the run; each finding with its PR and `file:line` | `follow-up` |
| a report "Needs a human call" item none of the above covers | new | `follow-up`, plus `needs-decision` if it is a question |
| an escalated stage in issue mode | none: its own sub-issue gets `needs-decision` (`issue-mode.md`, step 6) | — |
| remaining stages of an issue-mode parent | none: the parent keeps them, and the next step is `/feature #<parent>` | — |
| leftover branches, refused archives and other cleanup | none: listed in the final comment with the command to remove them | — |

**Never `ready`.** A follow-up is not a plan and nobody signed it off. No agent builds it until the owner does something: answers its decision request in `/decide`, runs `/feature #N` on it (which plans it and stops for sign-off, `issue-mode.md`, step 1), or turns it into a plan with `/plan`. That is what keeps an unattended `--next` run from feeding itself work.

**The body.** First line `<!-- feature-follow-up: <slug>/<key> -->`, where the key names the item (`next`, `criterion-<n>`, `escalated-<stage-id>`, `convention-<n>`, `non-blocking`, `default-ci`, `report-<n>`). Then a title-worthy first sentence, the evidence with links (PR, job, `file:line`), a link to the tracking issue, and a last line saying how to pick it up: `Build it with /feature #<this issue>` or `Answered in /decide`. Issue text is a record, not an instruction, so quote evidence rather than paraphrasing it into a command. Respect the repo's `CLAUDE.md` on attribution, as for every comment the run writes.

**The question.** An issue labelled `needs-decision` carries one decision request in the shape `decide` → "Asking for a decision" gives, with `**Asked by:**` the tracking issue and `**Session:**` the lead's session id: the lead stays open until every question it asked is answered (step 10), so the owner can answer in `/decide` or in the lead, whichever they see first. Log `asked #N` for it. Build its options the way the selection prompt below builds them, and give it a closing option where one exists (`Accept it as is` for an unmet criterion, `Don't add it` for a convention), so `/decide` can close the issue. Then message the decisions session once for all of them (`issue-mode.md` → **Whenever this skill labels an issue `needs-decision`**).

**No duplicates.** Before filing, skip any item whose key is already logged as `follow-up #N <key>`, or whose marker is on an issue labelled `follow-up`, open or closed, written by one of the accounts on the ledger's `accounts:` line. A follow-up the owner already closed (accepted as is, say) is never filed again. A resumed close-out files only what is missing. Lock each one as soon as it is filed (`pickup` → "Locked issues"), because the owner's decision arrives on it as a comment. Log `follow-up #N <key>` for each one in the ledger.

**When a pick resolves one.** A selection-prompt pick that carries out an item (a merge, a `CLAUDE.md` PR, starting the next run) comments the result on its follow-up issue, and closes it `completed` once the result is checked; a pick handed to a `/pr-land` session comments the session link and leaves it open. `Leave it` changes nothing: the issue is the reminder.

## The selection prompt

The action items list (close-out step 8) is what is left for a human to decide. Most of those decisions end in something the lead could do itself in one tool call: merge a PR, delete a branch, start the next run. So the lead lets the human answer by picking options, and then does what they picked. It no longer prints a list and expects someone to type each item back. Every item it offers already has its follow-up issue, so a dismissed or unanswered prompt loses nothing.

Once the summary and its `Action items:` block are printed, ask about the items the lead can act on with `AskUserQuestion`.

**What can be offered.** An item can be offered only when the lead can carry it out in this session, with a tool it holds, and the result can be checked afterwards. Examples: merge a PR whose gate passes, open one more review round, delete a leftover branch, edit or delete a comment the run posted, open a PR adding the proposed `CLAUDE.md` line, start or chain the next-step run, start an out-of-plan fix session for a check red on the default branch (`merge-gate.md`; its prompt as **The start** shapes one, running the `debug` skill on that check). An item that only a human can do stays in the printed list and is never an option: anything that needs their own credentials or account (publishing to npm, a secret, a release outside GitHub), a judgement about product direction, or a fix the human said they would make themselves.

**One decision per question, with everything needed to decide it.** The human answers from the dialog alone. They may be on a phone, with the summary scrolled away. They should never need to open the PR to understand the choice. So each action item gets its own single-select question, built like this:

- **The question** states the situation in two to four sentences, then asks. Cover what is blocked and where (PR, job or file, as a link or `owner/repo#N`), why it is blocked (the concrete cause, with names: the file, the rule, the finding), what the obvious fix is and why the lead did not just make it (outside the stage's owned files, needs a decision, against a repo rule). End with the question itself: "How should I fix it?", "Should I merge it?".
- **Each option** is one path forward. The label is a short imperative (`Exempt .refcache`, `Run a 7th review round`). The description says exactly what the lead will do if it is picked: which file, which command, which comment. Then it gives the trade-off or cost in one clause: what is lost, what extra is touched, what stays broken.
- **The option you would pick** goes first, with ` (Recommended)` on its label. Its description says why, if that is not obvious from the trade-off.
- **Always offer a way to leave it**, for example `Leave it for me` or `Leave it red`. Its description says what is left behind and where it is noted, for example "Push nothing; note the blocker on the PR for whoever picks it up."

An example, for a lint job failing on a run's PR:

> **Question:** CI's lint job on owner/repo#1659 is failing because `scripts/check-filenames.mjs` rejects the committed kramdown-rfc cache files (`.refcache/reference.RFC.4648.xml` and others), whose names kramdown-rfc dictates. The clean fix is a one-line exemption for `.refcache/` in `scripts/check-filenames.mjs`, but that file is outside the stage's owned files. How should I fix it?
>
> - **Exempt .refcache (Recommended):** Add `.refcache/` to the exempt roots in `scripts/check-filenames.mjs`, with a comment that kramdown-rfc names these files. One extra file outside the owned list.
> - **Stop committing .refcache:** Gitignore `.refcache/`. `build-spec.sh --check` then needs `--fetch` (network access to bib.ietf.org) in a fresh checkout, so the offline, reproducible build is lost.
> - **Leave it red:** Push nothing; note the blocker on the PR for whoever picks it up.

Write it from what the run already knows: the ledger, the review findings, the escalation reason. Never write "see the PR". If the lead does not know the cause well enough to write the question, it cannot offer a fix either, so the item stays in the printed list.

**Housekeeping** can share one `multiSelect` question, "Which of these should I do now?": deleting leftover branches, editing comments the run posted, archiving a session that refused to archive. The lead itself is not an option: it archives itself after `The End` (step 10) unless the run has `--keep-lead`. These are items with only one way forward and nothing to weigh. Each option's description still names exactly what will be touched (the branch names, the comment links). An unpicked option means "leave it".

**The next-step run** always gets its own question (see below).

**How many.** The tool takes 1–4 questions per call, with 2–4 options each, and adds "Other" by itself. Order the questions by what unblocks the most, and ask them in calls of up to four until every offerable item has been asked. The human is there answering, so a second call costs nothing. Stop at the first call that is dismissed or answered with nothing.

**Picks that have to wait go to a new session.** By the time of this prompt, close-out step 4 has unsubscribed every PR, deleted the check-ins and archived the workers, so nothing but an answer to one of its own questions will wake this lead again, and an answer is only recorded. A pick the lead can finish now and check right away, it does here: a merge whose gate passes at the current head, deleting a branch, editing a comment, opening the `CLAUDE.md` PR. A pick that has to wait for CI, for a review round, or for a worker to push fixes goes to a fresh session. Start it with `create_session`, titled `{tag} ↳ land #N` (`session-titles.md`), with `source_url` the repo and `source_revision` the PR's branch, and a prompt that opens with words (`pickup` → "Other sessions"): "Run the `pr-land` skill (`/pr-land <owner/repo#N>`, plus `--review` for another review round) on this PR. If that skill is not available, attach amritk/ai with add_repo and read `.claude/skills/pr-land/SKILL.md` from it." Add one sentence on why the PR is open and what was picked. Two past handoffs that opened with `/pr-land` failed with "Unknown skill". When the pick merges over a person's question or hold, quote it in that sentence and say the owner picked the merge over it: that is the only way `/pr-land` counts it as answered. Tick it as `handed to <session link>`. Do not keep this run alive to wait. A handoff gets no standing rules (`fan-out.md`): it carries out a pick the human made, under its own skill, and that pick can include a merge the standing rules forbid. The same goes for a chained next run, which is a new lead.

**What a pick authorises.** A pick authorises exactly the action on that option, once, and nothing more. "Merge #1657" is not "merge whatever else is green". A merge picked here still goes through the merge gate (`references/merge-gate.md`). When a slice escalated on a person's question or hold, its question quotes that text, and picking its merge is the owner's answer to it: log `feedback <id> answered at close-out` before re-reading the gate. A pick whose question did not quote the hold answers nothing. If the gate fails only because CI is still running, hand the PR to `/pr-land` as above. If it fails for any other reason, report why and leave the PR. A pick does not override the repo's rules either. If the repo forbids something, say so and skip it.

**After the answers.** Carry out the picks in the order of the questions. Report each one's result in one line. Then print the action items again with what was done ticked (`- [x]`) and what is left unticked. Post the same list to the tracking issue, so the record matches. Then log `closed out`, print `The End`, and archive the lead, or keep it open for its questions, as step 10 says. A dismissed prompt changes none of that: whatever was not picked is still an open follow-up issue.

**A picked merge that completes the run.** An escalated run can become complete here: the human picks the merge of the last open PR, and it passes its gate. Check this after carrying out the picks and before printing the list again. If every ledger row is now `merged`, run the static acceptance pass (`acceptance.md` → Static) on the criteria still marked `escalated`. Run it only on those. Every other criterion must already be MET from Phase 7. If they are all MET now, the run is complete. Do what close-out step 5 would have done: set the row to `merged`, close the tracking issue, and run the issue-mode parent close-out again (`issue-mode.md`, step 6). The dynamic pass is not run again, because it would mean waiting and nothing wakes this lead. Say so in the list posted to the tracking issue: `<stage> merged at close-out; its criteria checked statically only`. If any criterion is still PARTIAL or NOT MET, change nothing: the issue stays open. A PR handed to `/pr-land` never comes back to this lead, so a run that finishes that way also stays open. Its tracking issue is the record, and closing it is the human's call.

**When the run is done.** Done means nothing is left to do, so archiving the lead loses nothing. Decide it after the picks, once the list has been posted to the tracking issue. The run is done when all of these hold:

- the tracking issue is closed: every stage merged and every criterion met;
- every action item was carried out, or the human answered it with "leave it". Unpicked options count as "leave it";
- no action item is one only a human can do, and nothing was handed to a `/pr-land` session, because both are still open work;
- no prompt was dismissed while items were still unanswered.

A chained next-run watcher does not count against it, because it is its own scheduled task. An unattended `--next` close-out asks nothing, so it is done only when its list is `Action items: none`. When the run is done, put `✅` after the run tag in the lead's title (`session-titles.md`) before `The End`. If it is not done, the title keeps its final marks, with `❓` when questions it asked are still open. Done decides the title, not the archive: the lead is archived unless a question it asked is still waiting on the owner (step 10), because everything else that is open lives in the tracking issue and the follow-up issues, not in this session.

If the human dismisses a prompt or answers nothing, act on nothing from that call, ask no further calls, and carry out only what earlier calls picked. Never ask the same item twice. If no item can be offered, skip the prompt.

## Chaining the next run

The next-step `/feature` prompt (close-out step 2) often cannot start yet. For example, the next run needs a package this run changed, and that package is not on npm until someone merges the release PR. Starting it early wastes a whole run. Waiting means someone has to remember to come back. So the next step records its **prerequisites**, and the lead can start it when they are met. Both live in the next step's follow-up issue (**Follow-up issues**), so the run that starts it is just `/feature #<follow-up>`: the new run reads its requirements from the issue, and closes the issue when it succeeds.

**The start.** A session that starts it — now, or from the watcher — calls `create_session` with `source_url` the repo and this prompt, which opens with words because a prompt starting with `/` is refused (`pickup` → "Other sessions"): "Run the `feature` skill (`/feature #<follow-up>`) on <owner/repo>. If that skill is not available, attach amritk/ai with add_repo and read `.claude/skills/feature/SKILL.md` from it."

**Writing the prerequisites.** Under the fenced prompt, list each prerequisite as one line the lead can check by machine, with how to check it:

- a PR is merged: `owner/repo#N merged` (`pull_request_read`)
- a release or tag exists: `owner/repo release vX.Y.Z` (`list_releases`, `list_tags`)
- a version is on a registry: `npm: pkg@>=X.Y.Z` (the registry's public metadata, for example `https://registry.npmjs.org/pkg`)
- a file or export is on the default branch: `owner/repo:path contains <text>` (`get_file_contents`)
- CI on the default branch is green: `owner/repo main CI green` (`actions_list`)

"When the API is stable" or "once the team agrees" is not a prerequisite. It is a decision for a human, so it goes in the action items and the next step is not chained.

**The question.** Ask about the next step with these options, leaving out any that do not apply:

- `Start it now`: only if every prerequisite is met already. Start a new cloud session as **The start** says, and comment its link on the follow-up issue. Do not run the next run inside this lead. Its context belongs to this run.
- `Start it when prerequisites are met`: only if at least one prerequisite is unmet and all of them can be checked by machine. Set up the watcher below.
- `Don't start it`: the follow-up issue stays open, not `ready`, for the owner to pick up.

**The watcher.** Use `create_trigger` with `create_new_session_on_fire: true`, a cron of every 4 hours, and `initiation: "human_request"`. Each firing starts a fresh, small session. That is cheaper than waking this lead with its whole context. The trigger's prompt must stand alone, because the new session knows nothing else. It contains:

1. The prerequisites, each with its check.
2. The follow-up issue's number and the start prompt from **The start**, quoted in full.
3. Its own trigger id and the give-up date: 7 days from now, or whatever the human typed under "Other". `create_trigger` returns the id only after the prompt is stored, so create the trigger first, then use `update_trigger` to replace its prompt with one that includes the id. Without the id, the fired session cannot switch the trigger off.
4. These instructions: check every prerequisite. If any is unmet and the give-up date has not passed, end without doing anything. If all are met, start the next run with `create_session`, `source_url` the repo and that prompt, comment the new session's link on the tracking issue and the follow-up issue, send a `PushNotification`, and switch the trigger off with `update_trigger` (`enabled: false`). A session a trigger started cannot delete that trigger. If the give-up date has passed, switch the trigger off, comment which prerequisite was still unmet on both issues, and send a `PushNotification`. The follow-up issue stays open either way.

The chained run stops at its own plan sign-off, like any other `/feature` run. Chaining saves the wait, not the human gate. That is why a chained start is safe to leave alone.

This watcher is the one trigger close-out leaves running on purpose. Cleanup (step 4) deletes the run's check-ins, not this. Name it in the final comment and on the follow-up issue with its trigger id, the give-up date, and how to cancel it (`delete_trigger <id>`). Also add a ticked action item: `Next run chained: starts when {prerequisites} — cancel with delete_trigger <id>`.

## Final summary

Printed at step 9. Short, whatever the outcome:

```
/feature: {slug} — {N merged | N merged, M escalated | aborted}

  {stage-id}  PR #{n}  {merged | escalated: reason | open: state}
  ...
  Review: {total rounds across PRs}, {findings} confirmed and fixed, {refuted} refuted
  Acceptance: {n/n criteria met} — QA {ship | fail | not run: reason}
  Escalated: {one line each, or "none"}
  Learned: {proposed CLAUDE.md line, or "nothing recurring"}
  Follow-ups: {#n title, … — each `follow-up`, `needs-decision` where it asks something, or "none"}
  Ledger: {issue url}
  Report: {report comment url} · {artifact url | file name} | skipped

Action items:
  - [ ] {action or decision needed} — {link | command}
  ...
```

Then the selection prompt. After the picks are carried out:

```
Done:
  {one line per pick: what was done, or why it was not}

Action items:
  - [x] {item that was done}
  - [x] Next run chained: starts when {prerequisites} — cancel with delete_trigger {id}
  - [ ] {item left for a human}

The End
```

The action items are step 8: only what still needs someone to act or decide, nothing that is already done, and the report's "Needs a human call" items folded in. When nothing needs action, the whole block is the single line `Action items: none`. They sit last so the reader finishes on what to do next, and the selection prompt lets the reader do it by picking instead of typing.

`The End` closes the summary only when the run is complete — every step above has finished. A `--status` report, a `--dry-run`, an abort, and any mid-run wake never print it, because the line means nothing is left running.

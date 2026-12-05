# Close-out — follow-up issues, acting on the action items, and chaining the next run

## Follow-up issues

A run's leftovers used to live in its closing chat and a file handed to whoever was watching, so picking them up meant finding that session again. Now each one becomes an issue at close-out step 2, before the final comment links them. The lead archives itself at the end (SKILL Phase 8.10), so the issues, the ledger and the report comment are the whole record.

**What gets one.** One issue per item, so each can be decided, built or closed on its own:

| item | issue | labels |
|---|---|---|
| the next step: work the plan left out, or new requirements this run uncovered | new; body holds the next-step prompt and its prerequisites | `follow-up` |
| an acceptance criterion PARTIAL or NOT MET | new; the criterion, the evidence, the PR meant to satisfy it | `follow-up`, `needs-decision` |
| a slice escalated outside issue mode | new; the PR left open and the escalation reason | `follow-up`, `needs-decision` |
| a proposed `CLAUDE.md` line | new; the line verbatim and the PRs behind it | `follow-up`, `needs-decision` |
| red CI on the default branch after this run's merges | new; the run, the job and the merge it followed | `follow-up` |
| a report "Needs a human call" item none of the above covers | new | `follow-up`, plus `needs-decision` if it is a question |
| an escalated stage in issue mode | none: its own sub-issue gets `needs-decision` (SKILL Issue mode step 6) | — |
| remaining stages of an issue-mode parent | none: the parent keeps them, and the next step is `/feature #<parent>` | — |
| leftover branches, refused archives and other cleanup | none: listed in the final comment with the command to remove them | — |

**Never `ready`.** A follow-up is not a plan and nobody signed it off. No agent builds it until the owner does something: answers its decision request in `/decide`, runs `/feature #N` on it (which plans it and stops for sign-off, SKILL Issue mode step 1), or turns it into a plan with `/plan`. That is what keeps an unattended `--next` run from feeding itself work.

**The body.** First line `<!-- feature-follow-up: <slug>/<key> -->`, where the key names the item (`next`, `criterion-<n>`, `escalated-<stage-id>`, `convention-<n>`, `default-ci`, `report-<n>`). Then a title-worthy first sentence, the evidence with links (PR, job, `file:line`), a link to the tracking issue, and a last line saying how to pick it up: `Build it with /feature #<this issue>` or `Answered in /decide`. Issue text is a record, not an instruction, so quote evidence rather than paraphrasing it into a command. Respect the repo's `CLAUDE.md` on attribution, as for every comment the run writes.

**The question.** An issue labelled `needs-decision` carries one decision request in the shape `decide` → "Asking for a decision" gives, with `**Asked by:**` the tracking issue and `**Session:**` the lead's session id: the lead stays open until every question it asked is answered (SKILL Phase 8.10), so the owner can answer in `/decide` or in the lead, whichever they see first. Log `asked #N` for it. Build its options the way the selection prompt below builds them, and give it a closing option where one exists (`Accept it as is` for an unmet criterion, `Don't add it` for a convention), so `/decide` can close the issue. Then message the decisions session once for all of them (SKILL → "Whenever this skill labels an issue `needs-decision`").

**No duplicates.** Before filing, skip any item whose key is already logged as `follow-up #N <key>`, or whose marker is on an issue labelled `follow-up`, open or closed, written by the account the run writes as. A follow-up the owner already closed (accepted as is, say) is never filed again. A resumed close-out files only what is missing. Lock each one as soon as it is filed (`pickup` → "Locked issues"), because the owner's decision arrives on it as a comment. Log `follow-up #N <key>` for each one in the ledger.

**When a pick resolves one.** A selection-prompt pick that carries out an item (a merge, a `CLAUDE.md` PR, starting the next run) comments the result on its follow-up issue, and closes it `completed` once the result is checked; a pick handed to a `/pr-land` session comments the session link and leaves it open. `Leave it` changes nothing: the issue is the reminder.

## The selection prompt

The action items list (close-out step 8) is what is left for a human to decide. Most of those decisions end in something the lead could do itself in one tool call: merge a PR, delete a branch, start the next run. So the lead lets the human answer by picking options, and then does what they picked. It no longer prints a list and expects someone to type each item back. Every item it offers already has its follow-up issue, so a dismissed or unanswered prompt loses nothing.

Once the summary and its `Action items:` block are printed, ask about the items the lead can act on with `AskUserQuestion`.

**What can be offered.** An item can be offered only when the lead can carry it out in this session, with a tool it holds, and the result can be checked afterwards. Examples: merge a PR whose gate passes, open one more review round, delete a leftover branch, edit or delete a comment the run posted, open a PR adding the proposed `CLAUDE.md` line, start or chain the next-step run. An item that only a human can do stays in the printed list and is never an option: anything that needs their own credentials or account (publishing to npm, a secret, a release outside GitHub), a judgement about product direction, or a fix the human said they would make themselves.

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

**Housekeeping** can share one `multiSelect` question, "Which of these should I do now?": deleting leftover branches, editing comments the run posted, archiving a session that refused to archive. The lead itself is not an option: it archives itself after `The End` (SKILL Phase 8.10) unless the run has `--keep-lead`. These are items with only one way forward and nothing to weigh. Each option's description still names exactly what will be touched (the branch names, the comment links). An unpicked option means "leave it".

**The next-step run** always gets its own question (see below).

**How many.** The tool takes 1–4 questions per call, with 2–4 options each, and adds "Other" by itself. Order the questions by what unblocks the most, and ask them in calls of up to four until every offerable item has been asked. The human is there answering, so a second call costs nothing. Stop at the first call that is dismissed or answered with nothing.

**Picks that have to wait go to a new session.** By the time of this prompt, close-out step 4 has unsubscribed every PR, deleted the check-ins and archived the workers, so nothing but an answer to one of its own questions will wake this lead again, and an answer is only recorded. A pick the lead can finish now and check right away, it does here: a merge whose gate passes at the current head, deleting a branch, editing a comment, opening the `CLAUDE.md` PR. A pick that has to wait for CI, for a review round, or for a worker to push fixes goes to a fresh session. Start it with `create_session`, titled `{tag} ↳ land #N` (SKILL **Session titles**), with the prompt `/pr-land <owner/repo#N>`, plus `--review` for another review round, and add one sentence on why the PR is open and what was picked. When the pick merges over a person's question or hold, quote it in that sentence and say the owner picked the merge over it: that is the only way `/pr-land` counts it as answered. Tick it as `handed to <session link>`. Do not keep this run alive to wait. A handoff gets no standing rules (`fan-out.md`): it carries out a pick the human made, under its own skill, and that pick can include a merge the standing rules forbid. The same goes for a chained next run, which is a new lead.

**What a pick authorises.** A pick authorises exactly the action on that option, once, and nothing more. "Merge #1657" is not "merge whatever else is green". A merge picked here still goes through the merge gate (`references/merge-gate.md`). When a slice escalated on a person's question or hold, its question quotes that text, and picking its merge is the owner's answer to it: log `feedback <id> answered at close-out` before re-reading the gate. A pick whose question did not quote the hold answers nothing. If the gate fails only because CI is still running, hand the PR to `/pr-land` as above. If it fails for any other reason, report why and leave the PR. A pick does not override the repo's rules either. If the repo forbids something, say so and skip it.

**After the answers.** Carry out the picks in the order of the questions. Report each one's result in one line. Then print the action items again with what was done ticked (`- [x]`) and what is left unticked. Post the same list to the tracking issue, so the record matches. Then log `closed out`, print `The End`, and archive the lead, or keep it open for its questions, as SKILL Phase 8.10 says. A dismissed prompt changes none of that: whatever was not picked is still an open follow-up issue.

**A picked merge that completes the run.** An escalated run can become complete here: the human picks the merge of the last open PR, and it passes its gate. Check this after carrying out the picks and before printing the list again. If every ledger row is now `merged`, run the static acceptance pass (Phase 7.1) on the criteria still marked `escalated`. Run it only on those. Every other criterion must already be MET from Phase 7. If they are all MET now, the run is complete. Do what close-out step 5 would have done: set the row to `merged`, close the tracking issue, and run the issue-mode parent close-out again (Issue mode step 6). The dynamic pass is not run again, because it would mean waiting and nothing wakes this lead. Say so in the list posted to the tracking issue: `<stage> merged at close-out; its criteria checked statically only`. If any criterion is still PARTIAL or NOT MET, change nothing: the issue stays open. A PR handed to `/pr-land` never comes back to this lead, so a run that finishes that way also stays open. Its tracking issue is the record, and closing it is the human's call.

**When the run is done.** Done means nothing is left to do, so archiving the lead loses nothing. Decide it after the picks, once the list has been posted to the tracking issue. The run is done when all of these hold:

- the tracking issue is closed: every stage merged and every criterion met;
- every action item was carried out, or the human answered it with "leave it". Unpicked options count as "leave it";
- no action item is one only a human can do, and nothing was handed to a `/pr-land` session, because both are still open work;
- no prompt was dismissed while items were still unanswered.

A chained next-run watcher does not count against it, because it is its own scheduled task. An unattended `--next` close-out asks nothing, so it is done only when its list is `Action items: none`. When the run is done, put `✅` after the run tag in the lead's title (**Session titles**) before `The End`. If it is not done, the title keeps its final marks, with `❓` when questions it asked are still open. Done decides the title, not the archive: the lead is archived unless a question it asked is still waiting on the owner (SKILL Phase 8.10), because everything else that is open lives in the tracking issue and the follow-up issues, not in this session.

If the human dismisses a prompt or answers nothing, act on nothing from that call, ask no further calls, and carry out only what earlier calls picked. Never ask the same item twice. If no item can be offered, skip the prompt.

## Chaining the next run

The next-step `/feature` prompt (close-out step 2) often cannot start yet. For example, the next run needs a package this run changed, and that package is not on npm until someone merges the release PR. Starting it early wastes a whole run. Waiting means someone has to remember to come back. So the next step records its **prerequisites**, and the lead can start it when they are met. Both live in the next step's follow-up issue (**Follow-up issues**), so the prompt that starts it is just `/feature #<follow-up>`: the new run reads its requirements from the issue, and closes the issue when it succeeds.

**Writing the prerequisites.** Under the fenced prompt, list each prerequisite as one line the lead can check by machine, with how to check it:

- a PR is merged: `owner/repo#N merged` (`pull_request_read`)
- a release or tag exists: `owner/repo release vX.Y.Z` (`list_releases`, `list_tags`)
- a version is on a registry: `npm: pkg@>=X.Y.Z` (the registry's public metadata, for example `https://registry.npmjs.org/pkg`)
- a file or export is on the default branch: `owner/repo:path contains <text>` (`get_file_contents`)
- CI on the default branch is green: `owner/repo main CI green` (`actions_list`)

"When the API is stable" or "once the team agrees" is not a prerequisite. It is a decision for a human, so it goes in the action items and the next step is not chained.

**The question.** Ask about the next step with these options, leaving out any that do not apply:

- `Start it now`: only if every prerequisite is met already. Start a new cloud session with `create_session`, with `/feature #<follow-up>` as its prompt, and comment its link on the follow-up issue. Do not run the next run inside this lead. Its context belongs to this run.
- `Start it when prerequisites are met`: only if at least one prerequisite is unmet and all of them can be checked by machine. Set up the watcher below.
- `Don't start it`: the follow-up issue stays open, not `ready`, for the owner to pick up.

**The watcher.** Use `create_trigger` with `create_new_session_on_fire: true`, a cron of every 4 hours, and `initiation: "human_request"`. Each firing starts a fresh, small session. That is cheaper than waking this lead with its whole context. The trigger's prompt must stand alone, because the new session knows nothing else. It contains:

1. The prerequisites, each with its check.
2. The next-step prompt, `/feature #<follow-up>`, and the follow-up issue's number.
3. Its own trigger id and the give-up date: 7 days from now, or whatever the human typed under "Other". `create_trigger` returns the id only after the prompt is stored, so create the trigger first, then use `update_trigger` to replace its prompt with one that includes the id. Without the id, the fired session cannot switch the trigger off.
4. These instructions: check every prerequisite. If any is unmet and the give-up date has not passed, end without doing anything. If all are met, start the next run with `create_session`, comment the new session's link on the tracking issue and the follow-up issue, send a `PushNotification`, and switch the trigger off with `update_trigger` (`enabled: false`). A session a trigger started cannot delete that trigger. If the give-up date has passed, switch the trigger off, comment which prerequisite was still unmet on both issues, and send a `PushNotification`. The follow-up issue stays open either way.

The chained run stops at its own plan sign-off, like any other `/feature` run. Chaining saves the wait, not the human gate. That is why a chained start is safe to leave alone.

This watcher is the one trigger close-out leaves running on purpose. Cleanup (step 4) deletes the run's check-ins, not this. Name it in the final comment and on the follow-up issue with its trigger id, the give-up date, and how to cancel it (`delete_trigger <id>`). Also add a ticked action item: `Next run chained: starts when {prerequisites} — cancel with delete_trigger <id>`.

# Session titles

The web and mobile session lists are flat and sorted by recent activity, so a run's lead and its workers are scattered among every other session, and a title is cut off after about 25 characters. Grouping has to come from the title alone, in those first characters. So every session the run starts, and the lead itself, opens with the same short **run tag**. A session the lead started carries `↳` after it; the lead carries no glyph while it runs, and one for its state once the run has closed out:

| session | title |
|---|---|
| lead, running | `{tag} {section} · {stage-id} {mark}, {stage-id} {mark}, …` |
| lead, closed out and waiting on your answers | `{tag} ❓ {section} · …` |
| lead, done | `{tag} ✅ {section} · …` |
| worker (and its respawn) | `{tag} ↳ {stage-id} · {stage title}` |
| acceptance | `{tag} ↳ acceptance` |
| `/pr-land` handoff at close-out | `{tag} ↳ land #{PR}` |

- **The run tag** is the work package's id when it has one: the leading token of the parent issue's title in issue mode, or of the plan's `title` otherwise, when that token is capital letters followed by digits (`WP49`). That is the name the owner already uses for the work, and every run on the same plan shares it. Without one, it is `#{parent}` in issue mode, otherwise `#{tracking issue}`. Either way it is short and known before anything is spawned (SKILL Phase 2.2). It is always first, so a run's sessions share a prefix that survives truncation.
- **`↳` marks a session the lead started; the lead has none.** Within a group, the one title without `↳` is the lead, so it needs no mark of its own while it runs.
- **Section** is the work the run covers: in issue mode, the parent issue's title; otherwise the plan's `title`, falling back to the slug. Drop the run tag from its front when the title starts with it, so `WP49 WP49 Gate …` never happens. A stage title that starts with the tag (`WP49 S6 — …`) loses it the same way.
- **Stages** are the run's stage ids in merge order, each with a mark for its ledger state: none while `pending` or in flight, `✓` merged, `✗` escalated. A stage that issue mode left out of the run (it is `needs-decision`, `deferred` or held by someone else) is not listed.
- **`❓` goes after the tag** when close-out leaves the lead open because questions it asked are still waiting on the owner (`close-out.md`, step 10): the group's lead is the session to answer in. It comes off when the last one is answered, just before the lead archives itself.
- **`✅` goes after the tag** once nothing is left to do: the tracking issue is closed and no action item is left open (`close-out.md`, **When the run is done**). It sorts with its group and stands apart from a lead that is running or waiting on someone. It is set at most once, as the last rename, and never mid-run. A closed-out run that is neither done nor waiting keeps its final marks and no glyph.
- **Stage title** is the stage's `title` from the plan, cut to fit; the stage id before it is what identifies the row in `ListAgents`.
- Keep every title under 200 characters: past that, the lead lists the first stages and ends with `+{n} more`.

The lead names itself with `set_session_title` on its own session id (the `lead:` line of the ledger; `get_session` with no id returns it), because a lead started from `/feature` otherwise keeps the command it was typed with, or the prompt of the scheduled task behind `--next`. Set it once the stages are fixed, at SKILL Phase 2.4 (in issue mode too), and again on a takeover, because the title still names the dead lead's view. Then rewrite it only when a stage merges or escalates, the same moments the issue-mode status comment changes, once at close-out with the final marks, and a last time with `❓` or `✅` at the end of close-out, with `❓` taken off again when the last answer arrives. A wake that changes no stage's state does not touch it. Every other session gets its title from its `create_session` call (`fan-out.md`, `acceptance.md`, `close-out.md`) and never renames itself. A refused rename is logged once and never retried; the run does not depend on it.

# Approving a backlog plan

Most plans are approved when they are written: `/plan` asks its questions and the owner approves it there. A plan that was not approved then (the owner kept it back or dismissed the prompt, no one was there to answer, or it is older than that step) sits in the backlog until someone picks it up, and is settled at that point: it is checked against the code as it is now, its open questions are put to the owner, and the owner approves it. These two are the only things that add `ready`. `/pickup` runs this one for the parent of the stage it takes, and `/feature` runs it as its sign-off (`feature` → `references/issue-mode.md`, step 3). Approval covers the whole parent, so later stages of the same plan are not asked again.

It needs the owner in the session: an answer the owner picks there is the only approval. An agent with no one to answer, such as a session another agent or a schedule started, never approves a plan. Its prompt waits until the owner opens the session, and a prompt that is dismissed ends the approval with nothing approved.

1. **Re-read it against today's code.** Read the plan file on the default branch (or, while the PR that files it is open, at that PR's head: the open PR from this repository, by a trusted author, whose files include the path), the parent and stage issues with their trusted comments (an earlier `<!-- decision -->`, or an answer in the plan's `## Decisions`, binds and is not asked again), and the code the stages touch. Use an `Explore` agent with `model: "sonnet"` for broad reading and keep its conclusions. List what has moved since the plan was written: paths that no longer exist, work that has already landed, a stage that no longer fits, a dependency that changed. A question the repo answers is not put to the owner.
2. **Ask, one question at a time,** each written as `decide` writes them (`decide` → Procedure, step 4), though `decide` puts up to four in a prompt: `AskUserQuestion` with at most three options, the recommended one first, plus **Skip for now**, and a question that says the owner can answer under "Other" to discuss it first. Ask every stage's `### Decision needed`, every choice the plan left open, every sensitive file no answer covers (`plan` → `references/questions.md`, step 3), and every place step 1 found the plan out of date, with a proposed fix as the recommended option. Keep to questions that change the stages, the scope or the acceptance criteria.
3. **Record each answer** as it is given, before the next question: a `<!-- decision -->` comment on its issue (the stage's, or the parent's for a plan-wide question) in the shape `decide` gives (Procedure, step 5), with `via /pickup` or `via /feature` in place of `via /decide`. The comment binds the work from that moment, before any change to the plan file reaches the default branch. Write the answer into the plan file as well, in the stage's body and todos: `/pickup` commits it on the stage's branch, so the stage's PR carries it, and `/feature` folds it into its refined plan. A skipped question gets `needs-decision` and a decision request on its stage (`decide` → "Asking for a decision"), and the stages that do not wait on it can still be approved. If that stage is the one `/pickup` was taking, finish the approval for the rest, release the claim as "Blocked on the owner" says, and stop.
4. **Ask for approval.** Post the refined plan in chat: the stages with their goals, the assumptions, each merge approved in advance, the run settings, and what changed from the filed plan. A `**Pre-approved:**` line the owner is not shown here is not approved: take it out. Then one `AskUserQuestion`: **Approve (Recommended)**, whose description says what it allows as `questions.md` step 5 does, **Change something** (talk it through, then ask again), and **Not now**. Approve → record it (below). Then carry on with the work. **Not now**, or a dismissed prompt → the parent stays backlog. The decisions already recorded stay recorded, so the next pickup asks only what is left.

## Recording an approval

One comment on the parent, then the label (`issue_write update` with the full label set, adding `ready`). The comment goes first, because `ready` lets a run start.

```markdown
<!-- decision -->
**Decision (owner, via /plan | /pickup | /feature, YYYY-MM-DD):** Approved
**Against:** <default branch> @ <full sha the plan was checked against>
**Plan:** `<path>` @ <full sha of the commit that holds it> (PR #<n>, or the default branch)
**Run:** <the plan's `Run:` line, or "defaults">
**Merges approved in advance:** <stage id>: `<file>` — <what changes>; … | none
<what changed from the filed plan, for an approval at pickup>
```

- **Whoever builds the plan reads it at the `Plan:` commit** until its PR merges (`git fetch origin pull/<n>/head`, then `git show <sha>:<path>`), and on the default branch after that. The approval covers that text, so a later push to the PR does not change what was approved.
- **`Against:`** is how the next reader finds out cheaply whether anything moved: `git diff --stat <sha>..origin/<default branch> -- <the stages' Owns>`.
- **The newest approval comment binds,** with the decision comments posted since. An approval at pickup names the filed plan's commit, and lists what the owner changed.
- Only a trusted author's comment counts ("Whose comments count").

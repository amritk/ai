# Asking everything up front

A question asked while planning costs the owner a minute. The same question asked during a `/feature` run stops a stage until someone notices, often for hours, and by then the owner has forgotten the context. So `/plan` finds every question the build could raise and asks it now. A finished plan can be built by agents that never come back.

That is not a licence to ask everything. A question the repo answers, or one with an obvious answer that is cheap to change later, wastes the attention the real ones need.

## 1. Find the questions

After **Research first**, walk the request as the agents that will build it, stage by stage, and write down every point where one of them would have to stop, guess, or wait for a person. Go through each row; most give nothing for a small change.

| area | what tends to come up |
|---|---|
| Intent | who it is for, what problem it solves, which of two readings of the request is meant |
| Scope | the neighbouring case, platform or package that could go either way; what to leave out |
| Behaviour | empty, error, limit and permission cases; defaults; what happens to an old value |
| What people see | public names (API, flag, route, config key), wording, layout, the quality bar for anything visual |
| Compatibility | breaking an existing caller or format, a deprecation period, migrating stored data |
| Dependencies | adding or upgrading a package or service, and which one |
| Access | a secret, an account, a paid service or a network host the build, the tests or the acceptance check needs |
| Sensitive files | files a PR may not change without the owner's yes (`feature` → `references/merge-gate.md`, condition 7) |
| Rollout | behind a flag or on for everyone, a release, an order that matters |
| Fallback | for each part that may turn out not to work: what to build instead, or whether to drop it |
| Done | what the owner would check to call it finished, and any number it has to reach |

## 2. Sort them

- **Fact.** The repo, its docs, its history or an earlier decision answers it. Look it up and write it into the plan.
- **Assumption.** There is a clear convention or an obvious best answer, and changing it later is cheap. Take it and list it in the plan. The owner sees every assumption at approval, and can object there.
- **Question.** Only the owner knows, and a wrong guess would change the stages, the scope, the acceptance criteria, something users see or store, or would stop a run. Ask it.

When torn between the last two, ask if undoing the wrong guess would take a new PR. Otherwise assume.

## 3. Ask them

- **Ask with `AskUserQuestion`, up to four questions a call,** and keep calling until every question has been asked. Start with those whose answers change others. When one answer would change another question or its options, hold the second for a later call, and research any new ground an answer opens before going on.
- **Write each one as `decide` writes them** (`decide` → Procedure, step 4). It stands alone, in plain words with one concrete example. The recommended option comes first, there are at most three options plus **Skip for now**, and each says what choosing it leads to. It ends with "Answer under Other to discuss it first." A decision id, stage id or option letter is never the content: one owner, asked to pick "option B" for "D10", had to reply asking what the question was.
- **Skip for now** says in its description what the plan will assume. A skipped question becomes that assumption. When no assumption is safe, it becomes a `### Decision needed` in its stage.
- **There is no quota.** A one-file change often has no questions, and a large feature may have a dozen. Stop when what is left is facts and assumptions.
- **Sensitive files.** For each sensitive file a stage will change, ask whether the run may merge that change without asking again. Name the file and say exactly what will change in it ("add `zod` to `package.json` and the lockfile"). Recommend yes for a dependency or a CI step the plan can state in advance. Recommend seeing the PR first for authentication, secrets, crypto and release scripts. Do not offer it for the files `merge-gate.md` → **Merges approved in advance** excludes; say at approval that those PRs will wait. Only a yes the owner picks puts a `**Pre-approved:**` line in the plan. Skipped or dismissed means the PR waits.
- **A dismissed prompt** ends the questions. Draft on the assumptions, ask nothing more, approval included, and file the plan as backlog. Whoever picks it up asks what is left.

**When no one is there to answer** (a session a schedule or another agent started), ask nothing. Each question becomes a `### Decision needed` in its stage, and the plan is filed unapproved. A `/feature` run is different, because it cannot go on without a sign-off: there the prompts are asked anyway and wait until the owner opens the session.

## 4. Ask what the review found

The reviewer (SKILL → **Review the draft**) reads the draft as its builders will and reports each point where one would still have to stop. Sort those the same way, and ask the ones that are questions in the same form, before approval.

## 5. Approve

Show the plan in chat, briefly: the goal, what is out of scope, the stages with one line each, the acceptance criteria, the assumptions, the merges approved in advance, the PRs that will still wait for the owner, any `Model:` line or shared numbered registry (`feature` → `references/fan-out.md`), and anything under **Before the run** (below). Then ask once with `AskUserQuestion`:

- **Approve (Recommended).** The description says what approving allows: a `/feature` run builds it without asking again, merges each PR itself once review and CI pass (or leaves the merging to a person, where the repo requires that), hands its report over as a file, and stops at the deadline, given in hours.
- **Change something.** Talk it through, fix the plan, and ask again.
- **Keep it unapproved.** It is filed or saved as it is, and whoever picks it up settles it with the owner.

In a repo that files plans as issues, the same call asks where the plan goes in the queue (SKILL → **Filing the plan**).

Only an answer the owner picks here approves a plan. When `/feature` is drafting the plan, this prompt is its sign-off, and there is no second one.

## What goes in the plan

A staged plan carries these in its body, so that nothing depends on this session:

```markdown
## Decisions

- **Old config files keep working for one release.** Asked 2026-01-15: break them now, or warn for a release first.
- **Assumed:** the new command is called `export`, like the existing `import`.
- **If the streaming parser is slower than the current one:** keep the current one and drop the last stage.

**Run:** merges on its own · report as a file · deadline 12h
**Before the run:** a `STRIPE_TEST_KEY` secret in the cloud environment

## Acceptance

1. `tool export --json` on the sample project exits 0 and prints valid JSON.
```

- **`## Decisions`** holds each answer as a plain statement with the question behind it, each assumption, and each fallback. The stage sections state the same things as fact, because a stage's section is what its issue shows.
- **`Run:`** is what the approval said about merging, the report and the deadline. The deadline is 2–3 hours per stage on the critical path, never below 8.
- **`Before the run:`** lists what `/feature` needs and does not have. Check the repo against `feature` → `references/preconditions.md`, items 2, 3, 4 and 9 (who may merge, the install hook, the test and coverage commands, a way to exercise the result), plus every secret or host under **Access**. A run stops before it starts when one is missing, so say it now. Leave the line out when nothing is missing.
- **`## Acceptance`** holds the criteria, written as `feature` → `references/acceptance.md` → **The criteria** says.
- Each stage's section carries an `**Owns:**` line, and a `**Pre-approved:**` line for each sensitive file the owner said may merge, saying what changes in it: `**Pre-approved:** package.json, package-lock.json — add zod`.

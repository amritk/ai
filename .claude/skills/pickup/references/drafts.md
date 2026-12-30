# Draft pull requests

Some repos run only cheap CI jobs on a draft and the full suite on a PR that is ready. Whether a repo is one is written in its `CLAUDE.md` or `AGENTS.md`, and nowhere else.

**Without such a rule, open every PR ready**, and nothing below applies. A draft someone else opened there stays a draft until they or the user say otherwise.

With one (the **draft rule** the other skills name), the repo's own guide wins over this page, and otherwise:

1. **Open it as a draft**: `-F draft=true` on the `POST R/pulls` call.
2. **Fix the cheap jobs** the guide names like any red check. The aggregate gate is red on a draft by design, unless the guide names an exception (a label that runs everything): then a red gate is real. Red by design is not a failure: never fix it or re-run it for that.
3. **Make it ready** once the cheap jobs are green and the review has converged: `gh api -X POST repos/<owner>/<repo>/pulls/<N>/ccr/ready_for_review`. It is the cloud proxy's own path: plain REST cannot do it, and outside the cloud it is `gh pr ready <N>`. It starts the full run on the same head. Whoever drives the PR to its merge makes this call. In a `/feature` run that is the lead, never a worker. A session that opened the PR and hands it to nobody makes the call itself.
4. **Merge only on the full run that started after that.** A run from while it was a draft is never evidence for the aggregate gate, nor for any check whose workflow runs again when the PR is made ready (its `pull_request` or `pull_request_target` `types:` list `ready_for_review`). A check whose workflow does not run then, often the title check, gets no new run, so its result on this head stands. When you cannot tell which kind a check is, do not merge on it: say which check it is and ask, once for the PR. Whether a re-run of one counts is for the guide to say; without a word there, it does not. The draft's red gate stays listed on the head beside the new one: once the PR is ready, read the gate from the run that started after that, and count it as pending until it reports.
5. **A fix after that** is pushed to the ready PR as usual, and runs the full suite. For a rework that needs review again, `.../ccr/convert_to_draft` first, so the pushes in between stay cheap, then step 3 again.
6. **When making it ready is refused**, try once, then do what the guide says for that case, or ask the owner once for the PR, not once per head or per wake, to press "Ready for review".

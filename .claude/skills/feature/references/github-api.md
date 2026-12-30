# GitHub operations → `gh api`

The skill and its references name GitHub operations the way the GitHub MCP tools did (`issue_read`, `pull_request_read`, …). In Claude Code cloud those tools are not there: every past lead fell back to `gh api`, and agents that only had the MCP tools returned `unknown` for every field. So an operation name is a name for the REST call below, and the general rules are `pickup` → "Writing to GitHub": REST only, reads as `gh api -X GET`, pages as `per_page=100&page=N`, every body through a file with `-F body=@<file>` (capital `-F`; `-f` posts the path), the repo's attribution rule wins, the platform's footer is never touched or reported, and a refused write is tried once.

`R` is `repos/<owner>/<repo>`. Trim every read with `--jq` to the fields the step needs; a raw payload in the lead's context is paid for on every later wake.

| operation | `gh api` |
|---|---|
| `get_me` | `-X GET user --jq .login` |
| `issue_read get` / `get_comments` / `get_labels` | `-X GET R/issues/N`; `-X GET "R/issues/N/comments?per_page=100&page=1"` (each has `id`, `user.login`, `user.type`, `author_association`, `body`) |
| `issue_read get_sub_issues` | `-X GET "R/issues/N/sub_issues?per_page=100"` |
| `list_issues` | `-X GET "R/issues?labels=<label>&state=open&per_page=100&page=1"`, dropping entries with a `pull_request` key; by title: `-X GET search/issues -f q='repo:<owner>/<repo> is:issue in:title "Feature: <slug>"'` |
| `issue_write create` | `-X POST R/issues -f title=<title> -F body=@<file> -f 'labels[]=follow-up'` |
| `issue_write update` | `-X PATCH R/issues/N` with `-f state=closed -f state_reason=completed`, `-f 'labels[]=…'` and `-f 'assignees[]=…'` (each list is replaced whole; an empty one goes as `--input` of a JSON file), `-F body=@<file>` for the ledger |
| `sub_issue_write` | `-X POST R/issues/N/sub_issues -F sub_issue_id=<the child's id, not its number>`; reorder: `-X PATCH R/issues/N/sub_issues/priority` |
| `add_issue_comment` / `update_issue_comment` | `-X POST R/issues/N/comments -F body=@<file>` / `-X PATCH R/issues/comments/<id> -F body=@<file>` |
| lock | `-X PUT R/issues/N/lock`; is it locked: `-X GET R/issues/N --jq .locked` |
| `list_pull_requests` | `-X GET "R/pulls?state=all&head=<owner>:feature/<slug>/<stage-id>"`; every PR of a run: `-X GET "R/pulls?state=all&per_page=100" --jq '.[] \| select(.head.ref \| startswith("feature/<slug>/"))'` |
| `pull_request_read get` | `-X GET R/pulls/N` → `state`, `merged`, `draft`, `head.sha`, `mergeable`, `mergeable_state` (`null` while GitHub computes it: read once more) |
| `pull_request_read get_files` / `get_diff` | `-X GET "R/pulls/N/files?per_page=100"`; the diff: `-X GET R/pulls/N -H 'Accept: application/vnd.github.diff' > <file>` |
| `pull_request_read get_reviews` / `get_review_comments` | `-X GET "R/pulls/N/reviews?per_page=100"`; `-X GET "R/pulls/N/comments?per_page=100"` (a reply carries `in_reply_to_id`; a thread is a root comment and its replies) |
| review threads, resolved or not | `-X GET R/pulls/N/ccr/review_threads`: each thread's `resolved`, `outdated`, `path` and `comment_ids`. GitHub exposes this only through GraphQL; this is the cloud proxy's REST form of it (`pickup` → "Writing to GitHub"). Only if it is unavailable, report thread state `unknown`, and the lead treats a person's thread as open. Nobody in a run resolves a thread, so there is no resolve call |
| post a review (`pull_request_review_write`) | `-X POST R/pulls/N/reviews --input <review.json>`, the JSON written with the Write tool: `commit_id`, `event: "COMMENT"`, `body`, `comments[]` of `path`, `line`, `side`, `body` |
| reply in a thread | `-X POST R/pulls/N/comments/<comment id>/replies -F body=@<file>` |
| open a PR (workers) | `-X POST R/pulls -f title=<title> -f head=feature/<slug>/<stage-id> -f base=<default branch> -F body=@<file>`, plus `-F draft=true` where the repo's draft rule applies (`pickup` → "Writing to GitHub", rule 7); edit the body: `-X PATCH R/pulls/N -F body=@<file>` |
| make a draft ready / make it a draft again | `-X POST R/pulls/N/ccr/ready_for_review` / `-X POST R/pulls/N/ccr/convert_to_draft`: the cloud proxy's REST form, like the review threads above. A `PATCH` with `draft` does nothing |
| merge at a SHA | `-X PUT R/pulls/N/merge -f sha=<full 40-char head> -f merge_method=squash -f commit_title=<title> -F commit_message=@<file>` |
| `list_branches` | `git ls-remote origin 'refs/heads/feature/<slug>/*'` (every run branch and its head SHA in one call; the REST `matching-refs` path is refused in cloud when it ends in a slash); last commit time: `-X GET R/commits/<sha> --jq .commit.committer.date` |
| `get_file_contents` | `-X GET "R/contents/<path>?ref=<sha>" -H 'Accept: application/vnd.github.raw'`, or `git fetch origin <branch>` and `git show <sha>:<path>` in the local clone |
| `list_releases` / `list_tags` | `-X GET "R/releases?per_page=20"` / `-X GET "R/tags?per_page=20"` |
| check runs (`get_check_run`) | `-X GET "R/commits/<sha>/check-runs?per_page=100" --jq '.check_runs[] \| {name, status, conclusion, html_url, id}'`; older status checks: `-X GET R/commits/<sha>/status` |
| check suite complete | `-X GET R/commits/<sha>/check-suites --jq '.check_suites[] \| {app: .app.slug, status, conclusion}'`: complete when every suite's `status` is `completed` |
| `actions_list` / `actions_get` | `-X GET "R/actions/runs?head_sha=<sha>"`; the default branch: `-X GET "R/actions/runs?branch=<default branch>&event=push&per_page=5"`; a run's jobs: `-X GET R/actions/runs/<id>/jobs` |
| `get_job_logs` | `-X GET R/actions/jobs/<id>/logs > <scratchpad>/job-<id>.log`, then `tail` or `grep` the file; never print it |
| re-run failed jobs | `-X POST R/actions/runs/<run id>/rerun-failed-jobs`, once the run is `completed`: when, the run id and refusals are in `pickup` → "Writing to GitHub", rule 6. What replaces a refused re-run is in SKILL Phase 4.3 |
| what the default branch requires | `-X GET R/rules/branches/<default branch>` (the `branches/<name>/protection` path needs admin and returns 403) |

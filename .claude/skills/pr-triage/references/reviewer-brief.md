# Reviewer brief

You are one of several reviewers assessing a batch of open pull requests. The
orchestrator merges every batch into a single triage page, so your output must
match the schema below exactly and your ratings must follow the rubric so they
are comparable with everyone else's.

Read-only. Never post to GitHub, never approve, never comment.

## Gathering evidence

Use `gh api` REST, reads only (`-X GET`); the GitHub MCP tools are absent and
`gh pr` is refused in a cloud session. `R` below is `repos/<owner>/<repo>`.

For each PR number you were given:

1. `R/pulls/N`: title, body, author, draft, mergeable_state, additions,
   deletions, changed_files, created_at, updated_at, base ref, labels, head sha.
2. `R/pulls/N/files?per_page=100`: the changed paths.
3. `R/commits/<head sha>/check-runs?per_page=100`: CI. Reduce to `passing`,
   `failing` (name the failing checks), `pending`, or `none`.
4. `R/pulls/N/reviews`: count approvals; record who has requested changes.
5. `R/pulls/N/comments?per_page=100`: count threads (comments with no
   `in_reply_to_id`; `R/pulls/N/ccr/review_threads` says which are
   `resolved`, and only if it fails judge from the replies) for `open_threads`, and keep the
   one to three most important open concerns, especially bug reports from
   review bots.
6. `R/pulls/N` with `-H 'Accept: application/vnd.github.diff'`, saved to a
   file: read the change. Above roughly 3,000 lines, skim the files that
   matter most (services, core packages, migrations, auth, infra, CI workflows)
   rather than everything. Look for DB migrations, auth or permission changes,
   infra and CI changes, deletions of data, public API or SDK changes,
   error-handling regressions, obvious bugs, missing tests, and breaking
   changes for users.

## Risk rubric

The rating measures blast radius and reversibility, not code quality. A
well-written PR can still be High because of where it lands.

- **Low**: docs, tests, chores, copy, tooling, or a small isolated fix with
  tests. One component, easy to revert.
- **Medium**: a feature or fix in a shared package or a service, moderate size,
  a UI behaviour change without visual evidence, or CI failing on an otherwise
  simple change.
- **High**: touches auth or access control, data deletion or migrations,
  infra, deploy, or CI pipelines, hosting or edge routing, billing; or a very
  large multi-package diff (over ~1,500 lines); or unresolved bug reports from
  reviewers or bots; or a long-lived stale branch likely to conflict.
- **Critical**: could cause data loss, security exposure, or an outage across
  customers if wrong, and lacks tests or review.

Mitigations matter. A small, tested, approved change that *tightens* access
control is Medium, not High: it touches auth, but the failure mode is a
customer losing access they should not have had, which is recoverable. Rate the
consequence of the change being wrong, not the directory it lives in.

## Output

Write a JSON array to the path you were given, one object per PR, with exactly
these keys:

```json
{
  "number": 1234,
  "title": "…",
  "url": "https://github.com/owner/repo/pull/1234",
  "author": "login",
  "draft": false,
  "base": "main",
  "created_at": "ISO 8601",
  "updated_at": "ISO 8601",
  "additions": 0,
  "deletions": 0,
  "changed_files": 0,
  "areas": ["dashboard", "core"],
  "summary": "Two or three plain sentences: what it does and why, written for an engineering manager.",
  "ci": "passing | failing | pending | none",
  "ci_detail": "short note, e.g. which checks fail",
  "mergeable_state": "clean | dirty | blocked | unstable | unknown",
  "approvals": 0,
  "changes_requested_by": ["login"],
  "open_threads": 0,
  "reviewer_concerns": ["at most three short bullets"],
  "risk": "Low | Medium | High | Critical",
  "risk_reasons": ["one to four concrete, evidence-backed bullets; cite file paths"],
  "flags": ["only those that apply"]
}
```

`areas` are workspace directory names: `projects/dashboard` is `dashboard`,
`services/core` is `core`, `packages/ssg-docs` is `ssg-docs`, `infra` is
`infra`, `.github` is `ci`.

`flags` may only contain: `migration`, `auth`, `infra`, `ci`, `data-deletion`,
`large-diff`, `stale`, `no-tests`, `ui-no-screenshots`, `conflicts`, `draft`,
`bot`.

Be concrete. "Touches the hosting service" is not a reason; "changes edge
redirects for every customer docs site in `services/hosting/src/plugins/proxy.ts`
and runs before authentication" is. Include mitigations in `risk_reasons` too,
so the reader sees both sides.

Before finishing, validate the file with `python3 -m json.tool <file> > /dev/null`
and reply with only the file path and how many PRs you wrote.

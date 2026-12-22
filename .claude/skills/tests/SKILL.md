---
name: tests
description: House rules for Vitest and Playwright tests, and for running them scoped through the repo's task runner. Use when adding or reviewing a .test.ts or .spec.ts file, or deciding how to run a changed package's suite.
---

# Tests

The house rules for Vitest and Playwright. Where the repo's own guidance disagrees, it wins.

- Import `describe`, `it` and `expect` from `vitest`. No globals.
- `name.test.ts` sits next to `name.ts`, with a top-level `describe('name')` and a nested `describe` per function.
- Descriptions state the behaviour and never start with "should": `it('generates a slug from the title')`.
- Mock only what you cannot avoid. Prefer refactoring toward a pure function.
- For Vue components, assert behaviour, not DOM structure or Tailwind classes.
- Playwright (`*.spec.ts`) is for a small number of end-to-end flows. Do not run those suites unless asked.
- A comment on a test says why the test exists.

## Running tests

Two rules hold in every repo:

1. **Scope the run to what you touched.** A whole-repo run is slow, noisy, and
   surfaces unrelated pre-existing failures that hide the one you caused. Reach
   for an unfiltered run only as a deliberate pre-merge sanity check.
2. **Invoke through the repo's task runner from the repository root**, not by
   `cd`-ing into a package and calling its script.

The second rule is the one that bites. Where tests import sibling workspace
packages through their built `dist/`, the task runner is what encodes the build
ordering — bypass it and a run races in-flight builds and can read a
half-written `dist/`. The symptom is badly misleading: type or test failures in
files nobody touched, coming from a stale dependency `dist/`.

By task runner:

| Runner | Unit tests | Type check |
| --- | --- | --- |
| turbo | `pnpm turbo test:unit --filter=<package>` | `pnpm turbo types:check --filter=<package>` |
| pnpm + vitest | `pnpm vitest packages/<name> --run` | `pnpm --filter <package> types:check` |
| bun | `bun run test` | `bun run types:check` |

In a turbo repo, check `turbo.json` before assuming: only tasks declared under
`tasks` go through turbo. Everything else keeps its plain form
(`pnpm --filter <package> test:e2e`, `pnpm check`, and so on).

## Visual snapshots

Check how the repo's config reaches the browser before you touch a baseline or a flag:

- **Connecting is not launching.** When the suite connects to a pinned browser container (`PW_TEST_CONNECT_WS_ENDPOINT`), the image supplies the fonts and Chromium, so a baseline generated on any machine is valid. `launchOptions` in that config are silently ignored.
- **Prove a flag does something** before adding it to steady rendering: pass one with an unmissable effect (`--blink-settings=minimumFontSize=30`) and check that the screenshot moved.

## Property tests

Example tests check the inputs their author thought of. When the same author wrote the code, the tests share its blind spots. A property test states a rule that must hold for every input and lets a generator search for the one that breaks it. That finds edge cases nobody picked, and it runs as an ordinary test, at no cost per review.

Reach for one when the code has a rule you can state without naming an input:

- **Round trip**: `parse(serialize(x))` equals `x`; decode undoes encode.
- **Invariant**: a balance never goes negative; a sorted list stays sorted after an insert; output length never exceeds the limit.
- **Idempotency**: applying it twice gives the same result as once (normalisers, formatters, migrations).
- **Equivalence**: the new implementation returns what the old one, or a simple reference version, returns.

Use `fast-check` in TypeScript (`fc.assert(fc.property(fc.string(), (s) => ...))` inside an ordinary `it`), Hypothesis in Python, `proptest` in Rust. Use the library only when the repo already depends on it. Adding one is a dependency change: say so in the PR rather than slipping it in. When a property test fails, pin the shrunk counterexample it prints as an ordinary example test too, so the case stays covered even if the generator changes.

Keep example tests for the cases that document behaviour. A property test sits next to them; it does not replace them.

## See it fail once

A test that has only ever passed may test nothing: it can assert on a mock, miss the branch it was written for, or check a value that is right for any input. Before you trust a new test, watch it fail once.

- **Regression test**: write it before the fix and run it. It has to fail.
- **Test for code that already works**: break the code on purpose for one run. Flip a comparison, drop a field from the result, round the other way, or remove a guard. Run the test, watch it fail, then restore the code. Restore with an undo edit or `git checkout -- <file>` on a file that has no other uncommitted changes. Never use `git stash` here: it also takes the user's staged and uncommitted work.
- **The failure has to name the defect.** A failure from an import error, a typo or a missing fixture does not count. Read the message: it should be the assertion you wrote, failing on the value the defect produces.
- **Still green with the defect in?** Then the test does not cover that code. Fix the test, not the defect.

One deliberate break per test is enough. You do not need to try every possible defect.

## Where defects slip past

When someone planted 92 single-edit bugs in code that had passing checks, the 7 that survived fell into the first three gaps below. The fourth item catches what the others miss. Check all four when you write tests for logic (rules, money, limits, state changes, parsers).

- **Try the values that break limits.** A bug in a limit check survives when no test sends a value near it. For each numeric input, try zero, a negative, a fraction, and a value just past each limit, alongside the good values. For strings and lists, try empty and one past the maximum length.
- **Assert every field the call changes.** When a function returns or updates several fields, a test that checks only the one it cares about lets a wrong value in another field through. For each field the call changes, assert it, or assert that it stayed the same.
- **Say how a refusal fails.** Code can refuse bad input by throwing, or by returning the input unchanged. A test that checks only "the bad value did not get in" passes when the code silently does nothing, too. Assert the refusal the code promises: `expect(() => apply(x)).toThrow(...)` for a throw, or `const before = structuredClone(state)` and then `expect(apply(state, x)).toEqual(before)` for an unchanged result. Compare with a copy taken before the call: if `apply` changes `state` in place and returns it, `toEqual(state)` compares the object with itself and always passes.
- **Keep a few whole-result tests.** Field-by-field assertions only check the fields someone thought of. A few tests that compare the entire result with a literal (`toEqual({ ... })`) catch a field nobody thought to check.

---
name: tests
description: Write clear, maintainable Vitest and Playwright tests — precise assertions, consistent naming and structure, minimal mocking, and behavioral coverage — and run them scoped correctly through the repo's task runner. Use when adding or reviewing any .test.ts or .spec.ts file, or when deciding how to run a suite for a package you changed.
---

# Writing tests

Write tests that are clear, maintainable, and thorough. Optimize for readability and reliability. Tests should be easy to understand and cover both typical use cases and edge cases.

## Essentials

- Always scope a run to the package you touched, and go through the repo's task runner from the repository root — never `cd` into a package to run its script directly (see [Running tests](#running-tests)).
- Use Vitest; always import `describe`, `it`, and `expect` explicitly (no globals).
- Name test files `name.test.ts`, placed next to the file under test, with a top-level `describe()` matching the file name.
- Do not start test descriptions with "should" (`it('generates a slug')`, not `it('should generate a slug')`).
- Minimize mocking; prefer refactoring toward pure functions.
- For Vue components, assert behavior — not DOM structure or Tailwind classes.
- Playwright is for limited end-to-end testing only (`*.spec.ts`); do not run the e2e suites unless explicitly asked.
- A test you have never seen fail proves nothing. Watch each new test fail once, for the right reason (see [See it fail once](#see-it-fail-once)).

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

## Setup

- Use Vitest for most tests. Vitest is our primary testing framework.
- No globals. Always explicitly import `describe`, `it`, and `expect` from vitest in every test file.
- File naming conventions:
  - Unit/integration test files end with `.test.ts`.
  - Each test file matches the name of the file it tests. Example: if the code is in `custom-function.ts`, the test file should be named `custom-function.test.ts`.
  - The test file is located in the same folder as the file under test. This keeps code and tests closely related, improving discoverability and maintainability.
- Minimize mocking. Only mock when absolutely necessary. Prefer refactoring the code under test to make mocking unnecessary. Aim for simpler, pure functions that are easier to test without mocks.
- Every test file has a top-level `describe()`.
  - The top-level `describe()` matches the file name under test. Example: `describe('custom-function')` for `custom-function.test.ts`.
  - Inside this `describe()`, you can add nested `describe()` blocks if you are testing multiple functions or distinct features.
  - Deeper nesting is fine if it improves clarity.
  - Use `it()` for individual tests.
  - Keep descriptions concise and direct.
  - Do not start with "should".
    - ✅ `it('generates a slug from the title')`
    - ❌ `it('should generate a slug from the title')`

## Testing Vue components

- Do not rely on markup for assertions.
- Avoid testing the exact structure of the DOM unless necessary.
- Do not rely on Tailwind CSS classes in assertions.
- Focus on testing behavior, outputs, and user interactions instead of implementation details.

## Playwright tests

- Use Playwright for limited end-to-end testing.
- Put Playwright tests where the repo already keeps them (`/playwright/test/` in some).
- Files end with `.spec.ts`.
- Be selective. We intentionally limit the number of Playwright tests to avoid maintenance overhead.
- Do not run Playwright suites (`test:e2e`, `test:e2e:ci`, `test:e2e:update`) unless explicitly asked — they are slow and resource-hungry. Verify with the package's scoped unit tests and type check instead (see [Running tests](#running-tests)).

## Visual snapshots

This section applies only where the suites connect to a pinned Playwright runner container through `PW_TEST_CONNECT_WS_ENDPOINT`; check the repo's Playwright config and CI before relying on it. There, visual tests are `*.e2e.ts` with baselines committed next to them. Two things about how they render are not visible from the config, and both have been measured:

- **Baselines can be generated on any machine.** Every suite reaches the browser through a pinned Playwright runner container over `PW_TEST_CONNECT_WS_ENDPOINT`, so the fonts, freetype, and Chromium are the image's and the host contributes nothing but instruction execution. An arm64 Mac running the amd64 image emulated produces the same bytes as the amd64 CI runner. Harvesting `-actual.png` out of a CI report is a convenience, not a correctness requirement, and a local render is not suspect for being local.
- **`launchOptions` in these configs do nothing.** Connecting to a browser server is not launching one: Playwright's connect path passes only `{ wsEndpoint, headers, exposeNetwork }`, and the container's browser was already started with no arguments. Chromium flags added to a `playwright.config.ts` here are silently dropped — including ones that look load-bearing. If you need a flag to apply, the browser has to be launched rather than connected to, and then local and CI must both do it the same way or their baselines diverge.

Before adding a Chromium flag on the theory that it stabilises rendering, prove it changes anything: pass something unmissable (`--blink-settings=minimumFontSize=30`) and check the screenshot actually moved.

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

## Style and best practices

- Clarity first. Write tests that are easy to read and understand, even for someone unfamiliar with the code.
- Think like a QA engineer.
  - Cover all important code paths.
  - Test both the happy path and error handling.
  - Add tests for edge cases and potential failure scenarios.
- Comments are welcome when they add value.
  - Use comments to explain why a test exists, not what it is doing.
  - Avoid repeating what the code already makes obvious.

## Example test file structure

```
/src
  /lib
    custom-lib.ts
    custom-lib.test.ts
```

```ts
import { describe, it, expect } from 'vitest'
import { generateSlug } from './custom-lib'

describe('custom-lib', () => {
  describe('generateSlug', () => {
    it('generates a slug from the title', () => {
      const result = generateSlug('Hello World')
      expect(result).toBe('hello-world')
    })

    it('handles empty input gracefully', () => {
      const result = generateSlug('')
      expect(result).toBe('')
    })
  })
})
```

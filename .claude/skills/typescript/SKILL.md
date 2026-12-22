---
name: typescript
description: 'House rules for TypeScript: types, `Result` for fallible functions, ESM, no try/catch assignment. Use when writing or reviewing a .ts, .tsx or .vue file, or deciding how a function should report failure.'
---

# TypeScript

The house rules. Where the repo's own guidance or linter disagrees, it wins. Comments follow the `comments` skill, tests the `tests` skill, components the `vue-components` skill.

- `type`, not `interface`. String literal unions, not enums.
- Explicit return types on functions, composables included. In Vue, also type `defineProps`, `defineEmits`, `Ref` and `ComputedRef` explicitly.
- `unknown`, not `any`. `satisfies`, not `as`.
- `const`, not `let`. `readonly` where nothing should write.
- In ESM code, `import.meta.dirname` and `import.meta.filename`, never `__dirname` or `__filename`, and no `fileURLToPath` workaround (Node 20.11 and later).

## Fallible functions return `Result`

A function that can fail in an expected way returns the repo's `Result<T, E>`. It does not throw, return `null`, or invent a `{ data } | { error }` union. In a repo with no `Result`, a small local module is better than ad-hoc unions.

```ts
import { err, ok, type Result } from '@/helpers/result'

const loadUser = async (uid: string): Promise<Result<User>> => {
  const user = await findUser(uid)
  if (!user) return err('User not found')
  return ok(user)
}

const result = await loadUser(uid)
if (!result.ok) {
  toast(result.error, 'error')
  return
}
console.log(result.data)
```

The error is a `string` unless callers need to switch on it. Then it is a string literal union. Assert with the constructors: `expect(result).toEqual(err('User not found'))`.

A type that describes an external response keeps that response's real shape. Use the service's own exported types, and do not re-wrap them as `Result`.

## `.catch`, not try/catch assignment

When one awaited call needs a fallback, chain `.catch` so the binding stays `const`, and exit early:

```ts
// Bad
let document: unknown
try {
  document = await bundle(input)
} catch {
  return fail('Invalid input')
}

// Good
const document = await bundle(input).catch(() => null)
if (!document) return fail('Invalid input')
```

`try`/`catch` is for several statements that fail together, or when the error itself is used.

---
name: comments
description: Write comments and JSDoc that say why, not what, and never narrate the change. Use when adding comments or JSDoc, or reviewing over- or under-commented code.
---

# Comments

A comment says **why** the code is the way it is. The code already says what it does.

- **Worth a comment:** a constraint the code cannot show, a decision between options, a workaround and when it can go, an external API's quirk, security-sensitive escaping or path handling, a relationship between types, a fallback that loses information.
- **Not worth one:** a restatement of the code, a label for an obvious step, how the language or framework works.
- **Never narrate the change.** "Now uses X", "added for the new flow" and "previously this was Y" belong in the commit message. The comment has to make sense to someone who never saw the old code.
- **Keep it short.** One or two lines. Stop when the reader knows what they need. A workaround that needs a paragraph to sound acceptable is probably the wrong workaround.
- **Plain, human tone, no contractions**: "do not", not "don't". Many readers are not native speakers.
- **JSDoc** goes on a function, type or constant, new ones included, when its name and signature do not already say why it exists: what it preserves, a constraint, a surprising result. A small local helper that reads clearly needs none. Use one line when it fits on one.
- **TODO** only for something genuinely temporary, with enough context to remove it.

```ts
// Good
/**
 * We keep the original media type because emitters use it to choose a safe
 * fallback when the schema is ambiguous.
 */

// Bad
/** Compile responses. */
```

**When the repo generates code**, the comments it emits are part of its output. Escape text that comes from a spec or a user before emitting it, keep it deterministic so snapshots stay stable, and emit nothing rather than a comment that is wrong when the source is incomplete.

Before finishing, read your diff once for comments only: add the missing why, and delete the ones that restate the code.

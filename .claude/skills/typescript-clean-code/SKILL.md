---
name: typescript-clean-code
description: "Use when writing or reviewing TypeScript or React in frontend/: strict types, results, async, hooks, clean code principles."
---

# TypeScript and clean code

The compiler is the cheapest reviewer. Write code so it can do its job. Where a file goes is in the `structure` skill.

## Principles, and what they mean here

| Principle | In practice |
|---|---|
| KISS | The simplest code that is correct. If a reader needs a diagram, simplify |
| YAGNI | No option, parameter, layer or file for a need that does not exist yet |
| DRY | One place for each rule. Wait for the third copy before you abstract; the wrong abstraction costs more than two copies |
| Single responsibility | A function does one thing. A file has one reason to change |
| Separation of concerns | Pure logic apart from I/O. Parsing apart from rules. Rules apart from drawing |
| Dependency direction | Depend on stable things (`lib`, types), never the other way |
| Least surprise | Names say what the thing does. Functions do not secretly write |

## Types

- `strict` and `noUncheckedIndexedAccess` are on. Handle `undefined` from indexing.
- **No `any`.** Use `unknown` for outside data, then narrow it with a type guard. No `as` to silence an error. `// @ts-expect-error` only with a reason and only in tests.
- **API types are generated** from the OpenAPI file (`openapi-typescript`). Never write one by hand, and never edit the generated file. If the shape is wrong, fix the backend serializer and regenerate.
- **Model states as unions.** `{ status: "ok"; value } | { status: "error"; message }` with a literal tag, not three optional fields. End a `switch` over a union with a `never` check so a new case is a compile error.
- **A finding answer is a union,** `"positive" | "negative" | "uncertain"`, and "not answered yet" is `undefined`, never a default value. An unanswered row must be visible in the type.
- **Expected failures are values, not exceptions.** Return `{ ok: true, value }` or `{ ok: false, error }`. Throw only for bugs and impossible states.
- Prefer `readonly` and `as const` for fixed data. Prefer `satisfies` to check a shape without widening it.
- Export the least. A function used in one file is not exported. Each feature exposes its API through `index.ts`.

## Functions and files

- Small functions with early returns. If you nest more than two levels, split.
- No boolean parameters that flip behavior. Use two functions or a named option.
- About 300 lines per file and about 40 per function, as a smell, not a law.
- Name by meaning: `nextUnansweredFinding`, `isComplete`, `toRow`. No `data`, `info`, `temp`, `utils`.
- No dead code, no commented-out code, no unused exports. Delete what you replace.
- Comments say why (a constraint, a trap, a decision), never what.

## Async and errors

- `Promise.all` for independent work. Never `await` inside a loop for things that can run together.
- No floating promises. Await it or mark it `void` on purpose.
- Catch at a boundary (the API client, a mutation), turn the error into a message for a person, and show it next to what failed.
- Never swallow an error with an empty `catch`.

## React

- Components draw. Rules live in plain functions beside them with tests.
- State as low as it can go. Derive values instead of storing them.
- One query hook per server query. Handlers, not effects, for things a click causes.
- Effects are for syncing with the outside world, not for computing values. Every `eslint-disable react-hooks/exhaustive-deps` needs a reason on the same line.
- Keys are stable ids, not array indexes, for lists that change.
- Features never import each other. Shared parts go to `components` or `lib`.

## Review checklist

- [ ] No `any`, no unexplained `as`, no `@ts-ignore`
- [ ] API types come from the generated file
- [ ] Outside data narrowed at the edge
- [ ] Unions with exhaustive checks where they branch
- [ ] No default answer for a finding
- [ ] No duplicated rule, no premature abstraction
- [ ] Names read like a sentence
- [ ] Old code, tests and docs for what you replaced are gone

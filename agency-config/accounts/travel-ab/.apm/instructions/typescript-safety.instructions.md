---
description: TypeScript strictness mindset
applyTo: "**/*.{ts,tsx,svelte}"
---

# TypeScript safety

- Write code as if `strict` mode is enabled. Avoid patterns that would fail under strict TS.
- Never use `any`. Use `unknown` + narrowing/type guards instead. If `any` is genuinely impractical, explain why in a comment.
- Avoid generic `object`. Prefer `unknown`, `Record<string, unknown>`, or a specific shape.
- Avoid "trust me" casts (`value as SomeType`) unless there is no practical alternative; document the invariant if used.
- Strongly avoid `enum`. Prefer string/number unions or `as const` objects/arrays with derived union types.
- Prefer discriminated unions for variant data; use exhaustiveness checking (e.g. `assertNever`) in switches.
- Prefer `readonly` for immutable arrays/props when it improves correctness.
- Prefer TS utility types (`Pick`, `Omit`, `Record`, `Partial`, etc.) when they reduce duplication.
- Explicitly type function parameters and return types for non-trivial functions.
- Leverage `const` assertions for literal types
- Prefer `filter((x) => x != null)` over `filter(Boolean)` for nullable arrays. TypeScript 5.5+ infers the type predicate from `x != null` and narrows the result type correctly; `filter(Boolean)` does not eliminate `null`/`undefined` from the inferred type.

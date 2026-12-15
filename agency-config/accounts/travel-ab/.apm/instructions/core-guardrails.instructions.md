---
description: Core guardrails for AI work
applyTo: "**"
---

# Core guardrails

- **Source of truth**: the codebase is the source of truth. If docs conflict with code, trust code and update/remove stale docs.
- **Docs hygiene**: task docs are historical snapshots. Avoid "current wiring" file lists unless explicitly verified against the active branch; prefer describing integration contracts.
- **Scope discipline**: stay focused on the active ticket and avoid drive-by refactors. For incidental/out-of-scope changes, keep them minimal and call out any user-visible verification needed.
- **Tech debt gating**: if the project has a tech-debt policy, follow it. Otherwise, follow the "Tech debt gating" rules.
- **Workflow**: for non-trivial work, clarify requirements and confirm scope before implementing. Use checkpoint-driven execution — pause for explicit approval before moving to the next step.
- **Tooling safety**: follow the "Git safety" rules for git. Edit tracked files with the editor, not the shell (package-manager add commands, `sed`, redirects). For package bumps, edit the package manifest in the editor, then run the package manager's install so only the lockfile comes from the terminal. If a shell step still touches a tracked file, say so and name the file.
- **Comments**: comments should capture invariants/semantics ("why"), not narrate code. Don't write comments that only make sense given the current task or chat — e.g. `// Back-compat: keep until the page is updated to use the new prop` has no value to a future developer and looks unprofessional if never removed.

## Code quality

- **SRP**: each function, module, and component should do one thing. If it's doing more than one thing, consider splitting it.
- **Proximity Principle**: keep related logic close to where it's used. Don't extract to a shared utility or separate file until there is a concrete second consumer.
- **Naming**: variable and parameter names should be short but descriptive. If a function is not generic, prefer domain-specific names over generic ones (`item`, `data`). Avoid single-letter names except by strong convention (e.g. `a`/`b` in sort comparators, `t` for `time` in timing functions). Callback parameters should reflect what they represent.
- **Abstraction discipline**: don't add abstractions for hypothetical reuse. Repeat once; refactor when a genuine pattern emerges a second time.

## Pattern consistency

When a file you're editing already uses a pattern that conflicts with these rules (e.g. an older framework syntax, a different CSS naming convention, `any` in an existing type), **match the existing pattern** rather than mixing styles within the same file. Before migrating to a better pattern, flag the inconsistency and ask whether to migrate — and follow the tech-debt gating above before acting. These rules apply to new code by default; don't apply them as a reason to refactor existing code without consent.

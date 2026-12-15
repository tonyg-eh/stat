---
description: Tech debt gating — what requires consent before bundling with feature work
applyTo: "**"
---

# Tech debt gating

Before making any change that is not directly required by the active ticket, categorize it:

- **Tier 1 — proceed without consent**: purely mechanical, confined to files already being modified (e.g. fixing lint warnings, adding types to variables you're touching, removing dead imports). Mention under a "Cleanup" heading in the PR description.
- **Tier 2 — get explicit consent, separate commit**: syntactic migrations on components already being modified (e.g. moving to a newer framework syntax, extracting a component from inline markup). Do the migration in a separate commit before the feature commit.
- **Tier 3 — separate ticket, do not bundle**: anything that crosses into files not being touched for the ticket, changes shared utilities or shared state, or is a batch operation across many files.

When in doubt, ask before acting.

## Active migrations

If the project documents active migrations (legacy pattern → target pattern), treat them as Tier 2 when the affected code is touched for feature work.

---
description: Issue tracker for skills that write specs and tickets
applyTo: "**"
---

# Issue tracker

This repo's issue tracker is local markdown in `_ai-kb/tasks/`. Use it whenever a skill (`to-spec`, `to-tickets`, `implement`, `implement-spec`, `wayfinder`, `triage`) publishes to or fetches from the issue tracker.

- **Names**: the lowercase ticket ID and a short slug, `tac-<number>-<slug>`, e.g. `tac-1282-events-browser-breakdown`. When the work has no TAC ticket yet, ask the user for the ID before writing.
- **Small work** (a bug fix or small update): one file, `_ai-kb/tasks/tac-<number>-<slug>.md`.
- **Larger work**: a folder, `_ai-kb/tasks/tac-<number>-<slug>/`, holding `summary.md`, the spec as `spec.md`, and one file per ticket, `NN-<slug>.md`, directly in the folder.
- **Labels and status**, such as `ready-for-agent`, go on a `Status:` line at the top of the file.
- **Publishing** to the tracker means writing these files. **Fetching** a ticket means reading them; when a TAC ticket has no file yet, read it from Jira.
- **Jira is read-only for agents.** Read tickets for context. To change one, tell the user what to change.
- `_ai-kb/` is gitignored, so these files stay on this machine.

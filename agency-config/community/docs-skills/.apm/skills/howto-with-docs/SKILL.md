---
name: howto-with-docs
description: Write a Diátaxis how-to guide or runbook as a markdown doc in the workspace, portable for teammates.
disable-model-invocation: true
---

The doc is read later, by teammates on other machines, often skimmed or reached by a link in the middle of a task, and it outlives the versions it was checked against. Write for that reader; the chat carries only the hand-off.

## 1. Choose the file

Find folders named for how-tos anywhere in the workspace (`howto`, `how-to`, `howtos`, `how-tos`, any case), skipping dependency and build folders. If a doc there already covers this task, propose updating it.

Propose a path: the best-fitting folder, or `how-to/` at the workspace root when none exists, plus a kebab-case file name from the task, e.g. `publish-a-landing-page.md`. Ask the user to confirm or change it.

Done when the user has confirmed a path.

## 2. Build the guide

Call the Skill tool with "howto-core". Write its parts into the doc as in step 3.

## 3. Write the doc

Where the folder already has docs, their conventions (title style, front matter, heading levels, how they link each other) take precedence over the layout below.

- **Title**: an `#` heading naming the task, then a **Goal:** line.
- **Prerequisites**: the full list a fresh reader needs, each with how to check it and its fix. The reader's setup is unknown.
- **Steps**: one `## N. Step name` heading per step, so readers can skim and link to it. Fence commands with a language tag. A run of trivial actions can share a heading as a numbered list.
- **Portable**: `~` and `<placeholder>` stand in for personal paths, usernames, hostnames and machine-specific IDs; each placeholder comes with the command or place that finds it. Keep the names the team shares: repos, projects, environments, client systems.
- **Self-contained**: second person, and each step complete in itself, written as the action rather than "as we did above". Where a sibling doc covers a sub-task, link it relatively.
- **Lifecycle sections**, each only when it applies: **Update**, **Undo**, **Troubleshooting**.
- **Last verified**: the closing line, dated, with the evidence, e.g. "_Last verified 2026-12-15 with APM 0.40.3: `apm --version`, `apm install -g --dry-run`._"

Done when the file is written and every placeholder has its lookup.

## 4. Hand off in chat

Reply with the file path, whether it is new or updated, and any steps marked *untested*. The file is the guide; link to it.

---
name: howto-core
description: "How-to guide fundamentals (Diátaxis): pin down one real task, confirm each step, write the recipe. Use when the user asks for a how-to guide or runbook, or when /howto or /howto-with-docs calls it."
---

The user wants a **how-to guide**: a recipe a reader follows by hand to finish one real task. The reader already has the basics. You do the legwork that makes the recipe correct; the reader does every step.

The skill that called this one decides the medium: where the guide goes, its layout, and how specific to one reader it gets. With no caller, write it in chat.

## 1. Pin down the task

The task is what the user named when invoking the skill. When it says "this", or is empty, the task is the work done in this session: rebuild it from the steps that actually worked, leaving out detours.

When the request is really for learning, understanding or a full list of options, reply in one line that `/tutorial`, `/explain` or `/reference` fits better, and stop.

## 2. Investigate

Confirm every step against its source of truth, changing nothing:

- **On the machine:** versions, `--help`, `list`, `status`, reading config files, and `--dry-run` where the tool has one. Run each command the guide will contain in whichever of these forms it allows.
- **In the workspace and connected tools:** the code, schemas, config and existing docs that decide how a step behaves, and read-only lookups in systems the user has connected, such as a CMS, tracker or wiki.

Reach for official web docs only when those can't settle a step, such as a missing flag, a breaking change, or install instructions. Link each page you use from the step it supports.

Done when every step in the guide was either confirmed this way or is marked *untested*.

## 3. Compose the guide

These parts hold in every medium:

- **Goal**: one line naming the concrete outcome, not a restatement of the request.
- **Prerequisites**: what the reader needs before step 1, each with its fix, e.g. "APM 0.40.3+: `brew upgrade apm`".
- **Steps**: numbered and imperative, each with its command in a code block, or its exact UI path, e.g. **Settings → Members → Invite**. Write secrets as `<placeholder>` with the command or place that reveals them.
  - Where setups differ, branch with bold conditions: "**If you installed it with Homebrew:**".
  - Put a bold **Irreversible:** or **Overwrites:** warning in front of any step that deletes, overwrites or is hard to undo.
  - Mark steps you couldn't confirm with *(untested)*.
  - Keep explanation to a short parenthesis when it prevents a mistake; for more, point to `/explain`.
- **Verify** or **Troubleshooting**: only when there is a common way the task fails.
- **Evidence**: what you ran or read to confirm the guide, with the versions you saw.

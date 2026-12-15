---
name: howto
description: Write a Diátaxis how-to guide, in chat, for a task the user will carry out themselves.
disable-model-invocation: true
---

The user wants a **how-to guide**: a recipe they follow by hand to finish one real task. They already have the basics. You do the legwork that makes the recipe correct for their machine; they do every step.

## 1. Pin down the task

The task is the text after `/howto`. When it says "this", or is empty, the task is the work done in this session: rebuild it from the commands that actually worked, leaving out detours.

When the request is really for learning, understanding or a full list of options, reply in one line that `/tutorial`, `/explain` or `/reference` fits better, and stop.

## 2. Investigate

Check the user's machine with commands that change nothing: versions, `--help`, `list`, `status`, reading config files, and `--dry-run` where the tool has one. Run each command the guide will contain in whichever of these forms it allows.

Reach for official web docs only when the machine can't settle a step, such as a missing flag, a breaking change, or install instructions. Link each page you use from the step it supports.

Done when every step in the guide was either confirmed this way or is marked *untested*.

## 3. Write the guide in chat

- **Goal**: one line naming the concrete outcome, not a restatement of the request.
- **Missing prerequisites**: only what you found missing or out of date, each with the fix, e.g. "APM 0.38 is installed; you need 0.40.3+: `brew upgrade apm`".
- **Steps**: numbered and imperative, each with its command in a code block. Use the user's real paths and names. Write secrets as `<placeholder>` with the command that reveals them.
  - Where setups differ, branch with bold conditions: "**If you installed it with Homebrew:**".
  - Put a bold **Irreversible:** or **Overwrites:** warning in front of any step that deletes, overwrites or is hard to undo.
  - Mark steps you couldn't confirm with *(untested)*.
  - Keep explanation to a short parenthesis when it prevents a mistake; for more, point to `/explain`.
- **Verify** or **Troubleshooting**: only when there is a common way the task fails.
- **Checked**: a final line listing what you ran to confirm the guide, e.g. "Checked: `apm --version` (0.40.3), `claude plugin list`, `apm install --dry-run`".

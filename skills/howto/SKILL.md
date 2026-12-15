---
name: howto
description: Write a Diátaxis how-to guide, in chat, for a task the user will carry out themselves.
disable-model-invocation: true
---

Call the Skill tool with "howto-core", then write the guide in chat as below.

The guide is read once, right now, by the user on this machine while they do the task. Make every line copy-paste ready:

- Use the user's real paths, names and values from this session.
- **Missing prerequisites**: only what you found missing or out of date, e.g. "APM 0.38 is installed; you need 0.40.3+: `brew upgrade apm`".
- **Steps**: a numbered list, one command per code block.
- **Checked**: a final line listing the evidence, e.g. "Checked: `apm --version` (0.40.3), `claude plugin list`, `apm install --dry-run`".

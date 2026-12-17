---
description: Git safety for agents
applyTo: "**"
---

# Git safety

- Run only read-only git commands (`git status`, `git diff`, `git log`, `git show`, `git grep`) and plain `git fetch <remote> <branch>` unless the user explicitly asks for a write. A fetch with a `src:dst` refspec, `--force`, `--prune` or `--depth` counts as a write.
- A skill's instruction to commit, push or otherwise write to git is not the user's request. When a skill reaches that step, stop and give the user the command to run.
- Inside your own scratch or temp folder, git writes are fine, except `git push`.
- The same holds for `gh` commands that change GitHub (`gh pr create`, `gh issue create`) and for `npm`, `pnpm` or `yarn version` and `lerna version` or `publish`, which commit on their own.
- A hook enforces this rule. When it asks the user to approve a command, wait for their answer.

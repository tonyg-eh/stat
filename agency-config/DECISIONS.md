# Decisions: agent config MVP

Settled in the design session of 2026-12-15. Terms are defined in [GLOSSARY.md](GLOSSARY.md).

## Layout

- All packages live in this folder of `tonyg-eh/stat`, the team's shared knowledge base, one subfolder per package. Client org repos can't be created, and NDAs aren't a blocker: the goal is easier onboarding across accounts.
- Every package starts at version `0.1.0`. Consumers reference packages as `tonyg-eh/stat/agency-config/<path>#main`. Version references only work through GitHub, so `stat` must be pushed before a change reaches anyone.
- A hook ships in its own package limited to `targets: [claude]`, and the package holding its rule text depends on it. APM refuses to deploy one hook to both Claude and Cursor, and a package's `targets` applies to everything in it, rules included.

## Agency layer

- `agency/git-guardrail` (Git safety rule) depends on `agency/git-guardrail-hook`.
- The hook asks the user before git writes, `gh` writes, and `npm`, `pnpm` or `yarn version` and `lerna version` or `publish`. It returns "ask", not "deny", so the user can approve a write they requested.
- Git writes other than push run freely in system temp folders (`/tmp`, `/private/tmp`, `$TMPDIR`). The hook decides by where the repository's data lives (`git rev-parse --git-common-dir`), so worktrees, `--git-dir`, `GIT_DIR` and `--work-tree` can't escape.
- Read-only git is an allowlist: unknown subcommands and aliases ask.

## Account layer

- `accounts/travel-ab` holds `core-guardrails`, `tech-debt` and `typescript-safety` for the pilot, and depends on `agency/git-guardrail`.
- Promoting a rule to the agency layer requires the team's approval.

## Repo layer

- `repos/ta-consumer` holds the issue-tracker rule, and depends on `repos/ta-consumer-hooks` (the Jira-write hook).
- Pocock's skills use `_ai-kb/tasks/` as the tracker, named `tac-<n>-<slug>`: one file for small work, a folder with `summary.md`, `spec.md` and `NN-<slug>.md` for larger work. This follows `_ai-kb/README.md`.
- Jira is read-only for agents. `_ai-kb/` stays gitignored, and the pilot will show whether these files need sharing.

## Community

- `community/docs-skills` holds howto, howto-core, howto-with-docs, tutorial, explain and reference. They're kept here for versioning and still need improving. The name avoids tying them to one documentation framework.
- Each developer opts in with `apm install -g`.

## Installs

- Agency and account rules reach a developer only through a repo's `apm.yml`. Org policy doesn't govern global installs, and global copies would duplicate the repo's.
- TA consumer's pilot lives on its `poc-apm` branch, with targets `claude` and `cursor`. Cursor doesn't read `.claude/rules/`, which we confirmed.
- APM adds `apm_modules/` to `.gitignore` on every install, and this can't be turned off.
- Rule files APM writes into a repo aren't committed: each developer's install creates them. Rules specific to one repo, like TA consumer's `ui-css-guardrails.mdc`, stay committed.

## Open

- Enforcing the git and Jira rules in Cursor (its own hook format).
- Whether agency packages should be pinned to tags instead of `#main`.

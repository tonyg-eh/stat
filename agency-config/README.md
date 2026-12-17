# Agent config

Shared agent rules, hooks and skills for the agency's developers, packaged with [APM](https://github.com/microsoft/apm). Each client repo lists the packages it needs, so moving between accounts doesn't mean setting up your agents again.

## Where a rule goes

| Layer | Folder | Holds |
|---|---|---|
| Agency | `agency/` | Rules for every client's work. Moving a rule here needs the team's approval. |
| Account | `accounts/` | Rules for all work on one client. |
| Repo | `repos/` | Rules that fit the other layers to one repo's existing code. |

`community/` sits outside the layers: opt-in skills that developers install for themselves.

We say "rules", not "policy", because APM uses "policy" for its org-level file that allows or denies package sources.

## Install

**In a client repo:** list the packages in its `apm.yml`, then run `apm install`.

```yaml
targets: [claude, cursor]
dependencies:
  apm:
    - tonyg-eh/stat/agency-config/accounts/travel-ab#main
    - tonyg-eh/stat/agency-config/repos/ta-consumer#main
```

**Community skills, for yourself:**

```bash
apm install -g tonyg-eh/stat/agency-config/community/docs-skills#main
```

**To change a rule:** edit it here and push to `main`. Repos that already have it installed pick it up with `apm update`.

## Why it's built this way

- **Hooks have their own packages.** APM won't deploy one hook to both Claude and Cursor, and `targets` applies to a whole package. Keeping hooks separate lets the rule text reach both tools.
- **Hooks ask, they don't deny.** A skill's instructions can override a written rule but not a hook. Asking still lets you approve a write you requested.
- **Agency and account rules are never installed globally.** They'd duplicate the repo's copy and follow you into other clients' work.
- **Installed rule files aren't committed.** Each developer's install creates them. Rules written in the repo itself stay committed.
- **Jira is read-only for agents on TA consumer.** Specs and tickets go in `_ai-kb/tasks/` instead.

## Still open

- Enforcing the git and Jira rules in Cursor, which gets the rules but not the hooks.
- Pinning packages to tags instead of `#main`.
- Whether the gitignored `_ai-kb/` files need to be renamed, moved out of the repo and/or shared.
- Not yet tested: a full Claude Code session with `/implement` and `/to-spec`, Cursor on a fresh clone, and a teammate's machine.

# Install Matt Pocock's skills in every agent with APM

**Goal:** one list in `~/.apm/apm.yml` installs [mattpocock/skills](https://github.com/mattpocock/skills) into Claude Code, Cursor and Copilot. Each agent sees each skill once, and you can turn the skills off and on.

**Prerequisites**
- APM 0.40.3 or later. Install it with `brew install apm`, then check with `apm --version`.
- Close open agent sessions first, or plan to restart them. Running sessions keep the skills they loaded at startup.

## 1. Find existing installs

Follow [Find your global agent config](find-global-agent-config.md). In particular, run:

```bash
claude plugin list | grep -i pocock
find ~/.claude ~/.agents ~/.cursor ~/.copilot -name SKILL.md 2>/dev/null | grep -iE "tdd|grilling"
```

## 2. Remove other installs

Use APM as the only way these skills get installed. Any other install of the same skills shows each one twice.

- **If you installed the Claude Code plugin:**
  ```bash
  claude plugin uninstall mattpocock-skills@claude-plugins-official
  ```
- **If you used `npx skills`:** run `npx skills@latest remove` (or delete the skill folders it created).
- **If you copied skills by hand:** delete those folders.

## 3. Preview the install

Set `--target` to the agents you use.

```bash
apm install -g mattpocock/skills --target claude,cursor,copilot --dry-run
```

## 4. Install

```bash
apm install -g mattpocock/skills --target claude,cursor,copilot
```

This creates `~/.apm/apm.yml` and `~/.apm/apm.lock.yaml`, writes the skills to `~/.agents/skills/` (read by Cursor and Copilot), and creates a Claude Code plugin in `~/.agents/plugins/`.

## 5. Register the plugin with Claude Code

1. Check whether Claude Code already sees it:
   ```bash
   claude plugin list | grep -A4 pocock
   ```
2. If it isn't listed, find the name APM gave its marketplace (it looks like `apm-u-xxxxxxxx` and differs per machine):
   ```bash
   grep '"name"' ~/.agents/plugins/.claude-plugin/marketplace.json | head -1
   ```
3. Register the marketplace and install the plugin from it:
   ```bash
   claude plugin marketplace add ~/.agents/plugins
   claude plugin install mattpocock-skills@<marketplace-name>
   ```

## 6. Reload your agents

- **Claude Code:** run `/reload-plugins` in open sessions, or start new ones.
- **Cursor and Copilot:** start a new chat.

## 7. Verify

```bash
claude plugin details mattpocock-skills@<marketplace-name>   # expect "Skills (27)"
ls ~/.agents/skills
```

Then, in a new session, type `/tdd`. It should appear once in the list of suggestions.

## Turn the skills off and on

- **Turn the whole set off and on in Claude Code:**
  ```bash
  claude plugin disable mattpocock-skills@<marketplace-name>
  claude plugin enable mattpocock-skills@<marketplace-name>
  ```
- **Keep only some skills, in every agent:** install with `--skill`, which saves the choice in `apm.yml`:
  ```bash
  apm install -g mattpocock/skills --skill tdd --skill grilling
  ```
  To drop one skill, delete it from the `skills:` list in `~/.apm/apm.yml` and run `apm install -g`. To go back to all skills, use `--skill '*'`.
  > Not yet tested with this repo: APM installs it as a plugin, and `--skill` is documented for skill bundles.

## Update

```bash
apm update -g
```

`apm.lock.yaml` records the exact commit, so nothing changes until you run this.

## Undo

```bash
apm uninstall -g mattpocock/skills
claude plugin uninstall mattpocock-skills@<marketplace-name>
claude plugin marketplace remove <marketplace-name>
```

## Troubleshooting

- **A skill shows up twice:** a second install is still there. Repeat step 1.
- **Skills are missing in Claude Code:** native plugins don't load in git worktrees or in non-interactive `claude -p` runs (warning from APM).
- **Copilot CLI doesn't load the plugin:** APM warns that native plugins don't load in Copilot CLI 1.0.106. Copilot still reads the skill files from `~/.agents/skills/`.

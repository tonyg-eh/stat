# Find your global agent config

**Goal:** list every agent component installed for your user account (skills, plugins, MCP servers, hooks, instructions) in each agent, so you can spot duplicates before you install anything.

Run these from any folder. Commands that read files only print; nothing here changes your setup.

## Claude Code

Covers the CLI, the desktop app and the IDE extensions. They all share `~/.claude`.

1. List plugins and where each one comes from:
   ```bash
   claude plugin list
   ```
2. See what one plugin contains (skills, agents, hooks, MCP) and how many tokens it adds to every session:
   ```bash
   claude plugin details <plugin-name>
   ```
3. List MCP servers and their connection status:
   ```bash
   claude mcp list
   ```
4. List skills, subagents and slash commands you added by hand:
   ```bash
   ls ~/.claude/skills ~/.claude/agents ~/.claude/commands 2>/dev/null
   ```
5. Check your global instructions:
   ```bash
   cat ~/.claude/CLAUDE.md
   ```
6. Check hooks, permissions, enabled plugins and extra marketplaces:
   ```bash
   python3 -m json.tool ~/.claude/settings.json
   ```
7. Check MCP servers you added yourself:
   ```bash
   python3 -c "import json,os;print(list(json.load(open(os.path.expanduser('~/.claude.json'))).get('mcpServers',{})))"
   ```

Inside a session, `/context` shows what's loaded and its token cost, and `/hooks`, `/agents`, `/mcp` and `/memory` browse each one.

## Shared folder (Cursor, Copilot, Codex and others)

Most agents other than Claude Code read skills from one shared folder.

```bash
ls ~/.agents/skills ~/.agents/plugins 2>/dev/null
```

## Cursor

```bash
ls ~/.cursor
cat ~/.cursor/mcp.json 2>/dev/null
```

User rules aren't files. Find them under **Cursor Settings → Rules**.

## GitHub Copilot CLI

```bash
ls ~/.copilot ~/.copilot/installed-plugins
cat ~/.copilot/mcp-config.json
```

## APM

Only if you use APM.

```bash
apm list -g
cat ~/.apm/apm.yml
```

## Find every copy of one skill

Use this to check for duplicates, for example the same skill installed both as a plugin and as copied files:

```bash
find ~/.claude ~/.agents ~/.cursor ~/.copilot -name SKILL.md 2>/dev/null | grep -i <skill-name>
```

If a skill shows up in two places that the **same** agent reads, that agent sees it twice. Remove one install.

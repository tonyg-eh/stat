#!/usr/bin/env python3
"""PreToolUse hook: route every git command that isn't read-only to the user.

Enforces the core-guardrails rule "only read-only git commands are permitted"
in the harness, where a skill's instructions can't override it. The decision is
"ask" rather than "deny" because the rule allows writes the user explicitly
requests: the user approves those at the prompt.

Read-only is an allowlist, so unknown subcommands and aliases (`git ci`) ask.
This is a guard against instruction conflicts, not a sandbox: a command built
at run time (`eval "$(...)"`) or a script file that runs git is not inspected.
"""

import json
import re
import shlex
import sys

READ_ONLY = {
    "status", "diff", "log", "show", "grep", "blame", "annotate",
    "ls-files", "ls-tree", "ls-remote", "rev-parse", "rev-list", "describe",
    "shortlog", "cat-file", "show-ref", "for-each-ref", "merge-base",
    "name-rev", "whatchanged", "count-objects", "check-ignore", "var",
    "help", "version",
}

# Subcommands that read when given only listing flags, and write otherwise.
LISTING = {
    "branch": {"-a", "--all", "-r", "--remotes", "-l", "--list", "-v", "-vv",
               "--verbose", "--show-current", "--merged", "--no-merged",
               "--contains", "--no-contains", "--sort", "--format", "--color",
               "--no-color", "--column", "--no-column", "--points-at"},
    "tag": {"-l", "--list", "-n", "--contains", "--no-contains", "--merged",
            "--no-merged", "--points-at", "--sort", "--format", "--column"},
    "remote": {"-v", "--verbose"},
}

# Subcommands whose first argument picks a read-only action.
READ_ONLY_ACTIONS = {
    "stash": {"list", "show"},
    "worktree": {"list"},
    "reflog": {"show"},
    "remote": {"show", "get-url"},
    "notes": {"list", "show"},
    "submodule": {"status", "summary"},
}

CONFIG_READS = {"--get", "--get-all", "--get-regexp", "--list", "-l"}

# Global options that take their value as the next token.
VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace",
                 "--config-env", "--exec-path", "--super-prefix"}

WRAPPERS = {"sudo", "env", "command", "exec", "time", "nohup", "nice",
            "xargs", "builtin"}

# Shells and eval run their quoted arguments as commands, so those are inspected too.
SHELLS = {"sh", "bash", "zsh", "dash", "fish", "eval"}

SEGMENT_BREAK = re.compile(r"&&|\|\||[;|&\n()`]|\$\(")
ASSIGNMENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*=")
# A subcommand built at run time, e.g. git $(echo commit) or git "$SUB".
DYNAMIC_SUBCOMMAND = re.compile(r"(?:^|[\s;&|(])git(?:\s+-\S+)*\s+[\"']?[$`]")


def is_read_only(sub, args):
    if sub in READ_ONLY or (sub == "reflog" and not args):
        return True
    if sub == "config":
        return any(arg in CONFIG_READS for arg in args)
    if sub in READ_ONLY_ACTIONS and args and args[0] in READ_ONLY_ACTIONS[sub]:
        return True
    if sub in LISTING:
        return all(arg.split("=")[0] in LISTING[sub] for arg in args)
    return False


def program_index(tokens):
    """Index of the program a segment runs, past VAR=value and wrappers like sudo."""
    index = 0
    while index < len(tokens) and (ASSIGNMENT.match(tokens[index]) or tokens[index] in WRAPPERS):
        index += 1
    return index


def program_name(tokens, index):
    return tokens[index].rsplit("/", 1)[-1] if index < len(tokens) else ""


def git_subcommand(tokens):
    """Return (subcommand, args) when the tokens invoke git, else None."""
    index = program_index(tokens)
    if program_name(tokens, index) != "git":
        return None
    index += 1
    while index < len(tokens) and tokens[index].startswith("-"):
        option = tokens[index]
        if option in {"--version", "-v"}:
            return ("version", [])
        if option in {"--help", "-h"}:
            return ("help", [])
        index += 2 if option in VALUE_OPTIONS else 1
    if index >= len(tokens):
        return ("help", [])
    return (tokens[index], tokens[index + 1:])


def write_commands(command):
    """Yield each `git <sub>` in the command that isn't read-only."""
    if DYNAMIC_SUBCOMMAND.search(command):
        yield "git <dynamic subcommand>"
    for segment in SEGMENT_BREAK.split(command):
        try:
            tokens = shlex.split(segment, comments=True)
        except ValueError:
            tokens = segment.split()
        found = git_subcommand(tokens)
        if found and not is_read_only(*found):
            yield f"git {found[0]}"
        index = program_index(tokens)
        if program_name(tokens, index) in SHELLS:
            for token in tokens[index + 1:]:
                if "git" in token:
                    yield from write_commands(token)


def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return
    if event.get("tool_name") != "Bash":
        return
    command = (event.get("tool_input") or {}).get("command", "")
    found = sorted(set(write_commands(command)))
    if not found:
        return
    reason = (
        f"core-guardrails: {', '.join(found)} would write to git, and only read-only "
        "git commands run without the user's approval. A skill's instruction to "
        "commit or push is not the user's request."
    )
    json.dump({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": reason,
        }
    }, sys.stdout)


if __name__ == "__main__":
    main()

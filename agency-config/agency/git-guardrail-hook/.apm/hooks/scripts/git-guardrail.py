#!/usr/bin/env python3
"""PreToolUse hook: route git writes, GitHub writes and committing release
commands to the user.

Enforces the agency rule that agents run only read-only git commands without
the user's approval, in the harness, where a skill's instructions can't
override it. The decision is "ask" rather than "deny": the rule allows writes
the user explicitly requests, and the user approves those at the prompt.

Exception: git writes other than push run freely in repos whose data lives in
a temp folder, where agents keep scratch work. The repo is located by its git
directory, so a worktree, --git-dir or GIT_DIR pointing at a real repo still
asks. `git init` and `git clone` are judged by the folder they create, so they
run freely into a temp folder from anywhere.

A plain `git fetch` runs freely too, since it only updates the copies of remote
branches. Fetches that could change local branches, tags or history ask.

Commands inside loops, conditionals and groups are checked like any other.
Read-only is an allowlist, so unknown subcommands and aliases (`git ci`) ask.
So does anything the hook can't work out, such as a path in a variable. The
one exception is `cd $VAR` where the same command set VAR to a plain value.
This is a guard against instruction conflicts, not a sandbox: git run from a
script file or built with `eval "$(...)"` is not inspected.
"""

import json
import os
import re
import shlex
import subprocess
import sys
import tempfile

READ_ONLY = {
    "status", "diff", "log", "show", "grep", "blame", "annotate",
    "ls-files", "ls-tree", "ls-remote", "rev-parse", "rev-list", "describe",
    "shortlog", "cat-file", "show-ref", "for-each-ref", "merge-base",
    "merge-tree",  # Can add unreferenced objects, which change nothing visible.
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
CONFIG_KEY = re.compile(r"[A-Za-z0-9-]+\.[\w./:@-]+")

# Options each command is known to take, as (flags, options with a value). Any
# other option makes the command ask, because git accepts shortened names
# (`--outp` for `--output`) and an unknown option may take a value.
CONFIG_OPTIONS = (
    {"--global", "--system", "--local", "--worktree", "--show-origin",
     "--show-scope", "-z", "--null", "--name-only", "--includes",
     "--no-includes", "--bool", "--int", "--bool-or-int", "--bool-or-str",
     "--path", "--expiry-date"},
    {"-f", "--file", "--blob", "--type"},
)
ARCHIVE_OPTIONS = (
    {"-l", "--list", "-v", "--verbose", "--worktree-attributes",
     *(f"-{level}" for level in range(10))},
    {"--format", "--prefix", "--mtime"},
)
# Leaves out options that can overwrite or delete refs (--force, --prune,
# --refmap), cut history short (--depth) or run a program (--upload-pack).
FETCH_OPTIONS = (
    {"-q", "--quiet", "-v", "--verbose", "--progress", "--no-progress",
     "--all", "-t", "--tags", "-n", "--no-tags", "--no-prune", "--dry-run",
     "-4", "--ipv4", "-6", "--ipv6"},
    set(),
)
# A remote or branch name. A refspec such as `main:main` or `+main` can rewrite
# a local branch, and a URL can name a program to run.
FETCH_NAME = re.compile(r"\w[\w./-]*")
INIT_OPTIONS = (
    {"-q", "--quiet", "--bare", "--shared"},
    {"-b", "--initial-branch", "--template", "--separate-git-dir",
     "--object-format", "--ref-format"},
)
CLONE_OPTIONS = (
    {"-v", "--verbose", "-q", "--quiet", "--progress", "--no-progress", "-n",
     "--no-checkout", "--checkout", "--bare", "--mirror", "-l", "--local",
     "--no-local", "--no-hardlinks", "-s", "--shared", "--recurse-submodules",
     "--recursive", "--dissociate", "--single-branch", "--no-single-branch",
     "--tags", "--no-tags", "--shallow-submodules", "--no-shallow-submodules",
     "--remote-submodules", "--no-remote-submodules", "--sparse",
     "--reject-shallow", "--no-reject-shallow", "--also-filter-submodules",
     "-4", "--ipv4", "-6", "--ipv6"},
    {"-j", "--jobs", "--template", "--reference", "--reference-if-able", "-o",
     "--origin", "-b", "--branch", "--revision", "-u", "--upload-pack",
     "--depth", "--shallow-since", "--shallow-exclude", "--separate-git-dir",
     "--ref-format", "-c", "--config", "--server-option", "--filter",
     "--bundle-uri"},
)
WORKTREE_ADD_OPTIONS = (
    {"-f", "--force", "-d", "--detach", "--checkout", "--no-checkout",
     "--lock", "--orphan", "-q", "--quiet", "--track", "--no-track",
     "--guess-remote", "--no-guess-remote", "--relative-paths",
     "--no-relative-paths"},
    {"-b", "-B", "--reason"},
)

# Writes that stay inside the repo, allowed in temp folders. Push leaves the
# machine, and an unknown subcommand may be an alias for anything, so both ask.
LOCAL_WRITES = {
    "add", "am", "apply", "bisect", "branch", "checkout", "cherry-pick",
    "clean", "clone", "commit", "config", "fetch", "format-patch", "gc",
    "init", "maintenance", "merge", "mv", "notes", "prune", "pull", "rebase",
    "reflog", "remote", "repack", "replace", "reset", "restore", "revert", "rm",
    "sparse-checkout", "stash", "submodule", "switch", "tag", "update-index",
    "update-ref", "worktree",
}

# Global git options that take a value, as `-C path` or `--git-dir=path`.
VALUE_OPTIONS = {"-C", "-c", "--git-dir", "--work-tree", "--namespace",
                 "--config-env", "--exec-path", "--super-prefix"}

GH_READ_GROUPS = {"search", "status", "help", "browse", "version", "completion"}
GH_READ_ACTIONS = {"view", "list", "status", "diff", "checks", "watch"}
GH_API_WRITE_FLAGS = {"-f", "-F", "--field", "--raw-field", "--input"}

WRAPPERS = {"sudo", "env", "command", "exec", "time", "nohup", "nice",
            "xargs", "builtin"}
# Shell words that can come before a program in the same segment.
KEYWORDS = {"if", "then", "elif", "else", "while", "until", "do", "!", "{",
            "coproc", "function"}
# Words that open a block, whose contents may run any number of times or never.
BLOCK_ENDS = {"if": "fi", "while": "done", "until": "done", "for": "done",
              "select": "done", "case": "esac", "{": "}"}
# Shells and eval run their quoted arguments as commands, so those are inspected too.
SHELLS = {"sh", "bash", "zsh", "dash", "fish", "eval"}
RUNNERS = {"npx", "bunx"}

SEGMENT_BREAK = re.compile(r"(&&|\|\||[;|&\n()`]|\$\()")
ASSIGNMENT = re.compile(r"^([A-Za-z_][A-Za-z0-9_]*)=(.*)$")
# An unquoted redirection with its target. Quoted text is matched first, as
# group 1, so that a ">" inside it is kept.
REDIRECTION = re.compile(
    r"""("[^"]*"|'[^']*'|\\.)|(?:(?<!\S)\d+)?[<>]+\s*(?:"[^"]*"|'[^']*'|[^\s<>"'])*""")
VARIABLE = re.compile(r"\$(?:(\w+)|\{(\w+)\})")
PLAIN_VALUE = re.compile(r"[\w./@%+:,-]+")
# A variable named without "$", as in `read S`, `unset S` or `declare S=x`.
VARIABLE_NAME = re.compile(r"([A-Za-z_]\w*)(?:\+?=|\[|$)")
# A subcommand built at run time, e.g. git $(echo commit) or git "$SUB".
DYNAMIC_SUBCOMMAND = re.compile(r"(?:^|[\s;&|(])git(?:\s+-\S+)*\s+[\"']?[$`]")

TEMP_ROOTS = {
    os.path.realpath(path)
    for path in ("/tmp", "/private/tmp", "/var/tmp", tempfile.gettempdir(),
                 os.environ.get("TMPDIR") or "/tmp")
}


def is_dynamic(text):
    """Whether the shell fills in part of this text at run time."""
    return "$" in text or "`" in text


def resolve(base, path):
    """Absolute path, or None if it can't be known. A base of None is unknown."""
    path = os.path.expanduser(path)
    if is_dynamic(path) or (base is None and not os.path.isabs(path)):
        return None
    return os.path.realpath(os.path.join(base or "/", path))


def in_temp(path):
    return path is not None and any(
        path == root or path.startswith(root + os.sep) for root in TEMP_ROOTS)


def positional(args):
    return [arg for arg in args if not arg.startswith("-")]


def split_options(args, known):
    """Split args into (positional args, {option: value}), or None if an option
    isn't one of the known ones."""
    flags, value_options = known
    words, values = [], {}
    rest = iter(args)
    for arg in rest:
        if arg == "--":
            words.extend(rest)
        elif arg.startswith("--"):
            name, equals, value = arg.partition("=")
            if name in value_options:
                values[name] = value if equals else next(rest, "")
            elif name not in flags:
                return None
        elif arg.startswith("-") and arg != "-":
            # Short options can be joined, with a value last: -qb main, -j4.
            for position, letter in enumerate(arg[1:], start=2):
                name = "-" + letter
                if name in value_options:
                    values[name] = arg[position:] or next(rest, "")
                    break
                if name not in flags:
                    return None
        else:
            words.append(arg)
    return words, values


def git_is_read_only(sub, args):
    if sub in READ_ONLY or (sub == "reflog" and not args):
        return True
    if sub == "config":
        if any(arg in CONFIG_READS for arg in args):
            return True
        # A key alone reads its value; a key and a value writes.
        parsed = split_options(args, CONFIG_OPTIONS)
        return bool(parsed and len(parsed[0]) == 1 and CONFIG_KEY.fullmatch(parsed[0][0]))
    if sub == "archive":
        return (split_options(args, ARCHIVE_OPTIONS) is not None
                and not any(map(is_dynamic, args)))
    if sub in READ_ONLY_ACTIONS and args and args[0] in READ_ONLY_ACTIONS[sub]:
        return True
    if sub in LISTING:
        return all(arg.split("=")[0] in LISTING[sub] for arg in args)
    return False


def is_plain_fetch(args, options, env):
    """Whether a fetch leaves local branches, tags and history alone. Settings
    given with the command could change what it writes or runs, so they don't
    count as plain."""
    if options["overrides"] or env != dict(os.environ):
        return False
    parsed = split_options(args, FETCH_OPTIONS)
    return parsed is not None and all(map(FETCH_NAME.fullmatch, parsed[0]))


def parse_git(args):
    """Split git's arguments into (subcommand, its args, global options)."""
    options = {"-C": [], "--git-dir": None, "--work-tree": None,
               "overrides": False}
    index = 0
    while index < len(args) and args[index].startswith("-"):
        name, equals, value = args[index].partition("=")
        if name in {"--version", "-v"}:
            return "version", [], options
        if name in {"--help", "-h"}:
            return "help", [], options
        if name in VALUE_OPTIONS:
            if not equals:
                index += 1
                value = args[index] if index < len(args) else ""
            if name == "-C":
                options["-C"].append(value)
            elif name in options:
                options[name] = value
            elif name in {"-c", "--config-env", "--exec-path"}:
                options["overrides"] = True
        index += 1
    if index >= len(args):
        return "help", [], options
    return args[index], args[index + 1:], options


def git_common_dir(workdir, env):
    """Absolute path of the repository data a command in workdir would use."""
    if workdir is None:
        return None
    try:
        result = subprocess.run(
            ["git", "-C", workdir, "rev-parse", "--path-format=absolute", "--git-common-dir"],
            capture_output=True, text=True, timeout=5, env=env,
        )
    except (OSError, subprocess.TimeoutExpired):
        return None
    if result.returncode != 0:
        return None
    return os.path.realpath(result.stdout.strip())


def destinations(sub, args, workdir):
    """Folders a command creates outside the current repo. None stands for one
    that can't be known."""
    if sub == "init":
        parsed = split_options(args, INIT_OPTIONS)
    elif sub == "clone":
        parsed = split_options(args, CLONE_OPTIONS)
    elif sub == "worktree" and args[:1] == ["add"]:
        parsed = split_options(args[1:], WORKTREE_ADD_OPTIONS)
    else:
        return []
    if parsed is None or len(parsed[0]) > 2:
        return [None]
    words, values = parsed
    if sub == "clone":
        source = words[0] if words else ""
        targets = words[1:] or [re.sub(r"\.git$", "", source.rstrip("/").rsplit("/", 1)[-1])]
    else:
        targets = words[:1]
    if "--separate-git-dir" in values:
        targets = targets + [values["--separate-git-dir"]]
    return [resolve(workdir, target) for target in targets]


def stays_in_temp(sub, args, workdir, options, env):
    if sub not in LOCAL_WRITES:
        return False
    work_tree = options["--work-tree"] or env.get("GIT_WORK_TREE")
    if work_tree and not in_temp(resolve(workdir, work_tree)):
        return False
    created = destinations(sub, args, workdir)
    if not all(in_temp(path) for path in created):
        return False
    git_dir = options["--git-dir"] or env.get("GIT_DIR")
    if git_dir:
        return in_temp(resolve(workdir, git_dir))
    # init and clone leave the current repo alone when they name a folder. That
    # folder may already hold a repo, so its data is located too.
    written = created if created and sub in {"init", "clone"} else [workdir]
    return all(in_temp(git_common_dir(path, env) or path) for path in written)


def git_finding(args, cwd, env):
    sub, sub_args, options = parse_git(args)
    if git_is_read_only(sub, sub_args):
        return None
    if sub == "fetch" and is_plain_fetch(sub_args, options, env):
        return None
    workdir = cwd
    for path in options["-C"]:
        workdir = resolve(workdir, path)
    if sub != "push" and stays_in_temp(sub, sub_args, workdir, options, env):
        return None
    return f"`git {sub}` writes to git"


def gh_api_is_read(args):
    method = None
    for index, arg in enumerate(args):
        name, equals, value = arg.partition("=")
        if name in {"-X", "--method"}:
            method = value if equals else (args[index + 1] if index + 1 < len(args) else "")
        if name in GH_API_WRITE_FLAGS:
            return False
    return method is None or method.upper() == "GET"


def gh_finding(args):
    words = positional(args)
    if not words or words[0] in GH_READ_GROUPS:
        return None
    group = words[0]
    if group == "api":
        return None if gh_api_is_read(args) else "`gh api` writes to GitHub"
    if group == "auth" and words[1:2] == ["status"]:
        return None
    if len(words) > 1 and words[1] in GH_READ_ACTIONS:
        return None
    return f"`gh {' '.join(words[:2])}` writes to GitHub"


def release_finding(program, args):
    """Package-manager commands that make git commits or tags themselves."""
    words = positional(args)
    if program in RUNNERS:
        return release_finding(words[0], words[1:]) if words else None
    if program in {"pnpm", "yarn"} and words[:1] in (["exec"], ["dlx"], ["lerna"]):
        inner = words[1:] if words[0] != "lerna" else words
        return release_finding(inner[0], inner[1:]) if inner else None
    if program == "lerna" and words[:1] in (["version"], ["publish"]):
        return f"`lerna {words[0]}` commits, tags and pushes"
    if program in {"npm", "pnpm", "yarn"} and words[:1] == ["version"]:
        if program == "npm" and len(words) == 1:
            return None
        return f"`{program} version` commits and tags"
    return None


def program_index(tokens):
    """Index of the program a segment runs, past VAR=value, wrappers like sudo
    and shell keywords like `do`."""
    index = 0
    while index < len(tokens) and (ASSIGNMENT.match(tokens[index])
                                   or tokens[index] in WRAPPERS | KEYWORDS):
        index += 2 if tokens[index] == "function" else 1
    return index


def expand(text, variables):
    """Fill in known variables, leaving the rest as written."""
    return VARIABLE.sub(lambda m: variables.get(m[1] or m[2], m[0]), text)


def is_plain_code(text):
    """Whether what follows text is code, not part of a quote or heredoc."""
    try:
        shlex.split(text, comments=True)
    except ValueError:
        return False
    return "<<" not in text


def findings(command, cwd):
    """Yield a description of each command that needs the user's approval."""
    command = command.replace("\\\n", "")  # Line continuations.
    if DYNAMIC_SUBCOMMAND.search(command):
        yield "a git subcommand built at run time"
    cwds = {cwd}  # Every folder the command may be in; None is an unknown one.
    variables = {}  # Those certain to hold a plain value.
    blocks = []  # What closes each open block or parenthesis.
    before = ""
    parts = SEGMENT_BREAK.split(command) + [""]
    for position in range(0, len(parts), 2):
        segment, after = parts[position:position + 2]
        segment = REDIRECTION.sub(lambda m: m[1] or " ", segment)
        if after == "$(" or (after == "`" and "`" not in blocks):
            segment += "$("  # Keep a sign that the arguments are incomplete.
        try:
            tokens = shlex.split(segment, comments=True)
        except ValueError:
            tokens = segment.split()
        index = program_index(tokens)
        for token in tokens[:index + 1]:
            if token in BLOCK_ENDS:
                blocks.append(BLOCK_ENDS[token])
            elif blocks and token == blocks[-1]:
                blocks.pop()
        assignments = dict(m.groups() for m in map(ASSIGNMENT.match, tokens[:index]) if m)

        if index >= len(tokens):
            certain = (not blocks and before in {"", ";", "\n"}
                       and after in {"", ";", "\n", "&&"}
                       and all(map(ASSIGNMENT.match, tokens))
                       and is_plain_code("".join(parts[:position])))
            for name, value in assignments.items():
                variables.pop(name, None)
                value = expand(value, variables)
                if certain and PLAIN_VALUE.fullmatch(value):
                    variables[name] = value
        else:
            program = tokens[index].rsplit("/", 1)[-1]
            args = tokens[index + 1:]
            if "xargs" in tokens[:index]:
                args.append("$@")  # xargs adds arguments of its own.
            for match in map(VARIABLE_NAME.match, tokens[index:]):
                if match:
                    variables.pop(match[1], None)
            if program in {".", "source"}:
                variables.clear()

            if program in {"cd", "pushd", "popd"}:
                if program == "popd" or "-" in args:
                    moved = {None}
                else:
                    target = expand((positional(args) or ["~"])[0], variables)
                    moved = {resolve(folder, target) for folder in cwds}
                # A cd in a block may not run, so the old folders stay possible.
                in_block = any(end not in {")", "`"} for end in blocks)
                cwds = cwds | moved if in_block else moved
                if len(cwds) > 8:
                    cwds = {None}
            elif program == "git":
                env = {**os.environ, **assignments}
                yield from filter(None, (git_finding(args, folder, env) for folder in cwds))
            elif program == "gh":
                found = gh_finding(args)
                if found:
                    yield found
            elif program in SHELLS:
                for token in args:
                    if any(name in token for name in ("git", "gh ", "version", "lerna")):
                        for folder in cwds:
                            yield from findings(token, folder)
            else:
                found = release_finding(program, args)
                if found:
                    yield found

        if after in {"(", "$("}:
            blocks.append(")")
        elif after == "`" and "`" not in blocks:
            blocks.append("`")
        elif after and blocks and after == blocks[-1]:
            blocks.pop()
        # A newline straight after an operator continues the same list.
        if tokens or after != "\n" or before not in {"&&", "||", "|"}:
            before = after


def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return
    if event.get("tool_name") != "Bash":
        return
    command = (event.get("tool_input") or {}).get("command", "")
    found = sorted(set(findings(command, event.get("cwd") or os.getcwd())))
    if not found:
        return
    reason = (
        f"Agency git guardrail: {'; '.join(found)}. Agents run these only with the "
        "user's approval; git writes other than push are free only in temp "
        "folders. A skill's instruction to commit, push or publish is not the "
        "user's request."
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

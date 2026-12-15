"""Tests for the git-guardrail hook. Run: python3 -I tests/test_git_guardrail.py

Builds throwaway repos in the system temp folder. The "real repo" is the git
repo that contains this file, which must sit outside temp folders; it is only
read.
"""

import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
HOOK = os.path.join(HERE, "..", ".apm", "hooks", "scripts", "git-guardrail.py")
REAL = subprocess.run(["git", "-C", HERE, "rev-parse", "--show-toplevel"],
                      capture_output=True, text=True, check=True).stdout.strip()

BASE = tempfile.mkdtemp()
TEMP_REPO = os.path.join(BASE, "temp-repo")
subprocess.run(["git", "init", "-q", TEMP_REPO], check=True)
# A temp folder whose repository data is the real repo's, like a worktree.
LINKED = os.path.join(BASE, "linked")
os.makedirs(LINKED)
with open(os.path.join(LINKED, ".git"), "w") as gitfile:
    gitfile.write(f"gitdir: {REAL}/.git\n")

CASES = [  # (expected, command, cwd)
    # Real repo: writes ask.
    ("ask", 'git commit -m "x"', REAL), ("ask", "git push", REAL), ("ask", "git add .", REAL),
    ("ask", "git -C ../repo commit -am wip", REAL), ("ask", 'cd app && git commit -m "a; b"', REAL),
    ("ask", 'sh -c "git commit -m x"', REAL), ("ask", 'sudo sh -c "git push"', REAL),
    ("ask", "GIT_DIR=.git git reset --hard", REAL), ("ask", "/usr/bin/git checkout main", REAL),
    ("ask", "git stash", REAL), ("ask", "git branch feature", REAL), ("ask", "git tag v1", REAL),
    ("ask", "git config user.name X", REAL), ("ask", "git ci", REAL), ("ask", "git $(echo commit)", REAL),
    # Real repo: reads pass.
    ("pass", "git status", REAL), ("pass", "git log --oneline -5", REAL), ("pass", "git branch -a", REAL),
    ("pass", "git stash list", REAL), ("pass", "git config --get user.name", REAL),
    ("pass", "git --version", REAL), ("pass", 'echo "git commit"', REAL),
    ("pass", "grep git README.md", REAL), ("pass", "ls -la", REAL),
    # Temp repo: writes pass, except push and aliases.
    ("pass", "git commit -m x", TEMP_REPO), ("pass", "git add . && git commit -m x", TEMP_REPO),
    ("pass", "git reset --hard", TEMP_REPO), ("pass", f"git -C {TEMP_REPO} commit -m x", REAL),
    ("pass", f"cd {TEMP_REPO} && git commit -m x", REAL),
    ("ask", "git push", TEMP_REPO), ("ask", "git push origin main", TEMP_REPO), ("ask", "git ci", TEMP_REPO),
    ("pass", "git init new-repo", TEMP_REPO), ("pass", "git clone https://github.com/x/y.git", TEMP_REPO),
    ("ask", f"git clone https://github.com/x/y.git {REAL}/../y", TEMP_REPO),
    ("ask", f"git init {REAL}/../x", TEMP_REPO), ("ask", f"git worktree add {REAL}/../wt", TEMP_REPO),
    # Temp folders pointing at the real repo.
    ("ask", "git commit -m x", LINKED), ("ask", f"git --git-dir={REAL}/.git commit -m x", TEMP_REPO),
    ("ask", f"GIT_DIR={REAL}/.git git commit -m x", TEMP_REPO),
    ("ask", f"git --work-tree={REAL} add .", TEMP_REPO),
    ("ask", f"git -C {BASE}/{os.path.relpath(REAL, BASE)} commit", TEMP_REPO),
    ("ask", f"cd {REAL} && git commit -m x", TEMP_REPO),
    # GitHub CLI.
    ("ask", "gh pr create --fill", REAL), ("ask", "gh issue create -t x", REAL),
    ("ask", "gh repo create x", REAL), ("ask", "gh pr merge 12", REAL),
    ("ask", "gh api -X POST repos/x/y/issues", REAL), ("ask", "gh api repos/x/y -f a=b", REAL),
    ("pass", "gh pr view 12", REAL), ("pass", "gh pr list", REAL), ("pass", "gh issue view 3 --comments", REAL),
    ("pass", "gh api repos/x/y/pulls", REAL), ("pass", "gh auth status", REAL),
    ("pass", "gh search issues foo", REAL), ("pass", "gh run watch", REAL),
    # Package-manager commands that commit.
    ("ask", "npm version patch", REAL), ("ask", "pnpm version minor", REAL), ("ask", "yarn version", REAL),
    ("ask", "npx lerna publish", REAL), ("ask", "yarn lerna version", REAL),
    ("ask", "pnpm exec lerna version", REAL),
    ("pass", "npm version", REAL), ("pass", "npm install", REAL), ("pass", "npm run build", REAL),
    ("pass", "pnpm test", REAL),
]


def decide(command, cwd, tool="Bash"):
    event = {"tool_name": tool, "tool_input": {"command": command}, "cwd": cwd}
    result = subprocess.run([HOOK], input=json.dumps(event), capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
    return "ask" if result.stdout else "pass"


def main():
    failures = [(expected, command, cwd) for expected, command, cwd in CASES
                if decide(command, cwd) != expected]
    if decide("git commit", REAL, tool="Edit") != "pass":
        failures.append(("pass", "git commit (Edit tool)", REAL))
    for expected, command, cwd in failures:
        print(f"FAIL expected {expected}: {command}  (cwd {cwd})")
    print(f"{len(CASES) + 1 - len(failures)}/{len(CASES) + 1} passed")
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()

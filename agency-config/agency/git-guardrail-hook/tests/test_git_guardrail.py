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
    # A. Shell keywords before git: writes ask.
    ("ask", "for f in a; do git commit -m x; done", REAL),  # red
    ("ask", "if true; then git push; fi", REAL),  # red
    ("ask", "if git push; then echo ok; fi", REAL),  # red
    ("ask", "while git pull; do :; done", REAL),  # red
    ("ask", "! git push", REAL),  # red
    ("ask", "{ git push; }", REAL),  # red
    # B. Read-only commands pass.
    ("pass", "git merge-tree --write-tree HEAD main", REAL),  # red
    ("pass", f"git archive HEAD | tar x -C {BASE}", REAL),  # red
    ("ask", "git archive -o out.tar HEAD", REAL),
    ("ask", "git archive --output=out.tar HEAD", REAL),
    ("ask", "git archive --remote=origin HEAD", REAL),
    ("pass", "git config user.name", REAL),  # red
    ("pass", "git config --global user.name", REAL),  # red
    ("ask", "git config --unset user.name", REAL),
    ("ask", "git config --edit", REAL),
    # C. New repos in a temp folder pass, even when run from a real repo.
    ("pass", f"git init {BASE}/x", REAL),  # red
    ("pass", f"git clone . {BASE}/y", REAL),  # red
    ("pass", f"git clone --depth 1 . {BASE}/y", REAL),  # red
    ("pass", f"S={BASE}/z; mkdir -p $S; cd $S && git init && git add .", REAL),  # red
    ("ask", "git clone . ../y", REAL),
    ("ask", f"GIT_DIR={REAL}/.git git init {BASE}/x", REAL),
    ("ask", "cd $UNSET/main && git add .", REAL),
    ("ask", f"git worktree add {BASE}/wt", REAL),
    # D. A plain fetch passes. Forms that can change local branches, tags,
    # history depth or config, or run a program, ask.
    ("pass", "git fetch", REAL), ("pass", "git fetch origin", REAL),
    ("pass", "git fetch origin main", REAL), ("pass", "git fetch -q origin feature/tac-1 main", REAL),
    ("pass", "git fetch --all --tags", REAL), ("pass", f"git -C {REAL} fetch origin main", TEMP_REPO),
    ("pass", "git fetch origin main 2>&1 | tail -3", REAL),
    ("ask", "git fetch origin main:main", REAL), ("ask", "git fetch origin +main:main", REAL),
    ("ask", "git fetch origin +main", REAL), ("ask", "git fetch . HEAD~3:main", REAL),
    ("ask", "git fetch --force origin main", REAL), ("ask", "git fetch -qf origin main", REAL),
    ("ask", "git fetch --forc origin main", REAL), ("ask", "git fetch --prune origin", REAL),
    ("ask", "git fetch -P origin", REAL), ("ask", "git fetch --depth 1 origin main", REAL),
    ("ask", "git fetch --update-head-ok origin main", REAL), ("ask", "git fetch --stdin origin", REAL),
    ("ask", "git fetch --refmap=x origin main", REAL), ("ask", "git fetch --upload-pack=x origin", REAL),
    ("ask", "git fetch 'ext::sh -c x' main", REAL), ("ask", "git fetch origin $REF", REAL),
    ("ask", "git fetch origin main{,:main}", REAL), ("ask", "echo main:main | xargs git fetch origin", REAL),
    ("ask", "git -c remote.origin.fetch=+refs/heads/*:refs/heads/* fetch origin", REAL),
    ("ask", "git --config-env=remote.origin.fetch=X fetch origin", REAL),
    ("ask", "git --exec-path=/x fetch origin", REAL),
    ("ask", "GIT_SSH_COMMAND=x git fetch origin", REAL), ("ask", "git fetch origin main && git merge origin/main", REAL),
    ("ask", "git pull origin main", REAL),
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

---
name: pr-review
description: Review a TA consumer PR against its ticket and record the findings in _ai-kb/pr-reviews/. Check out the PR's branch and pull first.
argument-hint: "[ticket-id] [base branch] [extra context, e.g. Dev Q&A]"
disable-model-invocation: true
---

Review one PR with the **Reviewer** (the user). You find and test hypotheses; the Reviewer rules on them. The **Reviewee** is the PR's author.

The user gives a ticket ID, then optionally a base branch and extra context such as Dev Q&A. With no ticket ID, take it from the current branch name.

## Steps

### 1. Pin the PR

- **Branch**: the checked-out branch. If its name lacks the ticket ID, ask which branch to review.
- **Base**: `main` unless the user names another.
- **Sync**: compare `git rev-parse HEAD` with `git ls-remote origin <branch>`. If they differ, ask the Reviewer to pull, and wait. Then run `git fetch origin <base>`, so the comparison in step 4 uses the current base.
- **Ticket**: read it from Jira, comments included. If Jira is unreachable, ask the Reviewer to paste the requirements.
- **Type**: `bug-fix` or `feature`, from the ticket.
- **Earlier rounds**: read any record for this ticket in `_ai-kb/pr-reviews/`.

Done when all six are settled and HEAD matches the remote.

### 2. Summarise the diff

One paragraph: commits, files changed, net changes against the base.

On a later round, cover what changed since the last one, then re-run the repro of each earlier Finding and report the result.

Done when every changed file has been read and every earlier Finding is re-checked.

### 3. Check requirement coverage (feature PRs)

List each ticket requirement as **implemented**, **partial** or **not visible in diff**. The Reviewer confirms.

Done when every requirement in the ticket and its comments has a mark.

### 4. Triage

Turn each concern into a hypothesis, then sort it into a Finding or an Observation using the rules below. Run the **falsifier** of every candidate Finding before listing it.

Run `node <this skill's folder>/scripts/compare.mjs check <scratch folder> origin/<base>` for the lint, type and format errors the branch adds. It compares with the commit where the branch left the base, and counts ESLint errors the repo suppresses on both sides. To compare behaviour, `compare.mjs serve` with the same arguments runs the branch on port 5291 and the base on 5292; run it in the background and stop it when done. List every new error under Observations, on bug-fix PRs too. These don't count toward the cap of 5.

Done when every Finding has a falsifier result, or the reason it couldn't be run, and every new lint or type error is listed.

### 5. Write the record

Write to `_ai-kb/pr-reviews/`:

- First round: `TAC-<n>.md`
- Later rounds: `TAC-<n>-round-<N>-<descriptor>.md`

Open with the branch and its commit, base and type. Then use these headings: Diff summary, Requirement coverage (feature PRs), Findings, Observations (on bug-fix PRs, only new lint and type errors). On later rounds, add "Earlier findings, re-checked" after the diff summary.

In chat, give the Findings, any new lint or type errors, and what you need from the Reviewer, with a link to the record.

### 6. Close out (when the Reviewer is ready to merge)

Ask the Reviewer to rule on each Finding still marked hypothesis, and record the answers.

Done when every Finding is confirmed, denied or accepted.

## Findings

A Finding has a symptom the Reviewer could see in the running app. List at most 3, plus any blockers beyond that. If there are more, say how many in one go and ask whether to split the PR or raise the cap.

Each Finding has:

- **Severity**: B (blocker), S (suggestion) or F (follow-up). Under the tech-debt gating rule, Tier 1 is S, and Tier 2 or 3 is F.
- **Symptom**: one plain-English sentence on what looks wrong. If it can't be written without code references, it's an Observation.
- **Explanation**: 1–3 plain-English sentences naming the mechanism, readable without opening the file.
- **Falsifier**: the behaviour that would deny it, and what happened when you ran it.
- **Repro**: numbered steps in the running app that produce the falsifier's answer. If none exists, say so. Start with when they can be run: **now** (the branch running locally, or live for behaviour the PR doesn't change) or **after merge** (the dev site, which gets the work only once the PR is approved). For an after-merge repro, add the closest check that can be run now and what it would show.
- **Location**: linked `file:line`.
- **Status**: hypothesis, until the Reviewer rules it **confirmed**, **denied** or **accepted** (real, but no change needed).

## Evidence

- **Structural** evidence (code, query shape, types) narrows a hypothesis. Only **behavioural** evidence (live response, repro output, observed UI) can confirm one.
- No falsifier: make it an Observation or drop it.
- Falsifier disproves it: drop it.
- Falsifier couldn't be run: say why. It can't be a B, so list it as "possible B, untested".

## Observations

On bug-fix PRs, list only new lint and type errors. On feature PRs, also list concerns with no visible symptom: naming, duplication, dead code, missing types, unclear ownership. At most 5, one line each: `<linked file:line> — <concern>. Checked: <how, or "not checked">`. Status works as it does for Findings.

## On request

- **Fix directions** or a **comment for the Reviewee**: read [ON-REQUEST.md](ON-REQUEST.md) first.
- **A bug QA or production found after the review**: add it to that ticket's record under `## Missed`.

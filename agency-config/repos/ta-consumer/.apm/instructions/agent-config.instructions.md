---
description: Where this repo's agent rules, skills and hooks come from, and how to change them
applyTo: "**"
---

# Agent config

This repo's agent rules, skills and hooks are deployed by APM from `tonyg-eh/stat/agency-config`; the repo's `apm.yml` lists the packages.

To change one:

1. Run `apm list` to find the package that deployed it.
2. Edit its source in agency-config.
3. Push to `main`, then run `apm update` in this repo.

Files that `apm list` shows as untracked (no APM package) are written in the repo itself: edit them in place.

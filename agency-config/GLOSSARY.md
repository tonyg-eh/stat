# Agent config

Shared agent configuration for the agency's developers, packaged with APM so each kind of rule reaches the right repos and developers can move between accounts without setting up their agents again.

## Layers

**Layer**:
One of three scopes a rule can belong to: the **Agency layer**, the **Account layer** or the **Repo layer**.
_Avoid_: tier, level

**Agency layer**:
Rules every agency developer follows on every client's work.
_Avoid_: company layer, global rules

**Account layer**:
Rules for all work on one client, shipped as that client's **Account package**.
_Avoid_: client layer, account policy

**Repo layer**:
Rules that reconcile the broader layers with one repository's existing code.
_Avoid_: project layer, local overrides

**Promotion**:
Moving a rule from the **Account layer** to the **Agency layer**, which requires the team's approval.

## Packages

**Account package**:
The package that carries one client's **Account layer** and depends on the **Agency layer** packages.

**Community package**:
An opt-in package any developer may install for themselves, outside the three **Layers**.
_Avoid_: shared skills, personal package

**Policy**:
APM's org-level file that allows or denies package sources; never a set of rules for agents.
_Avoid_: using "policy" for any **Layer**'s rules

#!/usr/bin/env python3
"""PreToolUse hook: route Jira writes through Atlassian MCP tools to the user.

In TA consumer, Jira is read-only for agents: the tracker is `_ai-kb/tasks/`.
The decision is "ask" so the user can still approve a write they asked for.
"""

import json
import re
import sys

# Final segment of an Atlassian MCP tool name, e.g. createJiraIssue,
# transitionJiraIssue, addCommentToJiraIssue, createIssueLink.
JIRA_WRITE = re.compile(r"^(create|edit|update|transition|add|delete)\w*(Jira|IssueLink)")


def main():
    try:
        event = json.load(sys.stdin)
    except json.JSONDecodeError:
        return
    server, _, tool = event.get("tool_name", "").rpartition("__")
    if "atlassian" not in server.lower() or not JIRA_WRITE.match(tool):
        return
    json.dump({
        "hookSpecificOutput": {
            "hookEventName": "PreToolUse",
            "permissionDecision": "ask",
            "permissionDecisionReason": (
                f"TA consumer rule: `{tool}` writes to Jira, which is read-only "
                "for agents. Specs and tickets go to `_ai-kb/tasks/`."
            ),
        }
    }, sys.stdout)


if __name__ == "__main__":
    main()

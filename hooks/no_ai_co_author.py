#!/usr/bin/env python3
"""Claude Code hook: no commit names Claude as its co-author.

PreToolUse refuses commands, and files written for `git commit -F`, that contain the trailer.
"""
import json
import re
import sys

TRAILER = re.compile(r"co-authored-by:[^\n]*noreply@anthropic\.com", re.IGNORECASE)
WRITTEN_TEXT = {"Bash": "command", "Write": "content", "Edit": "new_string"}
REASON = ("Never add Claude as a co-author, even when older commits in the repository have the trailer. "
          "Leave the Co-Authored-By line out and try again.")

event = json.load(sys.stdin)
written_text = event["tool_input"].get(WRITTEN_TEXT.get(event["tool_name"]), "")
if TRAILER.search(written_text):
    print(json.dumps({"hookSpecificOutput": {
        "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": REASON}}))

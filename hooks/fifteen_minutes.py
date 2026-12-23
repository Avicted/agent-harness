#!/usr/bin/env python3
"""Claude Code hook: no tool calls later than the user allowed.

The limit is 15 minutes after the user's last message, or the one written in it, in one form only: "for max 52min", "for max 1h".
Over an hour it must end in "confirmed": "for max 1h 30min confirmed". Over four hours is never accepted.
UserPromptSubmit sets the session's deadline; PreToolUse refuses calls past it, and commands that could run past it.
"""
import json
import os
import re
import sys
import time

DEFAULT_MINUTES = 15
# A slip of the finger must not buy hours: 321 for 32.
MOST_MINUTES_UNCONFIRMED = 60
MOST_MINUTES = 240
DEFAULT_COMMAND_SECONDS = 120
# Claude Code submits these itself, so they are not the user speaking.
AUTOMATIC_PROMPT = re.compile(r"\s*(<system-reminder>\s*)?(<task-notification>|\[SYSTEM NOTIFICATION)")
PASTED_TEXT = re.compile(r"<pasted_content\b.*?</pasted_content[^>]*>", re.DOTALL)
LIMIT = re.compile(
    r"\bfor max (?:(?P<hours>\d{1,2}) ?h(?: ?(?P<extra>[0-5]?\d) ?min)?|(?P<minutes>\d{1,3}) ?min)"
    r"(?P<confirmed> confirmed)?(?=[.,;:!?)]*(?:\s|$))(?!,?\s*\d)",
    re.IGNORECASE)
LOOKS_LIKE_A_LIMIT = re.compile(r"\b(?:max|at most)\W+\d", re.IGNORECASE)


def deadline_path(session_id):
    folder = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or "/tmp", f"fifteen-minutes-{os.getuid()}")
    os.makedirs(folder, mode=0o700, exist_ok=True)
    return os.path.join(folder, re.sub(r"[^A-Za-z0-9_-]", "_", session_id))


def read_deadline(path):
    try:
        with open(path) as file:
            return float(file.read())
    except FileNotFoundError:
        return None


def write_deadline(path, deadline):
    with open(path, "w") as file:
        file.write(str(deadline))


def check_size(limit):
    minutes = int(limit["minutes"] or 0) + int(limit["hours"] or 0) * 60 + int(limit["extra"] or 0)
    if minutes == 0:
        return None, "ignored: 0 min is no limit"
    if minutes > MOST_MINUTES:
        return None, f"ignored: {minutes} min is over the most there is, {MOST_MINUTES} min"
    if minutes > MOST_MINUTES_UNCONFIRMED and not limit["confirmed"]:
        return None, f'ignored: {minutes} min is over {MOST_MINUTES_UNCONFIRMED}. If you mean it, write "for max {minutes // 60}h {minutes % 60}min confirmed"'
    return minutes, f"your limit, {minutes} min"


def limit_in(prompt):
    """The limit in minutes, or None, and what the hook made of the message. Exactly one valid limit counts; nothing is guessed."""
    own_words = PASTED_TEXT.sub("", prompt)
    limits = list(LIMIT.finditer(own_words))
    if len(limits) > 1:
        return None, "ignored: more than one limit in the message"
    if limits:
        return check_size(limits[0])
    if LOOKS_LIKE_A_LIMIT.search(own_words):
        return None, 'no limit read: the form is "for max 52min", "for max 1h" or "for max 1h 30min confirmed"'
    return None, "no limit given"


def take_message(prompt, path):
    if AUTOMATIC_PROMPT.match(prompt):
        return
    limit, reading = limit_in(prompt)
    deadline = time.time() + (limit or DEFAULT_MINUTES) * 60
    if limit is None:
        deadline = max(deadline, read_deadline(path) or 0)
    write_deadline(path, deadline)
    message = f"Time law: {reading}. Stop by {time.strftime('%H:%M:%S', time.localtime(deadline))}."
    print(json.dumps({"systemMessage": message, "hookSpecificOutput": {"hookEventName": "UserPromptSubmit", "additionalContext": message}}))


def refusal(event, seconds_left):
    if event["tool_name"] == "TaskStop":
        return None
    if seconds_left <= 0:
        return "The time law: the time is up. Use no more tools. Report what is done, what is not and what is next, then wait."
    if event["tool_name"] == "Bash":
        command_seconds = event["tool_input"].get("timeout", DEFAULT_COMMAND_SECONDS * 1000) / 1000
        if command_seconds > seconds_left:
            return (f"The time law: {int(seconds_left)} s are left and this command may run for {int(command_seconds)} s. "
                    "Set a shorter timeout if it fits, or stop and report.")
    return None


def check_tool(event, path):
    deadline = read_deadline(path)
    if deadline is None:
        deadline = time.time() + DEFAULT_MINUTES * 60
        write_deadline(path, deadline)
    reason = refusal(event, deadline - time.time())
    if reason:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PreToolUse", "permissionDecision": "deny", "permissionDecisionReason": reason}}))


event = json.load(sys.stdin)
session_deadline = deadline_path(event["session_id"])
if event["hook_event_name"] == "UserPromptSubmit":
    take_message(event.get("prompt", ""), session_deadline)
elif event["hook_event_name"] == "PreToolUse":
    check_tool(event, session_deadline)

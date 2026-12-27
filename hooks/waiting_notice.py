#!/usr/bin/env python3
"""Claude Code hook: a desktop notification when Claude waits for the user.

Stop: the turn ended; says so when the time law's deadline (fifteen_minutes.py) has passed. Notification: a question or a permission.
"""
import html
import json
import os
import re
import subprocess
import sys
import time


def time_is_up(session_id):
    folder = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or "/tmp", f"fifteen-minutes-{os.getuid()}")
    try:
        with open(os.path.join(folder, re.sub(r"[^A-Za-z0-9_-]", "_", session_id))) as file:
            return time.time() >= float(file.read())
    except (OSError, ValueError):
        return False


def notice(event):
    if event["hook_event_name"] == "Notification":
        return "Claude needs an answer", event.get("message") or "", "critical"
    first_line = (event.get("last_assistant_message") or "").strip().split("\n")[0]
    if time_is_up(event["session_id"]):
        return "Time is up: Claude has stopped", first_line, "critical"
    return "Claude is done and waiting", first_line, "normal"


event = json.load(sys.stdin)
title, text, urgency = notice(event)
project = os.path.basename(event.get("cwd") or "")
subprocess.run(["notify-send", "--app-name=Claude Code", f"--urgency={urgency}", "--",
                f"{title} ({project})", html.escape(text[:200], quote=False)], timeout=5, check=True)

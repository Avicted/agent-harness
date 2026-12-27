#!/usr/bin/env python3
"""Claude Code hook: tells the user when the context has grown so large that a handover and /clear pay off.

Stop: one line at 150k tokens and at every further 50k. Only the user sees it, so it neither costs tokens nor steers Claude.
"""
import json
import os
import re
import sys

FIRST_NUDGE = 150_000
STEP = 50_000
# Transcripts hold screenshots and can be huge; the last request is near the end.
TAIL_BYTES = 2_000_000


def context_size(transcript_path):
    """The tokens of the main conversation's last request, or None when the transcript does not tell."""
    try:
        with open(transcript_path, "rb") as file:
            file.seek(max(0, os.path.getsize(transcript_path) - TAIL_BYTES))
            lines = file.read().splitlines()
    except OSError:
        return None
    for line in reversed(lines):
        try:
            entry = json.loads(line)
            if entry["type"] != "assistant" or entry.get("isSidechain"):
                continue
            usage = entry["message"]["usage"]
            size = sum(usage.get(kind) or 0 for kind in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
        except (ValueError, KeyError, TypeError):
            continue
        if size:
            return size
    return None


def step_path(session_id):
    folder = os.path.join(os.environ.get("XDG_RUNTIME_DIR") or "/tmp", f"context-nudge-{os.getuid()}")
    os.makedirs(folder, mode=0o700, exist_ok=True)
    return os.path.join(folder, re.sub(r"[^A-Za-z0-9_-]", "_", session_id))


def read_step(path):
    try:
        with open(path) as file:
            return int(file.read())
    except (FileNotFoundError, ValueError):
        return 0


def write_step(path, step):
    with open(path, "w") as file:
        file.write(str(step))


event = json.load(sys.stdin)
size = context_size(event.get("transcript_path") or "")
if size is not None:
    path = step_path(event["session_id"])
    step = size // STEP if size >= FIRST_NUDGE else 0
    if step > read_step(path):
        print(json.dumps({"systemMessage": f"Context is {size // 1000}k. At a good stopping point: /handover, then /clear"}))
    write_step(path, step)

#!/usr/bin/env python3
"""Shows how Claude Code was used, from its local transcripts: context sizes, skills and refused tool calls. Prints totals only.

  usage.py <claude home> <days>
"""
import collections
import json
import pathlib
import re
import statistics
import sys
import time

LARGE_CONTEXT = 150_000
TYPED_COMMAND = re.compile(r"<command-name>/?([^<\s]+)")
REFUSALS = [
    ("time law", re.compile(r"The time law:")),
    ("co-author", re.compile(r"Never add Claude as a co-author")),
    ("removal safety check", re.compile(r"built-in Claude Code safety check")),
    ("auto mode", re.compile(r"denied by the Claude Code auto mode classifier")),
    ("deny rule", re.compile(r"Permission to use .* has been denied", re.DOTALL)),
    ("the user", re.compile(r"The user doesn't want to")),
]


class Usage:
    def __init__(self):
        self.seen = set()
        self.contexts = []
        self.largest_contexts = {}
        self.skills = collections.Counter()
        self.commands = collections.Counter()
        self.refusals = collections.Counter()
        self.compactions = 0

    def is_new(self, identity):
        """Resumed sessions repeat earlier entries, and one message can span several lines."""
        if identity in self.seen:
            return False
        self.seen.add(identity)
        return True

    def add_entry(self, entry, session):
        message = entry.get("message")
        if not isinstance(message, dict):
            return
        if entry.get("isCompactSummary") and self.is_new(entry.get("uuid")):
            self.compactions += 1
        content = message.get("content")
        blocks = [block for block in content if isinstance(block, dict)] if isinstance(content, list) else []
        if entry.get("type") == "assistant":
            self.add_request(message, session)
            self.add_skills(blocks)
        elif entry.get("type") == "user":
            self.add_refusals(blocks)
            self.add_commands(entry, content, blocks)

    def add_request(self, message, session):
        size = context_size(message.get("usage") or {})
        if size and self.is_new(message.get("id")):
            self.contexts.append(size)
            self.largest_contexts[session] = max(size, self.largest_contexts.get(session, 0))

    def add_skills(self, blocks):
        for block in blocks:
            if block.get("type") == "tool_use" and block.get("name") == "Skill" and self.is_new(block.get("id")):
                self.skills[(block.get("input") or {}).get("skill")] += 1

    def add_refusals(self, blocks):
        for block in blocks:
            if block.get("type") == "tool_result" and block.get("is_error") and self.is_new(block.get("tool_use_id")):
                reason = refusal_reason(json.dumps(block.get("content"), ensure_ascii=False))
                if reason:
                    self.refusals[reason] += 1

    def add_commands(self, entry, content, blocks):
        text = content if isinstance(content, str) else " ".join(block.get("text", "") for block in blocks)
        names = TYPED_COMMAND.findall(text)
        if names and self.is_new(entry.get("uuid")):
            self.commands.update(f"/{name}" for name in names)


def context_size(usage):
    return sum(usage.get(kind) or 0 for kind in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))


def refusal_reason(text):
    return next((reason for reason, pattern in REFUSALS if pattern.search(text[:600])), None)


def read_usage(claude_home, days):
    usage = Usage()
    oldest = time.time() - days * 86400
    for path in sorted(pathlib.Path(claude_home, "projects").rglob("*.jsonl")):
        if path.stat().st_mtime < oldest:
            continue
        with open(path, errors="replace") as lines:
            for line in lines:
                try:
                    entry = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(entry, dict):
                    usage.add_entry(entry, path)
    return usage


def print_counts(title, counts):
    print(f"\n{title}")
    for name, count in counts.most_common() or [("none", 0)]:
        print(f"  {count:6}  {name}")


def print_report(usage, days):
    if not usage.contexts:
        print(f"No requests in the last {days} days")
        return
    large = [size for size in usage.contexts if size > LARGE_CONTEXT]
    print(f"Last {days} days")
    print(f"  {len(usage.largest_contexts):6}  sessions, subagents counted apart")
    print(f"  {len(usage.contexts):6}  requests")
    print(f"  {len(large) / len(usage.contexts):6.0%}  of requests above {LARGE_CONTEXT // 1000}k tokens of context")
    print(f"  {sum(large) / sum(usage.contexts):6.0%}  of context tokens read by those requests")
    print(f"  {statistics.median(usage.largest_contexts.values()) / 1000:5.0f}k  median of the largest context in a session")
    print(f"  {usage.compactions:6}  compactions")
    print_counts("Skills used by Claude", usage.skills)
    print_counts("Commands typed", usage.commands)
    print_counts("Refused tool calls", usage.refusals)


if __name__ == "__main__":
    if len(sys.argv) != 3 or not sys.argv[2].isdigit():
        sys.exit("usage: usage.py <claude home> <days>")
    print_report(read_usage(sys.argv[1], int(sys.argv[2])), int(sys.argv[2]))

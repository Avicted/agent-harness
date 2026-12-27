import json
import os
import subprocess
import tempfile
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "scripts", "usage.py")


def request(identity, tokens, *blocks):
    usage = {"input_tokens": 0, "cache_read_input_tokens": tokens, "cache_creation_input_tokens": 0}
    return {"type": "assistant", "message": {"id": identity, "usage": usage, "content": list(blocks)}}


def refused(identity, text):
    block = {"type": "tool_result", "tool_use_id": identity, "is_error": True, "content": text}
    return {"type": "user", "message": {"content": [block]}}


SKILL = {"type": "tool_use", "id": "tool-1", "name": "Skill", "input": {"skill": "rgrv"}}
TYPED = {"type": "user", "uuid": "typed", "message": {"content": "<command-name>/clear</command-name> private words"}}
ENTRIES = [
    TYPED,
    request("small", 100_000, SKILL),
    request("large", 300_000),
    refused("tool-2", "Permission to use Bash with command git push has been denied."),
    refused("tool-3", "Exit code 1"),
]


class UsageReport(unittest.TestCase):
    def report(self, *sessions):
        with tempfile.TemporaryDirectory() as home:
            folder = os.path.join(home, "projects", "game")
            os.makedirs(folder)
            for number, lines in enumerate(sessions):
                with open(os.path.join(folder, f"{number}.jsonl"), "w") as file:
                    file.write("\n".join(lines))
            return subprocess.run([SCRIPT, home, "30"], capture_output=True, text=True, check=True).stdout

    def test_totals_count_repeated_entries_once_and_skip_broken_lines(self):
        lines = [json.dumps(entry) for entry in ENTRIES]
        report = self.report([*lines, '{"broken'], lines)
        for expected in ["1  sessions", "2  requests", "50%  of requests above 150k", "75%  of context tokens", "300k  median",
                         "1  rgrv", "1  /clear", "1  deny rule"]:
            with self.subTest(expected):
                self.assertRegex(report, rf"(?m)^ +{expected}")

    def test_no_words_of_the_user_are_printed(self):
        self.assertNotIn("private", self.report([json.dumps(TYPED), json.dumps(request("small", 1000))]))

    def test_no_transcripts(self):
        self.assertIn("No requests", self.report())


if __name__ == "__main__":
    unittest.main()

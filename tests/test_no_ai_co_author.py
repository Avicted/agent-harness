import json
import os
import subprocess
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "no_ai_co_author.py")

# In two parts, so that the installed hook does not refuse edits of this file.
TRAILER = "Co-Authored-By: " + "Claude Opus 5.6 <noreply@anthropic.com>"
HUMAN_TRAILER = "Co-Authored-By: Ada Lovelace <ada@example.com>"


class NoAiCoAuthor(unittest.TestCase):
    def refused(self, tool, **tool_input):
        event = {"hook_event_name": "PreToolUse", "tool_name": tool, "tool_input": tool_input}
        result = subprocess.run([HOOK], input=json.dumps(event), capture_output=True, text=True, check=True)
        if not result.stdout:
            return False
        return json.loads(result.stdout)["hookSpecificOutput"]["permissionDecision"] == "deny"

    def test_a_commit_command_with_the_trailer_is_refused(self):
        for command in [
            f"git commit -m 'fix: a bug' -m '{TRAILER}'",
            f"git commit -F - <<'E'\nfix: a bug\n\n{TRAILER}\nE",
            f"T='{TRAILER}'\ngit commit -m 'fix: a bug' -m \"$T\"",
            f"git commit -m 'fix: a bug' -m '{TRAILER.lower()}'",
        ]:
            with self.subTest(command):
                self.assertTrue(self.refused("Bash", command=command))

    def test_a_message_file_with_the_trailer_is_refused(self):
        self.assertTrue(self.refused("Write", file_path="/tmp/message", content=f"fix: a bug\n\n{TRAILER}\n"))
        self.assertTrue(self.refused("Edit", file_path="/tmp/message", old_string="a", new_string=TRAILER))

    def test_the_trailer_can_be_edited_away(self):
        self.assertFalse(self.refused("Edit", file_path="/tmp/message", old_string=TRAILER, new_string=""))

    def test_other_commands_pass(self):
        for command in ["git commit -m 'fix: a bug'", f"git commit -m 'fix: a bug' -m '{HUMAN_TRAILER}'", "git log --all"]:
            with self.subTest(command):
                self.assertFalse(self.refused("Bash", command=command))


if __name__ == "__main__":
    unittest.main()

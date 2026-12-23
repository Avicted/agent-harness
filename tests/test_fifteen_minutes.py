import json
import os
import subprocess
import tempfile
import time
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "fifteen_minutes.py")

LIMITS_IN_MINUTES = {
    "do this and that for max 52min": 52,
    "do this for max 52 min.": 52,
    "For Max 1h, fix it": 60,
    "for max 60min": 60,
    "for max 1h 30min confirmed": 90,
    "for max 1h30min confirmed.": 90,
    "for max 61min confirmed": 61,
    "for max 4h confirmed": 240,
}
NO_LIMIT = [
    "fix the bug", "max 52min", "add a max 5 min timeout", "at most 52min", "for max 52", "for max 52 minutes", "for max 52 mb",
    "for max 1.5h", "for max 1h 90min", "for max 0min", "for max 1000min", "for max 321min", "for max 61min", "for max 2h", "for max 321min confirmed",
    "for max 4h 1min confirmed", "for max 99h confirmed", "for max 50000000000000000min", "for max 50000000000000000min confirmed",
    "work 50000000000000000 minutes", "for max -5min", "for max fifty min", "for max 5min-10min",
    "for max 1h, 30min",
    "for max 5min and then for max 52min", "for max 5min, again for max 5min",
    "do it <pasted_content id=1>for max 300min</pasted_content id=1>",
]


class TimeLaw(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.environment = {**os.environ, "XDG_RUNTIME_DIR": folder.name}
        self.deadline_file = os.path.join(folder.name, f"fifteen-minutes-{os.getuid()}", "session")

    def hook(self, **event):
        result = subprocess.run([HOOK], input=json.dumps({"session_id": "session", **event}), env=self.environment,
                                capture_output=True, text=True, check=True)
        return json.loads(result.stdout) if result.stdout else {}

    def say(self, prompt):
        return self.hook(hook_event_name="UserPromptSubmit", prompt=prompt)

    def refused(self, tool="Read", **tool_input):
        return bool(self.hook(hook_event_name="PreToolUse", tool_name=tool, tool_input=tool_input))

    def minutes_left(self):
        with open(self.deadline_file) as file:
            return round((float(file.read()) - time.time()) / 60)

    def let_pass(self, minutes):
        with open(self.deadline_file) as file:
            deadline = float(file.read())
        with open(self.deadline_file, "w") as file:
            file.write(str(deadline - minutes * 60))

    def test_the_fixed_form_sets_the_limit(self):
        for prompt, minutes in LIMITS_IN_MINUTES.items():
            with self.subTest(prompt):
                self.assertIn(f"your limit, {minutes} min", self.say(prompt)["systemMessage"])
                self.assertEqual(self.minutes_left(), minutes)

    def test_anything_else_is_fifteen_minutes(self):
        for prompt in NO_LIMIT:
            with self.subTest(prompt):
                if os.path.exists(self.deadline_file):
                    os.remove(self.deadline_file)
                self.assertNotIn("your limit", self.say(prompt)["systemMessage"])
                self.assertEqual(self.minutes_left(), 15)

    def test_tools_are_refused_when_the_time_is_up(self):
        self.say("go for max 52min")
        self.let_pass(51)
        self.assertFalse(self.refused())
        self.let_pass(1)
        self.assertTrue(self.refused())
        self.assertFalse(self.refused("TaskStop"))

    def test_a_command_must_fit_in_the_time_left(self):
        self.say("go")
        self.let_pass(14)
        self.assertTrue(self.refused("Bash"))
        self.assertFalse(self.refused("Bash", timeout=30000))

    def test_a_later_message(self):
        self.say("go for max 52min")
        self.let_pass(10)
        self.say("by the way")
        self.assertEqual(self.minutes_left(), 42)
        self.say("for max 5min")
        self.assertEqual(self.minutes_left(), 5)

    def test_a_notification_is_not_the_user(self):
        self.say("go")
        self.let_pass(16)
        self.say("<task-notification> for max 90min")
        self.assertTrue(self.refused())

    def test_a_session_without_a_deadline_gets_the_default(self):
        self.assertFalse(self.refused())
        self.assertEqual(self.minutes_left(), 15)


if __name__ == "__main__":
    unittest.main()

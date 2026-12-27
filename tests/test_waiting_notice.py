import json
import os
import subprocess
import tempfile
import time
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "waiting_notice.py")
FAKE_NOTIFY_SEND = '#!/bin/sh\nprintf "%s\\n" "$@" > "$NOTICE"\n'


class WaitingNotice(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.notice_file = os.path.join(self.folder, "notice")
        fake = os.path.join(self.folder, "notify-send")
        with open(fake, "w") as file:
            file.write(FAKE_NOTIFY_SEND)
        os.chmod(fake, 0o755)

    def notice(self, **event):
        environment = {**os.environ, "PATH": f"{self.folder}:{os.environ['PATH']}", "NOTICE": self.notice_file,
                       "XDG_RUNTIME_DIR": self.folder}
        event = {"session_id": "session", "cwd": "/work/game", **event}
        subprocess.run([HOOK], input=json.dumps(event), env=environment, text=True, check=True)
        with open(self.notice_file) as file:
            return file.read()

    def test_the_end_of_a_turn_shows_the_project_and_the_first_line(self):
        notice = self.notice(hook_event_name="Stop", last_assistant_message="All <b>done</b>\nDetails")
        self.assertIn("Claude is done and waiting (game)", notice)
        self.assertIn("All &lt;b&gt;done&lt;/b&gt;", notice)
        self.assertNotIn("Details", notice)

    def test_it_says_when_the_time_was_up(self):
        deadlines = os.path.join(self.folder, f"fifteen-minutes-{os.getuid()}")
        os.mkdir(deadlines)
        with open(os.path.join(deadlines, "session"), "w") as file:
            file.write(str(time.time() - 1))
        self.assertIn("Time is up", self.notice(hook_event_name="Stop", last_assistant_message="Report"))

    def test_a_question_is_critical(self):
        notice = self.notice(hook_event_name="Notification", message="May I?")
        self.assertIn("--urgency=critical", notice)
        self.assertIn("May I?", notice)


if __name__ == "__main__":
    unittest.main()

import json
import os
import subprocess
import tempfile
import unittest

HOOK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "hooks", "context_nudge.py")


def request(tokens, **entry):
    usage = {"input_tokens": 3, "cache_read_input_tokens": tokens, "cache_creation_input_tokens": 0}
    return json.dumps({"type": "assistant", "message": {"usage": usage}, **entry})


class ContextNudge(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.transcript = os.path.join(self.folder, "transcript.jsonl")

    def nudge(self, *lines):
        with open(self.transcript, "w") as file:
            file.write("\n".join(lines))
        return self.stop()

    def stop(self):
        event = {"hook_event_name": "Stop", "session_id": "session", "transcript_path": self.transcript}
        result = subprocess.run([HOOK], input=json.dumps(event), env={**os.environ, "XDG_RUNTIME_DIR": self.folder},
                                capture_output=True, text=True, check=True)
        return json.loads(result.stdout)["systemMessage"] if result.stdout else None

    def test_a_small_context_is_left_alone(self):
        self.assertIsNone(self.nudge(request(149_000)))

    def test_once_at_the_first_limit_and_once_at_the_next_step(self):
        self.assertIn("163k", self.nudge(request(163_000)))
        self.assertIsNone(self.nudge(request(199_000)))
        self.assertIn("201k", self.nudge(request(201_000)))

    def test_again_after_the_context_was_compacted(self):
        self.nudge(request(163_000))
        self.nudge(request(40_000))
        self.assertIsNotNone(self.nudge(request(163_000)))

    def test_only_the_last_request_of_the_main_conversation_counts(self):
        self.assertIsNone(self.nudge(request(300_000), request(40_000), request(300_000, isSidechain=True)))

    def test_broken_lines_are_skipped(self):
        self.assertIn("163k", self.nudge(request(163_000), '{"type": "user"}', "[]", '{"broken'))

    def test_a_missing_transcript_is_silent(self):
        self.assertIsNone(self.stop())


if __name__ == "__main__":
    unittest.main()

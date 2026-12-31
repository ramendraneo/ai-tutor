import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tutor import conversation_coach


class ConversationCoachTests(unittest.TestCase):
    def test_modes_and_topics_are_available(self):
        self.assertIn("Socratic teacher", conversation_coach.MODES)
        self.assertIn("Mock interviewer", conversation_coach.MODES)
        self.assertIn("PySpark and Spark internals", conversation_coach.TOPICS)

    def test_session_journal_persists(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "coach.json"
            with patch.object(conversation_coach, "DATA_FILE", path):
                data = conversation_coach._load()
                data["sessions"].append({"topic": "Prompt engineering", "confidence": 3})
                conversation_coach._save(data)
                loaded = conversation_coach._load()
                self.assertEqual(len(loaded["sessions"]), 1)
                self.assertEqual(loaded["sessions"][0]["confidence"], 3)

    def test_lesson_prompt_is_beginner_first_and_lesson_specific(self):
        prompt = conversation_coach.build_lesson_prompt(
            "System design",
            "Read an architecture",
            "A service has a client, load balancer, API and database.",
            "Client -> Load Balancer -> API -> Database",
        )
        self.assertIn("complete beginner", prompt)
        self.assertIn("ONE diagnostic", prompt)
        self.assertIn("Read an architecture", prompt)
        self.assertIn("Client -> Load Balancer -> API -> Database", prompt)

    def test_lesson_conversation_persists_locally(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "coach.json"
            with patch.object(conversation_coach, "DATA_FILE", path):
                conversation_coach.save_lesson_conversation(
                    topic="System design",
                    lesson_id="sys_beginner_requirements",
                    lesson_title="Test requirements",
                    insight="I can distinguish scope and scale.",
                    gap="Need to revise P99.",
                    confidence=3,
                )
                loaded = conversation_coach._load()
                self.assertEqual(loaded["sessions"][0]["lesson_id"], "sys_beginner_requirements")
                self.assertEqual(loaded["sessions"][0]["confidence"], 3)


if __name__ == "__main__":
    unittest.main()

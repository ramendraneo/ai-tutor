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


if __name__ == "__main__":
    unittest.main()

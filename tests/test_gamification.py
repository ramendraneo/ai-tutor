import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from tutor.components import gamification


class GamificationTests(unittest.TestCase):
    def test_correct_expert_quiz_keeps_reward_and_badge_behavior(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            data = gamification._default_data()
            session_state = SimpleNamespace(gdata=data)
            with (
                patch.object(gamification, "SAVE_FILE", str(path)),
                patch.object(gamification.st, "session_state", session_state),
                patch.object(gamification.st, "toast"),
                patch.object(gamification.st, "balloons"),
            ):
                gamification.record_quiz(True, elapsed_secs=15, difficulty="Expert")
                saved = gamification._load()

            self.assertEqual(saved["xp"], 60)
            self.assertEqual(saved["carrom_queen"], 1)
            self.assertEqual(saved["kudos_count"], 3)
            self.assertEqual(saved["correct_quizzes"], 1)
            self.assertIn("queen_cover", saved["badges"])

    def test_incorrect_quiz_resets_streak_without_awarding_a_coin(self):
        data = gamification._default_data()
        data["quiz_streak"] = 2
        session_state = SimpleNamespace(gdata=data)
        with (
            patch.object(gamification.st, "session_state", session_state),
            patch.object(gamification.st, "toast"),
            patch.object(gamification, "_save"),
        ):
            gamification.record_quiz(False, elapsed_secs=15, difficulty="Medium")

        self.assertEqual(data["quiz_streak"], 0)
        self.assertEqual(data["xp"], 0)
        self.assertEqual(data["carrom_white"], 0)
        self.assertEqual(data["total_quizzes"], 1)

    def test_lesson_completion_persists_and_cannot_award_twice(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            with patch.object(gamification, "SAVE_FILE", str(path)):
                data = gamification._default_data()
                self.assertTrue(
                    gamification.record_lesson_read(data, "python_core", "closures")
                )
                gamification._save(data)

                restarted_data = gamification._load()
                self.assertIn(
                    "python_core:closures",
                    restarted_data["completed_lessons"],
                )
                self.assertFalse(
                    gamification.record_lesson_read(
                        restarted_data,
                        "python_core",
                        "closures",
                    )
                )
                self.assertFalse(Path(f"{path}.tmp").exists())

    def test_corrupt_progress_is_reported_instead_of_reset(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            path.write_text("{", encoding="utf-8")
            with patch.object(gamification, "SAVE_FILE", str(path)):
                with self.assertRaisesRegex(ValueError, "Unable to read Carrom progress"):
                    gamification._load()

    def test_non_object_progress_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            path.write_text("[]", encoding="utf-8")
            with patch.object(gamification, "SAVE_FILE", str(path)):
                with self.assertRaisesRegex(ValueError, "must be a JSON object"):
                    gamification._load()


if __name__ == "__main__":
    unittest.main()

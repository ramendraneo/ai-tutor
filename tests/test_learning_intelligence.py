import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from tutor.learning_intelligence import (
    AREAS,
    MASTERY_LEVELS,
    complete_review,
    default_data,
    due_reviews,
    load_data,
    record_evidence,
    save_data,
    scorecard_average,
)


class LearningIntelligenceTests(unittest.TestCase):
    def test_evidence_creates_three_spaced_reviews(self):
        data = default_data()
        today = date(2026, 12, 18)
        record_evidence(data, "SQL & analytics", 3, "Solved and tested 4 unseen window queries", today)
        self.assertEqual([review["due"] for review in data["reviews"]], [
            (today + timedelta(days=1)).isoformat(),
            (today + timedelta(days=7)).isoformat(),
            (today + timedelta(days=30)).isoformat(),
        ])

    def test_mastery_levels_match_curriculum_rubric(self):
        self.assertEqual(MASTERY_LEVELS[0], "Awareness")
        self.assertEqual(MASTERY_LEVELS[1], "Beginner")
        self.assertEqual(MASTERY_LEVELS[5], "Architecture & leadership")

    def test_evidence_validation(self):
        data = default_data()
        for topic, level, evidence in [
            ("not an area", 2, "proof"),
            (AREAS[0], 0, "proof"),
            (AREAS[0], 6, "proof"),
            (AREAS[0], 2, " "),
            (AREAS[0], 2, None),
        ]:
            with self.subTest(topic=topic, level=level, evidence=evidence):
                with self.assertRaises(ValueError):
                    record_evidence(data, topic, level, evidence)

    def test_due_and_complete_review(self):
        data = default_data()
        today = date(2026, 12, 18)
        record_evidence(data, AREAS[0], 2, "SQL artifact", today)
        self.assertEqual(due_reviews(data, today), [])
        self.assertEqual(len(due_reviews(data, today + timedelta(days=1))), 1)
        complete_review(data, AREAS[0], 1, today + timedelta(days=1))
        self.assertEqual(due_reviews(data, today + timedelta(days=1)), [])

    def test_future_review_cannot_be_completed_early(self):
        data = default_data()
        today = date(2026, 12, 18)
        record_evidence(data, AREAS[0], 2, "SQL artifact", today)

        with self.assertRaisesRegex(ValueError, "not due until"):
            complete_review(data, AREAS[0], 7, today + timedelta(days=1))
        self.assertEqual(data["reviews"][1]["status"], "scheduled")

    def test_atomic_persistence_round_trip(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "learning.json"
            data = default_data()
            data["scorecard"] = {"SQL": 4, "Design": 2}
            save_data(data, path)
            self.assertEqual(load_data(path)["scorecard"], data["scorecard"])
            self.assertFalse(path.with_suffix(".json.tmp").exists())

    def test_corrupt_persistence_is_reported_instead_of_silently_reset(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "learning.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unable to read learning data"):
                load_data(path)

    def test_non_object_and_unsupported_schema_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "learning.json"
            path.write_text(json.dumps([]), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "must be a JSON object"):
                load_data(path)
            path.write_text(json.dumps({"schema_version": 2}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unsupported learning data schema"):
                load_data(path)

    def test_scorecard_average_ignores_invalid_values(self):
        data = default_data()
        data["scorecard"] = {"SQL": 4, "Design": 2, "bad": 9, "missing": "3", "bool": True}
        self.assertEqual(scorecard_average(data), 3.0)
        self.assertIsNone(scorecard_average(default_data()))


if __name__ == "__main__":
    unittest.main()

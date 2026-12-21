import json
import tempfile
import unittest
from pathlib import Path

from tutor.cme295_pathway import (
    UNITS,
    default_progress,
    load_progress,
    save_progress,
)


class CME295PathwayTests(unittest.TestCase):
    def test_pathway_covers_prerequisites_lecture_sequence_and_cs336(self):
        stages = {unit["stage"] for unit in UNITS}
        self.assertIn("Prerequisite bridge", stages)
        self.assertEqual(
            sum(unit["stage"].startswith("CME295 · Lecture") for unit in UNITS),
            9,
        )
        self.assertIn("CME295 · Lecture 1", stages)
        self.assertIn("CME295 · Lecture 9", stages)
        self.assertIn("CS336 bridge", stages)

    def test_corrected_lecture_video_mapping_matches_audit(self):
        videos = {unit["id"]: unit.get("video") for unit in UNITS}
        self.assertEqual(videos["cme_l4"], "https://www.youtube.com/watch?v=3Vaj0Oka_t4")
        self.assertEqual(videos["cme_l6"], "https://www.youtube.com/watch?v=nU2a2lm6vDE")
        self.assertEqual(videos["cme_l7"], "https://www.youtube.com/watch?v=uoSynlTDyMs")
        self.assertEqual(videos["cme_l8"], "https://www.youtube.com/watch?v=rkByitBwAQo")

    def test_every_unit_has_explanations_practice_and_syntactically_valid_code(self):
        required_fields = {
            "intuition",
            "foundations",
            "worked",
            "code",
            "pitfalls",
            "interview",
            "practice",
            "mastery",
        }
        for unit in UNITS:
            with self.subTest(unit=unit["id"]):
                self.assertTrue(required_fields.issubset(unit))
                self.assertTrue(all(str(unit[field]).strip() for field in required_fields))
                compile(unit["code"], unit["id"], "exec")

    def test_progress_persists_and_rejects_malformed_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            progress = default_progress()
            progress["completed"] = [UNITS[0]["id"]]
            progress["notes"][UNITS[0]["id"]] = "Explained dimensions and solved a new shape exercise."
            progress["confidence"][UNITS[0]["id"]] = 4
            save_progress(progress, path)
            self.assertEqual(load_progress(path), progress)
            self.assertFalse(path.with_suffix(".json.tmp").exists())

            invalid = default_progress()
            invalid["confidence"][UNITS[0]["id"]] = True
            with self.assertRaisesRegex(ValueError, "invalid unit references or values"):
                save_progress(invalid, path)

            invalid = default_progress()
            invalid["notes"]["unknown-unit"] = "Some note"
            path.write_text(json.dumps(invalid), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid unit references or values"):
                load_progress(path)

    def test_duplicate_completion_entries_are_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "progress.json"
            path.write_text(
                json.dumps(
                    {
                        "completed": [UNITS[0]["id"], UNITS[0]["id"]],
                        "confidence": {},
                        "notes": {},
                        "last_unit": UNITS[0]["id"],
                    }
                ),
                encoding="utf-8",
            )
            with self.assertRaisesRegex(ValueError, "invalid unit references or values"):
                load_progress(path)


if __name__ == "__main__":
    unittest.main()

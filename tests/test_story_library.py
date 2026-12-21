import json
import tempfile
import unittest
from pathlib import Path

from tutor.story_library import (
    TRACKS,
    all_chapters,
    default_progress,
    load_progress,
    save_progress,
)


class StoryLibraryTests(unittest.TestCase):
    def test_curriculum_has_complete_chapter_material_and_unique_ids(self):
        chapters = all_chapters()
        self.assertGreaterEqual(len(TRACKS), 17)
        self.assertGreaterEqual(len(chapters), 95)
        ids = {chapter["id"] for chapter in chapters}
        for deep_id in (
            "sql-lag",
            "sql-lead",
            "sql-row-number",
            "sql-rank",
            "sql-dense-rank",
            "sql-frames",
            "pch-deep-contracts",
            "pch-deep-context",
            "pch-deep-harness",
            "sys-deep-gateway",
            "sys-deep-cdc-rag",
        ):
            self.assertIn(deep_id, ids)
        self.assertEqual(len({chapter["id"] for chapter in chapters}), len(chapters))
        for chapter in chapters:
            with self.subTest(chapter=chapter["id"]):
                self.assertTrue(chapter.get("story") or chapter.get("scene"))
                self.assertTrue(chapter.get("lesson") or chapter.get("idea"))
                self.assertTrue(chapter.get("worked") or chapter.get("walk"))
                self.assertTrue(chapter.get("code") or chapter.get("sql"))
                self.assertTrue(chapter.get("lab") or chapter.get("challenge"))
                self.assertTrue(chapter.get("quiz") or chapter.get("opts"))
                self.assertTrue(chapter.get("interview"))

    def test_progress_round_trip_and_rejects_unknown_chapters(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "story.json"
            chapter_id = all_chapters()[0]["id"]
            progress = default_progress()
            progress["completed"] = [chapter_id]
            progress["notes"][chapter_id] = "Built a query, checked its grain, and tested a NULL case."
            progress["quiz_results"][chapter_id] = True
            progress["last_chapter"] = chapter_id

            save_progress(progress, path)

            self.assertEqual(load_progress(path), progress)
            self.assertFalse(path.with_suffix(".json.tmp").exists())

            invalid = default_progress()
            invalid["notes"]["unknown-chapter"] = "Some evidence"
            with self.assertRaisesRegex(ValueError, "invalid values or chapter references"):
                save_progress(invalid, path)

    def test_corrupt_progress_is_reported_instead_of_reset(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "story.json"
            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unreadable"):
                load_progress(path)

            path.write_text(json.dumps({"completed": ["missing"]}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid values or chapter references"):
                load_progress(path)


if __name__ == "__main__":
    unittest.main()

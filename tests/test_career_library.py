import json
import tempfile
import unittest
from pathlib import Path

from tutor.career_library import (
    BOOKS,
    TOOL_CATEGORIES,
    default_progress,
    load_progress,
    save_progress,
)


class CareerLibraryTests(unittest.TestCase):
    def test_catalogue_items_include_applied_and_interview_work(self):
        for book in BOOKS:
            with self.subTest(book=book["id"]):
                self.assertTrue(book["topics"])
                self.assertTrue(book["apply"].strip())
                self.assertTrue(book["interview"].strip())
                self.assertTrue(book["reading"].strip())
        for category in TOOL_CATEGORIES:
            with self.subTest(category=category["id"]):
                self.assertTrue(category["tools"])
                self.assertTrue(category["skills"])
                self.assertTrue(category["lab"].strip())

    def test_progress_round_trip_and_atomic_save(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "career.json"
            progress = default_progress()
            book_id = BOOKS[0]["id"]
            tool_id = TOOL_CATEGORIES[0]["id"]
            progress["books_done"] = [book_id]
            progress["tools_done"] = [tool_id]
            progress["notes"] = {
                book_id: "Built an artifact and tested edge cases.",
                f"tool_{tool_id}": "Ran a lab and recorded what I verified.",
            }
            progress["last_updated"] = "2026-12-21T12:30:00"

            save_progress(progress, path)

            self.assertEqual(load_progress(path), progress)
            self.assertFalse(path.with_suffix(".json.tmp").exists())

    def test_invalid_progress_is_rejected_on_load_and_save(self):
        book_id = BOOKS[0]["id"]
        invalid_values = [
            {"books_done": [book_id, book_id]},
            {"books_done": [{}]},
            {"tools_done": ["unknown-tool-domain"]},
            {"notes": {"unknown-book": "note"}},
            {"notes": {book_id: 1}},
            {"last_updated": "not-a-timestamp"},
            {"unexpected": True},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "career.json"
            for changes in invalid_values:
                invalid = default_progress()
                invalid.update(changes)
                with self.subTest(changes=changes):
                    with self.assertRaises(ValueError):
                        save_progress(invalid, path)
                    path.write_text(json.dumps(invalid), encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_progress(path)


if __name__ == "__main__":
    unittest.main()

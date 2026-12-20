import json
import tempfile
import unittest
from pathlib import Path

from tutor.ai_tools_academy import (
    COURSIV_GUIDES,
    DAILY_PLAN,
    TOOLS,
    default_progress,
    load_progress,
    save_progress,
)


class AIToolsAcademyTests(unittest.TestCase):
    def test_curriculum_entries_and_daily_sequence_reference_valid_tools(self):
        required_fields = {
            "id",
            "name",
            "track",
            "level",
            "purpose",
            "official",
            "learn",
            "tasks",
            "workflow",
            "prompt",
            "pitfalls",
            "proof",
        }
        tool_ids = {tool["id"] for tool in TOOLS}
        self.assertEqual(len(TOOLS), 19)
        self.assertEqual(len(DAILY_PLAN), 28)
        self.assertTrue(COURSIV_GUIDES)
        for tool in TOOLS:
            with self.subTest(tool=tool["id"]):
                self.assertTrue(required_fields.issubset(tool))
                self.assertGreaterEqual(len(tool["tasks"]), 2)
                self.assertTrue(tool["official"].startswith("https://"))
                self.assertTrue(tool["learn"].startswith("https://"))
        self.assertTrue(all(tool_id in tool_ids for _, tool_id in DAILY_PLAN))

    def test_progress_round_trip_and_atomic_save(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "academy.json"
            progress = default_progress()
            tool_id = TOOLS[0]["id"]
            progress["completed_lessons"] = [tool_id]
            progress["daily_done"] = {"2026-12-21": True}
            progress["notes"] = {tool_id: "Practised a workflow and verified its output."}
            progress["quiz_scores"] = {tool_id: True}
            progress["last_updated"] = "2026-12-21T12:30:00"

            save_progress(progress, path)

            self.assertEqual(load_progress(path), progress)
            self.assertFalse(path.with_suffix(".json.tmp").exists())

    def test_invalid_progress_is_rejected_on_load_and_save(self):
        tool_id = TOOLS[0]["id"]
        invalid_values = [
            {"completed_lessons": [tool_id, tool_id]},
            {"completed_lessons": [{}]},
            {"daily_done": {"not-a-date": True}},
            {"daily_done": {"2026-12-21": 1}},
            {"notes": {"unknown-tool": "note"}},
            {"quiz_scores": {tool_id: 1}},
            {"last_updated": "not-a-timestamp"},
            {"unexpected": True},
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "academy.json"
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

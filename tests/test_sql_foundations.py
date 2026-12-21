import json
import tempfile
import unittest
from pathlib import Path

from tutor.sql_foundations import (
    CHAPTERS,
    DIAGNOSTIC,
    default_progress,
    load_progress,
    run_query,
    save_progress,
)


class SQLFoundationsTests(unittest.TestCase):
    def test_diagnostic_and_missions_are_structured(self):
        self.assertEqual(len(DIAGNOSTIC), 12)
        self.assertEqual(len(CHAPTERS), 8)
        self.assertEqual(len({chapter["id"] for chapter in CHAPTERS}), len(CHAPTERS))
        for chapter in CHAPTERS:
            with self.subTest(chapter=chapter["id"]):
                self.assertTrue(chapter["sql"].strip())
                self.assertTrue(chapter["challenge"].strip())
                self.assertGreaterEqual(len(chapter["opts"]), 2)
                self.assertIn(chapter["answer"], range(len(chapter["opts"])))

    def test_read_only_sandbox_returns_seeded_data_and_caps_rows(self):
        columns, rows = run_query(
            "SELECT customer_id, SUM(amount) AS total FROM transactions "
            "GROUP BY customer_id ORDER BY customer_id"
        )
        self.assertEqual(columns, ["customer_id", "total"])
        self.assertEqual(len(rows), 4)

        columns, rows = run_query(
            "WITH RECURSIVE n(x) AS (VALUES(1) UNION ALL "
            "SELECT x + 1 FROM n WHERE x < 205) SELECT x FROM n"
        )
        self.assertEqual(columns, ["x"])
        self.assertEqual(len(rows), 200)

    def test_read_only_sandbox_rejects_writes_and_multiple_statements(self):
        unsafe_queries = (
            "DELETE FROM customers",
            "UPDATE customers SET segment = 'x'",
            "WITH x AS (SELECT 1) DELETE FROM customers",
            "SELECT 1; SELECT 2",
        )
        for query in unsafe_queries:
            with self.subTest(query=query):
                with self.assertRaises(ValueError):
                    run_query(query)

    def test_progress_round_trip_and_invalid_values(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sql.json"
            progress = default_progress()
            progress["diagnostic_answers"] = {
                str(index): question["a"]
                for index, question in enumerate(DIAGNOSTIC)
            }
            progress["diagnostic_score"] = len(DIAGNOSTIC)
            progress["completed"] = [CHAPTERS[0]["id"]]
            progress["quiz_answers"][CHAPTERS[0]["id"]] = True
            progress["notes"][CHAPTERS[0]["id"]] = "Checked the result against the expected grain."

            save_progress(progress, path)

            self.assertEqual(load_progress(path), progress)
            self.assertFalse(path.with_suffix(".json.tmp").exists())

            invalid = default_progress()
            invalid["completed"] = ["unknown-mission"]
            with self.assertRaisesRegex(ValueError, "invalid values or references"):
                save_progress(invalid, path)

    def test_corrupt_progress_is_reported_instead_of_reset(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "sql.json"
            path.write_text(json.dumps({"completed": ["unknown"]}), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "invalid values or references"):
                load_progress(path)

            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "unreadable"):
                load_progress(path)


if __name__ == "__main__":
    unittest.main()

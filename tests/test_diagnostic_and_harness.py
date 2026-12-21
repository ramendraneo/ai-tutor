import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tutor"))

from content import prompt_context_harness
from daily_learning import FOCUS_SEQUENCE
from sql_refresher_page import REFRESHER_DRILLS, SQL_REFRESHER_SECTIONS
from diagnostic_quiz import (
    DIAGNOSTIC_BANK,
    LEVEL_BEGINNER,
    LEVEL_INTERMEDIATE,
    LEVEL_STRONG,
    REFRESHER_COURSES,
    evaluate_diagnostic,
    load_results,
    save_results,
)


class DiagnosticAndHarnessTests(unittest.TestCase):
    def test_every_focus_has_diagnostic_and_refresher(self):
        for item in FOCUS_SEQUENCE:
            fid = item["id"]
            self.assertIn(fid, DIAGNOSTIC_BANK, f"Missing diagnostic questions for {fid}")
            self.assertGreaterEqual(len(DIAGNOSTIC_BANK[fid]), 3)
            self.assertIn(fid, REFRESHER_COURSES, f"Missing refresher course for {fid}")
            ref = REFRESHER_COURSES[fid]
            self.assertTrue(ref["title"] and ref["mental_model"] and ref["modules"])

    def test_evaluate_diagnostic_levels_and_refresher_trigger(self):
        qs = DIAGNOSTIC_BANK["sql_analytics"]
        all_wrong = {q["id"]: (q["answer"] + 1) % len(q["options"]) for q in qs}
        res_beg = evaluate_diagnostic("sql_analytics", all_wrong)
        self.assertEqual(res_beg["level"], LEVEL_BEGINNER)
        self.assertTrue(res_beg["needs_refresher"])
        self.assertEqual(len(res_beg["missed"]), len(qs))

        half_right = {
            q["id"]: (q["answer"] if i < 2 else (q["answer"] + 1) % len(q["options"]))
            for i, q in enumerate(qs)
        }
        res_int = evaluate_diagnostic("sql_analytics", half_right)
        self.assertEqual(res_int["level"], LEVEL_INTERMEDIATE)
        self.assertFalse(res_int["needs_refresher"])

        all_right = {q["id"]: q["answer"] for q in qs}
        res_str = evaluate_diagnostic("sql_analytics", all_right)
        self.assertEqual(res_str["level"], LEVEL_STRONG)
        self.assertFalse(res_str["needs_refresher"])
        self.assertEqual(res_str["missed"], [])

    def test_diagnostic_results_round_trip(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "diag.json"
            payload = {"schema_version": 1, "results": {"sql_analytics": {"level": LEVEL_BEGINNER}}}
            save_results(payload, path)
            self.assertEqual(load_results(path), payload)

    def test_prompt_context_harness_module_complete(self):
        self.assertEqual(prompt_context_harness.TOPIC_KEY, "prompt_context_harness")
        self.assertGreaterEqual(len(prompt_context_harness.LESSONS), 4)
        tiers = {q["difficulty"] for q in prompt_context_harness.QUIZZES}
        self.assertTrue({"Medium", "Hard", "Expert"}.issubset(tiers))
        for q in prompt_context_harness.QUIZZES:
            self.assertIn("question", q)
            self.assertIn("correct", q)
            self.assertIn("options", q)
            self.assertIn("explanation", q)
        self.assertTrue(prompt_context_harness.YOUTUBE_RESOURCES)
        self.assertTrue(prompt_context_harness.EBOOK_RESOURCES)
        self.assertIn("harness", prompt_context_harness.ARCHITECT_EXTRACT.lower())

    def test_sql_refresher_page_content(self):
        self.assertGreaterEqual(len(SQL_REFRESHER_SECTIONS), 4)
        for sec in SQL_REFRESHER_SECTIONS:
            self.assertTrue(sec["title"] and sec["table"] and sec["code"])
        self.assertGreaterEqual(len(REFRESHER_DRILLS), 3)


if __name__ == "__main__":
    unittest.main()

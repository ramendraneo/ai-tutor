from __future__ import annotations

import sys
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tutor"))

from deep_learning import (
    DEEP_STUDY_STEPS,
    build_deep_lesson,
    build_handwritten_notes,
    build_step_quizzes,
    count_deep_words,
)
from story_library import TRACKS
from content.topics import ALL_TOPICS


def test_every_story_chapter_has_textbook_depth():
    assert len(TRACKS) >= 15
    for track in TRACKS:
        for chapter in track["chapters"]:
            deep = build_deep_lesson(
                track["id"], chapter["title"], chapter.get("lesson", ""),
                chapter.get("code", ""), chapter.get("worked", ""),
                chapter.get("lab", ""), chapter.get("interview", ""),
                chapter.get("quiz", {}),
            )
            assert len(deep) == 9
            assert count_deep_words(deep) >= 500, (track["id"], chapter["id"])


def test_every_topic_module_lesson_has_textbook_depth():
    count = 0
    for topic in ALL_TOPICS.values():
        for lesson in topic.get("LESSONS", []):
            deep = build_deep_lesson(
                topic.get("TOPIC_KEY", ""), lesson["title"],
                lesson.get("content", ""), lesson.get("code", ""),
                lesson.get("worked", ""), lesson.get("lab", ""),
                lesson.get("interview", ""), {},
            )
            assert count_deep_words(deep) >= 500, lesson["id"]
            count += 1
    assert count >= 25


def test_deep_engine_has_all_required_learning_layers():
    deep = build_deep_lesson(
        "sql", "LAG and LEAD window functions",
        "Access a previous or next row without collapsing the result set.",
        "SELECT LAG(amount) OVER (PARTITION BY account_id ORDER BY txn_date) FROM txns;",
    )
    required = {
        "mental_model", "first_principles", "worked_derivation",
        "implementation", "failure_modes", "architecture_tradeoffs",
        "deep_lab", "interview_defence", "mastery_rubric",
    }
    assert set(deep) == required
    assert "partition" in deep["mental_model"].lower()
    assert "NULL" in deep["failure_modes"]
    assert "mastered only" in deep["mastery_rubric"]

def test_all_standalone_subject_modules_have_deep_treatment():
    import importlib
    modules = [
        "content.python_core", "content.async_python", "content.cloud_architecture",
        "content.system_design", "content.credit_risk", "content.operational_risk",
        "content.risk_management", "content.stats_experimentation",
    ]
    checked = 0
    for module_name in modules:
        module = importlib.import_module(module_name)
        for lesson in getattr(module, "LESSONS", []):
            deep = build_deep_lesson(
                getattr(module, "TOPIC_KEY", ""), lesson["title"],
                lesson.get("content", ""), lesson.get("code", ""),
                lesson.get("worked", ""), lesson.get("lab", ""),
                lesson.get("interview", ""), {},
            )
            assert count_deep_words(deep) >= 500, (module_name, lesson["id"])
            checked += 1
    assert checked >= 25


def test_special_academies_have_deep_treatment():
    from sql_foundations import CHAPTERS
    from ai_tools_academy import TOOLS
    from cme295_pathway import UNITS

    for chapter in CHAPTERS:
        deep = build_deep_lesson(
            "sql", chapter["title"], chapter.get("idea", ""),
            chapter.get("sql", ""), chapter.get("walk", ""),
            chapter.get("challenge", ""), chapter.get("explain", {}),
        )
        assert count_deep_words(deep) >= 500

    for tool in TOOLS:
        deep = build_deep_lesson(
            "ai-tools", tool["name"], tool.get("purpose", ""),
            tool.get("prompt", ""), tool.get("workflow", ""),
            tool.get("proof", ""), tool.get("pitfalls", ""),
        )
        assert count_deep_words(deep) >= 500

    # CME295/CS336 already has its own derivation, worked example, code,
    # interview and mastery tabs; guard against accidental removal.
    assert len(UNITS) >= 10
    for unit in UNITS:
        assert all(unit.get(k) for k in ("intuition", "foundations", "worked", "code", "interview", "mastery"))


class DeepStudyCheckpointTests(unittest.TestCase):
    def test_sql_advanced_has_ten_complete_lessons(self):
        sql_topic = ALL_TOPICS["sql"]
        self.assertEqual(len(sql_topic["LESSONS"]), 10)
        for lesson in sql_topic["LESSONS"]:
            with self.subTest(lesson=lesson["id"]):
                self.assertTrue(lesson["content"].strip())
                self.assertTrue(lesson["code"].strip())
                self.assertTrue(lesson["tip"].strip())

    def test_system_design_has_ten_beginner_safe_deep_lessons(self):
        import importlib
        system_design = importlib.import_module("tutor.content.system_design")

        self.assertEqual(len(system_design.LESSONS), 10)
        self.assertTrue(system_design.LESSONS[0]["id"].startswith("sys_beginner"))
        self.assertTrue(system_design.LESSONS[-1]["id"].startswith("sys_fde"))
        for lesson in system_design.LESSONS:
            with self.subTest(lesson=lesson["id"]):
                self.assertGreaterEqual(len(lesson["content"].split()), 40)
                self.assertTrue(lesson["code"].strip())
                self.assertTrue(lesson["lab"].strip())
                self.assertTrue(lesson["interview"].strip())

    def test_every_deep_step_has_three_recall_questions(self):
        for step_key, _ in DEEP_STUDY_STEPS:
            with self.subTest(step=step_key):
                quizzes = build_step_quizzes("sql", "Join grain", step_key)
                self.assertEqual(len(quizzes), 3)
                for quiz in quizzes:
                    self.assertTrue(quiz["question"])
                    self.assertGreaterEqual(len(quiz["options"]), 3)
                    self.assertIn(quiz["answer"], range(len(quiz["options"])))
                    self.assertTrue(quiz["why"])

    def test_handwritten_note_download_contains_every_step_and_mastery(self):
        deep = build_deep_lesson("sql", "Join grain")
        notes = build_handwritten_notes("sql", "Join grain", deep)

        self.assertIn("Handwritten Deep-Dive Notes", notes)
        for _, step_title in DEEP_STUDY_STEPS:
            self.assertIn(step_title, notes)
        self.assertIn("Write the idea in 3–5 lines", notes)
        self.assertIn("Final Mastery Defence", notes)


if __name__ == "__main__":
    unittest.main()

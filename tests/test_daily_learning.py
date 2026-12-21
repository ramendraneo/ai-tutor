import json
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

from tutor.daily_learning import (
    ROUTINES,
    default_data,
    ensure_daily_plan,
    load_data,
    record_mistake,
    routine_for,
    save_data,
    set_daily_focus,
    set_session_length,
    update_task,
    weekly_report,
)


class DailyLearningTests(unittest.TestCase):
    def setUp(self):
        self.today = date(2026, 12, 18)
        self.data = default_data()

    def complete_plan(self, plan, score=85):
        for task in plan["tasks"]:
            result = update_task(
                self.data,
                self.today,
                task["id"],
                "completed",
                task["planned_minutes"],
                evidence=f"Verified evidence for {task['id']}.",
                assessment_score=score if task["id"] == "assessment" else None,
            )
        return result

    def test_routines_match_configured_session_lengths(self):
        for minutes, durations in ROUTINES.items():
            self.assertEqual(sum(routine_for(minutes)), minutes)
            self.assertEqual(tuple(durations), routine_for(minutes))
        with self.assertRaises(ValueError):
            routine_for(45)

    def test_first_plan_starts_with_sql_and_has_five_evidence_tasks(self):
        plan = ensure_daily_plan(self.data, self.today)
        self.assertEqual(plan["focus_id"], "sql_analytics")
        self.assertEqual(plan["session_minutes"], 60)
        self.assertEqual(len(plan["tasks"]), 5)
        self.assertEqual(sum(task["planned_minutes"] for task in plan["tasks"]), 60)
        self.assertTrue(all(task["status"] == "not_started" for task in plan["tasks"]))

    def test_due_review_precedes_weak_topic_and_is_in_recall_task(self):
        plan = ensure_daily_plan(
            self.data,
            self.today,
            due_topics=["Python engineering"],
            weak_topics=["SQL & analytics"],
        )
        self.assertEqual(plan["focus_id"], "python_engineering")
        self.assertEqual(plan["focus_source"], "spaced_review")
        self.assertIn("Python engineering", plan["tasks"][0]["instructions"])

    def test_recent_mistake_becomes_next_focus(self):
        record_mistake(
            self.data,
            "python_engineering",
            "Why did this generator stop early?",
            "I assumed iteration restarted automatically.",
            "A generator is exhausted after its values are consumed.",
            on=self.today,
        )
        plan = ensure_daily_plan(
            self.data,
            self.today + timedelta(days=1),
            weak_topics=["SQL & analytics"],
        )
        self.assertEqual(plan["focus_id"], "python_engineering")
        self.assertEqual(plan["focus_source"], "mistake")

    def test_low_assessment_repeats_focus_until_retested(self):
        plan = ensure_daily_plan(self.data, self.today)
        for task in plan["tasks"]:
            update_task(
                self.data,
                self.today,
                task["id"],
                "completed",
                task["planned_minutes"],
                evidence="Completed with a concrete artifact or explanation.",
                assessment_score=45 if task["id"] == "assessment" else None,
            )
        next_plan = ensure_daily_plan(self.data, self.today + timedelta(days=1))
        self.assertEqual(next_plan["focus_id"], "sql_analytics")
        self.assertEqual(next_plan["focus_source"], "assessment")
        self.assertIn("45%", next_plan["reason"])

    def test_only_one_unfinished_task_is_carried_without_extending_session(self):
        previous = ensure_daily_plan(self.data, self.today)
        update_task(
            self.data,
            self.today,
            "coding",
            "in_progress",
            4,
            notes="Started the SQL test fixture.",
        )
        next_day = self.today + timedelta(days=1)
        current = ensure_daily_plan(self.data, next_day)
        carried = current["tasks"][3]
        self.assertEqual(current["focus_id"], "sql_analytics")
        self.assertTrue(carried["title"].startswith("Continue:"))
        self.assertEqual(len(carried["carryover_from"]), 1)
        self.assertEqual(sum(task["planned_minutes"] for task in current["tasks"]), 60)
        self.assertIn("instead of adding backlog", current["reason"])
        self.assertEqual(previous["tasks"][3]["rescheduled_to"], next_day.isoformat())

        update_task(
            self.data,
            next_day,
            "coding",
            "completed",
            8,
            evidence="SQL query and duplicate retry test pass.",
        )
        self.assertEqual(previous["tasks"][3]["status"], "completed")
        self.assertEqual(carried["status"], "completed")

    def test_untouched_old_plan_does_not_create_carryover_or_lock_focus(self):
        first_day = ensure_daily_plan(self.data, self.today)
        next_day = self.today + timedelta(days=3)

        plan = ensure_daily_plan(self.data, next_day)

        self.assertEqual(plan["focus_source"], "curriculum")
        self.assertFalse(any(task["carryover_from"] for task in plan["tasks"]))
        set_daily_focus(self.data, "python_engineering", next_day)
        self.assertEqual(plan["focus_id"], "python_engineering")
        self.assertIsNone(first_day["tasks"][3]["rescheduled_to"])

    def test_stale_carryover_from_untouched_work_is_repaired_on_reopen(self):
        first_day = ensure_daily_plan(self.data, self.today)
        coding_task = first_day["tasks"][3]
        coding_task["status"] = "in_progress"
        coding_task["actual_minutes"] = 1
        next_day = self.today + timedelta(days=3)
        stale_plan = ensure_daily_plan(self.data, next_day)
        self.assertEqual(stale_plan["focus_source"], "carryover")

        coding_task.update(
            status="not_started",
            actual_minutes=None,
            evidence="",
            notes="",
        )
        repaired = ensure_daily_plan(self.data, next_day)

        self.assertIsNot(repaired, stale_plan)
        self.assertEqual(repaired["focus_source"], "curriculum")
        self.assertFalse(any(task["carryover_from"] for task in repaired["tasks"]))
        self.assertIsNone(coding_task["rescheduled_to"])

    def test_completion_requires_evidence_time_and_assessment_score(self):
        plan = ensure_daily_plan(self.data, self.today)
        with self.assertRaisesRegex(ValueError, "evidence"):
            update_task(self.data, self.today, "deep_lesson", "completed", 10)
        with self.assertRaisesRegex(ValueError, "at least one minute"):
            update_task(
                self.data,
                self.today,
                "deep_lesson",
                "completed",
                0,
                evidence="Explained the concept.",
            )
        with self.assertRaisesRegex(ValueError, "assessment score"):
            update_task(
                self.data,
                self.today,
                "assessment",
                "completed",
                5,
                evidence="Explained the answer.",
            )
        self.assertEqual(plan["tasks"][-1]["status"], "not_started")

    def test_completed_day_advances_curriculum_once(self):
        plan = ensure_daily_plan(self.data, self.today)
        for task in plan["tasks"]:
            result = update_task(
                self.data,
                self.today,
                task["id"],
                "completed",
                task["planned_minutes"],
                evidence="A tested query, written explanation, or scored assessment.",
                assessment_score=85 if task["id"] == "assessment" else None,
            )
        self.assertTrue(result["day_completed_now"])
        self.assertEqual(self.data["focus_cursor"], 1)
        repeated = update_task(
            self.data,
            self.today,
            "assessment",
            "completed",
            plan["tasks"][-1]["planned_minutes"],
            evidence="Updated assessment notes.",
            assessment_score=90,
        )
        self.assertFalse(repeated["completed_now"])
        self.assertFalse(repeated["day_completed_now"])
        self.assertEqual(self.data["focus_cursor"], 1)

    def test_session_length_can_change_only_before_work_starts(self):
        plan = ensure_daily_plan(self.data, self.today)
        set_session_length(self.data, 20, self.today)
        self.assertEqual(sum(task["planned_minutes"] for task in plan["tasks"]), 20)
        update_task(self.data, self.today, "recall", "in_progress", 2)
        with self.assertRaisesRegex(ValueError, "locked"):
            set_session_length(self.data, 30, self.today)

    def test_focus_can_be_changed_before_work_begins(self):
        plan = ensure_daily_plan(self.data, self.today)
        set_daily_focus(self.data, "python_engineering", self.today)
        self.assertEqual(plan["focus_id"], "python_engineering")
        self.assertEqual(plan["focus_source"], "user")
        self.assertIn("Python", plan["tasks"][1]["instructions"])

    def test_mistake_validation_and_bounded_history(self):
        with self.assertRaises(ValueError):
            record_mistake(self.data, "sql_analytics", "", "attempt", "correction")
        for index in range(105):
            record_mistake(
                self.data,
                "sql_analytics",
                f"Question {index}",
                "Attempt",
                "Correction",
                on=self.today,
            )
        self.assertEqual(len(self.data["mistakes"]), 100)

    def test_weekly_report_summarizes_planned_and_evidenced_work(self):
        plan = ensure_daily_plan(self.data, self.today)
        update_task(
            self.data,
            self.today,
            "coding",
            "completed",
            12,
            evidence="A query and test fixture.",
        )
        report = weekly_report(self.data, self.today)
        self.assertEqual(report["planned_sessions"], 1)
        self.assertEqual(report["planned_minutes"], 60)
        self.assertEqual(report["actual_minutes"], 12)
        self.assertEqual(report["coding_tasks_completed"], 1)
        self.assertEqual(report["average_assessment"], None)
        self.assertEqual(plan["focus_id"], "sql_analytics")

    def test_atomic_persistence_and_corrupt_json_error(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "daily.json"
            ensure_daily_plan(self.data, self.today)
            update_task(
                self.data,
                self.today,
                "deep_lesson",
                "completed",
                12,
                evidence="Explained the grain and tested a duplicate case.",
            )
            save_data(self.data, path)
            loaded = load_data(path)
            self.assertEqual(loaded, self.data)
            self.assertEqual(
                loaded["days"][self.today.isoformat()]["tasks"][1]["evidence"],
                "Explained the grain and tested a duplicate case.",
            )
            self.assertFalse(path.with_suffix(".json.tmp").exists())

            path.write_text("{", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Unable to read"):
                load_data(path)

    def test_invalid_stored_structure_is_rejected(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            path = Path(temporary_directory) / "daily.json"
            invalid = default_data()
            invalid["days"] = {"not-a-date": {}}
            path.write_text(json.dumps(invalid), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Invalid daily plan date"):
                load_data(path)

            invalid = default_data()
            plan = ensure_daily_plan(invalid, self.today)
            plan["tasks"].append(None)
            path.write_text(json.dumps(invalid), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "five routine tasks"):
                load_data(path)

    def test_missed_days_carry_one_priority_task_without_extending_session(self):
        missed_day = ensure_daily_plan(self.data, self.today)
        update_task(
            self.data,
            self.today,
            "coding",
            "in_progress",
            4,
            notes="Started, but did not finish, the coding exercise.",
        )
        return_day = self.today + timedelta(days=4)

        recovered = ensure_daily_plan(self.data, return_day)

        carried = recovered["tasks"][3]
        self.assertTrue(carried["title"].startswith("Continue:"))
        self.assertEqual(carried["carryover_from"][0]["date"], self.today.isoformat())
        self.assertEqual(sum(task["planned_minutes"] for task in recovered["tasks"]), 60)
        self.assertEqual(
            missed_day["tasks"][3]["rescheduled_to"],
            return_day.isoformat(),
        )
        for task in recovered["tasks"]:
            update_task(
                self.data,
                return_day,
                task["id"],
                "completed",
                task["planned_minutes"],
                evidence=f"Verified evidence for {task['id']}.",
                assessment_score=85 if task["id"] == "assessment" else None,
            )
        self.assertEqual(self.data["focus_cursor"], 1)
        next_day = ensure_daily_plan(self.data, return_day + timedelta(days=1))
        self.assertEqual(next_day["focus_id"], "python_engineering")


if __name__ == "__main__":
    unittest.main()

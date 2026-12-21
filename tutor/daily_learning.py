"""Persistent, evidence-based daily learning plans for AXIOM."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any, Sequence
from uuid import uuid4

DATA_FILE = Path(__file__).resolve().parent / "daily_learning.json"
SCHEMA_VERSION = 1
SESSION_MINUTES = (20, 30, 60)
EVIDENCE_TASK_XP = 5
TASK_STATUSES = ("not_started", "in_progress", "completed", "skipped")
TASK_IDS = ("recall", "deep_lesson", "hands_on", "coding", "assessment")
ROUTINES = {
    20: (2, 6, 7, 4, 1),
    30: (3, 10, 8, 6, 3),
    60: (5, 20, 15, 10, 10),
}

FOCUS_SEQUENCE = (
    {
        "id": "sql_analytics",
        "area": "SQL & analytics",
        "mission": "The ledger beacon is lying",
        "module": "SQL Advanced",
        "navigation": "🗄️ SQL Advanced",
        "why": "Start by defining the grain and business meaning of the ledger metrics; every later model depends on trustworthy numbers.",
        "lesson": "Define table grain, keys, null semantics, duplicate handling, and KPI definitions before writing a query.",
        "practice": "Reconcile a monthly KPI: state the grain, identify retry duplicates, handle missing periods, and list edge cases.",
        "build": "Write a monthly account aggregate and add a small test fixture for duplicates, nulls, and boundary dates.",
        "check": "Without notes, explain how aggregation changes row grain, how you detect duplicate retries, and how you validate the result.",
    },
    {
        "id": "python_engineering",
        "area": "Python engineering",
        "mission": "The console repeats commands",
        "module": "Python Core",
        "navigation": "🐍 Python Core",
        "why": "Reliable data and AI services depend on clear contracts, predictable errors, and tests around edge cases.",
        "lesson": "Review Python functions, types, exceptions, and the difference between validation and static typing.",
        "practice": "Trace a small data transformation and identify its input contract, failure modes, and boundary cases.",
        "build": "Implement one typed utility with tests for a normal case, an invalid input, and an edge case.",
        "check": "Explain one design choice and describe what your tests prove—and what they do not prove.",
    },
    {
        "id": "pyspark_platforms",
        "area": "PySpark & data platforms",
        "mission": "Cargo vanishes in transit",
        "module": "PySpark",
        "navigation": "💥 PySpark",
        "why": "A production pipeline must reconcile source and output data, survive retries, and make its execution cost visible.",
        "lesson": "Study Spark's lazy plan, transformations versus actions, partitioning, and shuffle boundaries.",
        "practice": "Sketch the execution stages for a join and identify where skew or excess shuffling could occur.",
        "build": "Create a small incremental transformation with a duplicate/retry case and a reconciliation assertion.",
        "check": "Explain the physical plan, one correctness check, and one measured optimization you would try next.",
    },
    {
        "id": "fabric_architecture",
        "area": "Fabric / Azure architecture",
        "mission": "Map the relay's data routes",
        "module": "Microsoft Fabric",
        "navigation": "🧵 Microsoft Fabric",
        "why": "Platform choices should follow data ownership, security, workload, and operating constraints—not product names.",
        "lesson": "Map ingestion, lakehouse/warehouse, semantic models, identity, lineage, and monitoring in Fabric/Azure.",
        "practice": "Trace one source-to-report data flow and mark its trust boundaries, permissions, and recovery points.",
        "build": "Draw a small platform design and state its data-quality checks, ownership, and cost controls.",
        "check": "Defend the selected storage and compute boundaries against a changed latency or access constraint.",
    },
    {
        "id": "ml_foundations",
        "area": "ML foundations",
        "mission": "The false-alarm nebula",
        "module": "ML Revision",
        "navigation": "🤖 ML Revision",
        "why": "Model quality is a decision problem: errors have different costs and averages can hide weak segments.",
        "lesson": "Review baselines, train/validation separation, leakage, class imbalance, and threshold selection.",
        "practice": "Compare precision and recall for a rare-event use case and explain the business cost of each error.",
        "build": "Evaluate a baseline on a public or synthetic dataset; include a slice analysis and leakage check.",
        "check": "Explain why your metric and threshold fit the use case, including one limitation of the evaluation.",
    },
    {
        "id": "llm_rag_agents",
        "area": "LLM / RAG / agents",
        "mission": "Open the policy archive",
        "module": "RAG",
        "navigation": "📚 RAG",
        "why": "Grounded answers require controlled context, correct authorization, and measured retrieval—not a prompt alone.",
        "lesson": "Trace a RAG request through query processing, authorized retrieval, ranking, context assembly, and generation.",
        "practice": "Inspect a small retrieval set and identify a missing source, irrelevant result, and access-control risk.",
        "build": "Implement or test one retrieval step with citations and a case where the system should abstain.",
        "check": "Separate retrieval quality from answer quality and explain how you would measure each.",
    },
    {
        "id": "prompt_context_harness",
        "area": "Prompt, context & harness engineering",
        "mission": "Harden the control harness",
        "module": "Prompt, Context & Harness",
        "navigation": "🎛️ Prompt, Context & Harness",
        "why": "P0 architecture skill: a prompt asks the model to behave well; a harness guarantees the system fails safely even when the model misbehaves.",
        "lesson": "Design versioned task contracts, pre-retrieval ACL context assembly, typed tool schemas, hard step/cost limits, and human approval gates.",
        "practice": "Review one agent/RAG flow and isolate instruction precedence, untrusted data boundaries, and tool blast radius.",
        "build": "Write a bounded tool runner with max_steps, token cap, approval gate, and citation validation.",
        "check": "Explain why ACL filtering and loop caps must live in harness code rather than prompt text.",
    },
    {
        "id": "evaluation_safety",
        "area": "Evaluation, safety & LLMOps",
        "mission": "Face the review council",
        "module": "LLM Evaluation",
        "navigation": "📊 LLM Evaluation",
        "why": "A demo is not a dependable system; teams need repeatable quality gates, traces, and a rollback decision.",
        "lesson": "Review evaluation sets, judge calibration, prompt/version tracking, traces, latency, cost, and safety checks.",
        "practice": "Classify failures as retrieval, generation, tool, policy, or operations failures using observable evidence.",
        "build": "Create a small golden test set and define a release threshold plus a rollback condition.",
        "check": "Explain what your evaluation misses and how you would detect a production regression.",
    },
    {
        "id": "system_design",
        "area": "System design",
        "mission": "Redesign the relay",
        "module": "System Design",
        "navigation": "🏗️ System Design",
        "why": "Senior design starts with requirements and failure assumptions, then makes trade-offs explicit.",
        "lesson": "Review workload estimates, interfaces, data flow, availability, consistency, security, and failure recovery.",
        "practice": "Turn a short business brief into functional requirements and measurable non-functional requirements.",
        "build": "Draw an architecture with one failure path, one security boundary, and a cost/scale trade-off.",
        "check": "Defend the design when load, availability, or residency requirements change.",
    },
    {
        "id": "technical_leadership",
        "area": "Technical leadership",
        "mission": "Take command",
        "module": "Interview Prep",
        "navigation": "🎯 Interview Prep",
        "why": "Leading teams requires clear decisions, ownership, coaching, and measurable outcomes in addition to technical depth.",
        "lesson": "Review decision records, prioritization, stakeholder alignment, mentoring, and incident ownership.",
        "practice": "Write a short decision brief that states the outcome, constraints, options, risks, owner, and measure of success.",
        "build": "Prepare one evidence-based leadership story using a real or safely generalized project example.",
        "check": "Answer a follow-up that changes a constraint; explain what you would revise and why.",
    },
)
FOCUS_BY_ID = {focus["id"]: focus for focus in FOCUS_SEQUENCE}
FOCUS_BY_AREA = {focus["area"]: focus for focus in FOCUS_SEQUENCE}


def default_data() -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "session_minutes": 60,
        "focus_cursor": 0,
        "days": {},
        "mistakes": [],
    }


def routine_for(minutes: int) -> tuple[int, ...]:
    if type(minutes) is not int or minutes not in ROUTINES:
        raise ValueError(f"Session length must be one of {SESSION_MINUTES}.")
    return ROUTINES[minutes]


def _is_int(value: Any) -> bool:
    return type(value) is int


def _validate_data(data: Any) -> dict[str, Any]:
    if not isinstance(data, dict):
        raise ValueError("Daily learning data must be a JSON object.")
    if data.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported daily learning data schema.")

    defaults = default_data()
    for key, default in defaults.items():
        if key not in data or type(data[key]) is not type(default):
            raise ValueError(f"Invalid '{key}' value in daily learning data.")
    if data["session_minutes"] not in SESSION_MINUTES:
        raise ValueError("Invalid daily session length.")
    if not _is_int(data["focus_cursor"]) or not 0 <= data["focus_cursor"] < len(FOCUS_SEQUENCE):
        raise ValueError("Invalid curriculum focus position.")
    if not isinstance(data["days"], dict):
        raise ValueError("Daily plans must be an object keyed by date.")
    if not isinstance(data["mistakes"], list):
        raise ValueError("Mistake notebook must be a list.")

    for day_key, plan in data["days"].items():
        try:
            plan_day = date.fromisoformat(day_key)
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid daily plan date.") from exc
        if not isinstance(plan, dict) or plan.get("date") != day_key:
            raise ValueError("Daily plan date does not match its key.")
        if plan.get("focus_id") not in FOCUS_BY_ID:
            raise ValueError("Unknown curriculum focus in daily plan.")
        if plan.get("focus_source") not in {
            "curriculum", "spaced_review", "mistake", "assessment", "weak_topic", "carryover", "user"
        }:
            raise ValueError("Invalid focus source in daily plan.")
        if plan.get("session_minutes") not in SESSION_MINUTES:
            raise ValueError("Invalid session length in daily plan.")
        focus_index = plan.get("focus_index")
        if focus_index is not None and (
            not _is_int(focus_index)
            or focus_index not in range(len(FOCUS_SEQUENCE))
            or FOCUS_SEQUENCE[focus_index]["id"] != plan["focus_id"]
        ):
            raise ValueError("Invalid curriculum position in daily plan.")
        if not isinstance(plan.get("reason"), str) or not isinstance(plan.get("tasks"), list):
            raise ValueError("Invalid daily plan structure.")
        if (
            len(plan["tasks"]) != len(TASK_IDS)
            or not all(isinstance(task, dict) for task in plan["tasks"])
            or [task.get("id") for task in plan["tasks"]] != list(TASK_IDS)
        ):
            raise ValueError("Daily plan must contain the five routine tasks in order.")
        if not isinstance(plan.get("reward_claimed"), bool):
            raise ValueError("Invalid daily reward state.")
        if plan.get("completed_at") is not None:
            try:
                date.fromisoformat(plan["completed_at"])
            except (TypeError, ValueError) as exc:
                raise ValueError("Invalid daily completion date.") from exc

        for task in plan["tasks"]:
            if task.get("status") not in TASK_STATUSES:
                raise ValueError("Invalid daily task status.")
            if not _is_int(task.get("planned_minutes")) or task["planned_minutes"] < 1:
                raise ValueError("Invalid planned task duration.")
            actual = task.get("actual_minutes")
            if actual is not None and (not _is_int(actual) or not 0 <= actual <= 600):
                raise ValueError("Invalid actual task duration.")
            for key in ("title", "instructions", "expected_evidence", "evidence", "notes"):
                if not isinstance(task.get(key), str):
                    raise ValueError(f"Invalid '{key}' task value.")
            score = task.get("assessment_score")
            if score is not None and (not _is_int(score) or not 0 <= score <= 100):
                raise ValueError("Assessment score must be between 0 and 100.")
            if task.get("completed_on") is not None:
                try:
                    date.fromisoformat(task["completed_on"])
                except (TypeError, ValueError) as exc:
                    raise ValueError("Invalid task completion date.") from exc
            carryover = task.get("carryover_from")
            if carryover is not None:
                if not isinstance(carryover, list):
                    raise ValueError("Invalid carryover history.")
                for reference in carryover:
                    try:
                        source_day = date.fromisoformat(reference.get("date"))
                    except (AttributeError, TypeError, ValueError) as exc:
                        raise ValueError("Invalid carryover source date.") from exc
                    if source_day >= plan_day or reference.get("task_id") not in TASK_IDS:
                        raise ValueError("Carryover must reference an earlier valid task.")

    for mistake in data["mistakes"]:
        if not isinstance(mistake, dict) or mistake.get("focus_id") not in FOCUS_BY_ID:
            raise ValueError("Invalid mistake notebook entry.")
        for key in ("id", "date", "prompt", "attempt", "correction"):
            if not isinstance(mistake.get(key), str) or not mistake[key].strip():
                raise ValueError(f"Missing '{key}' in mistake notebook entry.")
        try:
            date.fromisoformat(mistake["date"])
        except ValueError as exc:
            raise ValueError("Invalid mistake notebook date.") from exc
    return data


def load_data(path: Path | str = DATA_FILE) -> dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return default_data()
    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            f"Unable to read daily learning file ({type(exc).__name__})."
        ) from exc

    data = default_data()
    if not isinstance(loaded, dict) or loaded.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("Unsupported or invalid daily learning data.")
    for key, default in data.items():
        if key in loaded:
            if type(loaded[key]) is not type(default):
                raise ValueError(f"Invalid '{key}' value in daily learning data.")
            data[key] = loaded[key]
    return _validate_data(data)


def save_data(data: dict[str, Any], path: Path | str = DATA_FILE) -> None:
    _validate_data(data)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    temporary_path.replace(path)


def _resolve_focus(value: str) -> dict[str, str] | None:
    return FOCUS_BY_ID.get(value) or FOCUS_BY_AREA.get(value)


def _new_tasks(
    focus_id: str,
    session_minutes: int,
    due_topics: Sequence[str] = (),
) -> list[dict[str, Any]]:
    focus = FOCUS_BY_ID[focus_id]
    durations = routine_for(session_minutes)
    due_text = ", ".join(dict.fromkeys(due_topics))
    recall_instruction = (
        "If this is your first session, write what you already know and one question to resolve."
        if not due_text
        else f"Review these due topics from memory before opening notes: {due_text}."
    )
    descriptions = (
        (
            "Recall previous learning",
            recall_instruction,
            "A short closed-book recall or a clearly stated starting question.",
        ),
        (
            f"Deep lesson: {focus['mission']}",
            focus["lesson"],
            "A concise explanation of the mechanism and one question you still have.",
        ),
        (
            "Hands-on practice",
            focus["practice"],
            "Your result, one edge case, and the reasoning behind it.",
        ),
        (
            "Coding or problem solving",
            focus["build"],
            "A code/query artifact, attempted solution, or reproducible test result.",
        ),
        (
            "Assessment and reflection",
            focus["check"],
            "A closed-book answer, score, and the next gap to address.",
        ),
    )
    tasks = []
    for task_id, duration, (title, instructions, evidence_prompt) in zip(
        TASK_IDS, durations, descriptions
    ):
        tasks.append(
            {
                "id": task_id,
                "title": title,
                "instructions": instructions,
                "expected_evidence": evidence_prompt,
                "planned_minutes": duration,
                "actual_minutes": None,
                "status": "not_started",
                "completed_on": None,
                "evidence": "",
                "notes": "",
                "assessment_score": None,
                "carryover_from": None,
                "rescheduled_to": None,
            }
        )
    return tasks


def _latest_day(data: dict[str, Any], before: date) -> tuple[str, dict[str, Any]] | None:
    previous = [
        key for key in data["days"]
        if date.fromisoformat(key) < before
    ]
    if not previous:
        return None
    latest = max(previous)
    return latest, data["days"][latest]


def _task_has_activity(task: dict[str, Any]) -> bool:
    return (
        task["status"] != "not_started"
        or task["actual_minutes"] is not None
        or bool(task["evidence"])
        or bool(task["notes"])
    )


def _can_remove_unstarted_carryover(
    data: dict[str, Any],
    plan: dict[str, Any],
    day_key: str,
) -> bool:
    if plan["focus_source"] != "carryover" or any(
        _task_has_activity(task) for task in plan["tasks"]
    ):
        return False

    references = [
        reference
        for task in plan["tasks"]
        for reference in task.get("carryover_from") or []
    ]
    if not references:
        return False

    source_tasks = []
    for reference in references:
        source_plan = data["days"].get(reference["date"])
        if not source_plan:
            return False
        source_task = next(
            (
                task for task in source_plan["tasks"]
                if task["id"] == reference["task_id"]
            ),
            None,
        )
        if source_task is None or _task_has_activity(source_task):
            return False
        source_tasks.append(source_task)

    for source_task in source_tasks:
        if source_task.get("rescheduled_to") == day_key:
            source_task["rescheduled_to"] = None
    return True


def _carryover_candidate(
    day_key: str,
    plan: dict[str, Any],
) -> dict[str, Any] | None:
    priority = {"coding": 0, "deep_lesson": 1, "hands_on": 2, "assessment": 3, "recall": 4}
    unfinished = [
        task for task in plan["tasks"]
        if task["status"] not in {"completed", "skipped"}
        and task.get("rescheduled_to") is None
        and _task_has_activity(task)
    ]
    if not unfinished:
        return None
    source = min(unfinished, key=lambda task: priority[task["id"]])
    chain = [{"date": day_key, "task_id": source["id"]}]
    chain.extend(source.get("carryover_from") or [])
    deduplicated = []
    seen = set()
    for ref in chain:
        key = (ref["date"], ref["task_id"])
        if key not in seen:
            seen.add(key)
            deduplicated.append({"date": ref["date"], "task_id": ref["task_id"]})
    return {
        "title": source["title"],
        "instructions": source["instructions"],
        "expected_evidence": source["expected_evidence"],
        "task_id": source["id"],
        "chain": deduplicated,
    }


def ensure_daily_plan(
    data: dict[str, Any],
    on: date | None = None,
    due_topics: Sequence[str] = (),
    weak_topics: Sequence[str] = (),
) -> dict[str, Any]:
    _validate_data(data)
    on = on or date.today()
    day_key = on.isoformat()
    existing = data["days"].get(day_key)
    if existing is not None:
        if not _can_remove_unstarted_carryover(data, existing, day_key):
            return existing
        del data["days"][day_key]

    previous = _latest_day(data, on)
    carryover = _carryover_candidate(*previous) if previous else None
    chosen_focus = None
    source = "curriculum"
    focus_index: int | None = None
    reason = ""

    if carryover and previous:
        previous_key, previous_plan = previous
        chosen_focus = FOCUS_BY_ID[previous_plan["focus_id"]]
        source = "carryover"
        focus_index = previous_plan["focus_index"]
        reason = (
            f"Continue {chosen_focus['area']}: one high-priority unfinished item from "
            f"{previous_key} is carried into this session. The plan stays within "
            f"{data['session_minutes']} minutes instead of adding backlog."
        )
    if chosen_focus is None:
        for topic in due_topics:
            focus = _resolve_focus(topic)
            if focus:
                chosen_focus = focus
                source = "spaced_review"
                reason = f"A spaced review is due for {focus['area']}; it takes priority today."
                break
    if chosen_focus is None and data["mistakes"]:
        latest_mistake = max(data["mistakes"], key=lambda item: (item["date"], item["id"]))
        chosen_focus = FOCUS_BY_ID[latest_mistake["focus_id"]]
        source = "mistake"
        reason = f"Your latest logged mistake is in {chosen_focus['area']}; today's plan targets that gap."
    if chosen_focus is None and previous:
        previous_plan = previous[1]
        low_scores = [
            task["assessment_score"]
            for task in previous_plan["tasks"]
            if task["id"] == "assessment" and task["assessment_score"] is not None
        ]
        if low_scores and low_scores[-1] < 70:
            chosen_focus = FOCUS_BY_ID[previous_plan["focus_id"]]
            source = "assessment"
            reason = (
                f"The last assessment was {low_scores[-1]}%; revisit {chosen_focus['area']} "
                "with a different problem before moving on."
            )
    if chosen_focus is None:
        for topic in weak_topics:
            focus = _resolve_focus(topic)
            if focus:
                chosen_focus = focus
                source = "weak_topic"
                reason = f"Your recorded evidence points to {focus['area']} as a current practice priority."
                break
    if chosen_focus is None:
        focus_index = data["focus_cursor"]
        chosen_focus = FOCUS_SEQUENCE[focus_index]
        reason = (
            "Start with the first curriculum mission: define trustworthy SQL metrics "
            "before building later data and AI systems."
            if focus_index == 0
            else f"Continue the curriculum sequence with {chosen_focus['area']}."
        )

    due_for_recall = tuple(
        topic for topic in due_topics if _resolve_focus(topic) is not None
    )
    tasks = _new_tasks(chosen_focus["id"], data["session_minutes"], due_for_recall)
    if carryover:
        target_id = carryover["task_id"]
        if target_id not in TASK_IDS:
            target_id = "coding"
        target = next(task for task in tasks if task["id"] == target_id)
        target["title"] = f"Continue: {carryover['title']}"
        target["instructions"] = carryover["instructions"]
        target["expected_evidence"] = carryover["expected_evidence"]
        target["carryover_from"] = carryover["chain"]
        for reference in carryover["chain"]:
            source_plan = data["days"].get(reference["date"])
            if source_plan:
                source_task = next(
                    item for item in source_plan["tasks"]
                    if item["id"] == reference["task_id"]
                )
                source_task["rescheduled_to"] = day_key

    plan = {
        "date": day_key,
        "focus_id": chosen_focus["id"],
        "focus_source": source,
        "focus_index": focus_index,
        "reason": reason,
        "session_minutes": data["session_minutes"],
        "tasks": tasks,
        "completed_at": None,
        "reward_claimed": False,
    }
    data["days"][day_key] = plan
    return plan


def set_session_length(
    data: dict[str, Any],
    minutes: int,
    on: date | None = None,
) -> None:
    routine_for(minutes)
    on = on or date.today()
    plan = data["days"].get(on.isoformat())
    if plan:
        if any(
            task["status"] != "not_started"
            or task["actual_minutes"] is not None
            or task["evidence"]
            or task["notes"]
            for task in plan["tasks"]
        ):
            raise ValueError("Session length is locked after work starts; choose a different length tomorrow.")
        for task, duration in zip(plan["tasks"], ROUTINES[minutes]):
            task["planned_minutes"] = duration
        plan["session_minutes"] = minutes
    data["session_minutes"] = minutes


def set_daily_focus(data: dict[str, Any], focus_id: str, on: date | None = None) -> None:
    focus = FOCUS_BY_ID.get(focus_id)
    if not focus:
        raise ValueError(f"Unknown curriculum focus: {focus_id}")
    on = on or date.today()
    plan = data["days"].get(on.isoformat())
    if not plan:
        raise ValueError("Create today's plan before changing its focus.")
    if any(task["status"] != "not_started" or task["evidence"] or task["notes"] for task in plan["tasks"]):
        raise ValueError("Today's focus is locked after work starts.")
    if any(task.get("carryover_from") for task in plan["tasks"]):
        raise ValueError("Finish or skip the carried task before changing today's focus.")
    plan["focus_id"] = focus_id
    plan["focus_source"] = "user"
    plan["focus_index"] = None
    plan["reason"] = f"You selected {focus['area']} as today's focus."
    plan["tasks"] = _new_tasks(focus_id, plan["session_minutes"])


def update_task(
    data: dict[str, Any],
    day: date,
    task_id: str,
    status: str,
    actual_minutes: int,
    evidence: str = "",
    notes: str = "",
    assessment_score: int | None = None,
) -> dict[str, bool]:
    if status not in TASK_STATUSES:
        raise ValueError("Choose a valid task status.")
    if task_id not in TASK_IDS:
        raise ValueError(f"Unknown daily task: {task_id}")
    if not _is_int(actual_minutes) or not 0 <= actual_minutes <= 600:
        raise ValueError("Actual study time must be between 0 and 600 minutes.")
    if not isinstance(evidence, str) or len(evidence) > 4000:
        raise ValueError("Evidence must be text no longer than 4000 characters.")
    if not isinstance(notes, str) or len(notes) > 4000:
        raise ValueError("Notes must be text no longer than 4000 characters.")
    if assessment_score is not None and (
        task_id != "assessment"
        or not _is_int(assessment_score)
        or not 0 <= assessment_score <= 100
    ):
        raise ValueError("Assessment score must be an integer from 0 to 100.")

    day_key = day.isoformat()
    plan = data["days"].get(day_key)
    if not plan:
        raise ValueError("Today's plan was not found.")
    task = next(item for item in plan["tasks"] if item["id"] == task_id)
    if task["status"] == "completed" and status != "completed":
        raise ValueError("Completed tasks cannot be reopened; record new practice in a later session.")
    if status == "completed":
        if not evidence.strip():
            raise ValueError("Record evidence before completing this task.")
        if actual_minutes < 1:
            raise ValueError("Record at least one minute of actual work before completing this task.")
        if task_id == "assessment" and assessment_score is None:
            raise ValueError("Record the assessment score before completing the assessment.")

    completed_now = status == "completed" and task["status"] != "completed"
    task.update(
        {
            "status": status,
            "actual_minutes": actual_minutes,
            "evidence": evidence.strip(),
            "notes": notes.strip(),
            "assessment_score": assessment_score,
            "completed_on": day_key if status == "completed" else None,
        }
    )

    if completed_now:
        for reference in task.get("carryover_from") or []:
            source_plan = data["days"].get(reference["date"])
            if not source_plan:
                continue
            source_task = next(
                item for item in source_plan["tasks"]
                if item["id"] == reference["task_id"]
            )
            if source_task["status"] != "completed":
                source_task.update(
                    {
                        "status": "completed",
                        "completed_on": day_key,
                        "evidence": evidence.strip(),
                    }
                )

    day_completed_now = (
        all(item["status"] == "completed" for item in plan["tasks"])
        and plan["completed_at"] is None
    )
    if day_completed_now:
        plan["completed_at"] = day_key
        if (
            plan["focus_index"] is not None
            and plan["focus_index"] == data["focus_cursor"]
        ):
            data["focus_cursor"] = (plan["focus_index"] + 1) % len(FOCUS_SEQUENCE)
        if not plan["reward_claimed"]:
            plan["reward_claimed"] = True

    return {"completed_now": completed_now, "day_completed_now": day_completed_now}


def record_mistake(
    data: dict[str, Any],
    focus_id: str,
    prompt: str,
    attempt: str,
    correction: str,
    on: date | None = None,
) -> dict[str, str]:
    if focus_id not in FOCUS_BY_ID:
        raise ValueError(f"Unknown curriculum focus: {focus_id}")
    values = {
        "prompt": prompt.strip(),
        "attempt": attempt.strip(),
        "correction": correction.strip(),
    }
    if any(not value or len(value) > 4000 for value in values.values()):
        raise ValueError("Describe the question, your attempt, and the correction (up to 4000 characters each).")
    entry = {
        "id": uuid4().hex,
        "date": (on or date.today()).isoformat(),
        "focus_id": focus_id,
        **values,
    }
    data["mistakes"].insert(0, entry)
    data["mistakes"] = data["mistakes"][:100]
    return entry


def weekly_report(data: dict[str, Any], on: date | None = None) -> dict[str, Any]:
    on = on or date.today()
    week_start = date.fromordinal(on.toordinal() - 6)
    plans = [
        plan for key, plan in data["days"].items()
        if week_start <= date.fromisoformat(key) <= on
    ]
    tasks = [
        task for plan in plans for task in plan["tasks"]
        if task.get("rescheduled_to") is None
    ]
    scores = [
        task["assessment_score"]
        for task in tasks
        if task["id"] == "assessment" and task["assessment_score"] is not None
    ]
    return {
        "week_start": week_start.isoformat(),
        "week_end": on.isoformat(),
        "planned_sessions": len(plans),
        "completed_sessions": sum(plan["completed_at"] is not None for plan in plans),
        "planned_minutes": sum(plan["session_minutes"] for plan in plans),
        "actual_minutes": sum(task["actual_minutes"] or 0 for task in tasks),
        "completed_tasks": sum(task["status"] == "completed" for task in tasks),
        "lessons_completed": sum(
            task["id"] == "deep_lesson" and task["status"] == "completed"
            for task in tasks
        ),
        "coding_tasks_completed": sum(
            task["id"] == "coding" and task["status"] == "completed"
            for task in tasks
        ),
        "average_assessment": round(sum(scores) / len(scores), 1) if scores else None,
        "strong_topics": list(dict.fromkeys(
            plan["focus_id"] for plan in plans
            for task in plan["tasks"]
            if task["id"] == "assessment" and task["assessment_score"] is not None
            and task["assessment_score"] >= 80
        )),
        "weak_topics": list(dict.fromkeys(
            plan["focus_id"] for plan in plans
            for task in plan["tasks"]
            if task["id"] == "assessment" and task["assessment_score"] is not None
            and task["assessment_score"] < 70
        )),
    }

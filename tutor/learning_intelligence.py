"""AXIOM learning intelligence: evidence-based mastery, spaced review and interview readiness.

This store is separate from the Carrom engine and never edits legacy progress.
"""
from __future__ import annotations

import json
from datetime import date, timedelta
from pathlib import Path
from typing import Any

DATA_FILE = Path(__file__).resolve().parent / "learning_intelligence.json"
MASTERY_LEVELS = {
    0: "Awareness",
    1: "Beginner",
    2: "Intermediate",
    3: "Advanced",
    4: "Professional implementation",
    5: "Architecture & leadership",
}
AREAS = [
    "SQL & analytics",
    "Python engineering",
    "PySpark & data platforms",
    "Fabric / Azure architecture",
    "ML foundations",
    "LLM / RAG / agents",
    "Evaluation, safety & LLMOps",
    "System design",
    "Technical leadership",
]
REVIEW_INTERVALS = (1, 7, 30)


def default_data() -> dict[str, Any]:
    return {
        "schema_version": 1,
        "topics": {},
        "reviews": [],
        "scorecard": {},
        "cs336": {"completed_lectures": [], "notes": ""},
        "weekly_artifacts": [],
    }


def load_data(path: Path | str = DATA_FILE) -> dict[str, Any]:
    path = Path(path)
    if not path.exists():
        return default_data()

    try:
        loaded = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError(
            f"Unable to read learning data file ({type(exc).__name__})."
        ) from exc

    if not isinstance(loaded, dict):
        raise ValueError("Learning data must be a JSON object.")

    data = default_data()
    if loaded.get("schema_version", 1) != 1:
        raise ValueError("Unsupported learning data schema.")
    for key, default_value in data.items():
        if key in loaded:
            if type(loaded[key]) is not type(default_value):
                raise ValueError(f"Invalid '{key}' value in learning data.")
            data[key] = loaded[key]

    if not isinstance(data["topics"], dict) or not isinstance(data["scorecard"], dict):
        raise ValueError("Invalid learning data structure.")
    for topic, entry in data["topics"].items():
        if topic not in AREAS or not isinstance(entry, dict):
            raise ValueError("Invalid competency evidence.")
        level = entry.get("level")
        evidence = entry.get("evidence")
        assessed_on = entry.get("assessed_on")
        if type(level) is not int or level not in range(1, 6):
            raise ValueError(f"Invalid competency level for '{topic}'.")
        if not isinstance(evidence, str) or not evidence.strip():
            raise ValueError(f"Missing evidence for '{topic}'.")
        try:
            date.fromisoformat(assessed_on)
        except (TypeError, ValueError) as exc:
            raise ValueError(f"Invalid assessment date for '{topic}'.") from exc

    if not isinstance(data["reviews"], list) or not all(
        isinstance(review, dict) for review in data["reviews"]
    ):
        raise ValueError("Invalid spaced-review queue.")
    for review in data["reviews"]:
        if (
            review.get("topic") not in AREAS
            or review.get("interval_days") not in REVIEW_INTERVALS
            or review.get("status") not in {"due", "scheduled", "done"}
        ):
            raise ValueError("Invalid spaced-review entry.")
        try:
            date.fromisoformat(review.get("due"))
            if "completed_on" in review:
                date.fromisoformat(review["completed_on"])
        except (TypeError, ValueError) as exc:
            raise ValueError("Invalid spaced-review date.") from exc

    cs336 = data["cs336"]
    if (
        not isinstance(cs336.get("completed_lectures"), list)
        or not all(
            isinstance(lecture, str) for lecture in cs336["completed_lectures"]
        )
        or not isinstance(cs336.get("notes"), str)
    ):
        raise ValueError("Invalid CS336 progress.")
    if not all(isinstance(item, dict) for item in data["weekly_artifacts"]):
        raise ValueError("Invalid weekly artifacts.")

    return data


def save_data(data: dict[str, Any], path: Path | str = DATA_FILE) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


def record_evidence(
    data: dict[str, Any],
    topic: str,
    level: int,
    evidence: str,
    assessed_on: date | None = None,
) -> dict[str, Any]:
    if topic not in AREAS:
        raise ValueError(f"Unknown competency area: {topic}")
    if type(level) is not int or level not in range(1, 6):
        raise ValueError("Evidence-based level must be between 1 and 5")
    if not isinstance(evidence, str) or not evidence.strip():
        raise ValueError("Describe the evidence before recording a level")

    assessed_on = assessed_on or date.today()
    entry = {
        "level": level,
        "evidence": evidence.strip(),
        "assessed_on": assessed_on.isoformat(),
    }
    data.setdefault("topics", {})[topic] = entry
    reviews = data.setdefault("reviews", [])
    reviews[:] = [review for review in reviews if review.get("topic") != topic]
    reviews.extend(
        {
            "topic": topic,
            "due": (assessed_on + timedelta(days=days)).isoformat(),
            "interval_days": days,
            "status": "due" if days == 1 else "scheduled",
        }
        for days in REVIEW_INTERVALS
    )
    return entry


def due_reviews(data: dict[str, Any], on: date | None = None) -> list[dict[str, Any]]:
    on = on or date.today()
    return sorted(
        [
            review
            for review in data.get("reviews", [])
            if review.get("status") != "done" and review.get("due", "") <= on.isoformat()
        ],
        key=lambda review: (review.get("due", ""), review.get("topic", "")),
    )


def complete_review(
    data: dict[str, Any],
    topic: str,
    interval_days: int,
    completed_on: date | None = None,
) -> None:
    completed_on = completed_on or date.today()
    for review in data.get("reviews", []):
        if review.get("topic") == topic and review.get("interval_days") == interval_days:
            if review.get("status") == "done":
                return
            try:
                due_date = date.fromisoformat(review["due"])
            except (KeyError, TypeError, ValueError) as exc:
                raise ValueError("Review has an invalid due date.") from exc
            if completed_on < due_date:
                raise ValueError(f"Review is not due until {due_date.isoformat()}.")
            review["status"] = "done"
            review["completed_on"] = completed_on.isoformat()
            return
    raise ValueError("No matching spaced review was found.")


def scorecard_average(data: dict[str, Any]) -> float | None:
    values = [
        value
        for value in data.get("scorecard", {}).values()
        if type(value) is int and 1 <= value <= 5
    ]
    return round(sum(values) / len(values), 1) if values else None

r"""
AXIOM AI Tutor — Main Streamlit Application (Hinglish + Carrom & Kudos Edition)
================================================================================
Run karne ka command:
    .\.venv\Scripts\python.exe -m streamlit run tutor\app.py --server.port 8501

Architecture Overview (Yeh file kaise kaam karti hai):
1. Page Config & CSS Injection: `theme.css` load karke Carrom Board + Kudos styling lagata hai.
2. Gamification Init: `progress.json` se user ka XP, Carrom Coins, Kudos aur Badges load karta hai.
3. Sidebar Navigation: learning modules, annual curriculum, Learning Intelligence, notes, interview prep, and code viewer.
4. Topic Renderer: Har module ko 4 tabs mein dikhata hai, aur Quizzes ko 3 difficulty tiers
   (Medium ⚪, Hard ⚫, Expert 🔴) mein divide karta hai.
5. Behind-The-Scenes Code Viewer: User ko app ka commented source code UI ke andar hi dikhata hai!
"""

import os
import sys
import json
import datetime
from datetime import date
import streamlit as st

# Local `tutor/` folder ko sys.path mein add kar rahe hain taaki relative module imports clean chalein
sys.path.insert(0, os.path.dirname(__file__))

# ── 1. Page Config (Browser tab title, icon aur wide layout set karta hai) ──
st.set_page_config(
    page_title="AXIOM Carrom AI Tutor (Hinglish)",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── 2. Carrom & Kudos Light Theme CSS Load Karo ──────────────────────────────
CSS_PATH = os.path.join(os.path.dirname(__file__), "assets", "theme.css")
with open(CSS_PATH, encoding="utf-8") as f:
    st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

# ── 3. Components & Content Modules Import Karo ──────────────────────────────
from components.gamification import (
    init,
    get_level,
    xp_progress_html,
    carrom_board_html,
    BADGES,
    TOTAL_MODULES,
    mark_topic_complete,
    add_xp,
    give_kudos,
    record_lesson_read,
)
from components.ui import (
    axiom_says,
    section_header,
    tip_box,
    warning_box,
    success_box,
    kudos_box,
    code_example,
    quiz_widget,
    progress_sidebar,
    card,
)
from content import (
    python_core,
    async_python,
    cloud_architecture,
    system_design,
    prompt_context_harness,
)
from content.topics import ALL_TOPICS
from diagnostic_quiz import (
    DIAGNOSTIC_BANK,
    LEVEL_BEGINNER,
    LEVEL_INTERMEDIATE,
    REFRESHER_COURSES,
    evaluate_diagnostic,
    load_results as load_diagnostic_results,
    save_results as save_diagnostic_results,
)
from sql_refresher_page import render_sql_refresher_page
from deep_learning import (
    DEEP_STUDY_STEPS,
    build_deep_lesson,
    build_handwritten_notes,
    build_step_quizzes,
    count_deep_words,
)
from conversation_coach import render as render_conversation_coach
from conversation_coach import build_lesson_prompt, save_lesson_conversation
from daily_learning import (
    EVIDENCE_TASK_XP,
    FOCUS_BY_ID,
    FOCUS_SEQUENCE,
    TASK_STATUSES,
    ensure_daily_plan,
    load_data as load_daily_data,
    record_mistake,
    save_data as save_daily_data,
    set_daily_focus,
    set_session_length,
    update_task,
    weekly_report,
)
from cme295_pathway import (
    UNITS as CME295_UNITS,
    load_progress as load_cme295_progress,
    save_progress as save_cme295_progress,
)
from learning_intelligence import (
    AREAS,
    MASTERY_LEVELS,
    complete_review,
    due_reviews,
    load_data,
    record_evidence,
    save_data,
    scorecard_average,
)
from ai_tools_academy import (
    COURSIV_GUIDES,
    DAILY_PLAN,
    TOOLS as AI_ACADEMY_TOOLS,
    load_progress as load_ai_academy_progress,
    save_progress as save_ai_academy_progress,
)
from career_library import (
    BOOKS,
    TOOL_CATEGORIES,
    load_progress as load_career_progress,
    save_progress as save_career_progress,
)
from curriculum_catalog import CORE_MODULES, LEARNING_PATHS, NAV_OPTIONS
from story_library import (
    TRACKS as STORY_TRACKS,
    all_chapters as all_story_chapters,
    load_progress as load_story_progress,
    save_progress as save_story_progress,
)
from sql_foundations import (
    CHAPTERS as SQL_CHAPTERS,
    DIAGNOSTIC as SQL_DIAGNOSTIC,
    load_progress as load_sql_progress,
    run_query as run_sql_query,
    save_progress as save_sql_progress,
)


def render_deep_study(
    subject: str,
    title: str,
    sections: dict[str, str],
    key_prefix: str,
) -> None:
    """Render handwritten-style notes, recall prompts and step-level quizzes."""
    st.caption(
        f"Approximately {count_deep_words(sections):,} words · "
        "27 recall checks · write-your-own-explanation prompts"
    )
    st.download_button(
        "⬇️ Download handwritten deep-dive notes",
        data=build_handwritten_notes(subject, title, sections),
        file_name=f"{title.lower().replace(' ', '-').replace('/', '-')}-deep-notes.md",
        mime="text/markdown",
        key=f"{key_prefix}_download_deep_notes",
        use_container_width=True,
    )

    tabs = st.tabs([step_title for _, step_title in DEEP_STUDY_STEPS])
    for tab, (step_key, step_title) in zip(tabs, DEEP_STUDY_STEPS):
        with tab:
            st.markdown(f"### ✍️ Handwritten deep note · {step_title}")
            st.markdown(sections[step_key])
            st.text_area(
                "Rewrite this step in your own words (close the note first)",
                key=f"{key_prefix}_{step_key}_own_note",
                height=180,
                max_chars=5000,
                placeholder=(
                    "Write the mechanism, one example, one assumption, "
                    "and one failure case in your own words."
                ),
            )

            st.markdown("#### 3-question recall checkpoint")
            for index, quiz in enumerate(build_step_quizzes(subject, title, step_key), 1):
                st.write(f"**Recall {index}.** {quiz['question']}")
                answer = st.radio(
                    f"Choose an answer for {step_title.lower()} recall {index}",
                    quiz["options"],
                    index=None,
                    key=f"{key_prefix}_{step_key}_quiz_{index}",
                )
                if st.button(
                    f"Check recall {index}",
                    key=f"{key_prefix}_{step_key}_check_{index}",
                ):
                    if answer is None:
                        st.warning("Choose an answer before checking.")
                    elif answer == quiz["options"][quiz["answer"]]:
                        st.success(quiz["why"])
                    else:
                        st.error("Not yet. Review the handwritten note and try the recall.")
                        st.info(quiz["why"])

# ── 4. Session State & Daily Login Bonus Initialize Karo ─────────────────────
init()

# ── 5. Sidebar Scoreboard & Navigation Menu ──────────────────────────────────
progress_sidebar()

with st.sidebar:
    st.markdown("---")
    st.markdown("### 🗺️ Kahan Chalna Hai?")
    # Dashboard card click se aaya navigation target selectbox render hone se pehle apply karte hain
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = NAV_OPTIONS[0]
    elif (
        st.session_state.nav_page == "🏠 Dashboard (Carrom Board)"
        and not st.session_state.get("daily_landing_migrated", False)
    ):
        st.session_state.nav_page = NAV_OPTIONS[0]
    elif st.session_state.nav_page == "📖 6-Month Story Curriculum":
        st.session_state.nav_page = "📖 2027 Story Curriculum"
    st.session_state.daily_landing_migrated = True
    if "pending_nav" in st.session_state:
        target_nav = st.session_state.pop("pending_nav")
        if target_nav == "📖 6-Month Story Curriculum":
            target_nav = "📖 2027 Story Curriculum"
        if target_nav in NAV_OPTIONS:
            st.session_state.nav_page = target_nav

    page = st.selectbox("Select module:", NAV_OPTIONS, key="nav_page", label_visibility="collapsed")
    st.markdown("---")
    st.markdown(
        '<div style="color:#78350f;font-size:12px;font-weight:800;text-align:center;">AXIOM v3.0 · Hinglish Carrom Edition<br>2027 Banking Analytics → Enterprise AI Plan</div>',
        unsafe_allow_html=True,
    )


def render_daily_command_centre():
    """Render the evidence-based daily learning plan and review dashboard."""
    today = date.today()
    tomorrow = today + datetime.timedelta(days=1)
    st.info(
        f"📅 Official Week 1 starts **tomorrow, {tomorrow:%A, %d %B %Y}**. "
        "Build proof before polishing a CV; the goal is usable evidence, not rushed claims."
    )
    try:
        daily_data = load_daily_data()
    except ValueError as exc:
        st.error(f"Daily learning data could not be loaded: {exc}")
        st.info("Resolve or restore the local daily learning file, then reload this page.")
        return

    due_topics = []
    weak_topics = []
    learning_data = None
    try:
        learning_data = load_data()
        due_topics = list(dict.fromkeys(
            review["topic"] for review in due_reviews(learning_data)
        ))
        weak_topics = [
            area for area, entry in sorted(
                learning_data["topics"].items(),
                key=lambda item: (item[1]["level"], item[0]),
            )
            if entry["level"] <= 2
        ]
    except ValueError as exc:
        st.warning(
            "Learning Intelligence could not be used for due-review or weak-topic "
            f"prioritization: {exc}"
        )

    day_key = today.isoformat()
    previous_plan = daily_data["days"].get(day_key)
    plan = ensure_daily_plan(daily_data, today, due_topics, weak_topics)
    if previous_plan is not plan:
        save_daily_data(daily_data)
    focus = FOCUS_BY_ID[plan["focus_id"]]

    day_number = st.session_state.gdata.get("sessions", 1)
    if type(day_number) is not int or day_number < 1:
        day_number = 1
    st.markdown(
        f"""
<section class="dashboard-hero">
  <div class="dashboard-hero__eyebrow">AXIOM · STUDY DAY {day_number} · {today:%A, %d %B %Y}</div>
  <h1>Daily Command Centre</h1>
  <p>{focus['mission']} · {focus['area']}</p>
</section>
""",
        unsafe_allow_html=True,
    )
    st.markdown(f"**Why this matters:** {focus['why']}")
    st.caption(plan["reason"])

    duration_key = f"daily_duration_{day_key}"
    if duration_key not in st.session_state:
        st.session_state[duration_key] = plan["session_minutes"]

    def save_duration_selection():
        try:
            set_session_length(daily_data, st.session_state[duration_key], today)
            save_daily_data(daily_data)
            st.session_state.pop("daily_plan_error", None)
        except ValueError as exc:
            st.session_state["daily_plan_error"] = str(exc)
            st.session_state[duration_key] = plan["session_minutes"]

    task_has_started = any(
        task["status"] != "not_started"
        or task["actual_minutes"] is not None
        or task["evidence"]
        or task["notes"]
        for task in plan["tasks"]
    )
    has_carryover = any(task.get("carryover_from") for task in plan["tasks"])
    focus_key = f"daily_focus_{day_key}"
    if focus_key not in st.session_state:
        st.session_state[focus_key] = plan["focus_id"]

    def save_focus_selection():
        try:
            set_daily_focus(daily_data, st.session_state[focus_key], today)
            save_daily_data(daily_data)
            st.session_state.pop("daily_plan_error", None)
        except ValueError as exc:
            st.session_state["daily_plan_error"] = str(exc)
            st.session_state[focus_key] = plan["focus_id"]

    settings_left, settings_right = st.columns(2)
    settings_left.selectbox(
        "Available study time",
        options=[20, 30, 60],
        format_func=lambda value: {
            20: "20 min · Minimum win",
            30: "30 min · Focus session",
            60: "60 min · Full routine",
        }[value],
        key=duration_key,
        on_change=save_duration_selection,
    )
    settings_right.selectbox(
        "Today's focus",
        options=[item["id"] for item in FOCUS_SEQUENCE],
        format_func=lambda key: (
            f"{FOCUS_BY_ID[key]['area']} · {FOCUS_BY_ID[key]['mission']}"
        ),
        key=focus_key,
        disabled=task_has_started or has_carryover,
        on_change=save_focus_selection,
    )
    if st.session_state.get("daily_plan_error"):
        st.warning(st.session_state["daily_plan_error"])
    if has_carryover:
        st.info(
            "One priority item is carried into today's routine. The planner keeps the "
            "selected session length instead of adding missed work on top."
        )

    completed_count = sum(task["status"] == "completed" for task in plan["tasks"])
    actual_minutes = sum(task["actual_minutes"] or 0 for task in plan["tasks"])
    due_count = len(due_topics)
    metric_a, metric_b, metric_c, metric_d = st.columns(4)
    metric_a.metric("Tasks evidenced", f"{completed_count}/{len(plan['tasks'])}")
    metric_b.metric("Planned time", f"{plan['session_minutes']} min")
    metric_c.metric("Time logged", f"{actual_minutes} min")
    metric_d.metric("Reviews due", due_count)
    st.progress(
        completed_count / len(plan["tasks"]),
        text=f"{completed_count} of {len(plan['tasks'])} tasks completed with evidence",
    )
    if due_topics:
        st.caption("Due review included in today's recall block: " + ", ".join(due_topics))

    today_tab, week_tab, mistakes_tab = st.tabs(
        ["🛰️ Today's plan", "📊 Weekly debrief", "🧠 Mistake notebook"]
    )
    with today_tab:
        st.markdown(
            f"**Mission:** {focus['mission']}  ·  **Curriculum module:** {focus['module']}"
        )
        if focus["id"] == "sql_analytics":
            sql_lesson_col, sql_refresher_col, sql_foundations_col = st.columns(3)
            if sql_lesson_col.button(
                "Open SQL Advanced lessons →",
                key="daily_open_focus_module",
            ):
                st.session_state.pending_nav = focus["navigation"]
                st.rerun()
            if sql_refresher_col.button(
                "Open SQL Refresher →",
                key="daily_open_sql_refresher",
            ):
                st.session_state.pending_nav = "🔄 SQL Refresher"
                st.rerun()
            if sql_foundations_col.button(
                "Open SQL Foundations →",
                key="daily_open_sql_foundations",
            ):
                st.session_state.pending_nav = "🧭 SQL Foundations"
                st.rerun()
        elif st.button(
            f"Open {focus['module']} lessons →",
            key="daily_open_focus_module",
        ):
            st.session_state.pending_nav = focus["navigation"]
            st.rerun()

        # ── No-Typing Diagnostic Questionnaire & Auto Beginner Refresher ──
        diag_questions = DIAGNOSTIC_BANK.get(focus["id"], [])
        if diag_questions:
            diag_store = {"schema_version": 1, "results": {}}
            try:
                diag_store = load_diagnostic_results()
            except ValueError as exc:
                st.warning(f"Diagnostic history could not be loaded: {exc}")

            st.markdown("---")
            st.subheader(f"🧪 Quick Level Check: {focus['area']}")
            st.caption(
                "No typing needed — answer these quick multiple-choice questions and AXIOM will judge your level. "
                "If you score below 50% (Beginner), a refresher course unlocks automatically right below."
            )

            with st.form(f"diag_form_{focus['id']}"):
                chosen_map = {}
                for idx, item in enumerate(diag_questions, start=1):
                    choice = st.radio(
                        f"**Q{idx}. {item['q']}**",
                        options=list(range(len(item["options"]))),
                        format_func=lambda opt_i, opts=item["options"]: opts[opt_i],
                        index=None,
                        key=f"diag_q_{focus['id']}_{item['id']}",
                    )
                    if choice is not None:
                        chosen_map[item["id"]] = choice
                diag_submitted = st.form_submit_button(
                    "Judge my level →",
                    type="primary",
                )

            if diag_submitted:
                if len(chosen_map) < len(diag_questions):
                    st.warning("Please select an answer for every question before judging your level.")
                else:
                    verdict = evaluate_diagnostic(focus["id"], chosen_map)
                    diag_store.setdefault("results", {})[focus["id"]] = verdict
                    save_diagnostic_results(diag_store)
                    st.session_state[f"diag_verdict_{focus['id']}"] = verdict

            verdict = st.session_state.get(f"diag_verdict_{focus['id']}") or diag_store.get("results", {}).get(focus["id"])
            if verdict:
                lvl = verdict["level"]
                score_line = f"**Judged Level: {lvl}** ({verdict['correct']}/{verdict['total']} · {verdict['pct']}%)"
                if lvl == LEVEL_BEGINNER:
                    st.error(f"🌱 {score_line} — {verdict['summary']}")
                elif lvl == LEVEL_INTERMEDIATE:
                    st.warning(f"🛠️ {score_line} — {verdict['summary']}")
                else:
                    st.success(f"🚀 {score_line} — {verdict['summary']}")

                if verdict.get("missed"):
                    with st.expander(f"Review missed questions ({len(verdict['missed'])})", expanded=(lvl == LEVEL_BEGINNER)):
                        for m in verdict["missed"]:
                            st.markdown(f"- **{m['q']}**\n  - ✅ Correct: *{m['correct_option']}*\n  - 💡 {m['explanation']}")

                if verdict.get("needs_refresher") and focus["id"] in REFRESHER_COURSES:
                    ref = REFRESHER_COURSES[focus["id"]]
                    with st.expander(f"📘 Beginner Refresher Course: {ref['title']}", expanded=True):
                        st.info(ref["mental_model"])
                        for mod_title, mod_body in ref["modules"]:
                            st.markdown(f"**{mod_title}:** {mod_body}")
                        st.code(ref["snippet"])
                        st.warning(f"**Common pitfall to avoid:** {ref['avoid']}")
                        if st.button(
                            f"Open full {focus['module']} module →",
                            key=f"refresher_open_{focus['id']}",
                        ):
                            st.session_state.pending_nav = focus["navigation"]
                            st.rerun()
                        if focus["id"] == "sql_analytics":
                            if st.button(
                                "Open dedicated 🔄 SQL Refresher page →",
                                key="refresher_open_sql_refresher_page",
                            ):
                                st.session_state.pending_nav = "🔄 SQL Refresher"
                                st.rerun()

        st.markdown("---")
        with st.expander("📝 Today's 5-task routine & evidence", expanded=True):
            status_labels = {
                "not_started": "Not started",
                "in_progress": "In progress",
                "completed": "Completed",
                "skipped": "Skipped",
            }
            status_options = list(TASK_STATUSES)
            for task in plan["tasks"]:
                with st.container(border=True):
                    task_left, task_right = st.columns([5, 1])
                    task_left.markdown(f"#### {task['title']}")
                    task_right.caption(
                        f"{task['planned_minutes']} min · {status_labels[task['status']]}"
                    )
                    st.write(task["instructions"])
                    st.caption("Evidence to record: " + task["expected_evidence"])
                    if task["status"] == "completed":
                        st.success(
                            f"Completed {task['completed_on']} · "
                            f"{task['actual_minutes']} minutes logged."
                        )
                        st.caption("Evidence: " + task["evidence"])
                        if task["notes"]:
                            st.caption("Notes: " + task["notes"])
                        continue
                    with st.form(f"daily_task_{day_key}_{task['id']}"):
                        status = st.selectbox(
                            "Task status",
                            options=status_options,
                            index=status_options.index(task["status"]),
                            format_func=lambda value: status_labels[value],
                            key=f"daily_status_{day_key}_{task['id']}",
                        )
                        actual = st.number_input(
                            "Actual minutes",
                            min_value=0,
                            max_value=600,
                            value=task["actual_minutes"] or 0,
                            step=1,
                            key=f"daily_actual_{day_key}_{task['id']}",
                        )
                        evidence = st.text_area(
                            "Learning evidence (required to complete)",
                            value=task["evidence"],
                            max_chars=4000,
                            height=90,
                            key=f"daily_evidence_{day_key}_{task['id']}",
                        )
                        notes = st.text_area(
                            "Notes / questions",
                            value=task["notes"],
                            max_chars=4000,
                            height=70,
                            key=f"daily_notes_{day_key}_{task['id']}",
                        )
                        score = None
                        if task["id"] == "assessment":
                            score_options = [None, *range(101)]
                            current_score = task["assessment_score"]
                            score = st.selectbox(
                                "Self-assessed score (0-100)",
                                options=score_options,
                                index=score_options.index(current_score),
                                format_func=lambda value: (
                                    "Not scored" if value is None else f"{value}%"
                                ),
                                key=f"daily_score_{day_key}",
                            )
                            st.caption(
                                "This score is learner-entered; AXIOM does not automatically "
                                "grade the written answer."
                            )
                        elif task["id"] == "coding":
                            st.caption(
                                "This form stores your evidence; AXIOM does not execute or "
                                "validate the submitted code."
                            )
                        submitted = st.form_submit_button("Save task update")
                    if submitted:
                        try:
                            result = update_task(
                                daily_data,
                                today,
                                task["id"],
                                status,
                                int(actual),
                                evidence,
                                notes,
                                score,
                            )
                            save_daily_data(daily_data)
                            if result["completed_now"]:
                                add_xp(
                                    EVIDENCE_TASK_XP,
                                    f"Evidence recorded: {task['title']}",
                                )
                            if result["day_completed_now"]:
                                give_kudos(
                                    "Daily mission completed with evidence.",
                                    count=1,
                                )
                            st.rerun()
                        except ValueError as exc:
                            st.error(str(exc))

    with week_tab:
        report = weekly_report(daily_data, today)
        st.markdown("### 🗓️ Weekend-heavy Week 1 plan")
        schedule = [
            ("Friday", tomorrow, "90 min", "Deep notes + 27 recall checks"),
            ("Saturday", tomorrow + datetime.timedelta(days=1), "3 hours", "Build lab + portfolio artifact"),
            ("Sunday", tomorrow + datetime.timedelta(days=2), "3 hours", "Mock conversation + interview teach-back"),
        ]
        schedule_columns = st.columns(3)
        for column, (day_name, plan_date, duration, work) in zip(schedule_columns, schedule):
            with column:
                st.markdown(f"**{day_name} · {plan_date:%d %b}**")
                st.caption(duration)
                st.write(work)
        st.success(
            "Career signal: teams are hiring for people who can explain, test, secure, "
            "and operate AI/data systems. A visible portfolio and honest evidence matter "
            "more than a list of completed videos."
        )
        report_a, report_b, report_c, report_d = st.columns(4)
        report_a.metric(
            "Sessions completed",
            f"{report['completed_sessions']}/{report['planned_sessions']}",
        )
        report_b.metric(
            "Study time",
            f"{report['actual_minutes']}/{report['planned_minutes']} min",
        )
        report_c.metric("Tasks completed", report["completed_tasks"])
        report_d.metric(
            "Self-assessed average",
            f"{report['average_assessment']}%"
            if report["average_assessment"] is not None
            else "Not assessed",
        )
        st.caption(f"Rolling seven days · {report['week_start']} to {report['week_end']}")
        if learning_data:
            week_artifacts = [
                item for item in learning_data["weekly_artifacts"]
                if report["week_start"] <= item.get("date", "") <= report["week_end"]
            ]
            st.metric("Weekly artifacts logged", len(week_artifacts))
        if report["strong_topics"]:
            st.success(
                "Strong recent assessment areas: "
                + ", ".join(FOCUS_BY_ID[item]["area"] for item in report["strong_topics"])
            )
        if report["weak_topics"]:
            st.info(
                "Revisit after a score below 70%: "
                + ", ".join(FOCUS_BY_ID[item]["area"] for item in report["weak_topics"])
            )
        for day_key in sorted(daily_data["days"], reverse=True):
            if not report["week_start"] <= day_key <= report["week_end"]:
                continue
            prior_plan = daily_data["days"][day_key]
            with st.expander(
                f"{day_key} · {FOCUS_BY_ID[prior_plan['focus_id']]['area']} · "
                f"{sum(task['status'] == 'completed' for task in prior_plan['tasks'])}/"
                f"{len(prior_plan['tasks'])} tasks evidenced"
            ):
                for task in prior_plan["tasks"]:
                    st.caption(
                        f"{status_labels[task['status']]} · {task['title']} · "
                        f"{task['actual_minutes'] or 0} min"
                    )
                    if task["evidence"]:
                        st.write(task["evidence"])

    with mistakes_tab:
        st.caption(
            "Record a specific mistake and its correction. The planner will bring the "
            "most recent mistake back as a future focus."
        )
        with st.form("daily_mistake_form"):
            mistake_focus = st.selectbox(
                "Topic",
                options=[item["id"] for item in FOCUS_SEQUENCE],
                format_func=lambda key: FOCUS_BY_ID[key]["area"],
            )
            mistake_prompt = st.text_input("Question or problem")
            mistake_attempt = st.text_area("What did you try or believe?")
            mistake_correction = st.text_area("Correct explanation / next approach")
            mistake_submitted = st.form_submit_button("Save mistake")
        if mistake_submitted:
            try:
                record_mistake(
                    daily_data,
                    mistake_focus,
                    mistake_prompt,
                    mistake_attempt,
                    mistake_correction,
                    today,
                )
                save_daily_data(daily_data)
                st.success("Mistake and correction saved locally.")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))
        if not daily_data["mistakes"]:
            st.info("No mistakes recorded yet. Log one when an attempt exposes a gap.")
        for mistake in daily_data["mistakes"][:8]:
            with st.expander(
                f"{mistake['date']} · {FOCUS_BY_ID[mistake['focus_id']]['area']} · "
                f"{mistake['prompt'][:90]}"
            ):
                st.markdown(f"**Attempt:** {mistake['attempt']}")
                st.markdown(f"**Correction:** {mistake['correction']}")
        st.caption(
            "Daily plans, notes, and mistake entries are stored locally in a Git-ignored file. "
            "Use synthetic or explicitly authorized data only."
        )


# ═══════════════════════════════════════════════════════════════════════
# 1. DASHBOARD (CARROM ARENA + MODULE GRID + VANI READINESS)
# ═══════════════════════════════════════════════════════════════════════

def render_dashboard():
    """Render the study dashboard, module index, and annual Meridian Relay roadmap."""
    d = st.session_state.gdata
    study_day = d.get("sessions", 1)
    if type(study_day) is not int or study_day < 1:
        study_day = 1

    st.markdown(
        f"""
<section class="dashboard-hero">
  <div class="dashboard-hero__eyebrow">AXIOM · STUDY DAY {study_day} · THE MERIDIAN RELAY CAMPAIGN</div>
  <h1>Build the skills to lead AI systems.</h1>
  <p>A twelve-month mission through banking analytics, software engineering, and production AI.</p>
  <div class="dashboard-hero__footer"><span>LEARN</span><i></i><span>BUILD</span><i></i><span>TEST</span><i></i><span>LEAD</span></div>
</section>
""",
        unsafe_allow_html=True,
    )

    xp = d.get("xp", 0)
    _, lvl_name, _ = get_level(xp)
    done = d.get("completed_topics", [])

    # Keep the primary score strip compact; the scoreboard below carries Kudos detail.
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("⚡ Total XP", xp)
    c2.metric("🎖️ Carrom Rank", lvl_name.split(" ", 1)[1] if " " in lvl_name else lvl_name)
    c3.metric("✅ Modules Pocketed", f"{len(done)}/{TOTAL_MODULES}")
    c4.metric("🔥 Striker Streak", d.get("quiz_streak", 0))

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(xp_progress_html(xp), unsafe_allow_html=True)

    # Visual Carrom Board Scoreboard (White, Black, Red Queen + Kudos)
    st.markdown(carrom_board_html(d), unsafe_allow_html=True)

    sessions = d.get("sessions", 1)
    if sessions <= 1:
        mission_message = (
            "The Meridian Relay is losing trust. Mira Sen's risk ledger shows two totals, Dev Rao suspects "
            "a retry loop, and Sera Voss will not approve a fix without evidence. Join the crew: trace the data, "
            "build the system, test its failure modes, and brief the council."
        )
    else:
        mission_message = (
            f"Transmission restored, Captain. Your rank is {lvl_name} ({xp} XP, "
            f"{d.get('kudos_count', 0)} Kudos). Continue the Meridian Relay campaign; turn each chapter "
            "into tested evidence you can defend in an interview."
        )
    st.markdown(
        f"""
<section class="mission-brief">
  <div class="mission-brief__eyebrow">MERIDIAN RELAY · FLIGHT BRIEFING</div>
  <h3>The numbers disagree. The crew needs your call.</h3>
  <p>{mission_message}</p>
  <div class="mission-brief__footer">LEARN · BUILD · TEST · DEFEND</div>
</section>""",
        unsafe_allow_html=True,
    )

    # Keep activity progress distinct from interview readiness.
    readiness_pct = int(100 * len(done) / TOTAL_MODULES)
    kudos_box(
        f"<b>Module exposure: {readiness_pct}%</b> ({len(done)}/{TOTAL_MODULES} modules complete). "
        "This is a study-progress indicator, not an interview-readiness guarantee. Readiness comes from "
        "the weekly builds, tests, system-design walkthroughs, and mock interviews in the curriculum."
    )

    st.markdown("---")
    section_header(
        "📚",
        f"Core Engineering Modules ({TOTAL_MODULES})",
        "Train the skills the Meridian Relay crew needs; use the curriculum for weekly sequencing and proof.",
    )

    # Modules are the subject index; the story curriculum provides the learning sequence.
    cols = st.columns(4)
    for i, (em, ttl, desc, col, key, nav_target) in enumerate(CORE_MODULES):
        with cols[i % 4]:
            card(em, ttl, desc, col, done=(key in done))
            if st.button(f"{em} {ttl} Kholo →", key=f"dash_open_{key}", width="stretch"):
                st.session_state.pending_nav = nav_target
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    section_header(
        "🧭",
        f"More courses & learning paths ({len(LEARNING_PATHS)})",
        "Specialized courses, refreshers, and practice hubs added to AXIOM.",
    )
    path_cols = st.columns(3)
    for index, (emoji, title, description, color, nav_target) in enumerate(LEARNING_PATHS):
        with path_cols[index % 3]:
            card(emoji, title, description, color)
            if st.button(
                f"Open {title} →",
                key=f"dash_path_{index}",
                width="stretch",
            ):
                st.session_state.pending_nav = nav_target
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)
    section_header("🗓️", "The Meridian Relay: twelve monthly missions", "Each mission adds a capability to a fictional interstellar banking and logistics network.")
    plan = [
        ("Jan", "The ledger beacon is lying", "Advanced SQL, data modeling, KPI definitions, and banking cases.", "#10b981"),
        ("Feb", "The console repeats commands", "Python internals, testing, APIs, idempotency, and software engineering.", "#0ea5e9"),
        ("Mar", "Cargo vanishes in transit", "PySpark, Spark, Fabric/Azure, ETL, plus CS336 and PyTorch foundations.", "#8b5cf6"),
        ("Apr", "The false-alarm nebula", "Statistics, classical ML, evaluation, and practical banking use cases.", "#f59e0b"),
        ("May", "Decode the language core", "PyTorch, NLP, Transformers, Hugging Face, tokenization, and CS336.", "#ef4444"),
        ("Jun", "Open the policy archive", "Prompt/context/harness engineering, RAG, vectors, and an HR AI prototype.", "#be123c"),
        ("Jul", "Dispatch the autonomous scout", "Agent fundamentals, tool calling, state, limits, and LangGraph.", "#10b981"),
        ("Aug", "Bridge the protocol stars", "MCP, approvals, authentication, read-only tools, and audit trails.", "#0ea5e9"),
        ("Sep", "Face the review council", "Evaluation, LLMOps, observability, governance, and system architecture.", "#8b5cf6"),
        ("Oct", "Redesign the relay", "Distributed systems, AI architecture, reliability, security, and cost.", "#f59e0b"),
        ("Nov", "Take command", "BI, banking use cases, stakeholder stories, mentoring, and portfolio.", "#ef4444"),
        ("Dec", "Defend the frontier", "Mock interviews, CV/GitHub, polished demos, and role-market research.", "#be123c"),
    ]
    mcols = st.columns(3)
    for i, (m, stage_title, topics, col) in enumerate(plan):
        with mcols[i % 3]:
            st.markdown(
                f"""
<div style="background:#ffffff;border:1.5px solid #e7dcc8;border-top:4px solid {col};border-radius:14px;
     padding:16px;margin:6px 0;box-shadow:0 2px 10px rgba(120,53,15,0.04);">
  <div style="color:{col};font-weight:900;font-size:0.95rem;">{m}: {stage_title}</div>
  <div style="color:#64748b;font-size:0.84rem;margin-top:4px;line-height:1.45;">{topics}</div>
</div>""",
                unsafe_allow_html=True,
            )

    if st.button("📖 Open the full 2027 story curriculum", type="primary"):
        st.session_state.pending_nav = "📖 2027 Story Curriculum"
        st.rerun()


# ═══════════════════════════════════════════════════════════════════════
# 2. TOPIC PAGE RENDERER (4 TABS + 3 QUIZ DIFFICULTY SECTIONS)
# ═══════════════════════════════════════════════════════════════════════

def render_topic_page(topic_data: dict, module=None):
    """
    Kisi bhi curriculum module ko 4 interactive tabs mein render karta hai:
    - Tab 1: Lessons & Code Labs
    - Tab 2: Quizzes split into 3 Carrom Sections -> Medium ⚪, Hard ⚫, Expert 🔴
    - Tab 3: Free Video Courses & eBooks
    - Tab 4: Architect Deep-Dive Extracts
    """
    if module:
        key = module.TOPIC_KEY
        emoji = module.EMOJI
        color = module.COLOR
        title = module.TITLE
        subtitle = module.SUBTITLE
        lessons = getattr(module, "LESSONS", [])
        quizzes = getattr(module, "QUIZZES", [])
        youtube = getattr(module, "YOUTUBE_RESOURCES", [])
        ebooks = getattr(module, "EBOOK_RESOURCES", [])
        extract = getattr(module, "ARCHITECT_EXTRACT", "")
    else:
        key = topic_data["TOPIC_KEY"]
        emoji = topic_data["EMOJI"]
        color = topic_data["COLOR"]
        title = topic_data["TITLE"]
        subtitle = topic_data["SUBTITLE"]
        lessons = topic_data.get("LESSONS", [])
        quizzes = topic_data.get("QUIZZES", [])
        youtube = topic_data.get("YOUTUBE_RESOURCES", [])
        ebooks = topic_data.get("EBOOK_RESOURCES", [])
        extract = topic_data.get("ARCHITECT_EXTRACT", "")

    done = st.session_state.gdata.get("completed_topics", [])
    is_done = key in done

    career_signals = {
        "sql": "SQL accuracy is an enterprise career skill: wrong grain and joins create wrong decisions.",
        "system_design": "System Design separates strong engineers from senior candidates: requirements, trade-offs, and failure recovery.",
        "python_core": "Python depth is a hiring filter: contracts, edge cases, tests and clear failure behaviour.",
        "ml": "ML candidates stand out by defining leakage, thresholds, slices and production monitoring.",
        "rag": "RAG is a production system: retrieval quality, ACLs, citations and abstention decide trust.",
        "llm": "Transformer and LLM knowledge is more valuable when you can trace internals and defend trade-offs.",
        "pyspark": "PySpark depth matters in hiring: physical plans, shuffle, skew and measurable output checks.",
        "fabric": "Fabric/Azure candidates win when they connect storage, compute, security and ownership.",
        "guardrails": "Guardrails are a production skill: verify policy, tool risk, data boundaries and observability.",
    }

    if st.button("← Dashboard par Wapas", key=f"back_dash_{key}"):
        st.session_state.pending_nav = "🏠 Dashboard (Carrom Board)"
        st.rerun()

    # Header Banner
    st.markdown(
        f"""
<div style="
  background:#ffffff;
  border:1.5px solid #e7dcc8;
  border-left:6px solid {color};
  border-radius:16px;
  padding:20px 24px;margin-bottom:18px;
  box-shadow:0 4px 18px rgba(120,53,15,0.05);
">
  <div style="display:flex;align-items:center;gap:12px;">
    <div style="font-size:2.4rem;">{emoji}</div>
    <div>
      <div style="font-size:1.6rem;font-weight:900;color:#0f172a;letter-spacing:-0.5px;">{title}</div>
      <div style="color:#64748b;font-size:0.95rem;font-weight:600;">{subtitle}</div>
    </div>
  </div>
  {'<div style="margin-top:10px;"><span class="badge badge-green">✓ MODULE POCKETED (COMPLETE)</span></div>' if is_done else ''}
</div>""",
        unsafe_allow_html=True,
    )

    if key in career_signals:
        st.markdown(
            f'<div class="career-signal"><strong>🎯 Career proof:</strong> '
            f'{career_signals[key]}</div>',
            unsafe_allow_html=True,
        )

    if key == "system_design":
        st.markdown("### Beginner-first 10-lesson route")
        route_columns = st.columns(5)
        for index, lesson in enumerate(lessons):
            with route_columns[index % 5]:
                st.markdown(
                    f"**{index + 1}. {lesson['title']}**"
                )
        st.caption(
            "Start at lesson 1. Complete the notes, worked example, lab, "
            "3 recall checks per step, and the lesson conversation."
        )

    tab_labels = [
        "🧠 Deep Learning Mode",
        "📖 Lessons & Code Labs",
        "🗣️ Lesson Conversation",
        "🎯 Quizzes (Medium / Hard / Expert)",
        "🎥 Free Courses & eBooks",
        "🏛️ Architect Deep-Dive",
    ]
    t_deep, t1, t_conv, t2, t3, t4 = st.tabs(tab_labels)

    # ── DEFAULT TAB: DEEP LEARNING MODE ──
    with t_deep:
        st.markdown("### Textbook treatment · first principles → derivation → implementation → architecture")
        st.info("A lesson is not mastered by reading a summary. Work through the mechanism, trace an example, test edge cases, and defend the design.")
        if lessons:
            deep_titles = [f"{i+1}. {item['title']}" for i, item in enumerate(lessons)]
            deep_choice = st.selectbox("Choose a lesson for deep study", deep_titles, key=f"deep_lesson_select_{key}")
            deep_index = deep_titles.index(deep_choice)
            deep_item = lessons[deep_index]
            deep = build_deep_lesson(
                key, deep_item.get("title", "Lesson"), deep_item.get("content", ""),
                deep_item.get("code", ""), deep_item.get("worked", ""),
                deep_item.get("lab", ""), deep_item.get("interview", ""),
                deep_item.get("quiz", {}),
            )
            render_deep_study(
                key,
                deep_item.get("title", "Lesson"),
                deep,
                f"topic_{key}_{deep_item.get('id', deep_index)}",
            )
        else:
            st.info("This module has no lessons yet.")

    # ── TAB 1: LESSONS ──
    with t1:
        if not lessons:
            st.info("🚧 Is module ke lessons update ho rahe hain.")
        for i, lesson in enumerate(lessons):
            with st.expander(f"📖 Lesson {i+1}: {lesson['title']}  (+{lesson['xp']} XP)", expanded=(i == 0)):
                lesson_key = f"{key}:{lesson['id']}"
                completed_lessons = st.session_state.gdata.setdefault("completed_lessons", [])
                st.markdown(lesson["content"])
                if lesson.get("code"):
                    code_example(lesson["code"], title="Production Code Pattern (Comments ke saath)")
                if lesson.get("tip"):
                    tip_box(lesson["tip"])
                if lesson.get("warning"):
                    warning_box(lesson["warning"])
                with st.expander("✍️ Handwritten deep note — write before marking complete", expanded=False):
                    st.caption(
                        "Close the lesson above. Write the mechanism, one example, "
                        "one edge case, and one interview defence in your own words."
                    )
                    handwritten_note = st.text_area(
                        "My handwritten-style deep note",
                        key=f"handwritten_{key}_{lesson['id']}",
                        height=220,
                        max_chars=10000,
                        placeholder=(
                            "Mechanism: ...\nWorked example: ...\n"
                            "Failure/edge case: ...\nTrade-off: ...\n"
                            "Interview defence: ..."
                        ),
                    )
                    st.download_button(
                        "⬇️ Download this handwritten note",
                        data=(
                            f"# {lesson['title']}\n\n"
                            f"## My handwritten deep note\n\n{handwritten_note or 'Start by writing the mechanism from memory.'}\n"
                        ),
                        file_name=f"{lesson['id']}-handwritten-note.md",
                        mime="text/markdown",
                        key=f"download_handwritten_{key}_{lesson['id']}",
                    )

                col1, _ = st.columns([1, 4])
                with col1:
                    if lesson_key not in completed_lessons:
                        if st.button(f"✅ Padh Liya (+{lesson['xp']} XP)", key=f"btn_{lesson_key}"):
                            if record_lesson_read(st.session_state.gdata, key, lesson["id"]):
                                add_xp(lesson["xp"], f"Padh liya: {lesson['title']}")
                            st.rerun()
                    else:
                        st.markdown('<span class="badge badge-green">✓ Padh Liya</span>', unsafe_allow_html=True)

        if lessons:
            st.markdown("---")
            completed_lessons = st.session_state.gdata.setdefault("completed_lessons", [])
            all_read = all(
                f"{key}:{lesson['id']}" in completed_lessons
                for lesson in lessons
            )
            if all_read and not is_done:
                if st.button("🏆 Module Complete Karo — Red Queen 🔴 + 100 XP + Badge!", key=f"complete_{key}"):
                    mark_topic_complete(key)
                    st.rerun()
            elif is_done:
                success_box(f"Shabaash! {emoji} module complete ho chuka hai aur Badge unlock ho gaya!")
            else:
                st.caption("💡 Tip: Saare lessons 'Padh Liya' mark karne par Module Complete button unlock hoga.")

    # ── TAB 1.5: LESSON CONVERSATION ──
    with t_conv:
        st.markdown("### 🗣️ Learn this lesson through conversation")
        st.info(
            "For every lesson, start with intuition. The coach will ask one question at "
            "a time, wait for your answer, correct gaps, and finish with interview checks."
        )
        if lessons:
            conversation_titles = [
                f"{i + 1}. {item['title']}" for i, item in enumerate(lessons)
            ]
            conversation_choice = st.selectbox(
                "Choose a lesson to discuss",
                conversation_titles,
                key=f"conversation_lesson_select_{key}",
            )
            conversation_item = lessons[
                conversation_titles.index(conversation_choice)
            ]
            conversation_prompt = build_lesson_prompt(
                key,
                conversation_item.get("title", "Lesson"),
                conversation_item.get("content", ""),
                conversation_item.get("code", ""),
            )
            st.markdown("**Mentor opening prompt**")
            st.code(conversation_prompt, language="text")
            st.download_button(
                "⬇️ Download lesson conversation prompt",
                data=conversation_prompt,
                file_name=(
                    f"{conversation_item['id']}-conversation.txt"
                ),
                mime="text/plain",
                key=f"conversation_download_{key}_{conversation_item['id']}",
                use_container_width=True,
            )

            insight = st.text_area(
                "Conversation insight",
                key=f"conversation_insight_{key}_{conversation_item['id']}",
                height=100,
                placeholder="What became clear after answering and discussing?",
            )
            gap = st.text_area(
                "Still unclear",
                key=f"conversation_gap_{key}_{conversation_item['id']}",
                height=80,
                placeholder="Write the exact missing step or assumption.",
            )
            confidence = st.slider(
                "Confidence after conversation",
                1,
                5,
                2,
                key=f"conversation_confidence_{key}_{conversation_item['id']}",
            )
            if st.button(
                "Save lesson conversation",
                type="primary",
                key=f"conversation_save_{key}_{conversation_item['id']}",
            ):
                save_lesson_conversation(
                    topic=title,
                    lesson_id=conversation_item["id"],
                    lesson_title=conversation_item["title"],
                    insight=insight,
                    gap=gap,
                    confidence=confidence,
                )
                st.success("Lesson conversation saved locally.")
        else:
            st.info("This module has no lessons yet.")

    # ── TAB 2: 3-SECTION QUIZZES (MEDIUM / HARD / EXPERT) ──
    with t2:
        if not quizzes:
            st.info("🧠 Is module ke quizzes load ho rahe hain.")
        else:
            # Quizzes ko difficulty ke hisab se 3 groups mein baant rahe hain
            med_qs = [(i, q) for i, q in enumerate(quizzes) if q.get("difficulty", "Medium") == "Medium"]
            hard_qs = [(i, q) for i, q in enumerate(quizzes) if q.get("difficulty") == "Hard"]
            exp_qs = [(i, q) for i, q in enumerate(quizzes) if q.get("difficulty") == "Expert"]

            axiom_says(
                f"🎯 <b>Carrom Quiz Table Ready Hai!</b> Is module mein total <b>{len(quizzes)}</b> shots hain — "
                f"<b>{len(med_qs)} Medium (⚪ +25 XP)</b>, <b>{len(hard_qs)} Hard (⚫ +40 XP)</b>, aur "
                f"<b>{len(exp_qs)} Expert (🔴 Queen +60 XP)</b>. Pehle Medium warm-up karo, phir seedha Queen pe nishana lagao!"
            )

            # 3 Sub-tabs for Medium, Hard, Expert
            qtab_m, qtab_h, qtab_e = st.tabs([
                f"⚪ Medium ({len(med_qs)}) · +25 XP",
                f"⚫ Hard ({len(hard_qs)}) · +40 XP",
                f"🔴 Expert ({len(exp_qs)}) · +60 XP",
            ])

            with qtab_m:
                section_header("⚪", "Medium Section — Warm-Up Shots", "Core concepts aur solid fundamentals test karo (+25 XP & White Goti)")
                if not med_qs:
                    st.info("Is tier mein abhi questions add ho rahe hain.")
                for orig_idx, q in med_qs:
                    quiz_widget(
                        question=q["question"],
                        options=q["options"],
                        correct_idx=q["correct"],
                        explanation=q["explanation"],
                        key=f"{key}_q{orig_idx}",
                        topic_key=key,
                        difficulty="Medium",
                    )

            with qtab_h:
                section_header("⚫", "Hard Section — Rebound Shots", "Production edge cases, scaling bottlenecks aur real engineering trade-offs (+40 XP & Black Goti)")
                if not hard_qs:
                    st.info("Is tier mein abhi questions add ho rahe hain.")
                for orig_idx, q in hard_qs:
                    quiz_widget(
                        question=q["question"],
                        options=q["options"],
                        correct_idx=q["correct"],
                        explanation=q["explanation"],
                        key=f"{key}_q{orig_idx}",
                        topic_key=key,
                        difficulty="Hard",
                    )

            with qtab_e:
                section_header("🔴", "Expert Section — Queen + Cover Shots!", "Lead / Staff Architect level deep internals, security aur system traps (+60 XP & Red Queen 🔴)")
                if not exp_qs:
                    st.info("Is tier mein abhi questions add ho rahe hain.")
                for orig_idx, q in exp_qs:
                    quiz_widget(
                        question=q["question"],
                        options=q["options"],
                        correct_idx=q["correct"],
                        explanation=q["explanation"],
                        key=f"{key}_q{orig_idx}",
                        topic_key=key,
                        difficulty="Expert",
                    )

    # ── TAB 3: FREE COURSES & EBOOKS ──
    with t3:
        section_header("🎥", "Free Video Masterclasses (YouTube)", "Sirf high-yield lectures — zero time waste")
        if youtube:
            for channel, video_title, url, desc in youtube:
                st.markdown(
                    f"""
<div class="resource-card">
  <span class="badge badge-blue">📺 {channel}</span>
  <a href="{url}" target="_blank" style="color:#0f172a;font-weight:900;font-size:1.02rem;text-decoration:none;margin-left:8px;">
    {video_title} ↗
  </a>
  <div style="color:#64748b;font-size:0.86rem;margin-top:6px;line-height:1.45;">{desc}</div>
</div>""",
                    unsafe_allow_html=True,
                )
        else:
            st.info("Video links jald add honge.")

        st.markdown("<br>", unsafe_allow_html=True)
        section_header("📖", "Free Online eBooks & Official Docs", "Exact chapters jo padhne hain (baaki skip karo!)")
        if ebooks:
            for book_title, authors, url, desc in ebooks:
                st.markdown(
                    f"""
<div class="resource-card" style="border-left:4px solid #10b981;">
  <span class="badge badge-green">📖 {authors}</span>
  <a href="{url}" target="_blank" style="color:#0f172a;font-weight:900;font-size:1.02rem;text-decoration:none;margin-left:8px;">
    {book_title} ↗
  </a>
  <div style="color:#64748b;font-size:0.86rem;margin-top:6px;line-height:1.45;">{desc}</div>
</div>""",
                    unsafe_allow_html=True,
                )
        else:
            st.info("eBook links jald add honge.")

    # ── TAB 4: ARCHITECT DEEP-DIVE & EXTRACTS ──
    with t4:
        section_header("🏛️", "Architect's Deep-Dive Extract", "Production decision trees, scaling trade-offs, aur interview grill answers")
        if extract:
            st.markdown(extract, unsafe_allow_html=True)
        else:
            st.info("Architectural extract compile ho raha hai.")


# ═══════════════════════════════════════════════════════════════════════
# 3. PYTHON-FIRST 8-WEEK GROWTH PLAN (HINGLISH)
# ═══════════════════════════════════════════════════════════════════════

def render_python_start_plan():
    """8-week Python mastery roadmap + daily loop + 3-tier readiness diagnostic."""
    st.markdown('<div class="hero-title">🐍 Python-First 8-Week Plan</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Modern Python → Production Engineering → Async Systems → Vani Capstone Ready</div>', unsafe_allow_html=True)
    axiom_says(
        "Pehle <b>Python foundation solid</b> karo, phir distributed tools aur AI agents pe aao! "
        "Har week ka build task zarur code karo — sirf padhne se interview clear nahi hota."
    )

    tab1, tab2, tab3 = st.tabs(["📅 8-Week Roadmap", "⏱️ Daily 60-Min Loop", "🧪 Python Diagnostic (Med/Hard/Exp)"])

    with tab1:
        section_header("📅", "Tumhara 8-Week Curriculum", "Sequence mein complete karo; har week ka build task zaruri hai")
        weeks = [
            ("Week 1", "Python Mental Model", "LEGB scope, closures, nonlocal, references, mutability, itertools", "CLI metric tracker", "Reference semantics aur closure binding explain karo"),
            ("Week 2", "Types & Data Contracts", "Dataclasses, Protocol, generics, ParamSpec, Literal, mypy", "Typed configuration engine", "Runtime validation vs static typing defend karo"),
            ("Week 3", "Generators & Streaming", "yield, yield from, itertools, context managers, O(1) memory", "Multi-GB JSONL stream processor", "Memory aur backpressure estimate karo"),
            ("Week 4", "Decorators & Metaprogramming", "functools.wraps, ParamSpec, sync/async decorators, retries", "Typed retry & telemetry decorator", "Failure, cancellation, aur observability dikhao"),
            ("Week 5", "Async Python", "Event loop, coroutines, TaskGroup, cancellation, semaphores, queues", "Concurrent API aggregator", "Blocking aur unmanaged tasks kaise roke"),
            ("Week 6", "Production Python", "FastAPI, Pydantic, logging, exceptions, secrets, test doubles", "Resilient async microservice", "API contracts, timeouts, aur graceful degradation"),
            ("Week 7", "Testing & Performance", "pytest, fixtures, mocking, coverage, profiling, benchmarks", "90%+ critical path tests", "Slow ya flaky workload debug karo"),
            ("Week 8", "Interview Integration", "Code labs, SQL join drills, system design, STAR stories", "Portfolio repo + mock interview", "Review mein apna architecture defend karo"),
        ]
        completed = set(st.session_state.gdata.get("python_plan_complete", []))
        for i, (week, title, topics, build, interview) in enumerate(weeks):
            week_key = f"week_{i+1}"
            st.markdown(
                f"""
<div class="resource-card" style="border-left:4px solid {'#10b981' if week_key in completed else '#d97706'};">
  <span class="badge badge-blue">{week}</span>
  <span style="color:#0f172a;font-weight:900;margin-left:8px;">{title}</span>
  <div style="color:#64748b;font-size:0.86rem;margin-top:7px;"><b>Seekho:</b> {topics}</div>
  <div style="color:#64748b;font-size:0.86rem;margin-top:4px;"><b>Banao:</b> {build}</div>
  <div style="color:#64748b;font-size:0.86rem;margin-top:4px;"><b>Interview Proof:</b> {interview}</div>
</div>""",
                unsafe_allow_html=True,
            )
            if st.checkbox("Week complete ho gaya ✅", value=(week_key in completed), key=f"plan_{week_key}"):
                completed.add(week_key)
            else:
                completed.discard(week_key)

        st.session_state.gdata["python_plan_complete"] = sorted(completed)
        save_path = os.path.join(os.path.dirname(__file__), "progress.json")
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(st.session_state.gdata, f, indent=2, ensure_ascii=False)

    with tab2:
        section_header("⏱️", "Daily 60-Minute Study Formula")
        st.markdown("""
| Minutes | Kaam | Success Check |
|---:|---|---|
| 5 | Previous learning recall | Bina notes dekhe 3 concepts explain karo |
| 20 | Deep lesson | Mechanism samjho; ek example apne words mein likho |
| 15 | Hands-on practice | Ek unseen problem ya practical exercise solve karo |
| 10 | Coding / problem solving | Ek small artifact, query, or test banao |
| 10 | Assessment and reflection | Closed-book check, mistake, and next step record karo |

**Weekly Target:** 5 study days, 1 build/deploy day, 1 mock-interview/revision day.
""")

    with tab3:
        section_header("🧪", "Python Readiness Diagnostic", "Medium, Hard & Expert interview questions")
        diagnostics = [
            ("Medium", "20 GB ki log file padhne ke liye sabse memory-efficient tarika kaunsa hai?",
             ["Pandas se load karo", "Saari lines list mein daalo", "Generator (`yield`) se batch-by-batch stream karo", "Recursion use karo"], 2,
             "Generators O(1) constant RAM use karte hain aur consumer ke speed se stream karte hain."),
            ("Medium", "Frozen dataclass (`@dataclass(frozen=True)`) ka kya fayda hai?",
             ["Fields reassign ho sakti hain", "Object immutable ban jaata hai aur hashable domain keys ke liye safe hota hai", "Slots disable ho jaate hain", "Dict mein badal jaata hai"], 1,
             "Immutability accidental state mutation rokti hai aur cache keys/sets mein use allow karti hai."),
            ("Hard", "`asyncio.TaskGroup` `gather()` se better kyun hai?",
             ["GIL add karta hai", "Structured cancellation aur ExceptionGroup deta hai — ek fail toh baaki cancel!", "CPU-bound tasks parallel chalata hai", "Pydantic replace karta hai"], 1,
             "TaskGroup child tasks ko orphan leak hone se rokta hai."),
            ("Hard", "`typing.Protocol` kab use karna chahiye?",
             ["Runtime DB check ke liye", "Inheritance ke bina structural interface define karne ke liye (duck typing + type safety)", "Loops fast karne ke liye", "Classes delete karne ke liye"], 1,
             "Clean Architecture mein Domain layer Protocol define karti hai aur Infra adapters bina subclassing ke usse satisfy karte hain."),
            ("Expert", "FastAPI async route mein kabhi kya nahi karna chahiye?",
             ["Async HTTP client await karna", "SSE chunks yield karna", "Blocking `time.sleep()` ya sync `requests.get()` direct call karna", "Semaphore lagana"], 2,
             "Blocking call pure event loop ko freeze kar deti hai — saare concurrent users atak jaate hain!"),
            ("Expert", "CPU-bound Python heavy math ko parallel kaise karna chahiye?",
             ["Ek event loop mein async tasks se", "Sirf threads se", "`multiprocessing` ya Rust/Cython extensions (Polars/NumPy) se", "`time.sleep` se"], 2,
             "CPython GIL CPU-bound threads ko ek core par serialize karta hai; processes ya native compiled kernels use karo."),
        ]
        for i, (diff, question, options, correct, explanation) in enumerate(diagnostics):
            quiz_widget(question, options, correct, explanation, f"python_diagnostic_{i}", "python_core", difficulty=diff)


# ═══════════════════════════════════════════════════════════════════════
# 4. DAILY LEARNING NOTES (HINGLISH)
# ═══════════════════════════════════════════════════════════════════════

def render_daily_notes():
    """Daily study log save karta hai `tutor/daily_notes.json` mein aur +10 XP + 1 Kudos deta hai."""
    st.markdown('<div class="hero-title">📝 Daily Learning Notes</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Aaj kya seekha, kya banaya, kahan atke — sab ek notebook mein</div>', unsafe_allow_html=True)
    notes_file = os.path.join(os.path.dirname(__file__), "daily_notes.json")
    if os.path.exists(notes_file):
        try:
            with open(notes_file, "r", encoding="utf-8") as f:
                notes = json.load(f)
        except json.JSONDecodeError:
            notes = {}
    else:
        notes = {}

    today = datetime.date.today().isoformat()
    selected_date = st.date_input("Study Date chuno", value=datetime.date.today(), key="daily_notes_date")
    date_key = selected_date.isoformat()
    existing = notes.get(date_key, {})

    tab1, tab2 = st.tabs(["✍️ Aaj Ki Entry", "📚 Purane Notes"])
    with tab1:
        topic = st.text_input("Aaj ka focus topic", value=existing.get("topic", "Python Core"), key=f"notes_topic_{date_key}")
        minutes = st.number_input("Kitne minutes padhai ki?", 0, 600, int(existing.get("minutes", 60)), step=5, key=f"notes_minutes_{date_key}")
        learned = st.text_area("Aaj kya seekha? (Apne Hinglish/simple words mein likho)", value=existing.get("learned", ""), height=130, key=f"notes_learned_{date_key}")
        evidence = st.text_area("Kya code build ya test kiya?", value=existing.get("evidence", ""), height=95, key=f"notes_evidence_{date_key}")
        blocker = st.text_area("Kahan atke? (Exact error ya doubt likho)", value=existing.get("blocker", ""), height=95, key=f"notes_blocker_{date_key}")
        tomorrow = st.text_area("Kal ke pehle 30 minute ka target", value=existing.get("tomorrow", ""), height=95, key=f"notes_tomorrow_{date_key}")
        confidence = st.slider("Aaj ka interview confidence (1-10)", 1, 10, int(existing.get("confidence", 5)), key=f"notes_confidence_{date_key}")

        if st.button("💾 Save Entry (+10 XP & +1 Kudos)", key=f"save_notes_{date_key}", type="primary"):
            notes[date_key] = {
                "topic": topic.strip(),
                "minutes": int(minutes),
                "learned": learned.strip(),
                "evidence": evidence.strip(),
                "blocker": blocker.strip(),
                "tomorrow": tomorrow.strip(),
                "confidence": int(confidence),
                "updated_at": datetime.datetime.now().isoformat(timespec="minutes"),
            }
            with open(notes_file, "w", encoding="utf-8") as f:
                json.dump(notes, f, indent=2, ensure_ascii=False)
            add_xp(10, "Aaj ke learning notes save kiye")
            give_kudos(f"{date_key} ka daily reflection log save kiya!", count=1)
            st.success("Shabaash! Daily entry save ho gayi aur +1 Kudos mila! 👏")

    with tab2:
        if not notes:
            st.info("Abhi koi entry nahi hai. Aaj ka pehla note save karo!")
        for entry_date in sorted(notes, reverse=True):
            entry = notes[entry_date]
            with st.expander(f"{entry_date} — {entry.get('topic', 'Study')} ({entry.get('minutes', 0)} min)", expanded=(entry_date == today)):
                st.markdown(f"**Confidence:** {entry.get('confidence', 0)}/10")
                st.markdown(f"**Kya Seekha:** {entry.get('learned', '—')}")
                st.markdown(f"**Code Evidence:** {entry.get('evidence', '—')}")
                st.markdown(f"**Blocker:** {entry.get('blocker', '—')}")
                st.markdown(f"**Kal ka Target:** {entry.get('tomorrow', '—')}")


# ═══════════════════════════════════════════════════════════════════════
# 5. INTERVIEW PREP PLAYBOOK (HINGLISH)
# ═══════════════════════════════════════════════════════════════════════

def render_interview_prep():
    """Lead / AI Architect interview rounds, system design cases aur rapid drills."""
    st.markdown('<div class="hero-title">🎯 Lead AI &amp; Cloud Interview Prep</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Decision-first answers: Constraints → Options → Trade-offs → Production Reliability</div>', unsafe_allow_html=True)

    axiom_says(
        "Interview mein hamesha <b>Decision-First</b> answer do: Pehle constraints aur SLA pucho, "
        "2-3 options compare karo, ek recommend karo with clear trade-offs, phir security, FinOps aur monitoring batao!"
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "📋 Interview Rounds",
        "🏗️ System Design Cases",
        "🧪 Rapid Technical Drill",
        "📚 Official Docs",
    ])

    with tab1:
        section_header("📋", "Interview Rounds Structure", "Har round mein sirf syntax nahi, engineering judgment test hota hai")
        rounds = [
            ("Round 1", "Leadership & Consulting", "Client discovery, executive communication, conflict handling, delivery ownership."),
            ("Round 2", "Analytics Case", "Business metric define karna, data validate karna, uncertainty quantify karna."),
            ("Round 3", "Cloud & Data Architecture", "Source-to-consumption design, Azure/GCP/AWS choices, governance, FinOps, DR."),
            ("Round 4", "Python / SQL / Spark", "Live coding, query tuning, asyncio concurrency, memory behavior, skew & windows."),
            ("Round 5", "ML & GenAI Production", "Baselines, drift, Hybrid RAG, Guardrails, LLM evaluation, latency & cost."),
            ("Round 6", "Executive System Design", "Trade-offs, risk register, phased MVP rollout, NFRs aur team operating model."),
        ]
        for name, title, desc in rounds:
            st.markdown(
                f"""
<div class="resource-card">
  <span class="badge badge-purple">{name}</span>
  <span style="color:#0f172a;font-weight:900;margin-left:8px;">{title}</span>
  <div style="color:#64748b;font-size:0.86rem;margin-top:7px;">{desc}</div>
</div>""",
                unsafe_allow_html=True,
            )

        section_header("🎤", "C-L-A-R Answer Framework")
        st.markdown("""
1. **Context:** Business goal aur stakeholder pain point set karo.
2. **Levers:** Requirements, constraints (latency/budget/compliance) alag karo.
3. **Approach:** Best architecture recommend karo aur batao alternatives kyun reject kiye.
4. **Result:** Success metrics, pilot plan, risks aur rollback strategy define karo.
""")

    with tab2:
        section_header("🏗️", "Whiteboard Architecture Cases", "Har case ko 10-minute whiteboard plan ki tarah practice karo")
        cases = [
            ("Vani / Saheli Voice & Text English Tutor", "Hindi speaker ke liye low-latency (<800ms) streaming voice/text AI tutor with Redis semantic cache, Azure Container Apps, hybrid grammar RAG, aur RAGAS evals."),
            ("Customer 360 Lakehouse", "Batch + near-real-time ingestion on Microsoft Fabric OneLake, identity resolution, PII masking, aur Direct Lake governance."),
            ("Real-time Fraud / IoT", "100k events/sec process karo, late events handle karo, aur 500ms SLA mein anomaly score do."),
            ("Enterprise Authorization-Aware RAG", "SharePoint + PDFs + DB tickets par pre-filtered ACL search, citations, aur prompt-injection guardrails."),
            ("Multi-Tenant GenAI Gateway", "APIM / LiteLLM routing, TPM budgets per team, multi-region 429 failover, aur OpenTelemetry tracing."),
        ]
        for title, prompt in cases:
            st.markdown(
                f"""
<div class="resource-card" style="border-left:4px solid #d97706;">
  <div style="font-weight:900;color:#0f172a;">{title}</div>
  <div style="color:#64748b;font-size:0.86rem;margin-top:5px;">{prompt}</div>
</div>""",
                unsafe_allow_html=True,
            )

    with tab3:
        section_header("🧪", "Rapid Technical Grill (3-5 Sentences Rule)")
        questions = [
            ("Python", "CPython reference counting, cyclic GC (`gc.freeze()`), GIL, aur `asyncio` vs `multiprocessing` samjhao."),
            ("Cloud", "Azure Container Apps vs AKS vs App Service, aur Managed Identity kyun zaruri hai?"),
            ("SQL", "RANK vs DENSE_RANK vs ROW_NUMBER, SARGable predicates, aur Keyset vs OFFSET pagination."),
            ("PySpark", "Catalyst optimizer, Broadcast join, Data Skew salting/AQE, aur Pandas UDF vs Python UDF."),
            ("ML", "Bias-variance, L1 sparsity geometry, PR-AUC vs ROC-AUC imbalance par, aur probability calibration."),
            ("RAG & Evals", "Hybrid BM25+Vector, Cross-Encoder Reranking, Lost-in-the-Middle, aur RAGAS Faithfulness vs Relevancy."),
        ]
        for area, question in questions:
            with st.expander(f"{area}: {question}", expanded=False):
                st.text_input("Apna concise answer likho:", key=f"interview_answer_{area}")
                st.caption("Target 3-5 sentences: Definition → Example → Trade-off → Production impact.")

    with tab4:
        section_header("📚", "Official Documentation & High-Signal Links")
        resources = [
            ("Azure Architecture Center", "https://learn.microsoft.com/azure/architecture/", "Reference AI architectures, Well-Architected Framework, aur cloud trade-offs."),
            ("Microsoft Fabric Docs", "https://learn.microsoft.com/fabric/", "Lakehouse, OneLake Shortcuts, Direct Lake, V-Order, aur capacity governance."),
            ("Google Cloud Architecture", "https://cloud.google.com/architecture/framework", "Cloud Run, Vertex AI, aur multi-region reliability patterns."),
            ("PySpark Programming Guide", "https://spark.apache.org/docs/latest/api/python/", "DataFrame API, Spark SQL, AQE, aur performance tuning."),
            ("Polars Documentation", "https://docs.pola.rs/", "Lazy API, query plans, streaming engine, aur Arrow interop."),
            ("Python Documentation", "https://docs.python.org/3/", "Language reference, asyncio TaskGroup, typing, aur CPython memory model."),
            ("OWASP LLM Top 10", "https://genai.owasp.org/llm-top-10/", "Prompt injection, PII disclosure, aur AI security controls."),
            ("RAGAS Documentation", "https://docs.ragas.io/", "RAG evaluation metrics aur CI/CD regression gates."),
        ]
        for title, url, desc in resources:
            st.markdown(
                f"""
<div class="resource-card" style="border-left:4px solid #10b981;">
  <a href="{url}" target="_blank" style="color:#0f172a;font-weight:900;text-decoration:none;">{title} ↗</a>
  <div style="color:#64748b;font-size:0.86rem;margin-top:5px;">{desc}</div>
</div>""",
                unsafe_allow_html=True,
            )


# ═══════════════════════════════════════════════════════════════════════
# 6. ACHIEVEMENTS, CARROM CABINET & KUDOS WALL
# ═══════════════════════════════════════════════════════════════════════

def render_achievements():
    """Carrom Trophy Cabinet, Kudos Wall, aur 14-Module Completion Tracker."""
    st.markdown('<div class="hero-title">🏆 Carrom Trophy Cabinet &amp; Kudos Wall</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Tumhari pocketed goti, unlocked badges, aur recent Kudos celebrations</div>', unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    d = st.session_state.gdata
    earned = set(d.get("badges", []))
    done_topics = set(d.get("completed_topics", []))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🏆 Badges", f"{len(earned)}/{len(BADGES)}")
    c2.metric("✅ Modules", f"{len(done_topics)}/{TOTAL_MODULES}")
    total_q = d.get("total_quizzes", 0)
    correct_q = d.get("correct_quizzes", 0)
    c3.metric("🎯 Quizzes", f"{correct_q}/{total_q} sahi")
    c4.metric("👏 Total Kudos", d.get("kudos_count", 0))

    # Carrom Board widget
    st.markdown(carrom_board_html(d), unsafe_allow_html=True)

    # Kudos Wall
    section_header("👏", "Kudos Wall (Recent Wins)", "Har sahi shot, daily note aur module finish par Kudos add hote hain")
    klog = d.get("kudos_log", [])
    if klog:
        for entry in klog:
            st.markdown(f'<div class="kudos-banner" style="padding:10px 14px;margin:6px 0;">{entry}</div>', unsafe_allow_html=True)
    else:
        st.info("Abhi Kudos Wall khali hai — ek quiz solve karo ya Daily Note save karo!")

    st.markdown("---")
    section_header("🎖️", "Badge Collection (Carrom & Module Badges)")

    cols = st.columns(4)
    for i, (bkey, (emoji, name, desc)) in enumerate(BADGES.items()):
        unlocked = bkey in earned
        with cols[i % 4]:
            if unlocked:
                st.markdown(
                    f"""
<div style="
  background:#ffffff;
  border:2px solid #f59e0b;border-radius:16px;
  padding:16px;text-align:center;margin:6px 0;
  box-shadow:0 4px 18px rgba(245,158,11,0.16);
">
  <div style="font-size:2.2rem;">{emoji}</div>
  <div style="color:#0f172a;font-weight:900;font-size:0.95rem;margin-top:4px;">{name}</div>
  <div style="color:#64748b;font-size:0.78rem;margin-top:2px;">{desc}</div>
  <div style="margin-top:8px;"><span class="badge badge-gold">UNLOCKED</span></div>
</div>""",
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    f"""
<div style="
  background:#f8fafc;border:2px dashed #cbd5e1;border-radius:16px;
  padding:16px;text-align:center;margin:6px 0;opacity:0.65;
">
  <div style="font-size:2.2rem;filter:grayscale(100%);">🔒</div>
  <div style="color:#94a3b8;font-weight:800;font-size:0.95rem;margin-top:4px;">Locked</div>
  <div style="color:#94a3b8;font-size:0.78rem;margin-top:2px;">{desc}</div>
</div>""",
                    unsafe_allow_html=True,
                )

    st.markdown("<br>")
    section_header("📈", "15 Learning Modules: Progress Checklist")
    TOPIC_KEYS = [
        "system_design", "python_core", "sql", "async", "cloud", "pyspark",
        "fabric", "rag", "llm", "guardrails", "llm_eval", "ml",
        "polars", "huggingface", "dask",
    ]
    TOPIC_NAMES = [
        "System Design & AI Architecture", "Python Core", "SQL Advanced", "Async Python",
        "Cloud Architecture (Azure/GCP/AWS)", "PySpark", "Microsoft Fabric", "RAG",
        "LLM & Transformers", "Guardrails", "LLM Evaluation", "ML Revision",
        "Polars", "Hugging Face", "Dask",
    ]
    for tk, tn in zip(TOPIC_KEYS, TOPIC_NAMES):
        done = tk in done_topics
        icon = "✅" if done else "⬜"
        st.markdown(
            f"""
<div style="display:flex;align-items:center;gap:12px;padding:8px 0;border-bottom:1px solid #e7dcc8;">
  <span style="font-size:1.2rem;">{icon}</span>
  <span style="color:{'#0f172a' if done else '#64748b'};font-weight:{'800' if done else '500'};">{tn}</span>
  {'<span class="badge badge-green">Pocketed</span>' if done else ''}
</div>""",
            unsafe_allow_html=True,
        )


# ═══════════════════════════════════════════════════════════════════════
# 7. BEHIND THE SCENES — APP SOURCE CODE WITH COMMENTS VIEWER
# ═══════════════════════════════════════════════════════════════════════

def render_code_showcase():
    """
    User ko is pure AI Tutor app ka actual Python & CSS source code (detailed comments ke saath)
    UI ke andar hi inspect karne deta hai — taaki seekhne ke saath engineering architecture bhi dikhe!
    """
    st.markdown('<div class="hero-title">🛠️ Behind The Scenes: App Code</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-sub">Dekho yeh Hinglish Carrom AI Tutor kaise build hua hai — har file line-by-line comments ke saath!</div>', unsafe_allow_html=True)

    axiom_says(
        "👀 <b>Architecture Transparency!</b> Yahan tum dekh sakte ho ki AXIOM khud kaise bana hai: "
        "Streamlit state management (`st.session_state`), JSON persistence, Carrom gamification engine, "
        "difficulty-tiered quiz widget, aur CSS theming — sab kuch clean commented code mein!"
    )

    base_dir = os.path.dirname(__file__)
    code_files = {
        "tutor/content/system_design.py (System Design, AI Gateway, CDC & FDE Cases)": (os.path.join("content", "system_design.py"), "python"),
        "tutor/app.py (Main App, Hinglish Routing & 3-Tier Quizzes)": ("app.py", "python"),
        "tutor/components/gamification.py (Carrom Coins, Kudos, XP & JSON Persistence)": (os.path.join("components", "gamification.py"), "python"),
        "tutor/components/ui.py (Reusable Quiz Widget, Speech Bubble & Sidebar)": (os.path.join("components", "ui.py"), "python"),
        "tutor/content/cloud_architecture.py (Cloud Module: Azure, GCP, AWS & Quizzes)": (os.path.join("content", "cloud_architecture.py"), "python"),
        "tutor/content/quizzes_bank.py (Medium, Hard & Expert Quiz Bank)": (os.path.join("content", "quizzes_bank.py"), "python"),
        "tutor/assets/theme.css (Carrom Board, Coins, Kudos & Difficulty Badges CSS)": (os.path.join("assets", "theme.css"), "css"),
    }

    selected_label = st.selectbox("Kaunsi source file dekhni hai?", list(code_files.keys()))
    rel_path, lang = code_files[selected_label]
    abs_path = os.path.join(base_dir, rel_path)

    if os.path.exists(abs_path):
        with open(abs_path, "r", encoding="utf-8") as f:
            src = f.read()
        lines = src.splitlines()
        st.caption(f"📄 File: `tutor/{rel_path}` · Total Lines: **{len(lines)}**")
        st.code(src, language=lang, line_numbers=True)
    else:
        st.error(f"File nahi mili: {abs_path}")


# ═══════════════════════════════════════════════════════════════════════
# 8. ANNUAL STORY CURRICULUM
# ═══════════════════════════════════════════════════════════════════════

MISSION_CHECKS = {
    "January — The ledger beacon is lying": (
        "A KPI doubles after joining transaction rows to a one-to-many customer table. What should you check first?",
        [
            "Add DISTINCT to every selected column",
            "Confirm row grain and join cardinality, then reconcile totals",
            "Increase the warehouse size",
            "Replace the metric with an average",
        ],
        1,
        "A join can multiply facts when the grains differ. State each table's grain, validate cardinality, and reconcile before changing the metric.",
    ),
    "February — The console repeats commands": (
        "A client retries a timed-out payment request. How should the service prevent a duplicate operation?",
        [
            "Assume timeouts mean the first request failed",
            "Use an idempotency key and persist the outcome atomically",
            "Retry indefinitely with a shorter timeout",
            "Hide duplicate rows in the response",
        ],
        1,
        "A timeout does not reveal whether the server committed. An idempotency key lets retries safely return the original result.",
    ),
    "March — Cargo vanishes in transit": (
        "A batch pipeline may restart after writing only part of its output. Which design best supports safe recovery?",
        [
            "Overwrite the whole lake without a checkpoint",
            "Use an idempotent incremental write with a durable checkpoint or transaction boundary",
            "Skip reconciliation to finish faster",
            "Run the same append again after every failure",
        ],
        1,
        "Recovery needs a clear commit boundary and repeatable writes; reconcile source and sink counts after restart.",
    ),
    "April — The false-alarm nebula": (
        "Only 1% of cases are risky, but missing a risky case is costly. Which evaluation approach is most useful?",
        [
            "Report accuracy alone",
            "Compare precision/recall and threshold-specific business costs",
            "Choose the threshold with the most positive predictions",
            "Evaluate only on the training set",
        ],
        1,
        "Class imbalance makes accuracy misleading. Compare precision, recall, and the operational cost of false positives and false negatives at candidate thresholds.",
    ),
    "May — Decode the language core": (
        "Why does a causal language model mask future tokens during training?",
        [
            "To make token embeddings smaller",
            "To prevent each position from using information it is meant to predict",
            "To remove padding from the batch",
            "To guarantee every completion is factually correct",
        ],
        1,
        "The causal mask preserves the next-token prediction objective by blocking access to later tokens.",
    ),
    "June — Open the policy archive": (
        "A RAG assistant retrieves a relevant policy, but answers with unsupported details. What is the strongest first response?",
        [
            "Add more retrieved chunks without measuring",
            "Evaluate retrieval and grounding separately, then tighten context instructions and abstention behavior",
            "Fine-tune immediately on all company documents",
            "Increase temperature so the answer is more natural",
        ],
        1,
        "Harness quality is more than prompt wording: measure retrieval, constrain the context contract, test citations/grounding, and define when the assistant must abstain.",
    ),
    "July — Dispatch the autonomous scout": (
        "An agent has a read-only query tool and a task budget. Which control most directly bounds its actions?",
        [
            "Let the model decide when it is finished",
            "Enforce tool permissions, step/time limits, and a validated stop condition outside the model",
            "Give it access to every internal API",
            "Increase its context window",
        ],
        1,
        "Agent boundaries belong in the orchestrator and tool contracts, not only in natural-language instructions.",
    ),
    "August — Bridge the protocol stars": (
        "A tool protocol exposes an internal data resource. What must be checked before invoking it?",
        [
            "Only whether the tool description sounds relevant",
            "Caller identity, authorization for that resource/action, and an auditable approval path where required",
            "Whether the model can produce valid JSON",
            "Whether the tool is the newest version",
        ],
        1,
        "Protocol compatibility does not grant authorization. Verify identity and access at the tool boundary and record sensitive actions.",
    ),
    "September — Face the review council": (
        "A new model improves answer style but reduces grounded correctness on a held-out test set. What should the release gate do?",
        [
            "Ship because style improved",
            "Block or investigate against predefined quality thresholds and review the regression by slice",
            "Delete the held-out set",
            "Replace evaluation with user anecdotes",
        ],
        1,
        "A release gate should use predefined measures and investigate regressions, including affected slices, before rollout.",
    ),
    "October — Redesign the relay": (
        "A system-design interviewer adds strict data residency and a 99.9% availability target. What is the best next step?",
        [
            "Choose a database immediately",
            "Clarify workload and failure assumptions, then compare architectures against residency, availability, cost, and operations",
            "Promise both requirements without changing the design",
            "Move all components to the largest cloud region",
        ],
        1,
        "Start with requirements and assumptions, then make trade-offs explicit. Residency and availability shape deployment topology, recovery, observability, and cost.",
    ),
    "November — Take command": (
        "Two teams propose competing priorities with limited capacity. What should a new lead do first?",
        [
            "Choose the proposal from the most senior person",
            "Align on outcomes, constraints, evidence, and decision ownership before prioritizing",
            "Promise both teams immediate delivery",
            "Avoid documenting the decision",
        ],
        1,
        "Leadership means making the decision process legible: align on outcomes and constraints, document trade-offs, owners, and measures of success.",
    ),
    "December — Defend the frontier": (
        "An interviewer changes a system-design constraint midway through your answer. What best demonstrates senior readiness?",
        [
            "Repeat the original design unchanged",
            "Clarify the new constraint, identify affected decisions, and update trade-offs and failure modes",
            "Claim the design has no trade-offs",
            "Switch to a different project",
        ],
        1,
        "Senior design is iterative: state assumptions, adapt the architecture, and explain which costs, risks, and operational responsibilities change.",
    ),
}

def render_story_curriculum():
    """Render the repository curriculum as the app's 2027 learning path."""
    st.markdown('<div class="hero-title">📖 The Meridian Relay: 2027 Mission Campaign</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-sub">January-December · one focused hour each day · learn, build, test, and defend</div>',
        unsafe_allow_html=True,
    )
    axiom_says(
        "Mira Sen, Dev Rao, and Sera Voss need a crew lead who can make the Meridian Relay trustworthy. "
        "Every mission pairs a concept with a build, a failure test, and a briefing. A completed module is "
        "exposure—not mastery."
    )
    curriculum_path = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..", "CURRICULUM.md")
    )
    with open(curriculum_path, encoding="utf-8") as curriculum_file:
        st.markdown(curriculum_file.read())

    st.markdown("---")
    section_header(
        "🛰️",
        "Mission Debrief",
        "Choose a month, answer from first principles, then read the architecture explanation.",
    )
    mission = st.selectbox("Choose a mission", list(MISSION_CHECKS), key="mission_debrief_selection")
    question, options, correct_idx, explanation = MISSION_CHECKS[mission]
    mission_key = mission.split(" — ", 1)[0].lower()
    quiz_widget(
        question=question,
        options=options,
        correct_idx=correct_idx,
        explanation=explanation,
        key=f"mission_debrief_{mission_key}",
        topic_key="mission_debrief",
        difficulty="Hard",
    )


def render_cme295_pathway():
    """Render a deep-learning prerequisite bridge with locally saved teach-back notes."""
    st.markdown(
        '<div class="hero-title">🎓 CME295 → CS336 Deep Path</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Build the math, derive the ideas, implement small examples, '
        'and explain the trade-offs.</div>',
        unsafe_allow_html=True,
    )
    try:
        progress = load_cme295_progress()
    except ValueError as exc:
        st.error(f"CME295 progress could not be loaded: {exc}")
        st.info("Back up the local progress file before attempting any repair.")
        return

    completed = set(progress["completed"])
    total = len(CME295_UNITS)
    completion = len(completed) / total if total else 0
    metric_a, metric_b, metric_c = st.columns(3)
    metric_a.metric("Units completed", f"{len(completed)}/{total}")
    metric_b.metric("Pathway progress", f"{completion:.0%}")
    metric_c.metric("Interview prompts", total)
    st.progress(completion)
    st.info(
        "Suggested order: prerequisite bridge → CME295 lecture sequence → CS336 bridge. "
        "Completion is self-reported from your teach-back and practice; AXIOM does not "
        "automatically grade the explanation or run these code examples."
    )

    stages = list(dict.fromkeys(unit["stage"] for unit in CME295_UNITS))
    stage = st.selectbox("Learning stage", stages, key="cme295_stage")
    stage_units = [unit for unit in CME295_UNITS if unit["stage"] == stage]
    unit_ids = [unit["id"] for unit in stage_units]
    last_unit = progress["last_unit"]
    selected_index = unit_ids.index(last_unit) if last_unit in unit_ids else 0
    unit_title = st.selectbox(
        "Select a unit",
        [unit["title"] for unit in stage_units],
        index=selected_index,
        key=f"cme295_unit_{stage}",
    )
    unit = next(unit for unit in stage_units if unit["title"] == unit_title)
    is_complete = unit["id"] in completed
    status = "✅ Completed (self-reported)" if is_complete else "🟡 In progress"
    st.markdown(f"### {unit['title']} · {status}")
    st.caption(f"{unit['stage']} · Learning objective: {unit['goal']}")

    intuition_tab, foundations_tab, worked_tab, code_tab, practice_tab, teachback_tab = st.tabs(
        [
            "1 · Intuition",
            "2 · Foundations",
            "3 · Worked example",
            "4 · Code lab",
            "5 · Interview & practice",
            "6 · Teach-back",
        ]
    )
    with intuition_tab:
        st.markdown("#### Start with the mental model")
        st.write(unit["intuition"])
        st.markdown("**Why this matters**")
        st.write(unit["goal"])
    with foundations_tab:
        st.markdown("#### Definitions, equations, and dimensions")
        st.write(unit["foundations"])
        st.markdown("#### Common misconceptions")
        st.warning(unit["pitfalls"])
    with worked_tab:
        st.markdown("#### Work through the example")
        st.write(unit["worked"])
        st.markdown("#### Try it yourself")
        st.write(unit["practice"])
    with code_tab:
        st.markdown("#### Small implementation example")
        st.code(unit["code"], language="python")
        st.caption(
            "This is displayed code, not a sandbox. Predict the output, run it in your "
            "own environment, vary the inputs, and verify your result."
        )
    with practice_tab:
        st.markdown("#### Interview prompt")
        st.write(unit["interview"])
        st.markdown("#### Practice task")
        st.write(unit["practice"])
        st.markdown("#### Evidence to aim for")
        st.success(unit["mastery"])
        if unit.get("video"):
            st.markdown(f"[Open the lecture / course resource]({unit['video']})")
    with teachback_tab:
        st.markdown("#### Explain it without notes")
        st.caption(
            "Write your explanation, derivation, example, limitation, and unresolved "
            "question. Completion remains a learner assertion, not an automatic grade."
        )
        teachback = st.text_area(
            "Teach-back and practice evidence",
            value=progress["notes"].get(unit["id"], ""),
            height=220,
            max_chars=10000,
            key=f"cme295_teachback_{unit['id']}",
            placeholder=(
                "Explain the concept, derive the key equation, walk through the example, "
                "state a limitation, and summarize the fresh practice you attempted."
            ),
        )
        confidence = st.slider(
            "Self-rated confidence explaining this without notes",
            min_value=1,
            max_value=5,
            value=progress["confidence"].get(unit["id"], 1),
            key=f"cme295_confidence_{unit['id']}",
        )
        done = st.checkbox(
            "I completed the teach-back and attempted a fresh practice problem",
            value=is_complete,
            key=f"cme295_completed_{unit['id']}",
        )
        if st.button("Save pathway evidence", type="primary", key=f"cme295_save_{unit['id']}"):
            progress["notes"][unit["id"]] = teachback.strip()
            progress["confidence"][unit["id"]] = confidence
            progress["last_unit"] = unit["id"]
            if done and len(teachback.strip()) >= 80:
                completed.add(unit["id"])
            else:
                completed.discard(unit["id"])
            progress["completed"] = sorted(completed)
            try:
                save_cme295_progress(progress)
                if done and unit["id"] not in completed:
                    st.warning(
                        "Draft and confidence saved, but completion needs at least "
                        "80 characters of teach-back evidence."
                    )
                else:
                    st.success("Pathway evidence saved locally, separately from Carrom XP.")
                st.rerun()
            except (OSError, ValueError) as exc:
                st.error(f"Could not save CME295 pathway progress: {exc}")

    st.divider()
    st.markdown("#### Course source and sequence")
    st.write(
        "The pathway adds five math/PyTorch prerequisites, nine CME295 lecture units, "
        "and one CS336 implementation-readiness unit. Use the official syllabus for "
        "authoritative lecture order and course materials."
    )
    st.markdown(
        "[Stanford CME295 syllabus](https://cme295.stanford.edu/syllabus/) · "
        "[Stanford CS336 course](https://cs336.stanford.edu/)"
    )
    st.caption(
        "AXIOM's explanations and exercises are supplementary original study aids, "
        "not Stanford course materials. Progress is local and is not account-isolated."
    )


def render_learning_intelligence():
    """Track demonstrated competency separately from XP and quiz activity."""
    st.markdown('<div class="hero-title">🧭 Learning Intelligence</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-sub">Turn study activity into demonstrable skill. XP is motivation; evidence is mastery.</div>',
        unsafe_allow_html=True,
    )
    try:
        data = load_data()
    except ValueError as exc:
        st.error(f"Learning Intelligence data could not be loaded: {exc}")
        st.info("Resolve or restore the local learning data file, then reload this page.")
        return

    topics = data["topics"]
    assessed = len(topics)
    average = (
        sum(item["level"] for item in topics.values()) / assessed
        if assessed
        else 0
    )
    due = due_reviews(data)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Competencies assessed", f"{assessed}/{len(AREAS)}")
    c2.metric("Evidence level average", f"{average:.1f}/5" if assessed else "Not assessed")
    c3.metric("Reviews due", len(due))
    score_average = scorecard_average(data)
    c4.metric(
        "Interview scorecard",
        f"{score_average}/5" if score_average is not None else "Not assessed",
    )
    st.warning(
        "This page stores entries locally in an ignored JSON file. Use synthetic project evidence; "
        "do not enter passwords, customer/employee data, or confidential employer information."
    )
    st.info(
        "A level needs concrete evidence: an artifact, solved problem, test, or defensible design. "
        "Watching a lecture or earning XP alone does not count."
    )

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        [
            "📈 Competency evidence",
            "🔁 Spaced revision",
            "🎤 Interview scorecard",
            "🛰️ Weekly mission & CS336",
            "🧪 Practice labs",
        ]
    )
    with tab1:
        st.subheader("Record demonstrated competency")
        with st.form("axiom_evidence_form"):
            area = st.selectbox("Competency area", AREAS)
            level = st.select_slider(
                "Demonstrated level",
                options=[1, 2, 3, 4, 5],
                value=2,
                format_func=lambda value: f"L{value} · {MASTERY_LEVELS[value]}",
            )
            evidence = st.text_area(
                "Evidence (required)",
                placeholder="Example: solved 3 unseen window-function problems; explained the query plan and tested edge cases.",
            )
            submitted = st.form_submit_button(
                "Save evidence & schedule 1d / 7d / 30d reviews",
                type="primary",
            )
        if submitted:
            try:
                record_evidence(data, area, level, evidence)
                save_data(data)
                st.success(f"Evidence saved for {area}. Three spaced reviews are scheduled.")
                st.rerun()
            except ValueError as exc:
                st.error(str(exc))

        st.markdown("#### Current evidence ledger")
        if not topics:
            st.caption("No competency evidence recorded yet. Start with SQL or Python.")
        for area_name in AREAS:
            item = topics.get(area_name)
            if item:
                level_number = item["level"]
                st.markdown(
                    f"**{area_name} — L{level_number} · {MASTERY_LEVELS[level_number]}**"
                )
                st.caption(
                    f"Assessed {item['assessed_on']} · {item['evidence']}"
                )
            else:
                st.caption(f"○ {area_name} — not yet assessed")

    with tab2:
        st.subheader("Spaced repetition queue")
        st.caption(
            "After recording evidence, revisit it after 1 day, 1 week and 1 month. "
            "Explain from memory, solve a fresh problem, then mark complete."
        )
        if not data["reviews"]:
            st.info("Your review queue will appear after the first evidence entry.")
        else:
            for index, review in enumerate(
                sorted(
                    data["reviews"],
                    key=lambda entry: (entry.get("due", ""), entry.get("topic", "")),
                )
            ):
                is_due = (
                    review["due"] <= date.today().isoformat()
                    and review["status"] != "done"
                )
                label = (
                    f"{'🔔 DUE' if is_due else '🗓️'} {review['topic']} · "
                    f"{review['interval_days']}-day review · due {review['due']}"
                )
                if review["status"] == "done":
                    st.caption("✅ " + label)
                elif not is_due:
                    st.caption(label)
                else:
                    col_a, col_b = st.columns([5, 1])
                    col_a.write(label)
                    if col_b.button("Complete", key=f"review_done_{index}"):
                        complete_review(
                            data,
                            review["topic"],
                            review["interval_days"],
                        )
                        save_data(data)
                        st.rerun()

    with tab3:
        st.subheader("Senior-role interview readiness")
        st.caption(
            "Rate yourself only after a timed practice answer or mock. "
            "1 = needs work; 5 = can defend trade-offs under follow-ups."
        )
        score_labels = [
            "SQL / analytical problem solving",
            "Python / PySpark coding",
            "System design & architecture",
            "Applied ML / GenAI",
            "Evaluation, security & governance",
            "Cloud / data platform trade-offs",
            "Leadership & stakeholder communication",
        ]
        for label in score_labels:
            current = data["scorecard"].get(label, "Not assessed")
            options = ["Not assessed", 1, 2, 3, 4, 5]
            value = st.selectbox(
                label,
                options,
                index=options.index(current) if current in options else 0,
                key="score_" + label,
                format_func=lambda selected: (
                    "Not assessed"
                    if selected == "Not assessed"
                    else f"{selected}/5"
                ),
            )
            if value == "Not assessed":
                data["scorecard"].pop(label, None)
            else:
                data["scorecard"][label] = value
        score_average = scorecard_average(data)
        if score_average is not None:
            st.metric("Current self-assessed average", f"{score_average}/5")
        if st.button("Save interview scorecard", type="primary"):
            save_data(data)
            st.success("Scorecard saved. Re-rate after your next mock interview.")
        st.warning(
            "This is a self-assessment, not a validated hiring prediction. "
            "Keep mock notes synthetic and avoid confidential or personal data."
        )

    with tab4:
        st.subheader("Your one-hour weekly rotation")
        schedule = [
            ("Monday", "Advanced SQL", "One timed query + explain the query plan."),
            ("Tuesday", "Python / PySpark", "Implement one function or transformation; add tests."),
            ("Wednesday", "SQL interview practice", "One analytics case; explain KPI semantics."),
            ("Thursday", "GenAI practical", "Build one small RAG / agent / evaluation component."),
            ("Friday", "Stanford CS336", "Watch one lecture; write a 3-2-1 flight log."),
            ("Saturday", "System design", "Draw one architecture and defend failure/security/cost trade-offs."),
            ("Sunday", "CS336 revision & review", "Recall from memory, review due topics, update evidence."),
        ]
        for day_name, focus, task in schedule:
            st.markdown(f"**{day_name} · {focus}** — {task}")

        st.markdown("#### CS336 lecture tracker")
        lectures = [
            "Language modeling overview & tokenization",
            "PyTorch / tensor foundations",
            "Transformers and attention",
            "Training data and data pipelines",
            "Optimization and training dynamics",
            "GPU computation and kernels",
            "Distributed training and scaling",
            "Evaluation and model analysis",
        ]
        completed_lectures = set(data["cs336"]["completed_lectures"])
        selected_lectures = st.multiselect(
            "Lectures studied (tick only after watching and taking notes)",
            lectures,
            default=[lecture for lecture in lectures if lecture in completed_lectures],
            key="cs336_lectures",
        )
        flight_log = st.text_area(
            "CS336 3-2-1 flight log",
            value=data["cs336"]["notes"],
            placeholder="3 ideas recalled · 2 implications for the project · 1 experiment/question",
        )
        if st.button("Save weekly / CS336 update"):
            data["cs336"] = {
                "completed_lectures": selected_lectures,
                "notes": flight_log.strip(),
            }
            save_data(data)
            st.success("Learning update saved.")

        st.markdown("#### Weekly proof of work")
        with st.form("weekly_artifact_form"):
            artifact = st.text_input(
                "Artifact built this week",
                placeholder="e.g. SQL reconciliation query + tests",
            )
            artifact_type = st.selectbox(
                "Evidence type",
                [
                    "Code / notebook",
                    "SQL problem set",
                    "Architecture diagram",
                    "Evaluation report",
                    "Mock interview",
                    "Technical write-up",
                ],
            )
            reflection = st.text_area("What did it prove? What remains weak?")
            save_artifact = st.form_submit_button("Log weekly artifact")
        if save_artifact:
            if not artifact.strip():
                st.error("Add the artifact name first.")
            else:
                data["weekly_artifacts"].insert(
                    0,
                    {
                        "date": date.today().isoformat(),
                        "name": artifact.strip(),
                        "type": artifact_type,
                        "reflection": reflection.strip(),
                    },
                )
                data["weekly_artifacts"] = data["weekly_artifacts"][:30]
                save_data(data)
                st.success("Weekly proof of work logged.")
        for item in data["weekly_artifacts"][:8]:
            st.caption(
                f"{item.get('date')} · {item.get('type')} · {item.get('name')} "
                f"— {item.get('reflection', '')}"
            )

    with tab5:
        st.subheader("Banking analytics SQL drill")
        st.markdown(
            "**Scenario:** `transactions(account_id, txn_date, amount, status)` contains "
            "duplicate retries. Produce one monthly row per account using only successful "
            "transactions, excluding duplicate transaction IDs if present in your real schema. "
            "Calculate monthly debit/credit totals, prior-month movement, and a 3-month rolling "
            "total. State how you handle missing months and late-arriving records."
        )
        st.markdown(
            "**Your answer should demonstrate:** grain definition → deduplication rule → "
            "conditional aggregation → calendar spine / missing months → window frame → "
            "reconciliation checks → query-plan considerations."
        )
        sql_answer = st.text_area(
            "Write your SQL solution",
            height=180,
            key="axiom_sql_drill_answer",
            placeholder="WITH ...",
        )
        sql_review = st.text_area(
            "Self-review: edge cases, indexes/partitioning, and correctness tests",
            key="axiom_sql_drill_review",
        )
        if st.button("Save SQL drill to weekly evidence", key="save_sql_drill"):
            if not sql_answer.strip():
                st.error("Write a SQL attempt before saving this drill.")
            else:
                data["weekly_artifacts"].insert(
                    0,
                    {
                        "date": date.today().isoformat(),
                        "name": "Monthly account transaction analytics SQL drill",
                        "type": "SQL problem set",
                        "reflection": (
                            sql_review.strip()
                            + " | SQL: "
                            + sql_answer.strip()[:1200]
                        ),
                    },
                )
                data["weekly_artifacts"] = data["weekly_artifacts"][:30]
                save_data(data)
                st.success(
                    "SQL drill saved. Compare against an independently tested solution "
                    "before claiming mastery."
                )
        st.divider()
        st.subheader("Prompt, context & harness engineering checklist")
        checklist = [
            "Define the task contract: user, goal, allowed actions, refusal / escalation conditions.",
            "Separate trusted instructions from retrieved or user-provided untrusted content.",
            "Build context deliberately: retrieve, rank, deduplicate, compress, and preserve source metadata / ACLs.",
            "Specify tool schemas, input validation, least privilege, idempotency, timeouts and retry budgets.",
            "Bound agent loops with step limits, budgets, stop conditions and human approval for consequential actions.",
            "Add traces for prompt/version, retrieval, tool calls, latency, token/cost, errors and final outcome.",
            "Create golden and adversarial test sets; measure task success, groundedness, safety and regressions.",
            "Version prompts, models, tools, retrieval settings and datasets; define rollback and incident ownership.",
        ]
        checks = [
            st.checkbox(item, key=f"harness_check_{index}")
            for index, item in enumerate(checklist)
        ]
        st.caption(
            f"Harness design coverage in this session: {sum(checks)}/{len(checklist)}. "
            "This is a checklist, not an automated quality score."
        )
        st.markdown(
            "**Portfolio build:** implement a read-only banking policy assistant with "
            "authorization-aware retrieval, citations, prompt-injection tests, a bounded tool "
            "workflow, offline evaluation set, trace review and a release/rollback note. "
            "Use synthetic or explicitly authorized data only."
        )


def _save_local_progress(save_function, progress, success_message, rerun=False):
    try:
        save_function(progress)
    except (OSError, ValueError) as exc:
        st.error(f"Could not save local progress: {exc}")
        return False
    st.success(success_message)
    if rerun:
        st.rerun()
    return True


def render_career_bookshelf():
    """Render the curated reading roadmap and its learner-reported evidence."""
    st.markdown(
        '<div class="hero-title">📚 Career Bookshelf & Reading Room</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Read selectively. Turn each topic into an artifact, '
        'a test, and an interview explanation.</div>',
        unsafe_allow_html=True,
    )
    try:
        progress = load_career_progress()
    except ValueError as exc:
        st.error(str(exc))
        return

    completed = set(progress["books_done"])
    first, second, third = st.columns(3)
    first.metric("Books with evidence", f"{len(completed)}/{len(BOOKS)}")
    second.metric("Books catalogued", len(BOOKS))
    third.metric("AI tool domains", len(TOOL_CATEGORIES))
    st.progress(len(completed) / len(BOOKS))
    st.info(
        "Do not buy the whole list. Completion is learner-reported and requires "
        "a saved application note; it is not an independently verified credential."
    )

    selected = st.selectbox(
        "Choose a book",
        BOOKS,
        format_func=lambda book: f"{book['priority']} · {book['title']}",
        key="career_book_select",
    )
    st.markdown(f"### {selected['title']}")
    st.caption(f"{selected['authors']} · {selected['role']}")
    learn_tab, apply_tab, evidence_tab = st.tabs(
        ["What to learn", "Apply in a project", "Interview & evidence"]
    )
    with learn_tab:
        st.markdown("**Focus areas**")
        for topic in selected["topics"]:
            st.markdown(f"- {topic}")
        st.markdown("**Suggested reading strategy**")
        st.write(selected["reading"])
    with apply_tab:
        st.markdown("**Build this artifact**")
        st.write(selected["apply"])
        st.markdown("**Suggested definition of done**")
        st.write(
            "Create a reproducible artifact, test at least two edge or failure "
            "cases, and explain assumptions and trade-offs."
        )
    with evidence_tab:
        st.markdown("**Interview challenge**")
        st.write(selected["interview"])
        note = st.text_area(
            "3-2-1 flight log / evidence",
            value=progress["notes"].get(selected["id"], ""),
            height=180,
            key=f"book_note_{selected['id']}",
            max_chars=10000,
            placeholder=(
                "3 ideas from memory; 2 implications for your project; "
                "1 experiment or open question. Add an artifact path if available."
            ),
        )
        marked_complete = st.checkbox(
            "I can explain the key ideas and completed an applied artifact",
            value=selected["id"] in completed,
            key=f"book_done_{selected['id']}",
        )
        if st.button(
            "Save book evidence", type="primary", key=f"save_book_{selected['id']}"
        ):
            progress["notes"][selected["id"]] = note.strip()
            if marked_complete and len(note.strip()) >= 20:
                completed.add(selected["id"])
            else:
                completed.discard(selected["id"])
                if marked_complete:
                    st.error("Add at least 20 characters of evidence before marking complete.")
            progress["books_done"] = sorted(completed)
            progress["last_updated"] = datetime.datetime.now().isoformat(
                timespec="seconds"
            )
            _save_local_progress(
                save_career_progress, progress, "Book evidence saved locally.", rerun=True
            )

    with st.expander("Suggested study order"):
        st.markdown(
            "1. **The Data Warehouse Toolkit** and SQL performance refresh.\n"
            "2. **Fundamentals of Data Engineering**.\n"
            "3. **Learning Spark**.\n"
            "4. **Designing Data-Intensive Applications**.\n"
            "5. **AI Engineering** and Transformer/LLM foundations.\n"
            "6. **Fundamentals of Software Architecture** and "
            "**The Staff Engineer's Path**."
        )
        st.caption(
            "Streaming and enterprise data-management titles are specialist references; "
            "defer them until a project or role calls for them."
        )


def render_ai_tools_academy():
    """Render practical tool lessons with explicit self-reporting limitations."""
    st.markdown(
        '<div class="hero-title">🧑‍🏫 Daily AI Tools Academy</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Practice transferable workflows across AI tools; '
        'no paid academy subscription is required.</div>',
        unsafe_allow_html=True,
    )
    try:
        progress = load_ai_academy_progress()
    except ValueError as exc:
        st.error(str(exc))
        return

    today = date.today()
    baseline = date(2026, 12, 21)
    day_number = max(1, (today - baseline).days + 1)
    daily_index = (day_number - 1) % len(DAILY_PLAN)
    daily_title, daily_tool_id = DAILY_PLAN[daily_index]
    tools_by_id = {tool["id"]: tool for tool in AI_ACADEMY_TOOLS}
    daily_tool = tools_by_id[daily_tool_id]
    completed = set(progress["completed_lessons"])

    first, second, third = st.columns(3)
    first.metric("Tool lessons with evidence", f"{len(completed)}/{len(AI_ACADEMY_TOOLS)}")
    second.metric("Today's sequence position", f"Day {daily_index + 1}/28")
    third.metric("Catalogue subjects mapped", len(COURSIV_GUIDES))
    st.progress(len(completed) / len(AI_ACADEMY_TOOLS))
    st.info(
        "The 28-day sequence repeats after day 28. Catalogue subjects are mapped "
        "to related lessons; this is not a claim of equivalent instruction, "
        "endorsement, or bundled access."
    )
    st.warning(
        "Use synthetic or public data in personal accounts. Never upload employer, "
        "customer, employee, credential, source-code, or confidential information "
        "to an unapproved service."
    )

    st.markdown("### ☀️ Today's guided lesson")
    st.markdown(f"**{daily_title}**")
    st.write(daily_tool["purpose"])
    st.markdown("**Today's task**")
    st.write(daily_tool["tasks"][0])
    st.markdown("**Suggested prompt**")
    st.code(daily_tool["prompt"], language="text")
    daily_key = today.isoformat()
    daily_checked = st.checkbox(
        "I completed today's AI practice",
        value=progress["daily_done"].get(daily_key, False),
        key=f"ai_academy_daily_done_{daily_key}",
    )
    if st.button("Save today's practice", type="primary", key=f"ai_academy_daily_save_{daily_key}"):
        progress["daily_done"][daily_key] = daily_checked
        progress["last_updated"] = datetime.datetime.now().isoformat(
            timespec="seconds"
        )
        _save_local_progress(
            save_ai_academy_progress,
            progress,
            "Today's practice saved locally.",
        )

    st.divider()
    st.markdown("### 📚 Guided tool lessons")
    selected = st.selectbox(
        "Choose a tool to learn",
        AI_ACADEMY_TOOLS,
        format_func=lambda tool: (
            f"{'✅' if tool['id'] in completed else '○'} "
            f"{tool['name']} · {tool['track']}"
        ),
        key="ai_academy_tool_select",
    )
    st.markdown(f"#### {selected['name']}")
    st.caption(f"{selected['track']} · {selected['level']}")
    st.write(selected["purpose"])
    deep_tab, learn_tab, practice_tab, quiz_tab, evidence_tab = st.tabs(
        [
            "🧠 Handwritten deep study",
            "Learn step by step",
            "Practice lab",
            "Safety check",
            "My evidence",
        ]
    )
    with deep_tab:
        deep_tool = build_deep_lesson(
            "ai-tools",
            selected["name"],
            selected["purpose"],
            selected["prompt"],
            selected["workflow"],
            selected["proof"],
            selected["pitfalls"],
            {
                "q": f"How would you validate {selected['name']} for a real task?",
                "options": [
                    "Task-specific acceptance tests and independent evidence",
                    "A confident first response",
                    "A screenshot of the interface",
                ],
                "answer": 0,
            },
        )
        render_deep_study(
            "ai-tools",
            selected["name"],
            deep_tool,
            f"ai_tool_{selected['id']}",
        )
    with learn_tab:
        st.markdown("**Step 1 — Official product and learning resources**")
        st.markdown(
            f"[Official product/help page]({selected['official']}) · "
            f"[Learning resources]({selected['learn']})"
        )
        st.write(
            "Create or sign in to an account only if you choose to use the product. "
            "Access and limits vary by provider, plan, and region."
        )
        st.markdown("**Step 2 — Understand the task fit**")
        st.write(selected["purpose"])
        st.markdown("**Step 3 — Follow this workflow**")
        st.write(selected["workflow"])
        st.markdown("**Step 4 — Try guided tasks**")
        for index, task in enumerate(selected["tasks"], 1):
            st.markdown(f"{index}. {task}")
        st.markdown("**Step 5 — Understand limitations**")
        st.write(selected["pitfalls"])
    with practice_tab:
        st.markdown("**Starter prompt**")
        st.code(selected["prompt"], language="text")
        st.markdown("**Practical lab**")
        st.write(selected["tasks"][0])
        st.markdown("**Suggested evidence**")
        st.write(selected["proof"])
        st.caption(
            "The app does not execute this tool or inspect your output. "
            "Save what you tried and what you independently verified."
        )
    with quiz_tab:
        st.markdown("**Interview challenge**")
        st.write(
            f"When would you choose {selected['name']} over another tool? "
            "Explain task fit, quality verification, privacy, cost, and limitations."
        )
        st.markdown("**Data-safety check (the same question for every tool)**")
        st.caption(
            "This checks one general safety principle only; it does not assess "
            "product-specific skill or understanding."
        )
        answer = st.radio(
            "Choose the safest approach for an enterprise-style practice task.",
            [
                "Paste a real employee workbook to get realistic results",
                "Use synthetic/public data, verify outputs and follow approved data policies",
                "Trust the first answer if it includes confident explanations",
            ],
            key=f"ai_quiz_{selected['id']}",
        )
        prior_result = progress["quiz_scores"].get(selected["id"])
        if prior_result is not None:
            st.caption(
                "Last recorded safety check: "
                + ("passed" if prior_result else "not passed")
            )
        if st.button("Check answer", key=f"ai_quiz_submit_{selected['id']}"):
            correct = answer.startswith("Use synthetic/public data")
            progress["quiz_scores"][selected["id"]] = correct
            progress["last_updated"] = datetime.datetime.now().isoformat(
                timespec="seconds"
            )
            if _save_local_progress(
                save_ai_academy_progress,
                progress,
                "Safety-check result saved locally.",
            ):
                if correct:
                    st.success(
                        "Correct. Protect data and independently verify AI outputs."
                    )
                else:
                    st.error(
                        "Not correct. Use synthetic/public data, verify outputs, "
                        "and follow approved policies."
                    )
    with evidence_tab:
        note = st.text_area(
            "Learning evidence / 3-2-1 notes",
            value=progress["notes"].get(selected["id"], ""),
            height=160,
            key=f"ai_academy_note_{selected['id']}",
            max_chars=10000,
            placeholder=(
                "3 things learned; 2 things verified; 1 limitation or next "
                "experiment. Add a path to your safe practice artifact if available."
            ),
        )
        marked_complete = st.checkbox(
            "I practised the tool and can explain when to use it and its limitations",
            value=selected["id"] in completed,
            key=f"ai_academy_complete_{selected['id']}",
        )
        if st.button(
            "Save lesson evidence",
            type="primary",
            key=f"ai_academy_save_{selected['id']}",
        ):
            progress["notes"][selected["id"]] = note.strip()
            if marked_complete and len(note.strip()) >= 20:
                completed.add(selected["id"])
            else:
                completed.discard(selected["id"])
                if marked_complete:
                    st.error("Add at least 20 characters of evidence before marking complete.")
            progress["completed_lessons"] = sorted(completed)
            progress["last_updated"] = datetime.datetime.now().isoformat(
                timespec="seconds"
            )
            _save_local_progress(
                save_ai_academy_progress,
                progress,
                "Lesson evidence saved locally.",
                rerun=True,
            )

    with st.expander("Mapped catalogue subjects"):
        st.write(
            "These subjects are mapped to related lessons. The list is a coverage "
            "aid, not a guarantee of matching another provider's course depth."
        )
        for guide in COURSIV_GUIDES:
            st.markdown(f"- {guide}")
    st.caption(
        "Tool interfaces, pricing, availability, and capabilities change. "
        "Check each vendor's official resources for current details."
    )


def render_ai_tools_stack():
    """Render the tooling domains and track learner-reported lab evidence."""
    st.markdown(
        '<div class="hero-title">🧰 AI Tools & Engineering Stack</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Learn the workflows behind the tools—not every '
        'brand or feature release.</div>',
        unsafe_allow_html=True,
    )
    try:
        progress = load_career_progress()
    except ValueError as exc:
        st.error(str(exc))
        return

    completed = set(progress["tools_done"])
    st.warning(
        "Use synthetic/public data in personal accounts. Do not enter employer, "
        "customer, employee, credential, source-code, or confidential data in "
        "unapproved AI tools."
    )
    st.markdown("#### Suggested learning sequence")
    st.markdown(
        "- **Now:** coding-agent workflows, general assistants, and "
        "prompt/context/harness engineering.\n"
        "- **Next:** enterprise data platforms, MCP, and agent/workflow design.\n"
        "- **Then:** RAG, retrieval evaluation, observability, and LLMOps.\n"
        "- **Compare selectively:** tools when a target role or project justifies them."
    )
    st.progress(len(completed) / len(TOOL_CATEGORIES))
    st.caption(f"Domains with learner-reported lab evidence: {len(completed)}/{len(TOOL_CATEGORIES)}")
    selected = st.selectbox(
        "Choose a tool domain",
        TOOL_CATEGORIES,
        format_func=lambda item: f"{item['priority']} · {item['name']}",
        key="ai_tool_domain",
    )
    st.markdown(f"### {selected['name']}")
    st.write(selected["why"])
    with st.expander("Tools in this category", expanded=True):
        for tool in selected["tools"]:
            st.markdown(f"- {tool}")
    with st.expander("Skills to develop", expanded=True):
        for skill in selected["skills"]:
            st.markdown(f"- {skill}")
    st.markdown("**Hands-on lab**")
    st.write(selected["lab"])
    interview_prompts = {
        "coding_agents": "How do you safely delegate a multi-file change to an AI coding agent and verify the result?",
        "general_models": "How do you select an LLM for a task and validate its answer rather than trusting fluency?",
        "enterprise_data_ai": "Design an enterprise AI solution and explain identity, retrieval, governance, and evaluation.",
        "data_engineering_ai": "How would you validate AI-generated SQL and data transformations before production?",
        "agents_mcp": "When is an agent justified over a deterministic workflow, and how should tool permissions work?",
        "rag_search": "How do you measure retrieval quality separately from answer quality?",
        "eval_observability": "What should be traced and evaluated in a production RAG or agent application?",
        "context_harness": "What belongs in a coding-agent harness beyond a prompt?",
    }
    st.markdown("**Interview prompt**")
    st.write(interview_prompts[selected["id"]])
    note_id = f"tool_{selected['id']}"
    note = st.text_area(
        "Record what you tried, evidence, and lessons",
        value=progress["notes"].get(note_id, ""),
        height=140,
        key=f"tool_note_{selected['id']}",
        max_chars=10000,
        placeholder="What did you build? What failed? What did you verify? What would you change?",
    )
    marked_complete = st.checkbox(
        "I completed the lab and can explain the trade-offs",
        value=selected["id"] in completed,
        key=f"tool_done_{selected['id']}",
    )
    if st.button(
        "Save tool-learning evidence",
        type="primary",
        key=f"save_tool_{selected['id']}",
    ):
        progress["notes"][note_id] = note.strip()
        if marked_complete and len(note.strip()) >= 20:
            completed.add(selected["id"])
        else:
            completed.discard(selected["id"])
            if marked_complete:
                st.error("Add at least 20 characters of evidence before marking complete.")
        progress["tools_done"] = sorted(completed)
        progress["last_updated"] = datetime.datetime.now().isoformat(
            timespec="seconds"
        )
        _save_local_progress(
            save_career_progress,
            progress,
            "Tool-learning evidence saved locally.",
            rerun=True,
        )
    st.caption(
        "Progress is stored locally and is self-reported; AXIOM does not execute "
        "the lab or independently grade its result."
    )


def render_meridian_technical_library():
    """Render the long-form technical library and evidence-backed chapter progress."""
    st.markdown(
        '<div class="hero-title">📚 Meridian Technical Library</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Follow the Meridian case files from first principles '
        'to practical engineering decisions.</div>',
        unsafe_allow_html=True,
    )
    try:
        progress = load_story_progress()
    except ValueError as exc:
        st.error(f"Technical library progress could not be loaded: {exc}")
        return

    chapters_all = all_story_chapters()
    completed = set(progress["completed"])
    st.progress(len(completed) / len(chapters_all))
    st.caption(
        f"Chapters with saved quiz and lab evidence: "
        f"{len(completed)}/{len(chapters_all)}"
    )
    st.info(
        "A correct quiz is only a knowledge check. Completion also requires your "
        "confirmation that you did the lab and a saved explanation or artifact note."
    )

    track = st.selectbox(
        "Choose a technical track",
        STORY_TRACKS,
        format_func=lambda item: f"{item['title']} · {item['category']}",
        key="meridian_track",
    )
    chapters = track["chapters"]
    selected_chapter = st.selectbox(
        "Choose a chapter",
        chapters,
        format_func=lambda item: (
            f"{'✅' if item['id'] in completed else '○'} {item['title']}"
        ),
        key=f"meridian_chapter_{track['id']}",
    )
    chapter_id = selected_chapter["id"]
    st.markdown(f"### {selected_chapter['title']}")
    st.caption(
        f"{track['title']} · "
        f"{selected_chapter.get('level', track.get('category', 'Technical'))}"
    )

    scene = selected_chapter.get("scene") or selected_chapter.get("story")
    if scene:
        st.info(scene)
    lesson = selected_chapter.get("lesson") or selected_chapter.get("idea")
    if lesson:
        st.markdown("#### First principles")
        st.markdown(lesson)
    worked = selected_chapter.get("worked") or selected_chapter.get("walk")
    if worked:
        st.markdown("#### Worked investigation")
        st.markdown(worked)
    trace_table = selected_chapter.get("trace_table")
    if trace_table:
        st.markdown("#### Step-by-step row trace")
        st.markdown(trace_table)
    code = selected_chapter.get("code") or selected_chapter.get("sql")
    if code:
        st.markdown("#### Code or query")
        st.code(code, language="sql" if track["id"] == "sql" else "python")
    edge_cases = selected_chapter.get("edge_cases")
    if edge_cases:
        st.markdown("#### Edge cases & production traps")
        st.markdown(edge_cases)
    spot_the_bug = selected_chapter.get("spot_the_bug")
    if spot_the_bug:
        with st.expander("🐛 Spot the bug (diagnose before expanding your notes)", expanded=True):
            st.markdown(spot_the_bug)
    result = selected_chapter.get("result")
    if result:
        st.markdown("#### Expected result")
        st.write(result)
    lab = selected_chapter.get("lab") or selected_chapter.get("challenge")
    if lab:
        st.markdown("#### Practical lab")
        st.write(lab)
    interview = selected_chapter.get("interview")
    if interview:
        st.markdown("#### Interview defence")
        st.write(interview)
    deep_chapter = build_deep_lesson(
        track["id"],
        selected_chapter["title"],
        selected_chapter.get("lesson") or selected_chapter.get("idea") or "",
        selected_chapter.get("code") or selected_chapter.get("sql") or "",
        selected_chapter.get("worked") or selected_chapter.get("walk") or "",
        selected_chapter.get("lab") or selected_chapter.get("challenge") or "",
        selected_chapter.get("interview") or "",
        selected_chapter.get("quiz") or {},
    )
    with st.expander("🧠 9-Layer Deep Study Mode · notes + 27 recall checks", expanded=False):
        render_deep_study(
            track["id"],
            selected_chapter["title"],
            deep_chapter,
            f"story_{track['id']}_{chapter_id}",
        )
    video = selected_chapter.get("video")
    if video:
        st.markdown(f"[Related lecture video]({video})")

    quiz = selected_chapter.get("quiz") or {}
    question = quiz.get("q") or selected_chapter.get("challenge")
    options = quiz.get("options") or selected_chapter.get("opts")
    correct_answer = quiz.get("answer")
    explanation = quiz.get("why") or selected_chapter.get("explain")
    if question and options and isinstance(correct_answer, int):
        st.markdown("#### Knowledge check")
        st.write(question)
        answer = st.radio(
            "Choose one answer",
            options,
            index=None,
            key=f"meridian_quiz_{chapter_id}",
        )
        if st.button("Check answer", key=f"meridian_check_{chapter_id}"):
            is_correct = answer == options[correct_answer]
            progress["quiz_results"][chapter_id] = is_correct
            if _save_local_progress(
                save_story_progress,
                progress,
                "Knowledge-check result saved locally.",
            ):
                if is_correct:
                    st.success(explanation or "Correct.")
                else:
                    st.error("Not quite. Review the explanation and try again.")
                    if explanation:
                        st.info(explanation)
    elif explanation:
        st.info(explanation)

    st.divider()
    note = st.text_area(
        "Lab evidence / teach-back note",
        value=progress["notes"].get(chapter_id, ""),
        height=160,
        max_chars=10000,
        key=f"meridian_note_{chapter_id}",
        placeholder=(
            "Record what you built or tested, the result, an edge case, and "
            "what you can now explain without notes."
        ),
    )
    lab_completed = st.checkbox(
        "I completed the practical lab and can defend my result",
        value=chapter_id in completed,
        key=f"meridian_lab_done_{chapter_id}",
    )
    if st.button(
        "Save chapter evidence",
        type="primary",
        key=f"meridian_save_{chapter_id}",
    ):
        progress["notes"][chapter_id] = note.strip()
        progress["last_chapter"] = chapter_id
        quiz_passed = progress["quiz_results"].get(chapter_id) is True
        if lab_completed and quiz_passed and len(note.strip()) >= 40:
            completed.add(chapter_id)
        else:
            completed.discard(chapter_id)
            if lab_completed:
                st.error(
                    "To complete this chapter, pass its knowledge check and save "
                    "at least 40 characters of lab evidence."
                )
        progress["completed"] = sorted(completed)
        _save_local_progress(
            save_story_progress,
            progress,
            "Chapter evidence saved locally.",
            rerun=True,
        )


def render_sql_foundations():
    """Render SQL foundations, objective diagnostic, missions and read-only sandbox."""
    st.markdown(
        '<div class="hero-title">🧭 SQL Foundations</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="hero-sub">Build reliable SQL from grain and joins through '
        'windows, cohorts and query plans.</div>',
        unsafe_allow_html=True,
    )
    try:
        progress = load_sql_progress()
    except ValueError as exc:
        st.error(f"SQL Foundations progress could not be loaded: {exc}")
        return

    completed = set(progress["completed"])
    first, second = st.columns(2)
    first.metric("Missions with evidence", f"{len(completed)}/{len(SQL_CHAPTERS)}")
    score = progress["diagnostic_score"]
    second.metric(
        "Diagnostic score",
        f"{score}/{len(SQL_DIAGNOSTIC)}" if score is not None else "Not taken",
    )
    st.progress(len(completed) / len(SQL_CHAPTERS))
    diagnostic_tab, mission_tab, sandbox_tab = st.tabs(
        ["Diagnostic", "Mission path", "Read-only SQL lab"]
    )

    with diagnostic_tab:
        st.markdown(
            "Answer all questions to establish a baseline. The score is objective; "
            "it identifies topics to revisit, not a credential."
        )
        diagnostic_answers = {}
        for index, question in enumerate(SQL_DIAGNOSTIC):
            previous = progress["diagnostic_answers"].get(str(index))
            diagnostic_answers[str(index)] = st.radio(
                f"{index + 1}. {question['q']}",
                question["opts"],
                index=previous,
                key=f"sql_diagnostic_{index}",
            )
        if st.button("Grade diagnostic", type="primary", key="sql_grade_diagnostic"):
            if any(answer is None for answer in diagnostic_answers.values()):
                st.error("Answer all diagnostic questions before grading.")
            else:
                answer_indices = {
                    str(index): question["opts"].index(
                        diagnostic_answers[str(index)]
                    )
                    for index, question in enumerate(SQL_DIAGNOSTIC)
                }
                score = sum(
                    answer_indices[str(index)] == question["a"]
                    for index, question in enumerate(SQL_DIAGNOSTIC)
                )
                progress["diagnostic_answers"] = answer_indices
                progress["diagnostic_score"] = score
                _save_local_progress(
                    save_sql_progress,
                    progress,
                    f"Diagnostic graded: {score}/{len(SQL_DIAGNOSTIC)}.",
                    rerun=True,
                )
        if progress["diagnostic_score"] is not None:
            st.markdown("#### Answer review")
            for index, question in enumerate(SQL_DIAGNOSTIC):
                chosen = progress["diagnostic_answers"].get(str(index))
                is_correct = chosen == question["a"]
                st.markdown(
                    f"**{index + 1}. {'Correct' if is_correct else 'Review'}** — "
                    f"{question['why']}"
                )

    with mission_tab:
        selected = st.selectbox(
            "Choose a SQL mission",
            SQL_CHAPTERS,
            format_func=lambda chapter: (
                f"{'✅' if chapter['id'] in completed else '○'} "
                f"{chapter['title']}"
            ),
            key="sql_mission_select",
        )
        chapter_id = selected["id"]
        st.markdown(f"### {selected['title']}")
        st.info(selected["scene"])
        st.markdown("#### Concept")
        st.markdown(selected["idea"])
        st.markdown("#### Worked example")
        st.markdown(selected["walk"])
        st.markdown("#### Query")
        st.code(selected["sql"], language="sql")
        st.markdown("#### Interpretation")
        st.write(selected["result"])
        st.markdown("#### Practical challenge")
        st.write(selected["challenge"])
        deep_mission = build_deep_lesson(
            "sql",
            selected["title"],
            selected["idea"],
            selected["sql"],
            selected["walk"],
            selected["challenge"],
            selected["explain"],
            {
                "q": selected["challenge"],
                "options": selected["opts"],
                "answer": selected["answer"],
            },
        )
        with st.expander("🧠 Handwritten deep study + recall checks", expanded=False):
            render_deep_study(
                "sql",
                selected["title"],
                deep_mission,
                f"sql_mission_{chapter_id}",
            )
        answer = st.radio(
            "Knowledge check: " + selected["challenge"],
            selected["opts"],
            index=None,
            key=f"sql_mission_answer_{chapter_id}",
        )
        if st.button("Check mission answer", key=f"sql_mission_check_{chapter_id}"):
            is_correct = answer == selected["opts"][selected["answer"]]
            progress["quiz_answers"][chapter_id] = is_correct
            if _save_local_progress(
                save_sql_progress,
                progress,
                "Mission answer saved locally.",
            ):
                if is_correct:
                    st.success(selected["explain"])
                else:
                    st.error("Not quite. Review the explanation and try again.")
                    st.info(selected["explain"])
        note = st.text_area(
            "Lab evidence / teach-back note",
            value=progress["notes"].get(chapter_id, ""),
            height=140,
            max_chars=10000,
            key=f"sql_mission_note_{chapter_id}",
            placeholder=(
                "Record your query, expected and actual row grain, edge cases, "
                "and how you checked the result."
            ),
        )
        lab_completed = st.checkbox(
            "I completed the mission exercise",
            value=chapter_id in completed,
            key=f"sql_mission_done_{chapter_id}",
        )
        if st.button(
            "Save mission evidence",
            type="primary",
            key=f"sql_mission_save_{chapter_id}",
        ):
            progress["notes"][chapter_id] = note.strip()
            quiz_passed = progress["quiz_answers"].get(chapter_id) is True
            if lab_completed and quiz_passed and len(note.strip()) >= 40:
                completed.add(chapter_id)
            else:
                completed.discard(chapter_id)
                if lab_completed:
                    st.error(
                        "To complete this mission, pass its knowledge check and "
                        "save at least 40 characters of lab evidence."
                    )
            progress["completed"] = sorted(completed)
            _save_local_progress(
                save_sql_progress,
                progress,
                "Mission evidence saved locally.",
                rerun=True,
            )

    with sandbox_tab:
        st.markdown(
            "The in-memory SQLite lab contains synthetic customer and transaction "
            "rows. It accepts one read-only query and returns at most 200 rows."
        )
        query = st.text_area(
            "SQL query",
            value=(
                "SELECT customer_id, SUM(amount) AS total_spend\n"
                "FROM transactions\n"
                "GROUP BY customer_id\n"
                "ORDER BY total_spend DESC"
            ),
            height=180,
            key="sql_foundations_query",
            max_chars=10000,
        )
        if st.button("Run query", type="primary", key="sql_foundations_run_query"):
            try:
                columns, rows = run_sql_query(query)
            except ValueError as exc:
                st.error(str(exc))
            else:
                st.dataframe(
                    [dict(zip(columns, row)) for row in rows],
                    use_container_width=True,
                )
                st.caption(f"Returned {len(rows)} row(s), capped at 200.")


def render_restart_plan():
    st.markdown("# 🗓️ Restart Plan — Aaj se, bina guilt ke")
    st.markdown(
        "**28 December 2026 se fresh start.** Pichhle kuch din miss hue? Koi backlog nahi, koi punishment nahi. "
        "Aaj ka kaam aaj se shuru. Target 7 focused hours/week hai—family aur work ke saath sustainable pace."
    )
    st.success("Rule: consistency beats intensity. Ek din miss hua toh next planned session par wapas. Double workload nahi.")
    st.markdown("## Pehle 14 din: Prompt → Context → Harness")
    weeks = [
        ("Week 1 · 28 Dec–3 Jan", "Prompt engineering foundations", ["Day 1: AI/LLM ko instruction kaise samajh aati hai? Prompt anatomy: task, context, constraints, output format.", "Day 2: Zero-shot vs few-shot. Same task par 3 prompts likho aur outputs compare karo.", "Day 3: Role, audience, tone, delimiters aur structured output. JSON output ko validate karna seekho.", "Weekend lab: Banking analytics ke 5 reusable prompts banao—SQL, PySpark, RCA, data quality, requirement breakdown."], "Deliverable: Prompt Library v1 + 5 test cases."),
        ("Week 2 · 4–10 Jan", "Prompt testing + context engineering intro", ["Day 1: Prompt failure modes—ambiguity, missing context, conflicting instructions.", "Day 2: Examples, decomposition, verification and critique loops.", "Day 3: Context window, tokens, attention limits, lost-in-the-middle intuition.", "Weekend lab: Ek business question ke liye context pack banao; irrelevant context remove karke answer quality compare karo."], "Deliverable: Prompt evaluation sheet + context pack."),
        ("Week 3 · 11–17 Jan", "Context engineering", ["Day 1: Context sources—system instructions, user input, files, retrieval, memory and tools.", "Day 2: Context selection, ranking, compression and freshness.", "Day 3: RAG basics—chunking, embeddings, vector search, metadata filters.", "Weekend lab: Fictional HR policy Q&A design; answer ke saath source citation and abstention rule."], "Deliverable: Context architecture diagram + 10 evaluation questions."),
        ("Week 4 · 18–24 Jan", "Harness engineering", ["Day 1: Model call lifecycle, tool schemas, structured outputs and retries.", "Day 2: State, control flow, permissions, timeouts and failure handling.", "Day 3: Test harness, traces, logging, guardrails and human approval.", "Weekend lab: HR analytics assistant ka end-to-end harness design; SQL tool vs RAG kab use hoga decide karo."], "Deliverable: Assistant design + failure-mode register."),
        ("Week 5 · 25–31 Jan", "SQL analytical depth", ["Day 1: Grain, joins, NULL semantics and aggregation traps.", "Day 2: Window functions—ROW_NUMBER, RANK, DENSE_RANK, LAG and LEAD.", "Day 3: Window frames, CTEs, cohort and month-over-month analysis.", "Weekend lab: Attrition and headcount investigation using fictional employee tables."], "Deliverable: 10 reviewed SQL queries with explanations."),
        ("Week 6 · 1–7 Feb", "Dimensional modelling", ["Day 1: OLTP vs OLAP; why analytics needs a model.", "Day 2: Fact table grain, dimensions, surrogate keys and star schema.", "Day 3: SCD Type 1/2, snapshots, late-arriving dimensions.", "Weekend lab: HR headcount/attrition star schema with sample rows and metric definitions."], "Deliverable: ERD/star schema + data dictionary."),
        ("Week 7 · 8–14 Feb", "Data engineering foundations", ["Day 1: Data lifecycle, batch vs streaming, source-to-consumption architecture.", "Day 2: Idempotency, CDC, schema evolution, data contracts and orchestration.", "Day 3: Data quality, observability, lineage, SLAs and recovery.", "Weekend lab: Design a config-driven incremental HR pipeline."], "Deliverable: Pipeline architecture + DQ rules."),
        ("Week 8 · 15–21 Feb", "PySpark execution model", ["Day 1: DataFrame transformations/actions, lazy evaluation and DAG.", "Day 2: Partitions, jobs, stages, tasks and shuffle.", "Day 3: Catalyst plans, explain(), narrow vs wide transformations.", "Weekend lab: Implement a small synthetic ETL and inspect physical plans."], "Deliverable: Working PySpark notebook + annotated plan."),
        ("Week 9 · 22–28 Feb", "Spark performance", ["Day 1: Join strategies, broadcast joins and shuffle joins.", "Day 2: Skew, AQE, partition sizing and file layout.", "Day 3: Caching, memory, Delta Lake and incremental writes.", "Weekend lab: Benchmark two join strategies and explain why results differ."], "Deliverable: Performance note with measurements."),
        ("Week 10 · 1–7 Mar", "Fabric and enterprise architecture", ["Day 1: OneLake, Lakehouse vs Warehouse, medallion architecture.", "Day 2: Data Factory pipelines, notebooks, orchestration and deployment boundaries.", "Day 3: Governance, access, lineage, capacity and cost controls.", "Weekend lab: Design a governed People Analytics lakehouse."], "Deliverable: Fabric reference architecture."),
        ("Week 11 · 8–14 Mar", "LLM fundamentals", ["Day 1: Tokens, embeddings, positional information and next-token prediction.", "Day 2: Self-attention with a small worked example; Q, K, V intuition.", "Day 3: Transformer blocks, training vs inference, context length and KV cache.", "Weekend lab: Trace a tiny text example through tokenisation, embeddings and attention."], "Deliverable: Explain transformer inference without notes."),
        ("Week 12 · 15–21 Mar", "RAG + evaluation integration", ["Day 1: Retrieval pipeline, chunking, embeddings, hybrid search and reranking.", "Day 2: Faithfulness, relevance, groundedness, answer quality and test datasets.", "Day 3: SQL tool + RAG routing, permissions, prompt injection and abstention.", "Weekend capstone: Present an HR analytics assistant architecture, evaluation plan and risk register."], "Deliverable: Portfolio-ready architecture walkthrough."),
    ]
    for title, focus, tasks, output in weeks:
        with st.expander(f"{title} — {focus}", expanded=title.startswith("Week 1")):
            for task in tasks:
                st.markdown(f"- [ ] {task}")
            st.caption(output)
    st.markdown("## Weekly rhythm — 7 hours, realistic")
    st.markdown(
        "| Day | Time | Kaam |\n|---|---:|---|\n"
        "| Monday | 45 min | AXIOM lesson: intuition + fundamentals |\n"
        "| Tuesday | 45 min | Book reading + notes |\n"
        "| Wednesday | 45 min | Conversation Room: Socratic tutor |\n"
        "| Thursday | 45 min | Worked examples / code tracing |\n"
        "| Friday | Rest | No guilt, no compulsory study |\n"
        "| Saturday | 2 hours | Hands-on lab / build |\n"
        "| Sunday | 2 hours | Revision, mock interview, weekly review |"
    )


# ═══════════════════════════════════════════════════════════════════════
# 9. PAGE ROUTING (Sidebar selection ke hisab se view render karta hai)
# ═══════════════════════════════════════════════════════════════════════
if page == "🛰️ Daily Command Centre":
    render_daily_command_centre()
elif page == "🗣️ Learn by Conversation":
    render_conversation_coach()
elif page == "🗓️ Restart Plan — From Today":
    render_restart_plan()
elif page == "🏠 Dashboard (Carrom Board)":
    render_dashboard()
elif page == "📖 2027 Story Curriculum":
    render_story_curriculum()
elif page == "🧭 Learning Intelligence":
    render_learning_intelligence()
elif page == "🎓 CME295 → CS336 Deep Path":
    render_cme295_pathway()
elif page == "🧑‍🏫 AI Tools Academy":
    render_ai_tools_academy()
elif page == "📚 Career Bookshelf":
    render_career_bookshelf()
elif page == "🧰 AI Tools & Engineering Stack":
    render_ai_tools_stack()
elif page == "📚 Meridian Technical Library":
    render_meridian_technical_library()
elif page == "🧭 SQL Foundations":
    render_sql_foundations()
elif page == "🔄 SQL Refresher":
    render_sql_refresher_page()
elif page == "🏗️ System Design":
    render_topic_page({}, module=system_design)
elif page == "🎛️ Prompt, Context & Harness":
    render_topic_page({}, module=prompt_context_harness)
elif page == "🐍 Python 8-Week Plan":
    render_python_start_plan()
elif page == "📝 Daily Notes":
    render_daily_notes()
elif page == "🎯 Interview Prep":
    render_interview_prep()
elif page == "🐍 Python Core":
    render_topic_page({}, module=python_core)
elif page == "⚡ Async Python":
    render_topic_page({}, module=async_python)
elif page == "☁️ Cloud Architecture":
    render_topic_page({}, module=cloud_architecture)
elif page == "🐻‍❄️ Polars":
    render_topic_page(ALL_TOPICS["polars"])
elif page == "🌊 Dask":
    render_topic_page(ALL_TOPICS["dask"])
elif page == "💥 PySpark":
    render_topic_page(ALL_TOPICS["pyspark"])
elif page == "🧵 Microsoft Fabric":
    render_topic_page(ALL_TOPICS["fabric"])
elif page == "🤖 ML Revision":
    render_topic_page(ALL_TOPICS["ml"])
elif page == "🗄️ SQL Advanced":
    render_topic_page(ALL_TOPICS["sql"])
elif page == "🧠 LLM & Transformers":
    render_topic_page(ALL_TOPICS["llm"])
elif page == "🤗 Hugging Face":
    render_topic_page(ALL_TOPICS["huggingface"])
elif page == "📚 RAG":
    render_topic_page(ALL_TOPICS["rag"])
elif page == "🛡️ Guardrails":
    render_topic_page(ALL_TOPICS["guardrails"])
elif page == "📊 LLM Evaluation":
    render_topic_page(ALL_TOPICS["llm_eval"])
elif page == "🏆 Achievements & Kudos":
    render_achievements()
elif page == "🛠️ App Code (Comments)":
    render_code_showcase()

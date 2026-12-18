r"""
AXIOM AI Tutor — Main Streamlit Application (Hinglish + Carrom & Kudos Edition)
================================================================================
Run karne ka command:
    .\.venv\Scripts\python.exe -m streamlit run tutor\app.py --server.port 8501

Architecture Overview (Yeh file kaise kaam karti hai):
1. Page Config & CSS Injection: `theme.css` load karke Carrom Board + Kudos styling lagata hai.
2. Gamification Init: `progress.json` se user ka XP, Carrom Coins, Kudos aur Badges load karta hai.
3. Sidebar Navigation: 14 learning modules + Python Plan + Daily Notes + Interview Prep + Code Viewer.
4. Topic Renderer: Har module ko 4 tabs mein dikhata hai, aur Quizzes ko 3 difficulty tiers
   (Medium ⚪, Hard ⚫, Expert 🔴) mein divide karta hai.
5. Behind-The-Scenes Code Viewer: User ko app ka commented source code UI ke andar hi dikhata hai!
"""

import os
import sys
import json
import datetime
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
from content import python_core, async_python, cloud_architecture, system_design
from content.topics import ALL_TOPICS

# ── 4. Session State & Daily Login Bonus Initialize Karo ─────────────────────
init()

# ── 5. Sidebar Scoreboard & Navigation Menu ──────────────────────────────────
progress_sidebar()

with st.sidebar:
    st.markdown("---")
    st.markdown("### 🗺️ Kahan Chalna Hai?")
    NAV_OPTIONS = [
        "🏠 Dashboard (Carrom Board)",
        "📖 2027 Story Curriculum",
        "🏗️ System Design",
        "🐍 Python 8-Week Plan",
        "📝 Daily Notes",
        "🎯 Interview Prep",
        "🐍 Python Core",
        "🗄️ SQL Advanced",
        "⚡ Async Python",
        "☁️ Cloud Architecture",
        "💥 PySpark",
        "🧵 Microsoft Fabric",
        "📚 RAG",
        "🧠 LLM & Transformers",
        "🛡️ Guardrails",
        "📊 LLM Evaluation",
        "🤖 ML Revision",
        "🐻‍❄️ Polars",
        "🤗 Hugging Face",
        "🌊 Dask",
        "🏆 Achievements & Kudos",
        "🛠️ App Code (Comments)",
    ]
    # Dashboard card click se aaya navigation target selectbox render hone se pehle apply karte hain
    if "nav_page" not in st.session_state:
        st.session_state.nav_page = NAV_OPTIONS[0]
    elif st.session_state.nav_page == "📖 6-Month Story Curriculum":
        st.session_state.nav_page = "📖 2027 Story Curriculum"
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


# ═══════════════════════════════════════════════════════════════════════
# 1. DASHBOARD (CARROM ARENA + MODULE GRID + VANI READINESS)
# ═══════════════════════════════════════════════════════════════════════

def render_dashboard():
    """Render the study dashboard, module index, and annual Meridian Relay roadmap."""
    st.markdown('<div class="hero-title">🎯 AXIOM CARROM AI TUTOR</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="hero-sub">An original space-opera campaign for mastering banking analytics and enterprise AI in 2027</div>',
        unsafe_allow_html=True,
    )
    st.markdown("<br>", unsafe_allow_html=True)

    d = st.session_state.gdata
    xp = d.get("xp", 0)
    _, lvl_name, _ = get_level(xp)
    done = d.get("completed_topics", [])

    # Key metrics strip (5 columns)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric("⚡ Total XP", xp)
    c2.metric("🎖️ Carrom Rank", lvl_name.split(" ", 1)[1] if " " in lvl_name else lvl_name)
    c3.metric("✅ Modules Pocketed", f"{len(done)}/{TOTAL_MODULES}")
    c4.metric("🔥 Striker Streak", d.get("quiz_streak", 0))
    c5.metric("👏 Kudos", d.get("kudos_count", 0))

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
        "Core Engineering Modules",
        "Train the skills the Meridian Relay crew needs; use the curriculum for weekly sequencing and proof.",
    )

    # Modules are the subject index; the story curriculum provides the learning sequence.
    TOPIC_META = [
        ("🏗️", "System Design",      "AI Gateways, CDC-to-Vector, ACLs, VPC & FDE",    "#be123c", "system_design", "🏗️ System Design"),
        ("🐍", "Python Core",        "Closures, decorators, generators, typing",       "#10b981", "python_core",   "🐍 Python Core"),
        ("🗄️", "SQL Advanced",       "Window functions, recursive CTEs, EXPLAIN",      "#f59e0b", "sql",           "🗄️ SQL Advanced"),
        ("⚡", "Async Python",       "asyncio, TaskGroup, semaphores, queues",         "#f59e0b", "async",         "⚡ Async Python"),
        ("☁️", "Cloud Architecture", "Azure, GCP, AWS, Managed Identity, FinOps",      "#0ea5e9", "cloud",         "☁️ Cloud Architecture"),
        ("💥", "PySpark",            "Catalyst, skew tuning, broadcast, Delta Lake",   "#ef4444", "pyspark",       "💥 PySpark"),
        ("🧵", "Microsoft Fabric",   "OneLake shortcuts, Direct Lake, V-Order",        "#8b5cf6", "fabric",        "🧵 Microsoft Fabric"),
        ("📚", "RAG",                "Hybrid search, Reranking, CRAG, Lost-in-Middle", "#06b6d4", "rag",           "📚 RAG"),
        ("🧠", "LLM & Transformers", "Attention math, KV Cache, FlashAttn, QLoRA",     "#a855f7", "llm",           "🧠 LLM & Transformers"),
        ("🛡️", "Guardrails",         "PII masking, prompt injection, constrained JSON","#ef4444", "guardrails",    "🛡️ Guardrails"),
        ("📊", "LLM Evaluation",     "RAGAS, Judge alignment, CI/CD eval gates",       "#ec4899", "llm_eval",      "📊 LLM Evaluation"),
        ("🤖", "ML Revision",        "Bias-variance, Lasso/Ridge, ensembles, metrics", "#10b981", "ml",            "🤖 ML Revision"),
        ("🐻‍❄️", "Polars",             "Rust LazyFrames, window functions, streaming",   "#06b6d4", "polars",        "🐻‍❄️ Polars"),
        ("🤗", "Hugging Face",       "Pipelines, SFTTrainer, dynamic padding, PEFT",   "#eab308", "huggingface",   "🤗 Hugging Face"),
        ("🌊", "Dask",               "Parallel DataFrames, delayed DAGs, clusters",    "#3b82f6", "dask",          "🌊 Dask"),
    ]

    cols = st.columns(4)
    for i, (em, ttl, desc, col, key, nav_target) in enumerate(TOPIC_META):
        with cols[i % 4]:
            card(em, ttl, desc, col, done=(key in done))
            if st.button(f"{em} {ttl} Kholo →", key=f"dash_open_{key}", width="stretch"):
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

    tab_labels = [
        "📖 Lessons & Code Labs",
        "🎯 Quizzes (Medium / Hard / Expert)",
        "🎥 Free Courses & eBooks",
        "🏛️ Architect Deep-Dive",
    ]
    t1, t2, t3, t4 = st.tabs(tab_labels)

    # ── TAB 1: LESSONS ──
    with t1:
        if not lessons:
            st.info("🚧 Is module ke lessons update ho rahe hain.")
        for i, lesson in enumerate(lessons):
            with st.expander(f"📖 Lesson {i+1}: {lesson['title']}  (+{lesson['xp']} XP)", expanded=(i == 0)):
                lesson_key = f"{key}_lesson_{lesson['id']}_read"
                st.markdown(lesson["content"])
                if lesson.get("code"):
                    code_example(lesson["code"], title="Production Code Pattern (Comments ke saath)")
                if lesson.get("tip"):
                    tip_box(lesson["tip"])
                if lesson.get("warning"):
                    warning_box(lesson["warning"])

                col1, _ = st.columns([1, 4])
                with col1:
                    if lesson_key not in st.session_state:
                        if st.button(f"✅ Padh Liya (+{lesson['xp']} XP)", key=f"btn_{lesson_key}"):
                            st.session_state[lesson_key] = True
                            add_xp(lesson["xp"], f"Padh liya: {lesson['title']}")
                            st.rerun()
                    else:
                        st.markdown('<span class="badge badge-green">✓ Padh Liya</span>', unsafe_allow_html=True)

        if lessons:
            st.markdown("---")
            all_read = all(f"{key}_lesson_{l['id']}_read" in st.session_state for l in lessons)
            if all_read and not is_done:
                if st.button("🏆 Module Complete Karo — Red Queen 🔴 + 100 XP + Badge!", key=f"complete_{key}"):
                    mark_topic_complete(key)
                    st.rerun()
            elif is_done:
                success_box(f"Shabaash! {emoji} module complete ho chuka hai aur Badge unlock ho gaya!")
            else:
                st.caption("💡 Tip: Saare lessons 'Padh Liya' mark karne par Module Complete button unlock hoga.")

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

    tab1, tab2, tab3 = st.tabs(["📅 8-Week Roadmap", "⏱️ Daily 90-Min Loop", "🧪 Python Diagnostic (Med/Hard/Exp)"])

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
        section_header("⏱️", "Daily 90-Minute Study Formula")
        st.markdown("""
| Minutes | Kaam | Success Check |
|---:|---|---|
| 10 | Kal ka Recall | Bina notes dekhe 3 concepts explain karo |
| 25 | Lesson / Docs Padho | Ek architecture rule aur ek trade-off note karo |
| 35 | Code From Scratch | Ek working script + edge-case assertion likho |
| 10 | Interview Drill | 3-5 crisp sentences mein aloud answer do |
| 10 | Daily Notes Save | Aaj kya seekha, blocker aur kal ka target save karo |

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
        minutes = st.number_input("Kitne minutes padhai ki?", 0, 600, int(existing.get("minutes", 90)), step=5, key=f"notes_minutes_{date_key}")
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


# ═══════════════════════════════════════════════════════════════════════
# 9. PAGE ROUTING (Sidebar selection ke hisab se view render karta hai)
# ═══════════════════════════════════════════════════════════════════════
if page == "🏠 Dashboard (Carrom Board)":
    render_dashboard()
elif page == "📖 2027 Story Curriculum":
    render_story_curriculum()
elif page == "🏗️ System Design":
    render_topic_page({}, module=system_design)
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

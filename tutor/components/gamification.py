"""
AXIOM AI Tutor — Gamification Engine (Carrom Coins + Kudos + XP + Badges)
==========================================================================
Yeh module app ka pura game loop manage karta hai:
1. XP & Carrom Levels: Gully Striker se lekar Grand Slam Architect tak.
2. Carrom Coins (Goti):
   - Medium Quiz sahi -> White Coin ⚪ (+25 XP)
   - Hard Quiz sahi   -> Black Coin ⚫ (+40 XP)
   - Expert Quiz sahi -> Red Queen 🔴 (+60 XP + 2 Kudos!)
3. Kudos System: Streak, fast speed (<10s), aur module completion par Kudos milte hain.
4. Persistence: Sab kuch local JSON file `tutor/progress.json` mein save hota hai.
"""

import json
import os
import datetime
import streamlit as st

# Progress file ka absolute/relative path resolve kar rahe hain
SAVE_FILE = os.path.join(os.path.dirname(__file__), "..", "progress.json")

# Carrom-themed Hinglish Rank Ladder: (minimum_xp, display_title, hex_color)
LEVELS = [
    (0,    "🥚 Gully Striker",         "#6b7280"),
    (200,  "⚪ White Goti Rookie",     "#10b981"),
    (500,  "⚫ Black Goti Pro",        "#3b82f6"),
    (900,  "🎯 Board Breaker",         "#f59e0b"),
    (1500, "🔥 Rebound Ustad",         "#8b5cf6"),
    (2500, "🔴 Queen Hunter",          "#ec4899"),
    (4000, "🏆 Carrom Maharaj",        "#f43f5e"),
    (6000, "👑 Grand Slam Architect",  "#d97706"),
]

# Sabhi 15 Modules + Carrom/Kudos Skill Badges (Hinglish descriptions ke saath)
BADGES = {
    "system_design":  ("🏗️", "System Architect",    "Enterprise AI System Design & FDE architecture mastered!"),
    "prompt_context_harness": ("🎛️", "Harness Architect", "Prompt contracts, authorized context & safe harnesses mastered!"),
    "python_core":    ("🐍", "Python Ustad",        "Python Core module complete kar liya!"),
    "async":          ("⚡", "Async Ninja",         "Async Python ka event loop jeet liya!"),
    "polars":         ("🐻‍❄️", "Polar Explorer",      "Polars DataFrames ko speed se pocket kiya!"),
    "dask":           ("🌊", "Dask Surfer",         "Dask distributed graphs par mastery!"),
    "pyspark":        ("💥", "Spark Commander",     "PySpark Catalyst optimizer crack kiya!"),
    "fabric":         ("🧵", "Fabric Weaver",       "Microsoft Fabric OneLake architect bane!"),
    "cloud":          ("☁️", "Cloud Badshah",       "Azure, GCP & AWS Cloud module complete!"),
    "ml":             ("🤖", "ML Maestro",          "Classical ML foundations solid kiye!"),
    "sql":            ("🗄️", "SQL Jadugar",         "Advanced SQL windows & CTEs master kiye!"),
    "llm":            ("🧠", "LLM Whisperer",       "Transformers & Attention math samajh liya!"),
    "huggingface":    ("🤗", "HF Champion",         "Hugging Face pipelines & PEFT ship kiya!"),
    "rag":            ("📚", "RAG Architect",       "Production RAG & Hybrid Search build kiya!"),
    "guardrails":     ("🛡️", "Safety Guardian",     "AI Guardrails & PII safety lagayi!"),
    "llm_eval":       ("📊", "Eval Expert",         "RAGAS & LLM-as-Judge mastered!"),
    "quiz_streak_3":  ("🎯", "Hat-Trick Striker",   "Lagatar 3 sahi shots (3-quiz streak)!"),
    "quiz_streak_5":  ("🏹", "Sharpshooter",        "Lagatar 5 sahi shots (5-quiz streak)!"),
    "quiz_streak_10": ("⭐", "Carrom Legend",       "Lagatar 10 sahi shots (10-quiz streak)!"),
    "queen_cover":    ("🔴", "Queen + Cover!",      "Expert quiz sahi karke Red Queen pocket ki!"),
    "speedster":      ("💨", "Tez Striker",         "10 second se kam mein quiz crack kiya!"),
    "kudos_hero":     ("👏", "Kudos Magnet",        "10+ Kudos collect kiye!"),
}

# Difficulty-wise XP aur Carrom Coin mapping
DIFFICULTY_REWARDS = {
    "Medium": {"xp": 25, "coin_field": "carrom_white", "coin_label": "⚪ White Goti", "kudos": 1},
    "Hard":   {"xp": 40, "coin_field": "carrom_black", "coin_label": "⚫ Black Goti", "kudos": 2},
    "Expert": {"xp": 60, "coin_field": "carrom_queen", "coin_label": "🔴 Red Queen",  "kudos": 3},
}

TOPIC_XP = {
    "lesson_read": 10,
    "quiz_correct": 25,
    "topic_complete": 100,
    "daily_login": 30,
}

# Total curriculum modules count (ab 16 hain: core + System Design + Prompt, Context & Harness)
TOTAL_MODULES = 16


def _default_data() -> dict:
    """Naya user profile dict return karta hai safe defaults ke saath."""
    return {
        "xp": 0,
        "badges": [],
        "completed_topics": [],
        "quiz_streak": 0,
        "best_streak": 0,
        "last_login": None,
        "total_quizzes": 0,
        "correct_quizzes": 0,
        "sessions": 0,
        "python_plan_complete": [],
        "completed_lessons": [],
        # Carrom & Kudos counters
        "carrom_white": 0,
        "carrom_black": 0,
        "carrom_queen": 0,
        "kudos_count": 0,
        "kudos_log": [],
    }


def _load() -> dict:
    """JSON file se saved progress load karta hai aur missing keys ko fill karta hai."""
    defaults = _default_data()
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                loaded = json.load(f)
        except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError(
                f"Unable to read Carrom progress file ({type(exc).__name__})."
            ) from exc
        if not isinstance(loaded, dict):
            raise ValueError("Carrom progress data must be a JSON object.")
        # Merge defaults to upgrade older progress files without discarding saved values.
        for key, val in defaults.items():
            loaded.setdefault(key, val)
        return loaded
    return defaults


def _save(data: dict):
    """Updated progress dict ko safely disk par write karta hai."""
    os.makedirs(os.path.dirname(SAVE_FILE), exist_ok=True)
    temporary_file = f"{SAVE_FILE}.tmp"
    with open(temporary_file, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    os.replace(temporary_file, SAVE_FILE)


def init():
    """App start hote hi session_state initialize karta hai aur daily login bonus deta hai."""
    if "gdata" not in st.session_state:
        st.session_state.gdata = _load()
        d = st.session_state.gdata
        today = datetime.date.today().isoformat()
        if d.get("last_login") != today:
            d["xp"] += TOPIC_XP["daily_login"]
            d["last_login"] = today
            d["sessions"] = d.get("sessions", 0) + 1
            d["kudos_count"] = d.get("kudos_count", 0) + 1
            d.setdefault("kudos_log", []).insert(0, f"📅 {today}: Daily Login Bonus (+30 XP, +1 Kudos)!")
            d["kudos_log"] = d["kudos_log"][:12]
        _save(d)


def get_level(xp: int) -> tuple:
    """Current XP ke hisab se user ka Carrom Level return karta hai."""
    lvl = LEVELS[0]
    for threshold, name, color in LEVELS:
        if xp >= threshold:
            lvl = (threshold, name, color)
        else:
            break
    return lvl


def get_next_level(xp: int) -> tuple:
    """Agle level ka threshold aur naam batata hai progress bar ke liye."""
    for threshold, name, color in LEVELS:
        if xp < threshold:
            return (threshold, name, color)
    return LEVELS[-1]


def add_xp(amount: int, reason: str = ""):
    """User ke account mein XP add karke toast notification dikhata hai."""
    d = st.session_state.gdata
    d["xp"] = d.get("xp", 0) + amount
    _save(d)
    if reason:
        st.toast(f"⚡ +{amount} XP — {reason}", icon="🎯")


def record_lesson_read(data: dict, topic_key: str, lesson_id: str) -> bool:
    """Persist a lesson completion marker once, so reloads cannot award XP again."""
    if not topic_key.strip() or not lesson_id.strip():
        raise ValueError("Topic and lesson identifiers are required.")
    completed = data.setdefault("completed_lessons", [])
    lesson_key = f"{topic_key}:{lesson_id}"
    if lesson_key in completed:
        return False
    completed.append(lesson_key)
    return True


def give_kudos(message: str, count: int = 1):
    """Kudos points add karta hai, log mein record karta hai, aur badge check karta hai."""
    d = st.session_state.gdata
    d["kudos_count"] = d.get("kudos_count", 0) + count
    stamp = datetime.datetime.now().strftime("%H:%M")
    log = d.setdefault("kudos_log", [])
    log.insert(0, f"👏 [{stamp}] +{count} Kudos — {message}")
    d["kudos_log"] = log[:12]  # Sirf latest 12 kudos entries rakhte hain
    _save(d)
    if d["kudos_count"] >= 10:
        award_badge("kudos_hero")


def award_badge(badge_key: str):
    """Naya badge unlock hone par balloons aur Hinglish toast trigger karta hai."""
    d = st.session_state.gdata
    if badge_key not in d["badges"] and badge_key in BADGES:
        d["badges"].append(badge_key)
        _save(d)
        emoji, name, desc = BADGES[badge_key]
        st.balloons()
        st.toast(f"{emoji} Naya Badge Unlocked: **{name}** — {desc}", icon="🏆")


def mark_topic_complete(topic_key: str):
    """Module complete hone par +100 XP, 1 Red Queen coin, Kudos aur badge deta hai."""
    d = st.session_state.gdata
    if topic_key not in d["completed_topics"]:
        d["completed_topics"].append(topic_key)
        d["carrom_queen"] = d.get("carrom_queen", 0) + 1
        add_xp(TOPIC_XP["topic_complete"], f"{topic_key} module complete! 🔴 Red Queen Pocketed!")
        give_kudos(f"{topic_key} module finish kiya — Queen + Cover!", count=3)
        award_badge(topic_key)
        _save(d)


def record_quiz(correct: bool, elapsed_secs: float = 99, difficulty: str = "Medium"):
    """
    Quiz attempt record karta hai:
    - Difficulty (Medium/Hard/Expert) ke hisab se XP + Carrom Coin + Kudos milta hai.
    - Streak aur Speedster badges check hote hain.
    """
    d = st.session_state.gdata
    d["total_quizzes"] = d.get("total_quizzes", 0) + 1
    reward = DIFFICULTY_REWARDS.get(difficulty, DIFFICULTY_REWARDS["Medium"])

    if correct:
        d["correct_quizzes"] = d.get("correct_quizzes", 0) + 1
        d["quiz_streak"] = d.get("quiz_streak", 0) + 1
        d["best_streak"] = max(d.get("best_streak", 0), d["quiz_streak"])

        # Carrom Coin pocket karo!
        coin_field = reward["coin_field"]
        d[coin_field] = d.get(coin_field, 0) + 1

        add_xp(reward["xp"], f"Sahi Shot ({difficulty})! {reward['coin_label']} pocketed!")
        give_kudos(f"{difficulty} quiz pocket kiya ({reward['coin_label']})", count=reward["kudos"])

        if difficulty == "Expert":
            award_badge("queen_cover")
        if elapsed_secs < 10:
            award_badge("speedster")

        s = d["quiz_streak"]
        if s >= 10:
            award_badge("quiz_streak_10")
        elif s >= 5:
            award_badge("quiz_streak_5")
        elif s >= 3:
            award_badge("quiz_streak_3")
    else:
        d["quiz_streak"] = 0
    _save(d)


def xp_progress_html(xp: int) -> str:
    """Striker XP bar ka HTML render karta hai current se next rank tak."""
    _, cur_name, cur_color = get_level(xp)
    cur_thresh = max(t for t, *_ in LEVELS if t <= xp)
    next_thresh, next_name, _ = get_next_level(xp)
    if next_thresh == cur_thresh:
        pct = 100
    else:
        pct = int(100 * (xp - cur_thresh) / (next_thresh - cur_thresh))
    return f"""
<div style="color:#475569;font-size:12px;margin-bottom:3px;font-weight:700;">
  <span style="color:{cur_color};font-weight:900;">{cur_name}</span>
  &nbsp;→&nbsp; <span style="color:#0f172a;">{next_name}</span> &nbsp;·&nbsp; <span style="color:#b45309;font-weight:900;">{xp} XP</span>
</div>
<div class="xp-bar-wrapper">
  <div class="xp-bar-fill" style="width:{pct}%"></div>
</div>
<div style="color:#64748b;font-size:11px;text-align:right;font-weight:700;">Agle rank ke liye {pct}% striker charge</div>
"""


def carrom_board_html(d: dict) -> str:
    """
    Dashboard ke liye ek visual Carrom Board scoreboard render karta hai.
    4 corner pockets, pocketed White/Black/Queen goti, aur Kudos meter dikhata hai.
    """
    white = d.get("carrom_white", 0)
    black = d.get("carrom_black", 0)
    queen = d.get("carrom_queen", 0)
    kudos = d.get("kudos_count", 0)
    streak = d.get("quiz_streak", 0)
    _, lvl_name, _ = get_level(d.get("xp", 0))

    return f"""
<div class="carrom-board">
  <div class="carrom-pockets-row">
    <div class="carrom-pocket" title="Top-Left Pocket"></div>
    <div class="carrom-heading">
      <div class="carrom-scoreboard-title">🎯 CARROM ARENA &amp; KUDOS SCOREBOARD</div>
      <span class="carrom-rank">{lvl_name}</span>
    </div>
    <div class="carrom-pocket" title="Top-Right Pocket"></div>
  </div>
  <div class="carrom-center-ring">
    <div style="display:flex;flex-wrap:wrap;justify-content:center;align-items:center;gap:8px;">
      <span class="coin-pill coin-white">⚪ White Goti (Medium): {white}</span>
      <span class="coin-pill coin-black">⚫ Black Goti (Hard): {black}</span>
      <span class="coin-pill coin-queen">🔴 Red Queen (Expert): {queen}</span>
      <span class="coin-pill coin-kudos">👏 Kudos Points: {kudos}</span>
      <span class="coin-pill coin-white" style="border-color:#d97706;">🔥 Striker Streak: {streak}</span>
    </div>
    <div class="carrom-board-rule">
      Rule simple hai Boss: <b>Medium</b> se White Goti, <b>Hard</b> se Black Goti, aur <b>Expert</b> crack karke <b>Red Queen 🔴 + Cover</b> jeeto!
    </div>
  </div>
  <div class="carrom-pockets-row carrom-board-footer">
    <div class="carrom-pocket" title="Bottom-Left Pocket"></div>
    <div class="carrom-footer-text">⚡ Har sahi shot par XP + Carrom Goti + Kudos milte hain!</div>
    <div class="carrom-pocket" title="Bottom-Right Pocket"></div>
  </div>
</div>
"""

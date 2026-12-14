"""
AXIOM AI Tutor — Reusable Hinglish UI Components (Carrom & Kudos Edition)
==========================================================================
Is file mein saare UI building blocks hain jo pure app mein reuse hote hain:
- `card`: Dashboard par module cards render karta hai
- `axiom_says`: AXIOM robot coach ka Hinglish speech bubble
- `quiz_widget`: Medium / Hard / Expert difficulty support ke saath interactive quiz box
- `progress_sidebar`: Left sidebar mein Carrom coins, Kudos, aur badges dikhata hai
"""

import time
import streamlit as st


def card(emoji: str, title: str, desc: str, color: str = "#d97706", done: bool = False):
    """Dashboard ke liye ek interactive module card render karta hai."""
    done_badge = (
        '<span style="float:right;font-size:11px;font-weight:800;background:#10b981;color:#fff;padding:3px 10px;border-radius:50px;">✓ Pocketed</span>'
        if done else ""
    )
    st.markdown(
        f"""
<div class="topic-card" style="border-top:4px solid {color};text-align:left;">
  {done_badge}
  <div style="font-size:2rem;margin-bottom:6px;">{emoji}</div>
  <div style="font-weight:900;color:#0f172a;font-size:1.05rem;">{title}</div>
  <div style="color:#64748b;font-size:0.84rem;margin-top:4px;line-height:1.4;">{desc}</div>
</div>""",
        unsafe_allow_html=True,
    )


def concept_box(text: str, icon: str = "💡"):
    """Core concept highlight karne ke liye blue callout box."""
    st.markdown(f'<div class="concept-box">{icon} {text}</div>', unsafe_allow_html=True)


def tip_box(text: str):
    """Pro Tip / Jugad dikhane ke liye amber callout box."""
    st.markdown(f'<div class="tip-box">🔥 <b>Pro Tip (Guru Mantra):</b> {text}</div>', unsafe_allow_html=True)


def warning_box(text: str):
    """Common galtiyan aur interview traps dikhane ke liye red callout box."""
    st.markdown(f'<div class="warning-box">⚠️ <b>Dhyan Rakhna (Trap Alert):</b> {text}</div>', unsafe_allow_html=True)


def success_box(text: str):
    """Success / completion message ke liye green callout box."""
    st.markdown(f'<div class="success-box">✅ {text}</div>', unsafe_allow_html=True)


def kudos_box(text: str):
    """Carrom + Kudos celebration banner dikhata hai."""
    st.markdown(f'<div class="kudos-banner">👏 <b>KUDOS!</b> {text}</div>', unsafe_allow_html=True)


def architect_extract_box(title: str, text: str):
    """Senior/Lead Architect deep-dive extract card."""
    st.markdown(
        f"""
<div class="extract-box">
  <div style="font-weight:900;font-size:1.05rem;color:#4c1d95;margin-bottom:6px;">🏛️ Architect ka Asli Nichod: {title}</div>
  <div style="color:#3b0764;font-size:0.92rem;line-height:1.6;">{text}</div>
</div>""",
        unsafe_allow_html=True,
    )


def axiom_says(text: str):
    """AXIOM robot mentor ka Hinglish speech bubble render karta hai."""
    st.markdown(
        f"""
<div style="display:flex;align-items:flex-start;margin:14px 0;">
  <div style="font-size:2.8rem;margin-right:12px;flex-shrink:0;">🤖</div>
  <div class="char-bubble">{text}</div>
</div>""",
        unsafe_allow_html=True,
    )


def section_header(icon: str, title: str, subtitle: str = ""):
    """Har section ke upar styled heading strip banata hai."""
    st.markdown(
        f"""
<div style="
  background:linear-gradient(90deg,rgba(217,119,6,0.10),transparent);
  border-left:4.5px solid #d97706;
  border-radius:0 12px 12px 0;
  padding:12px 18px;margin:16px 0 10px 0;
">
  <div style="font-size:1.25rem;font-weight:900;color:#0f172a;">{icon} {title}</div>
  {'<div style="color:#64748b;font-size:0.85rem;margin-top:2px;">'+subtitle+'</div>' if subtitle else ''}
</div>""",
        unsafe_allow_html=True,
    )


def code_example(code: str, language: str = "python", title: str = ""):
    """High-contrast code snippet box label ke saath render karta hai."""
    if title:
        st.markdown(
            f"<div style='color:#b45309;font-weight:800;font-size:0.88rem;margin-bottom:4px;'>📝 {title}</div>",
            unsafe_allow_html=True,
        )
    st.code(code.strip(), language=language)


def quiz_widget(
    question: str,
    options: list,
    correct_idx: int,
    explanation: str,
    key: str,
    topic_key: str,
    difficulty: str = "Medium",
):
    """
    Interactive Carrom-themed Quiz Widget render karta hai.
    - `difficulty`: "Medium" (+25 XP, ⚪ White Goti), "Hard" (+40 XP, ⚫ Black Goti), "Expert" (+60 XP, 🔴 Red Queen)
    - `st.session_state` mein answer state aur response time track hota hai.
    """
    from components.gamification import record_quiz, DIFFICULTY_REWARDS

    reward = DIFFICULTY_REWARDS.get(difficulty, DIFFICULTY_REWARDS["Medium"])
    diff_css = {
        "Medium": "diff-medium",
        "Hard": "diff-hard",
        "Expert": "diff-expert",
    }.get(difficulty, "diff-medium")
    diff_label = {
        "Medium": f"🎯 MEDIUM SHOT · +{reward['xp']} XP · ⚪ White Goti",
        "Hard":   f"🔥 HARD REBOUND · +{reward['xp']} XP · ⚫ Black Goti",
        "Expert": f"👑 EXPERT QUEEN · +{reward['xp']} XP · 🔴 Red Queen + Cover",
    }.get(difficulty, f"🎯 {difficulty}")

    # Session state initialize karte hain taaki rerun par user ka state na khoye
    if f"{key}_answered" not in st.session_state:
        st.session_state[f"{key}_answered"] = False
        st.session_state[f"{key}_selected"] = None
        st.session_state[f"{key}_start"] = time.time()

    # Native bordered container poori quiz (pill + question + options + feedback) ko ek saaf card mein rakhta hai
    with st.container(border=True):
        st.markdown(
            f'<span class="diff-badge {diff_css}">{diff_label}</span>'
            f'<div style="font-size:1.02rem;font-weight:800;color:#0f172a;margin:4px 0 10px 0;">❓ {question}</div>',
            unsafe_allow_html=True,
        )

        if not st.session_state[f"{key}_answered"]:
            selected = st.radio(
                "Apna jawab chuno:",
                options,
                key=f"{key}_radio",
                index=None,
                label_visibility="collapsed",
            )
            col1, _ = st.columns([1, 4])
            with col1:
                if st.button("Shot Maaro 🎯", key=f"{key}_submit"):
                    if selected is not None:
                        elapsed = time.time() - st.session_state[f"{key}_start"]
                        is_correct = options.index(selected) == correct_idx
                        st.session_state[f"{key}_answered"] = True
                        st.session_state[f"{key}_selected"] = selected
                        st.session_state[f"{key}_correct"] = is_correct
                        st.session_state[f"{key}_elapsed"] = elapsed
                        record_quiz(is_correct, elapsed, difficulty=difficulty)
                        st.rerun()
                    else:
                        st.warning("Pehle ek option select karo Boss!")
        else:
            sel = st.session_state[f"{key}_selected"]
            is_correct = st.session_state[f"{key}_correct"]
            elapsed = st.session_state.get(f"{key}_elapsed", 99)

            # Sabhi options ko color/icon ke saath review mein dikhate hain
            for i, opt in enumerate(options):
                if i == correct_idx:
                    st.markdown(f"✅ **{opt}** ← Bilkul Sahi!")
                elif opt == sel and not is_correct:
                    st.markdown(f"❌ ~~{opt}~~ ← Tumhara Choice")
                else:
                    st.markdown(f"○ {opt}")

            if is_correct:
                st.markdown(
                    f'<div class="quiz-correct" style="margin-top:10px;">👏 <b>KUDOS! Seedha Pocket! +{reward["xp"]} XP &amp; {reward["coin_label"]}!</b> ({elapsed:.1f}s mein crack kiya)</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    '<div class="quiz-wrong" style="margin-top:10px;">💪 <b>Arre Koi Baat Nahi! Striker thoda slip hua.</b> Niche explanation padho, interview mein kaam aayega!</div>',
                    unsafe_allow_html=True,
                )

            st.info(f"💡 **Asli Architecture Explanation:** {explanation}")

    return st.session_state.get(f"{key}_correct", False)


def progress_sidebar():
    """Left sidebar mein Hinglish Carrom scoreboard, XP bar, Kudos aur unlocked badges dikhata hai."""
    from components.gamification import get_level, xp_progress_html, BADGES, TOTAL_MODULES

    d = st.session_state.get("gdata", {})
    xp = d.get("xp", 0)

    _, lvl_name, lvl_color = get_level(xp)
    st.sidebar.markdown(
        f"""
<div style="text-align:center;padding:12px 0 6px 0;">
  <div style="font-size:2.8rem;">🤖</div>
  <div style="font-weight:900;color:#0f172a;font-size:1.15rem;letter-spacing:-0.5px;">AXIOM CARROM TUTOR</div>
  <div style="color:{lvl_color};font-weight:800;font-size:0.88rem;margin-top:2px;">{lvl_name}</div>
</div>""",
        unsafe_allow_html=True,
    )

    st.sidebar.markdown(xp_progress_html(xp), unsafe_allow_html=True)
    st.sidebar.markdown("<hr style='border:none;border-top:1px solid #e7dcc8;margin:10px 0;'/>", unsafe_allow_html=True)

    # Carrom Coins & Kudos Mini Strip
    st.sidebar.markdown(
        f"""
<div style="background:#fef3c7;border:1.5px solid #f59e0b;border-radius:12px;padding:8px 10px;text-align:center;margin-bottom:10px;">
  <div style="font-size:0.78rem;font-weight:900;color:#78350f;">🎯 CARROM POCKET &amp; KUDOS</div>
  <div style="font-size:0.84rem;font-weight:800;color:#0f172a;margin-top:4px;">
    ⚪ {d.get('carrom_white', 0)} &nbsp;|&nbsp; ⚫ {d.get('carrom_black', 0)} &nbsp;|&nbsp; 🔴 {d.get('carrom_queen', 0)} &nbsp;|&nbsp; 👏 {d.get('kudos_count', 0)}
  </div>
</div>""",
        unsafe_allow_html=True,
    )

    total = len(d.get("completed_topics", []))
    streak = d.get("quiz_streak", 0)
    total_q = d.get("total_quizzes", 0)
    correct_q = d.get("correct_quizzes", 0)
    acc = int(100 * correct_q / total_q) if total_q > 0 else 0

    col1, col2 = st.sidebar.columns(2)
    col1.metric("Modules", f"{total}/{TOTAL_MODULES}")
    col2.metric("🔥 Streak", streak)
    col1.metric("📝 Quizzes", total_q)
    col2.metric("🎖️ Accuracy", f"{acc}%")

    earned = d.get("badges", [])
    if earned:
        st.sidebar.markdown(
            "<div style='font-size:0.85rem;font-weight:800;color:#78350f;margin-top:10px;'>🏆 Unlocked Badges</div>",
            unsafe_allow_html=True,
        )
        badge_html = "<div style='margin-top:4px;'>"
        for b in earned:
            if b in BADGES:
                e, n, _ = BADGES[b]
                badge_html += f'<span class="badge badge-gold" title="{n}">{e} {n}</span> '
        badge_html += "</div>"
        st.sidebar.markdown(badge_html, unsafe_allow_html=True)

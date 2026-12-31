"""Conversation-led learning and interview practice for AXIOM.

Offline-first prompt builder: it prepares a rich coaching prompt for the learner to
paste into an approved AI assistant. It does not pretend to provide a live model API.
"""
from __future__ import annotations
import json
from pathlib import Path
from datetime import date, datetime

DATA_FILE = Path(__file__).resolve().parent / "conversation_coach_progress.json"
MODES = {
    "Socratic teacher": "Teach me through questions. Start from intuition, ask one question at a time, wait for my answer, expose gaps gently, then build the concept step by step. Do not lecture unless I am stuck.",
    "Mock interviewer": "Act as a demanding but fair senior hiring manager for a Lead Analytics / AI Data role at an international bank. Ask one question at a time, wait for my answer, probe assumptions and trade-offs, then score me with evidence.",
    "Explain like a colleague": "Explain this as a thoughtful colleague over coffee. Use natural Hinglish where useful, plain language, relatable banking/data examples, and no unnecessary jargon. Check my understanding often.",
    "Debug my thinking": "Give me a realistic problem and let me reason aloud. Do not reveal the solution immediately. Challenge weak assumptions, ask what I would inspect next, then show a robust solution and failure cases.",
    "Architecture debate": "Be a principal engineer reviewing my design. Ask about scale, latency, cost, security, data quality, reliability, observability and governance. Challenge every major choice and compare alternatives.",
    "Teach-back examiner": "Ask me to explain the topic as if teaching a new team member. Identify missing links, misconceptions and vague statements. Ask follow-ups until I can explain the mechanism and trade-offs clearly.",
}
TOPICS = ["Prompt engineering", "Context engineering", "Harness engineering", "LLM fundamentals", "RAG and retrieval", "Agents and tool calling", "SQL and analytics", "Python engineering", "PySpark and Spark internals", "Microsoft Fabric / Azure", "Data modelling", "System design", "ML foundations", "Evaluation and LLMOps"]


def build_lesson_prompt(topic: str, title: str, lesson_text: str, code: str = "") -> str:
    """Build a one-question-at-a-time coach prompt for a specific lesson."""
    lesson_context = " ".join(lesson_text.split())
    if len(lesson_context) > 3500:
        lesson_context = lesson_context[:3500].rsplit(" ", 1)[0] + "..."
    code_context = code.strip()[:3000]
    return f"""You are a patient beginner-to-practical system-design mentor.

LESSON: {title}
TOPIC: {topic}

LESSON CONTEXT:
{lesson_context}

{("CODE OR DIAGRAM EXAMPLE:" + chr(10) + code_context) if code_context else ""}

RULES:
- Treat me as a complete beginner in this lesson, even if I have banking or analytics experience.
- Teach through conversation. Ask exactly ONE diagnostic or application question at a time.
- Wait for my answer before giving the next question.
- Start with intuition and a relatable real-world example.
- Explain jargon immediately with plain language.
- After I answer, expose one gap, give a short correction, and ask the next question.
- Make me predict, calculate, trace, compare alternatives, spot a failure mode, and teach it back.
- Use diagrams in text when useful: User -> Service -> Store -> Cache -> Queue.
- Distinguish facts, assumptions and estimates.
- Do not present a numbered full lesson.
- End after 6–8 exchanges with:
  1. a plain-language recap,
  2. demonstrated understanding,
  3. remaining gaps,
  4. a 10-minute practice task,
  5. three interview questions with answer outlines.

Begin with a short welcome and your first question about this lesson."""


def save_lesson_conversation(
    topic: str,
    lesson_id: str,
    lesson_title: str,
    insight: str,
    gap: str,
    confidence: int,
) -> None:
    """Persist a lesson-specific conversation journal entry."""
    data = _load()
    data.setdefault("sessions", []).append(
        {
            "date": date.today().isoformat(),
            "mode": "Lesson conversation",
            "topic": topic,
            "lesson_id": lesson_id,
            "lesson_title": lesson_title,
            "level_before": "Complete beginner",
            "question": lesson_title,
            "goal": "Build a usable mental model and teach it back.",
            "insight": insight,
            "gap": gap,
            "evidence": "",
            "confidence": confidence,
            "saved_at": datetime.now().isoformat(timespec="seconds"),
        }
    )
    _save(data)


def _load():
    try:
        return json.loads(DATA_FILE.read_text(encoding="utf-8")) if DATA_FILE.exists() else {"sessions": []}
    except (OSError, json.JSONDecodeError):
        return {"sessions": []}


def _save(data):
    DATA_FILE.parent.mkdir(parents=True, exist_ok=True)
    tmp = DATA_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(DATA_FILE)


def render():
    import streamlit as st
    st.markdown("# 🗣️ Learn by Conversation — Mentor & Interview Room")
    st.markdown("**Yahan sirf padhna nahi hai. Bolna hai, sochna hai, galti karni hai, defend karna hai.** AXIOM tumhare liye ek guided conversation setup banayega.")
    st.info("Honest note: this page does not secretly call an AI API. It creates a tailored coaching prompt that you can copy into an approved assistant (ChatGPT, Gemini or Copilot). Your answers and reflections can be saved locally in AXIOM.")

    mode = st.selectbox("Aaj kis mode mein seekhna hai?", list(MODES), index=0)
    topic = st.selectbox("Topic choose karo", TOPICS, index=0)
    level = st.select_slider("Abhi apna level kya lagta hai?", options=["Bilkul beginner", "Basics pata hain", "Kaam kiya hai, depth kam hai", "Confident, interview polish chahiye"], value="Bilkul beginner")
    context = st.text_area("Aaj ka exact doubt / scenario", placeholder="Example: Few-shot prompting kaise kaam karta hai? Banking analytics ka example lekar samjhao.", height=100)
    personal_goal = st.text_input("Is session ke end tak kya kar paana chahte ho?", placeholder="Example: Explain kar sakun ki few-shot prompting kab useful hai aur kab nahi.")

    st.markdown("### Conversation kaise chalegi")
    st.markdown("1. AI ek time par **sirf ek sawaal** poochega.\n2. Tum apni language mein answer doge—Hinglish bilkul fine hai.\n3. AI tumhare answer ke basis par next question dega; ready-made lecture nahi.\n4. End mein recap, gaps, mini assignment aur interview feedback milega.")

    prompt = f"""You are my long-term learning mentor and interview coach. I am an experienced banking analytics professional (13+ years) transitioning towards Lead Analytics / AI Data leadership. I have business and risk analytics experience, SQL/SAS, working exposure to Python/PySpark and Microsoft Fabric, and I am building depth in AI engineering. Treat me as a beginner in this specific topic without treating me as a beginner in business or banking.

SESSION MODE: {mode}
COACHING BEHAVIOUR: {MODES[mode]}
TOPIC: {topic}
MY CURRENT LEVEL: {level}
MY CONTEXT / QUESTION: {context or 'Start with a diagnostic question and discover my gaps.'}
MY SESSION GOAL: {personal_goal or 'Build a correct mental model and explain it independently.'}

LANGUAGE: Natural conversational Hinglish (Hindi + English technical terms). Sound like a normal, patient, sharp mentor—not a textbook, not a motivational speaker. Avoid fake praise. Explain jargon when first used. Use banking, HR analytics, risk, SQL, Spark and enterprise examples when relevant.

TEACHING RULES:
- Ask ONE question at a time and wait for my response. Do not dump a full lesson.
- Begin with a relatable problem / intuition, then uncover fundamentals and mechanism.
- Adapt difficulty based on my answer. If I am wrong, explain exactly where my mental model breaks without shaming me.
- Make me predict outcomes, compare alternatives, debug examples and explain concepts back.
- Include a small worked example, then a fresh problem I must solve.
- For engineering topics, discuss internals, failure modes, trade-offs, security, cost, observability and production constraints as appropriate.
- Distinguish what is known from assumptions. Never invent current product features or documentation facts.
- At the end, give: (1) what I understood, (2) gaps, (3) a 10-minute practice task, (4) 3 interview questions with model answer outlines, (5) confidence check from 1-5.

Start now with a warm, short opening and your first question. Wait for my answer."""

    st.markdown("### Your personalised session prompt")
    st.code(prompt, language="text")
    st.download_button("⬇️ Download this session prompt", prompt, file_name="axiom_conversation_session.txt", mime="text/plain")

    st.markdown("### Session journal — apni learning capture karo")
    answer = st.text_area("Conversation ke baad: sabse important insight kya tha?", key="coach_reflection", height=110)
    gap = st.text_area("Abhi bhi kya unclear hai?", key="coach_gap", height=80)
    evidence = st.text_area("Proof: kya explain / solve / build kiya?", key="coach_evidence", height=80)
    confidence = st.slider("Ab kitna confidence hai?", 1, 5, 2, key="coach_confidence")
    if st.button("💾 Save my session", type="primary"):
        data = _load()
        data.setdefault("sessions", []).append({"date": date.today().isoformat(), "mode": mode, "topic": topic, "level_before": level, "question": context, "goal": personal_goal, "insight": answer, "gap": gap, "evidence": evidence, "confidence": confidence, "saved_at": datetime.now().isoformat(timespec="seconds")})
        _save(data)
        st.success("Session saved. Progress ka proof capture ho gaya—ab next session mein isi gap se continue karna.")

    history = _load().get("sessions", [])
    st.markdown(f"### Your conversation history · {len(history)} saved sessions")
    for item in reversed(history[-10:]):
        with st.expander(f"{item.get('date')} · {item.get('topic')} · {item.get('mode')}"):
            st.write("**Insight:**", item.get("insight") or "Not recorded")
            st.write("**Still unclear:**", item.get("gap") or "—")
            st.write("**Evidence:**", item.get("evidence") or "—")
            st.write("**Confidence:**", f"{item.get('confidence', '—')}/5")

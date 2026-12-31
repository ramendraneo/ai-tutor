# ai-tutor

AXIOM is a Streamlit learning lab for a year-long, story-driven banking analytics and enterprise AI curriculum. Join the original Meridian Relay space-opera campaign as its crew resolves disputed risk metrics and builds a governed, evaluated AI assistant. Project Atlas remains the practical banking portfolio track.

The curriculum targets senior roles across banking analytics, applied AI, AI engineering, and data/AI architecture in India and Europe. It emphasizes Python, SQL, PySpark, Spark, Fabric/Azure, ML/LLMs, prompt/context/harness engineering, RAG, evaluation, safety, system design, and leadership.

## Run the tutor

From the repository root, using the project `.venv`:

```bash
# macOS / Linux
./.venv/bin/python -m streamlit run tutor/app.py --server.port 8501
```

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe -m streamlit run tutor\app.py --server.port 8501
```

Open [http://localhost:8501](http://localhost:8501). The January-December 2027 curriculum, chapter-by-chapter reading plan, monthly Mission Debrief checks, and June interview-readiness checkpoint are in [CURRICULUM.md](CURRICULUM.md) and on the tutor's **2027 Story Curriculum** page.

The **CME295 → CS336 Deep Path** page adds five math/PyTorch prerequisites, nine CME295 lecture-topic units, and a CS336 implementation bridge. Each unit contains explanations, worked examples, pitfalls, practice, an interview prompt, and locally saved teach-back notes. The notes and completion checks are self-reported; AXIOM does not automatically grade answers or run the displayed code. Progress is kept in the Git-ignored `tutor/cme295_progress.json`.

The app's quizzes and XP track activity; they are not proof of interview readiness. Use the curriculum's weekly builds, tests, system-design reviews, and mock-interview scorecard as evidence. Use synthetic, public, or explicitly authorized data only.

## Learning Intelligence

The **Learning Intelligence** page adds an evidence ledger, 1-day / 1-week / 1-month spaced reviews, an interview self-assessment, a CS336 lecture tracker, weekly proof-of-work logging, a banking SQL drill, and a prompt/context/harness engineering checklist. The feature keeps this data separately from Carrom progress in the local, Git-ignored `tutor/learning_intelligence.json` file.

Use synthetic evidence only. Do not enter passwords, customer/employee data, or confidential employer information. The JSON file is local to this app instance and is not an account-isolated multi-user store; do not commit it or share it.

## AI tools and career library

The **AI Tools Academy** contains 19 guided lessons across AI tools, framed around transferable workflows, and a repeating 28-day practice sequence. The **Career Bookshelf** provides an applied reading roadmap, and **AI Tools & Engineering Stack** groups practical AI/data-engineering domains. Notes and completion are learner-reported; the generic safety quiz does not grade product-specific skill, and AXIOM does not run external tools or verify submitted artifacts. Local progress is stored in the Git-ignored `tutor/ai_tools_academy_progress.json` and `tutor/career_library_progress.json` files.

## Meridian Technical Library and SQL Foundations

The **Meridian Technical Library** adds 17 tracks and 85 long-form chapters, including SQL, Python, data engineering, statistics, ML, GenAI, Spark, Fabric, architecture, banking risk, AI tools, and CME295 → CS336. Chapters combine a story case, first-principles teaching, worked investigation, code or query, practical lab, knowledge check, and interview defence. Deep Learning Mode adds deterministic, offline nine-part handwritten-style notes to curriculum modules, Meridian chapters, SQL Foundations missions, and AI Tools Academy lessons. Each step includes an own-explanation prompt and three recall questions (27 checks per lesson), and a complete Markdown note download makes external reference books optional rather than required. Chapter completion requires a correct knowledge check plus learner-confirmed lab evidence in a saved note; the app does not execute or independently verify those labs.

The separate **SQL Foundations** page contains a 12-question diagnostic, eight guided missions, and an in-memory SQLite practice lab. The lab uses synthetic data, permits only read-only queries, limits execution, and returns at most 200 rows. Both pages store progress locally in Git-ignored `tutor/story_library_progress.json` and `tutor/sql_foundations_progress.json`. Invalid or unreadable progress is reported instead of being silently reset.

SQL Advanced and System Design now contain exactly 10 complete deep-dive lessons each. Every standard topic lesson includes a Deep Learning Mode, handwritten-style notes, 27 recall checks, downloadable notes and a dedicated Lesson Conversation page that generates a one-question-at-a-time coach prompt and saves local reflection evidence.

The dashboard lists the 16 badge-tracked core modules separately from additional courses and learning paths, so the module-completion denominator does not count practice hubs as mastered modules. The sidebar, dashboard cards, and core-module count use a shared catalog. SQL-focused daily plans link directly to SQL Advanced, SQL Refresher, and SQL Foundations. An unfinished task is carried forward only after work was started; untouched plans no longer lock the next day's focus.

## Tests

Run the focused unit tests from the repository root with the project environment:

```bash
./.venv/bin/python -m unittest discover -s tests -v
```

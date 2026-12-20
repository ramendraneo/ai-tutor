# AXIOM — The Meridian Relay Learning Campaign

AXIOM is a Hinglish-friendly, gamified Streamlit tutor and interview-preparation lab. Its year-long curriculum follows the original Meridian Relay space-opera campaign; Project Atlas remains the practical banking portfolio track.

## Run locally

Use the repository's project `.venv`:

```bash
# macOS / Linux
./.venv/bin/python -m streamlit run tutor/app.py --server.port 8501
```

```powershell
# Windows PowerShell
.\.venv\Scripts\python.exe -m streamlit run tutor\app.py --server.port 8501
```

Then open http://localhost:8501.

## Learn through the product story

Open **2027 Story Curriculum** in the sidebar for the January-December learning plan, chapter-specific reading assignments, and monthly Mission Debrief quiz. The first six months build an interview-ready foundation; the second half deepens agentic AI, production architecture, leadership, and portfolio evidence. Each stage follows the same loop: learn the internals, build a mission artifact, test failure modes, and defend the trade-offs.

The path covers advanced SQL, Python, PySpark/Spark, Fabric/Azure, statistics and ML, Transformers/CS336, prompt and context engineering, RAG, harness engineering, agents/MCP, safety, evaluation, observability and deployment. The complete plan, weekly deliverables and interview-readiness scorecard are maintained in [`../CURRICULUM.md`](../CURRICULUM.md).

## CME295 → CS336 Deep Path

Open **CME295 → CS336 Deep Path** for five prerequisite units, nine CME295 lecture-topic units, and one CS336 implementation bridge. Units include conceptual explanations, foundations, worked examples, illustrative code, common pitfalls, practice and interview prompts. Teach-back notes and completion markers are saved locally to the Git-ignored `tutor/cme295_progress.json`, separate from Carrom XP. Completion and confidence are learner-reported; this page does not auto-grade explanations or execute code examples. The [Stanford CME295 syllabus](https://cme295.stanford.edu/syllabus/) and [Stanford CS336 course](https://cs336.stanford.edu/) remain the authoritative course sources.

## Learning Intelligence

The **Learning Intelligence** page tracks demonstrated competency separately from XP. It includes evidence notes, spaced reviews, an interview self-assessment, CS336 progress, weekly artifacts, a SQL drill, and a prompt/context/harness checklist. Entries are stored locally in the Git-ignored `tutor/learning_intelligence.json`; use synthetic examples and do not enter sensitive personal or employer data.

## AI tools and career library

The **AI Tools Academy** offers 19 guided tool lessons, a repeating 28-day practice sequence, and saved learner notes. The **Career Bookshelf** links reading to project artifacts and interview prompts. **AI Tools & Engineering Stack** organizes tool domains, skills, labs, and interview questions. Completion and notes remain self-reported: the shared safety quiz is not a product-skills assessment, and AXIOM does not execute external tools or verify artifacts. Progress is kept locally in Git-ignored `tutor/ai_tools_academy_progress.json` and `tutor/career_library_progress.json`.

## Carrom & Kudos

- **Medium quizzes:** +25 XP and a White Goti
- **Hard quizzes:** +40 XP and a Black Goti
- **Expert quizzes:** +60 XP and a Red Queen
- Daily notes, streaks and module completion unlock Kudos and badges.

Gamification tracks practice activity only. Interview readiness is measured by tested builds, system-design walkthroughs, and mock interview performance—not XP or module completion alone.

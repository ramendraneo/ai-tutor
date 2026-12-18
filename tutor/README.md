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

## Carrom & Kudos

- **Medium quizzes:** +25 XP and a White Goti
- **Hard quizzes:** +40 XP and a Black Goti
- **Expert quizzes:** +60 XP and a Red Queen
- Daily notes, streaks and module completion unlock Kudos and badges.

Gamification tracks practice activity only. Interview readiness is measured by tested builds, system-design walkthroughs, and mock interview performance—not XP or module completion alone.

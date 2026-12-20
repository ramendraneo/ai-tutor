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

Run the focused unit tests from the repository root with the project environment:

```bash
./.venv/bin/python -m unittest discover -s tests -v
```

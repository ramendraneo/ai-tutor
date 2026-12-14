# 🎯 AXIOM — Hinglish Carrom AI Tutor (Lead AI & Cloud Architect Track)

**AXIOM** ek interactive, gamified AI Tutor hai jo Python + Streamlit se build kiya gaya hai — **Hinglish interface** aur **Carrom Board + Kudos** game theme ke saath, taaki tum **Lead AI / Cloud Architect** interviews aur apna **Vani / Saheli English Tutor Capstone** confidently ship kar sako!

---

## 🚀 Launch Kaise Karein

PowerShell mein `c:\Users\ramen\OneDrive\Desktop\ai` folder se:

```powershell
.\start_tutor.ps1
```
Ya directly:
```powershell
.\.venv\Scripts\python.exe -m streamlit run tutor\app.py --server.port 8501
```
Browser mein kholo: **http://localhost:8501**

---

## 🎮 Carrom & Kudos Game System
- **Medium Quizzes (`⚪ White Goti`)**: +25 XP + 1 Kudos
- **Hard Quizzes (`⚫ Black Goti`)**: +40 XP + 2 Kudos
- **Expert Quizzes (`🔴 Red Queen + Cover`)**: +60 XP + 3 Kudos + Queen Badge!
- **Ranks**: `🥚 Gully Striker` se lekar `👑 Grand Slam Architect` tak!
- **Kudos Wall & Badges**: Streak, fast speed (`<10s`), daily notes, aur module completion par badges + Kudos unlock hote hain (`tutor/progress.json` mein auto-save).

---

## 📚 14 Modules + App Code Viewer
1. **🐍 Python Core**
2. **⚡ Async Python**
3. **☁️ Cloud Architecture (Azure, GCP & AWS)** — Compute, Zero-Secret Managed Identity, Hybrid AI Search, Redis Semantic Cache, FinOps & Multi-Region Failover
4. **🐻‍❄️ Polars**
5. **🌊 Dask**
6. **💥 PySpark**
7. **🧵 Microsoft Fabric**
8. **🤖 ML Revision**
9. **🗄️ SQL Advanced**
10. **🧠 LLM & Transformers**
11. **🤗 Hugging Face**
12. **📚 RAG**
13. **🛡️ Guardrails**
14. **📊 LLM Evaluation**
15. **🛠️ App Code (Comments)**: App ke andar hi commented source files (`app.py`, `gamification.py`, `ui.py`, `cloud_architecture.py`, `quizzes_bank.py`, `theme.css`) inspect karo!

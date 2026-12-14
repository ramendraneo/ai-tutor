@echo off
echo.
echo  =====================================================
echo   AXIOM AI TUTOR - Starting...
echo  =====================================================
echo.
cd /d "c:\Users\ramen\OneDrive\Desktop\ai"
.venv\Scripts\python.exe -m streamlit run tutor\app.py --server.port 8501 --browser.gatherUsageStats false

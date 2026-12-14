Write-Host "=====================================================" -ForegroundColor Cyan
Write-Host "   AXIOM AI TUTOR - Starting Streamlit App..." -ForegroundColor Yellow
Write-Host "=====================================================" -ForegroundColor Cyan
Set-Location "c:\Users\ramen\OneDrive\Desktop\ai"
& ".\.venv\Scripts\python.exe" -m streamlit run tutor\app.py --server.port 8501 --browser.gatherUsageStats false

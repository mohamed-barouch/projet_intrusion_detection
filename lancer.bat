@echo off
cd /d "%~dp0"
if not exist venv\Scripts\python.exe py -3.12 -m venv venv
if not exist venv\Scripts\python.exe goto erreur
venv\Scripts\python -c "import streamlit, pyarrow, pymysql" >nul 2>&1
if errorlevel 1 venv\Scripts\python -m pip install -r requirements.txt pyarrow==24.0.0
if errorlevel 1 goto erreur
echo Verifiez que MySQL est demarre dans XAMPP.
venv\Scripts\python -m streamlit run Home.py
:erreur
pause

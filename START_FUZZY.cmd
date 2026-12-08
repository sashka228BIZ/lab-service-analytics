@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" python -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r fuzzy\requirements.txt
if errorlevel 1 goto failed
".venv\Scripts\python.exe" run_fuzzy.py
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Setup or computation failed. See the message above and fuzzy\logs.
pause
exit /b 1

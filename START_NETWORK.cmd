@echo off
cd /d "%~dp0network"
python demo.py
if errorlevel 1 goto failed
python check_compose.py
if errorlevel 1 goto failed
pause
exit /b 0
:failed
echo Check Docker Desktop and the error above.
pause
exit /b 1

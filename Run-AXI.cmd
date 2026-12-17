@echo off
cd /d "%~dp0"
python run_win.py %*
set result=%errorlevel%
pause
exit /b %result%

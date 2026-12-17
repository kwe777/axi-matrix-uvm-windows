@echo off
cd /d "%~dp0"
python run_win.py axi_smoke_single_rw_test
set result=%errorlevel%
pause
exit /b %result%


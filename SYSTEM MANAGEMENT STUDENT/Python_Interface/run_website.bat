@echo off
cd /d "%~dp0"
echo Starting server - keep this window open.
start "Smart University Server" cmd /k "cd /d "%~dp0" && python app.py"
timeout /t 3 /nobreak >nul
start http://127.0.0.1:5000
echo Browser should open. If not, open: http://127.0.0.1:5000
exit

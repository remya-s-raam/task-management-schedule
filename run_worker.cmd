@echo off

cd /d "%~dp0" || exit /b 1

if not exist "logs" mkdir "logs"

".venv\Scripts\python.exe" manage.py mark_overdue_tasks >> "logs\worker.log" 2>&1

exit /b %ERRORLEVEL%
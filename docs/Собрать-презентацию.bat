@echo off
chcp 65001 >nul
cd /d "%~dp0.."
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" "docs\_build_presentation_v2.py"
) else (
  python "docs\_build_presentation_v2.py"
)
if errorlevel 1 pause
exit /b %errorlevel%

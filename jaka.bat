@echo off
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo JAKA virtual environment not found. Create .venv and install requirements.txt first.
  exit /b 1
)
if "%~1"=="" (
  ".venv\Scripts\python.exe" -m jaka.cli --help
  exit /b 0
)
".venv\Scripts\python.exe" -m jaka.cli %*

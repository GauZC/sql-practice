@echo off
setlocal
cd /d "%~dp0"
chcp 65001 >nul
python -B -X utf8 -c "import sys,sqlite3; assert sys.version_info >= (3,11) and hasattr(sqlite3.Connection,'serialize')" >nul 2>&1
if not errorlevel 1 (
  python -B -X utf8 lab.py %*
  goto finish
)
py -3 -B -X utf8 -c "import sys,sqlite3; assert sys.version_info >= (3,11) and hasattr(sqlite3.Connection,'serialize')" >nul 2>&1
if errorlevel 1 (
  echo Please install Python 3.11 or later with SQLite support.
  pause
  exit /b 1
)
py -3 -B -X utf8 lab.py %*
:finish
if errorlevel 1 (
  pause
  exit /b 1
)
exit /b 0

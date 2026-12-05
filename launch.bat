@echo off
cd /d "%~dp0"
where python >nul 2>&1 && (python diary.py) || (py diary.py)
if errorlevel 1 (
  echo.
  echo Could not start. Install Python from python.org and tick "Add to PATH".
  pause
)

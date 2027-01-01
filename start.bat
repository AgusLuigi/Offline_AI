@echo off
REM ============================================================================
REM [AI_ARCHITECTURE_NOTE] Universal Windows Root Launcher for Offline_AI.
REM Delegates cleanly to `start.py` (standard Python `configparser` for `start.ini`):
REM - Existing HTML UI (`Container-Hub.html` or assigned UI): starts background
REM   `pythonw.exe` server (<1s bind, 0 log locks) and opens the UI immediately!
REM - No HTML UI on disk (or `--chat` / `launch_mode = terminal`): opens
REM   Interactive Terminal Chat right inside this console window!
REM ============================================================================
setlocal EnableExtensions
chcp 65001 >nul 2>&1
set "ROOT_DIR=%~dp0"

set "PY_EXE="
if exist "%USERPROFILE%\miniconda3\envs\MaiOmni\python.exe" set "PY_EXE=%USERPROFILE%\miniconda3\envs\MaiOmni\python.exe"
if not defined PY_EXE if exist "%LOCALAPPDATA%\miniconda3\envs\MaiOmni\python.exe" set "PY_EXE=%LOCALAPPDATA%\miniconda3\envs\MaiOmni\python.exe"
if not defined PY_EXE if exist "%USERPROFILE%\miniforge3\envs\MaiOmni\python.exe" set "PY_EXE=%USERPROFILE%\miniforge3\envs\MaiOmni\python.exe"
if not defined PY_EXE if exist "%USERPROFILE%\anaconda3\envs\MaiOmni\python.exe" set "PY_EXE=%USERPROFILE%\anaconda3\envs\MaiOmni\python.exe"
if not defined PY_EXE set "PY_EXE=python"

cd /d "%TEMP%"
"%PY_EXE%" "%ROOT_DIR%start.py" %*
exit /b %ERRORLEVEL%

@echo off
REM ============================================================================
REM [AI_ARCHITECTURE_NOTE] One-click windowless root launcher for Offline_AI.
REM Launches `pythonw.exe` with working directory `%TEMP%` so ZERO console window
REM flashes and ZERO directory or `logs/` file handles are held open on NTFS!
REM ============================================================================
setlocal EnableExtensions
set "ROOT_DIR=%~dp0"

set "CONDA_ENV=MaiOmni"
set "STARTER_REL=src\agent\level_7_plus\myomni_orchestrator.py"

if exist "%ROOT_DIR%start.ini" (
    for /f "usebackq tokens=1,* delims==" %%A in ("%ROOT_DIR%start.ini") do (
        for /f "tokens=* delims= " %%K in ("%%A") do (
            if /I "%%K"=="conda_env" (
                for /f "tokens=* delims= " %%V in ("%%B") do set "CONDA_ENV=%%V"
            )
            if /I "%%K"=="starter_script" (
                for /f "tokens=* delims= " %%V in ("%%B") do set "STARTER_REL=%%V"
            )
        )
    )
)
set "STARTER_REL=%STARTER_REL:/=\%"

set "PYW_EXE="
if exist "%USERPROFILE%\miniconda3\envs\%CONDA_ENV%\pythonw.exe" set "PYW_EXE=%USERPROFILE%\miniconda3\envs\%CONDA_ENV%\pythonw.exe"
if not defined PYW_EXE if exist "%LOCALAPPDATA%\miniconda3\envs\%CONDA_ENV%\pythonw.exe" set "PYW_EXE=%LOCALAPPDATA%\miniconda3\envs\%CONDA_ENV%\pythonw.exe"
if not defined PYW_EXE if exist "%USERPROFILE%\anaconda3\envs\%CONDA_ENV%\pythonw.exe" set "PYW_EXE=%USERPROFILE%\anaconda3\envs\%CONDA_ENV%\pythonw.exe"
if not defined PYW_EXE set "PYW_EXE=pythonw"

cd /d "%TEMP%"
start "" "%PYW_EXE%" "%ROOT_DIR%%STARTER_REL%"
exit /b 0

@echo off
SETLOCAL EnableDelayedExpansion

echo ===========================================
echo HSARN Project Cleanup and Environment Fix
echo ===========================================

REM 1. Create archive directory
if not exist archive (
    echo [1/4] Creating archive directory...
    mkdir archive
)

REM 2. Move redundant/broken files
echo [2/4] Archiving redundant files...
if exist launch_all.bat move launch_all.bat archive\ >nul
if exist launch_hsarn_local.bat move launch_hsarn_local.bat archive\ >nul
if exist launch_hsarn_system.bat move launch_hsarn_system.bat archive\ >nul
if exist index_hold.html move index_hold.html archive\ >nul
echo      - Archived broken launchers and backups.

REM 3. Fix corrupted .venv
echo [3/4] Recreating virtual environment (this may take a moment)...
if exist .venv (
    echo      - Removing corrupted .venv...
    rmdir /s /q .venv
)
python -m venv .venv
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] Failed to create virtual environment. Ensure Python is installed.
    pause
    exit /b 1
)
echo      - .venv recreated successfully.

REM 4. Final verification
echo [4/4] Verification...
if exist .venv\Scripts\activate.bat (
    echo [SUCCESS] Environment is now ready.
) else (
    echo [WARNING] Environment created but activate.bat not found. Check Python installation.
)

echo.
echo ===========================================
echo DONE! You can now run "launch.bat".
echo ===========================================
pause

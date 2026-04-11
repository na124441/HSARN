@echo off
ECHO =================================================================
ECHO HSARN SYSTEM FULL LAUNCHER
ECHO =================================================================
ECHO.
ECHO This script will start all components for the complete HSARN system pipeline.
ECHO It will:
ECHO   1. Install dependencies for Python and Node.js applications.
ECHO   2. Launch 'HSARN Command Center' (Electron App).
ECHO   3. Launch 'World Model Builder' (Visualization App).
ECHO   4. Launch 'Risk Assessment Engine' (Python Backend).
ECHO   5. Launch 'Autonomy Engine' (Decision Engine UI).
ECHO.
ECHO Make sure Node.js, npm, and Python are installed.
ECHO.
PAUSE

REM Set the project root directory
SET PROJECT_ROOT=%~dp0
CD /D %PROJECT_ROOT%

REM == 1. INSTALL DEPENDENCIES ==
ECHO [LAUNCHER] Installing Node.js dependencies for HSARN Command Center...
cd /d "%PROJECT_ROOT%"
call npm install
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Failed to install Node.js dependencies for Command Center.
    PAUSE
    EXIT /B 1
)
ECHO.

ECHO [LAUNCHER] Installing Node.js dependencies for World Model Builder...
cd /d "%PROJECT_ROOT%world_model_builder"
call npm install
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Failed to install Node.js dependencies for World Model Builder.
    PAUSE
    EXIT /B 1
)
ECHO.

ECHO [LAUNCHER] Installing Node.js dependencies for Autonomy Engine...
cd /d "%PROJECT_ROOT%aa_autonomy"
call npm install
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Failed to install Node.js dependencies for Autonomy Engine.
    PAUSE
    EXIT /B 1
)
ECHO.

ECHO [LAUNCHER] Setting up Python virtual environment and installing dependencies...
cd /d "%PROJECT_ROOT%"

REM Create virtual environment if it doesn't exist
IF NOT EXIST .venv\ (
    ECHO Creating virtual environment...
    python -m venv .venv
    IF %ERRORLEVEL% NEQ 0 (
        ECHO [ERROR] Failed to create virtual environment. Ensure Python is in your PATH.
        PAUSE
        EXIT /B 1
    )
)

REM Activate virtual environment
call .venv\Scripts\activate.bat
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Failed to activate virtual environment.
    PAUSE
    EXIT /B 1
)
ECHO Virtual environment activated.

REM Install Python dependencies into the virtual environment
ECHO Installing Python dependencies...
pip install -r requirements.txt -v
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Failed to install Python dependencies. Check the output above for details.
    PAUSE
    EXIT /B 1
)
ECHO Python dependencies installed.
ECHO.

REM == 2. LAUNCH APPS ==
ECHO [LAUNCHER] Launching HSARN Unified Command Center...
cd /d "%PROJECT_ROOT%"
npm start

ECHO.
ECHO =================================================================
ECHO HSARN Unified Application has been launched!
ECHO =================================================================
ECHO.
PAUSE

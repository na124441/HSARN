@echo off
ECHO =================================================================
ECHO HSARN SYSTEM LAUNCHER
ECHO =================================================================
ECHO.
ECHO This script will start all the necessary components for the HSARN system.
ECHO It will:
ECHO   1. Start the backend Kafka services using Docker Compose.
ECHO   2. Install dependencies for all applications (only if needed).
ECHO   3. Launch the 'HSARN Command Center' (Ingestion App).
ECHO   4. Launch the 'World Model Builder' (Visualization App).
ECHO   5. Launch the 'Risk Assessment Engine' (Python Backend).
ECHO   6. Launch the 'Autonomy Engine' (Decision Engine UI).
ECHO.
ECHO Make sure you have Node.js, npm, Python, and Docker Desktop installed and running.
ECHO.
PAUSE

REM == 1. START BACKEND KAFKA SERVICES ==
ECHO [LAUNCHER] Starting Kafka and Zookeeper services via Docker...
cd /d "D:\HSARN\hsarn_inputv1\world_model_builder"
docker-compose up -d
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Failed to start Docker containers. Please check if Docker is running.
    PAUSE
    EXIT /B 1
)
ECHO [LAUNCHER] Docker services started. Waiting 30 seconds for them to initialize...
timeout /t 30

REM == 2. INSTALL DEPENDENCIES (IF NEEDED) ==
ECHO [LAUNCHER] Checking dependencies for HSARN Command Center...
cd /d "D:\HSARN\hsarn_inputv1"
IF NOT EXIST node_modules (
    ECHO [LAUNCHER] Installing dependencies for HSARN Command Center...
    call npm install
    IF %ERRORLEVEL% NEQ 0 (
        ECHO [ERROR] Failed to install dependencies for Command Center.
        PAUSE
        EXIT /B 1
    )
)
ECHO.

ECHO [LAUNCHER] Checking dependencies for World Model Builder...
cd /d "D:\HSARN\hsarn_inputv1\world_model_builder"
IF NOT EXIST node_modules (
    ECHO [LAUNCHER] Installing dependencies for World Model Builder...
    call npm install
    IF %ERRORLEVEL% NEQ 0 (
        ECHO [ERROR] Failed to install dependencies for World Model Builder.
        PAUSE
        EXIT /B 1
    )
)
ECHO.

ECHO [LAUNCHER] Checking dependencies for Autonomy Engine...
cd /d "D:\HSARN\hsarn_inputv1\aa_autonomy"
IF NOT EXIST node_modules (
    ECHO [LAUNCHER] Installing dependencies for Autonomy Engine...
    call npm install
    IF %ERRORLEVEL% NEQ 0 (
        ECHO [ERROR] Failed to install dependencies for Autonomy Engine.
        PAUSE
        EXIT /B 1
    )
)
ECHO.

ECHO [LAUNCHER] Installing dependencies for Risk Assessment Engine...
cd /d "D:\HSARN\hsarn_inputv1\hsarn\risk_assessment_engine"
call pip install -r requirements.txt
IF %ERRORLEVEL% NEQ 0 (
    ECHO [ERROR] Failed to install Python dependencies.
    PAUSE
    EXIT /B 1
)
ECHO.

REM == 3. LAUNCH ELECTRON AND PYTHON APPS ==
ECHO [LAUNCHER] Launching HSARN Command Center (Ingestion App)...
cd /d "D:\HSARN\hsarn_inputv1"
start "HSARN Command Center" cmd /c "npm start"

ECHO [LAUNCHER] Launching World Model Builder (Visualization App)...
cd /d "D:\HSARN\hsarn_inputv1\world_model_builder"
start "HSARN World Model Builder" cmd /c "npm start"

ECHO [LAUNCHER] Launching Risk Assessment Engine (Python Backend)...
cd /d "D:\HSARN\hsarn_inputv1"
set PYTHONPATH=D:\HSARN\hsarn_inputv1
start "HSARN Risk Assessment Engine" cmd /k "python -m hsarn.risk_assessment_engine.main"

ECHO [LAUNCHER] Launching Autonomy Engine...
cd /d "D:\HSARN\hsarn_inputv1\aa_autonomy"
start "HSARN Autonomy Engine" cmd /c "npm start"

ECHO.
ECHO =================================================================
ECHO All applications have been launched in separate windows.
ECHO =================================================================
ECHO.
PAUSE
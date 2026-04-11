# PowerShell script to start all HSARN backend services in the correct order.
#
# Usage:
#   1. Open PowerShell
#   2. Navigate to this directory (D:\HSARN\hsarn_inputv1\world_model_builder)
#   3. If scripts are disabled, run: Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
#   4. Run the script: .\start_hsarn_services.ps1

Write-Host "--- Starting HSARN Backend Infrastructure (Kafka, Zookeeper) ---" -ForegroundColor Green

# Start Docker containers in detached mode
docker-compose up -d

if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Docker-compose failed to start. Please check if Docker is running." -ForegroundColor Red
    exit 1
}

Write-Host "Waiting for Kafka to initialize (15 seconds)..."
Start-Sleep -Seconds 15

Write-Host "--- Starting HSARN World Model Builder Service ---" -ForegroundColor Green

# Activate virtual environment if it exists and we're not already in it
# This makes the script more portable
if (Test-Path -Path "..\..\.venv\Scripts\Activate.ps1") {
    Write-Host "Activating Python virtual environment..."
    & "..\..\.venv\Scripts\Activate.ps1"
}

# Run the main Python application
# This will connect to Kafka and start listening for events.
python run.py start

Write-Host "--- HSARN World Model Builder has stopped. ---" -ForegroundColor Yellow
Write-Host "To stop the backend infrastructure, run: docker-compose down"

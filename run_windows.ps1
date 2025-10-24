# Windows PowerShell startup script for GoodStewards
# Run this script to start the application on Windows

Write-Host "Starting GoodStewards Sales Tax Refund Assistant..." -ForegroundColor Green

# Check if virtual environment exists
if (Test-Path "venv\Scripts\Activate.ps1") {
    Write-Host "Activating virtual environment..." -ForegroundColor Yellow
    & "venv\Scripts\Activate.ps1"
} else {
    Write-Host "Virtual environment not found. Creating one..." -ForegroundColor Yellow
    python -m venv venv
    & "venv\Scripts\Activate.ps1"
}

# Install/upgrade dependencies
Write-Host "Installing dependencies..." -ForegroundColor Yellow
pip install -r requirements.txt

# Set environment variables for Windows
$env:PYTHONPATH = $PWD
$env:STREAMLIT_SERVER_HEADLESS = "true"

# Initialize database
Write-Host "Initializing database..." -ForegroundColor Yellow
python init_db.py

# Start the application
Write-Host "Starting Streamlit application..." -ForegroundColor Green
Write-Host "Application will be available at: http://localhost:8501" -ForegroundColor Cyan
streamlit run app.py

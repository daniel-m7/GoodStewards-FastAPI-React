@echo off
REM Windows batch startup script for GoodStewards
REM Alternative to PowerShell script for systems with execution policy restrictions

echo Starting GoodStewards Sales Tax Refund Assistant...

REM Check if virtual environment exists
if exist "venv\Scripts\activate.bat" (
    echo Activating virtual environment...
    call venv\Scripts\activate.bat
) else (
    echo Virtual environment not found. Creating one...
    python -m venv venv
    call venv\Scripts\activate.bat
)

REM Install/upgrade dependencies
echo Installing dependencies...
pip install -r requirements.txt

REM Set environment variables for Windows
set PYTHONPATH=%CD%
set STREAMLIT_SERVER_HEADLESS=true

REM Initialize database
echo Initializing database...
python init_db.py

REM Start the application
echo Starting Streamlit application...
echo Application will be available at: http://localhost:8501
streamlit run app.py

pause

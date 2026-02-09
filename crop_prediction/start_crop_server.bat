@echo off
echo Starting Crop Prediction Backend Server...
echo.

if not exist "venv\Scripts\activate.bat" (
    echo Creating virtual environment...
    python -m venv venv
    call venv\Scripts\activate.bat
    pip install -r requirements.txt
) else (
    call venv\Scripts\activate.bat
)

echo.
echo Starting server on http://localhost:8002
echo Press Ctrl+C to stop
echo.
python app.py

pause

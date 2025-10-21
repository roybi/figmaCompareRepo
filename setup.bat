@echo off
echo Creating virtual environment...
python -m venv venv

echo Activating virtual environment...
call venv\Scripts\activate

echo Installing dependencies...
pip install -r requirements.txt

echo Installing Playwright browsers...
python -m playwright install chromium

echo.
echo ================================
echo Setup complete!
echo ================================
echo.
echo To run the tool:
echo   1. venv\Scripts\activate
echo   2. python main.py
echo.
pause
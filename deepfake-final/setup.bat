@echo off
echo ========================================
echo Deepfake Detection Platform Setup
echo ========================================
echo.

REM Check Python
python --version
if errorlevel 1 (
    echo ERROR: Python not found!
    echo Please install Python 3.10 or higher
    pause
    exit /b 1
)

REM Create virtual environment
if not exist "venv" (
    echo Creating virtual environment...
    python -m venv venv
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Upgrade pip
python -m pip install --upgrade pip

REM Install requirements
echo.
echo Installing dependencies...
pip install -r requirements.txt

REM Create directories
mkdir logs 2>nul
mkdir data 2>nul
mkdir app\static\uploads 2>nul
mkdir processed 2>nul
mkdir models\xception 2>nul
mkdir models\rawnet2 2>nul
mkdir models\syncnet 2>nul

REM Check .env
if not exist ".env" (
    echo.
    echo WARNING: .env file not found!
    echo Please create .env file with your configuration
    echo Copy from .env and edit it
)

REM Initialize database
echo.
echo Initializing database...
python -c "from run import app; from app import db; app.app_context().push(); db.create_all(); print('Database initialized!')"

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo NEXT STEPS:
echo.
echo 1. Copy your model files to:
echo    - models\xception\xception.pth
echo    - models\rawnet2\pre_trained_DF_RawNet2.pth
echo    - models\syncnet\syncnet_v2.model
echo.
echo 2. Edit .env file with your PostgreSQL password
echo.
echo 3. Make sure Redis is running
echo.
echo 4. Make sure Ollama is installed and running
echo    ollama pull llama2:7b
echo.
echo 5. Start the application:
echo    Terminal 1: python run.py
echo    Terminal 2: celery -A app.celery worker --loglevel=info --pool=solo
echo.
echo 6. Open: http://localhost:5000
echo.
pause

@echo off
REM Local testing script for Render deployment (Windows)

echo.
echo 🚀 Walmart Store Sales Forecasting - Local Deployment Test
echo ===========================================================
echo.

REM Check Python version
echo ✓ Checking Python version...
python --version
echo.

REM Check if virtual environment exists
if not exist "walmart_env\Scripts\activate.bat" (
    echo ⚠️  Virtual environment not found
    echo Creating virtual environment...
    python -m venv walmart_env
)

echo ✓ Activating virtual environment...
call walmart_env\Scripts\activate.bat
echo.

REM Install dependencies
echo ✓ Installing dependencies from requirements.txt...
pip install -r requirements.txt
echo.

REM Check for required files
echo ✓ Checking required files...
setlocal enabledelayedexpansion

for %%F in (app.py requirements.txt model.pkl all_features.csv Procfile render.yaml) do (
    if exist "%%F" (
        echo   ✅ %%F found
    ) else (
        echo   ❌ %%F NOT found
    )
)
echo.

REM Check data files
echo ✓ Checking data files...
for %%F in (data\train.csv data\features.csv data\stores.csv) do (
    if exist "%%F" (
        echo   ✅ %%F found
    ) else (
        echo   ❌ %%F NOT found
    )
)
echo.

REM Create instance directory if needed
if not exist "instance" (
    mkdir instance
    echo ✓ Created instance directory
)
echo.

REM Set environment variables for local testing
echo ✓ Setting environment variables...
set FLASK_ENV=production
set SECRET_KEY=test-secret-key-for-local-testing
set PYTHONUNBUFFERED=1

echo   FLASK_ENV = production
echo   SECRET_KEY = [test value]
echo.

REM Test imports
echo ✓ Testing Python imports...
python -c "import flask; print('  ✅ Flask imported')" 2>nul || echo   ❌ Flask import failed
python -c "import pandas; print('  ✅ Pandas imported')" 2>nul || echo   ❌ Pandas import failed
python -c "import sklearn; print('  ✅ Scikit-learn imported')" 2>nul || echo   ❌ Scikit-learn import failed
python -c "import joblib; print('  ✅ Joblib imported')" 2>nul || echo   ❌ Joblib import failed
echo.

REM Test model loading
echo ✓ Testing model loading...
python -c "
try:
    import joblib
    model = joblib.load('model.pkl')
    print('  ✅ Model loaded successfully')
    print('  Model type:', type(model).__name__)
except Exception as e:
    print('  ❌ Model loading failed:', str(e))
"
echo.

REM Test CSV loading
echo ✓ Testing CSV files...
python -c "
try:
    import pandas as pd
    train = pd.read_csv('data/train.csv')
    features = pd.read_csv('data/features.csv')
    stores = pd.read_csv('data/stores.csv')
    print('  ✅ train.csv loaded:', train.shape[0], 'rows')
    print('  ✅ features.csv loaded:', features.shape[0], 'rows')
    print('  ✅ stores.csv loaded:', stores.shape[0], 'rows')
except Exception as e:
    print('  ❌ CSV loading failed:', str(e))
"
echo.

REM Check database path
echo ✓ Checking database configuration...
python -c "
import os
from app import app
db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', 'Not configured')
print('  Database URI:', db_uri)
"
echo.

REM Setup complete
echo ✓ Setup complete!
echo.
echo ===========================================================
echo.
echo Would you like to start the application? (y/n)
set /p response=
if /i "%response%"=="y" (
    echo.
    echo 🚀 Starting application on http://localhost:8000
    echo.
    echo To test:
    echo   1. Open browser: http://localhost:8000
    echo   2. Login with: admin@walmart.com / admin123
    echo   3. Test features (predictions, trends, reports)
    echo.
    echo Press Ctrl+C to stop
    echo.
    
    REM Start with gunicorn (as Render does)
    gunicorn app:app --bind 0.0.0.0:8000 --timeout 120 --reload
) else (
    echo ✓ Skipped application startup
    echo.
    echo To start manually later, run:
    echo   gunicorn app:app --bind 0.0.0.0:8000 --reload
    echo.
    echo Or for Flask development server:
    echo   python app.py
    echo.
)

pause

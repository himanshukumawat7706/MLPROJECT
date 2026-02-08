#!/bin/bash
# Local testing script for Render deployment

echo "🚀 Walmart Store Sales Forecasting - Local Deployment Test"
echo "==========================================================="
echo ""

# Check Python version
echo "✓ Checking Python version..."
python --version
echo ""

# Check if virtual environment is activated
if [[ -z "$VIRTUAL_ENV" ]]; then
    echo "⚠️  No virtual environment detected"
    echo "Creating virtual environment..."
    python -m venv walmart_env
    
    # Activate based on OS
    if [[ "$OSTYPE" == "msys" || "$OSTYPE" == "win32" ]]; then
        walmart_env/Scripts/activate
    else
        source walmart_env/bin/activate
    fi
fi

echo "✓ Virtual environment ready"
echo ""

# Install dependencies
echo "✓ Installing dependencies from requirements.txt..."
pip install -r requirements.txt
echo ""

# Check for required files
echo "✓ Checking required files..."
files_required=("app.py" "requirements.txt" "model.pkl" "all_features.csv" "Procfile" "render.yaml")

for file in "${files_required[@]}"; do
    if [[ -f "$file" ]]; then
        echo "  ✅ $file found"
    else
        echo "  ❌ $file NOT found"
    fi
done
echo ""

# Check data files
echo "✓ Checking data files..."
data_files=("data/train.csv" "data/features.csv" "data/stores.csv")

for file in "${data_files[@]}"; do
    if [[ -f "$file" ]]; then
        echo "  ✅ $file found"
    else
        echo "  ❌ $file NOT found"
    fi
done
echo ""

# Create instance directory if needed
if [[ ! -d "instance" ]]; then
    mkdir -p instance
    echo "✓ Created instance directory"
fi

# Set environment variables for local testing
echo "✓ Setting environment variables..."
export FLASK_ENV=production
export SECRET_KEY=$(python -c 'import secrets; print(secrets.token_hex(32))')
export PYTHONUNBUFFERED=1

echo "  FLASK_ENV = production"
echo "  SECRET_KEY = [generated]"
echo ""

# Test imports
echo "✓ Testing Python imports..."
python -c "import flask; print('  ✅ Flask imported')" 2>/dev/null || echo "  ❌ Flask import failed"
python -c "import pandas; print('  ✅ Pandas imported')" 2>/dev/null || echo "  ❌ Pandas import failed"
python -c "import sklearn; print('  ✅ Scikit-learn imported')" 2>/dev/null || echo "  ❌ Scikit-learn import failed"
python -c "import joblib; print('  ✅ Joblib imported')" 2>/dev/null || echo "  ❌ Joblib import failed"
echo ""

# Test model loading
echo "✓ Testing model loading..."
python -c "
try:
    import joblib
    model = joblib.load('model.pkl')
    print('  ✅ Model loaded successfully')
    print('  Model type:', type(model).__name__)
except Exception as e:
    print('  ❌ Model loading failed:', str(e))
" 2>&1
echo ""

# Test CSV loading
echo "✓ Testing CSV files..."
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
" 2>&1
echo ""

# Check database path
echo "✓ Checking database configuration..."
python -c "
import os
from app import app
db_uri = app.config.get('SQLALCHEMY_DATABASE_URI', 'Not configured')
print('  Database URI:', db_uri)
" 2>&1
echo ""

# Offer to start app
echo "✓ Setup complete!"
echo ""
echo "=========================================================="
echo "Would you like to start the application? (y/n)"
read -r response

if [[ "$response" == "y" || "$response" == "Y" ]]; then
    echo ""
    echo "🚀 Starting application on http://localhost:8000"
    echo ""
    echo "To test:"
    echo "  1. Open browser: http://localhost:8000"
    echo "  2. Login with: admin@walmart.com / admin123"
    echo "  3. Test features (predictions, trends, reports)"
    echo ""
    echo "Press Ctrl+C to stop"
    echo ""
    
    # Start with gunicorn (as Render does)
    gunicorn app:app --bind 0.0.0.0:8000 --timeout 120 --reload
else
    echo "✓ Skipped application startup"
    echo ""
    echo "To start manually later, run:"
    echo "  gunicorn app:app --bind 0.0.0.0:8000 --reload"
    echo ""
    echo "Or for Flask development server:"
    echo "  python app.py"
fi

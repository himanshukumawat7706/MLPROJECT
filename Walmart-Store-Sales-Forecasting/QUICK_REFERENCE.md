# Walmart Store Sales Forecasting - Quick Reference Guide

## 🚀 Quick Start

### Setup & Run
```bash
# Activate environment
walmart_env\Scripts\activate

# Install dependencies (if needed)
pip install -r requirements.txt

# Start application
python app.py
# Application runs on: http://localhost:5000
```

### Default Credentials
- **Email:** admin@walmart.com
- **Password:** admin123
- **Store:** 1

---

## 📂 Key Files at a Glance

| File | Lines | Purpose |
|------|-------|---------|
| **app.py** | 1,100 | Main Flask application with all routes |
| **improve_model.py** | 269 | Model optimization with hyperparameter tuning |
| **model_evaluation.py** | 321 | Model evaluation & performance metrics |
| **model.pkl** | Binary | Trained Random Forest ML model |
| **all_features.csv** | Merged | Complete feature set for predictions |
| **requirements.txt** | 15 deps | Python package dependencies |

---

## 🎯 Core Modules Overview

### 1. Authentication (app.py, Lines 75-180)
```
Routes: /login, /register, /logout, /
Functions: login(), register(), logout(), load_user()
Database: User model with password hashing
```

### 2. Dashboard (app.py, Lines 183-242)
```
Routes: /profile, /
Functions: profile(), home()
Features: User stats, store info, yearly analysis
```

### 3. Sales Prediction (app.py, Lines 971-1100)
```
Routes: /predict-sales, /api/predict-future-sales
Functions: predict_sales(), predict_future_sales(), generate_sales_insight()
Output: 4/8/12 week forecasts with metrics
```

### 4. Trend Analysis (app.py, Lines 244-308)
```
Routes: /trend, /api/trend/<store>/<year>
Functions: trend_dashboard(), get_trend_data()
Output: Monthly sales trends for selected year
```

### 5. Store Comparison (app.py, Lines 310-485)
```
Routes: /compare, /api/compare/<stores>/<year>
Functions: compare_dashboard(), get_comparison_data()
Output: Multi-store comparison with charts
```

### 6. Report Generation (app.py, Lines 487-900)
```
Routes: /api/report/trend/<store>/<year>/<format>
Routes: /api/report/comparison/<stores>/<year>/<format>
Functions: generate_trend_pdf(), generate_comparison_excel()
Output: Professional PDF/Excel reports
```

### 7. Predictions (app.py, Lines 930-970)
```
Routes: /predict
Functions: predict()
Process: Form input → Feature matching → Model → Sales prediction
```

---

## 📊 Data Structure

### Key Tables
```
User Table:
- id (int, PK)
- email (str, unique)
- password_hash (str)
- store_id (int)
- name (str)
- created_at (datetime)

CSV Data:
train.csv: Store, Dept, Date, Weekly_Sales, IsHoliday (421,572 rows)
features.csv: Store, Date, Temp, Fuel_Price, MarkDown1-5, CPI, Unemployment, IsHoliday
stores.csv: Store, Type, Size
all_features.csv: Merged feature data for quick access
```

---

## 🤖 ML Model Details

### Model Type
- **Algorithm:** Random Forest Regressor
- **Framework:** scikit-learn 0.22.1
- **Features:** 12 input variables
- **File:** model.pkl (joblib serialized)

### Feature Order (Critical!)
```
[0]  CPI
[1]  Day (1-31)
[2]  Dept (Department)
[3]  Fuel_Price
[4]  IsHoliday (0/1)
[5]  Month (1-12)
[6]  Size
[7]  Store
[8]  Temperature
[9]  Type_encoded (0 or 1)
[10] Unemployment
[11] Year (2010-2012)
```

### Feature Lookup
```python
# From all_features.csv
df = fet[(fet['Store']==store_num) & 
         (fet['IsHoliday']==is_holiday) & 
         (fet['Date']==date_str)]
```

---

## 🔗 API Endpoints Cheat Sheet

### Authentication
```
POST /login          - Login with email/password
POST /register       - Create new account
GET  /logout         - Clear session
```

### Dashboard
```
GET  /               - Homepage/redirect
GET  /profile        - User dashboard
GET  /api/stores     - Get user's stores
```

### Analytics
```
GET  /trend                           - Trend page
GET  /api/trend/<store>/<year>        - Trend data
GET  /compare                         - Compare page
GET  /api/compare/<stores>/<year>     - Compare data
GET  /api/stores/compare              - Get all stores
```

### Predictions
```
GET  /predict-sales                   - Predictor page
POST /predict                         - Single prediction
POST /api/predict-future-sales        - Future forecast
```

### Reports
```
GET  /api/report/trend/<store>/<year>/<pdf|excel>
GET  /api/report/comparison/<stores>/<year>/<pdf|excel>
```

---

## 🛡️ Security Checklist

- ✅ Passwords hashed with Bcrypt
- ✅ User authentication required on protected routes
- ✅ Store access restricted to user's assigned store
- ✅ Input validation on all endpoints
- ✅ SQL injection protected via SQLAlchemy ORM
- ⚠️ Change SECRET_KEY in production
- ⚠️ Use HTTPS in production
- ⚠️ Set up CORS if needed

---

## 🎨 Frontend Tech Stack

| Technology | Purpose |
|-----------|---------|
| **Bootstrap 5** | Responsive grid & components |
| **Chart.js** | Interactive data visualization |
| **Font Awesome** | Icons |
| **CSS Variables** | Theming & consistency |
| **CSS Gradients** | Modern visual effects |
| **JavaScript Fetch** | API communication |

---

## 🗂️ Template Files Map

| File | Lines | Purpose |
|------|-------|---------|
| index.html | ~150 | Homepage |
| login.html | ~100 | Login form |
| register.html | ~120 | Registration form |
| profile.html | 527 | User dashboard |
| predict_sales.html | 654 | Sales predictor |
| trend.html | ~400 | Trend dashboard |
| compare.html | ~400 | Comparison page |

---

## 📈 Common Workflows

### Workflow 1: Predict Sales
```
1. User logs in
2. Navigates to /predict-sales
3. Selects: Department, Year, Period (4/8/12 weeks)
4. Clicks "Predict Sales"
5. API calls /api/predict-future-sales (POST)
6. Backend: Gets historical data → Generates features → Predicts
7. Returns: Chart, metrics, AI insights
```

### Workflow 2: View Trends
```
1. User clicks Trends in navigation
2. System loads /trend
3. Fetches available years from /api/stores
4. User selects store & year
5. API calls /api/trend/<store>/<year> (GET)
6. Backend: Filters data → Calculates monthly averages
7. Returns: Chart data with statistics
```

### Workflow 3: Compare Stores
```
1. User clicks Compare
2. API fetches all stores from /api/stores/compare
3. User selects multiple stores & year
4. API calls /api/compare/<stores>/<year> (GET)
5. Backend: Fetches data for each store → Normalizes weeks
6. Returns: Multi-line chart + statistics
```

### Workflow 4: Generate Report
```
1. After analysis, click "Download Report"
2. Select format: PDF or Excel
3. API calls /api/report/trend/<store>/<year>/<format> (GET)
4. Backend: Generates chart → Creates document → Returns file
5. Browser downloads report automatically
```

---

## 🐛 Debugging Tips

### Model Not Loaded
```python
# Check in Python shell:
>>> import joblib
>>> model = joblib.load('model.pkl')
>>> print(type(model))
# Should output: <class 'sklearn.ensemble._forest.RandomForestRegressor'>
```

### CSV Not Found
```python
# Verify paths:
>>> import os
>>> os.path.exists('data/train.csv')
>>> os.path.exists('all_features.csv')
```

### Database Issues
```python
# Reset database:
>>> from app import app, db, User
>>> with app.app_context():
...     db.drop_all()
...     db.create_all()
```

### Feature Lookup Failed
```python
# Check features exist:
>>> import pandas as pd
>>> fet = pd.read_csv('all_features.csv')
>>> fet[fet['Store']==1].head()
>>> fet['Date'].unique()[:5]
```

---

## 🔄 Model Training/Updating

### Training New Model
```bash
# Run optimization script
python improve_model.py

# This will:
# 1. Load training data
# 2. Prepare features
# 3. Perform hyperparameter tuning
# 4. Save best model as model.pkl
```

### Evaluating Model
```bash
python model_evaluation.py

# Outputs:
# - Current model accuracy metrics
# - Feature importance
# - Cross-validation scores
# - Comparison with other algorithms
```

---

## 📊 Feature Importance (From Training)

Typical importance (varies by dataset):
```
1. Size          - 25%
2. Temperature   - 15%
3. CPI           - 12%
4. Unemployment  - 10%
5. Dept          - 10%
6. Store         - 8%
7. Fuel_Price    - 7%
8. Month         - 5%
9. IsHoliday     - 3%
10. Type_encoded - 3%
11. Year         - 1%
12. Day          - 1%
```

---

## 🎯 Performance Metrics

### Typical Model Performance
- **R² Score:** 0.85-0.95 (85-95% variance explained)
- **RMSE:** $2,000-$5,000 (varies by store)
- **MAE:** $1,500-$4,000 (mean absolute error)
- **Cross-Val:** Consistent across folds

---

## 🔍 Testing Commands

### Test Single Prediction
```python
# app.py /predict route
# Form inputs: Store=1, Dept=1, Date=2011-01-07, IsHoliday=0
# Returns: Predicted sales value
```

### Test API Directly
```bash
# Trend data
curl http://localhost:5000/api/trend/1/2011

# Comparison data
curl http://localhost:5000/api/compare/1,2,3/2011

# Future prediction
curl -X POST http://localhost:5000/api/predict-future-sales \
  -H "Content-Type: application/json" \
  -d '{"store_id": 1, "department": 1, "year": 2011, "prediction_weeks": 8}'
```

---

## 📦 Dependencies Breakdown

### ML Stack (Data Science)
- scikit-learn: ML algorithms
- pandas: Data manipulation
- numpy: Numerical computing
- joblib: Model serialization

### Web Framework
- Flask: Web server
- SQLAlchemy: ORM
- Flask-Login: Authentication
- Flask-Bcrypt: Password hashing
- gunicorn: Production server

### Reporting
- ReportLab: PDF generation
- openpyxl: Excel files
- matplotlib/seaborn: Charting

---

## ⚙️ Configuration

### Flask Config (app.py, Lines 25-31)
```python
SECRET_KEY = 'your-secret-key-change-this-in-production'
SQLALCHEMY_DATABASE_URI = 'sqlite:///walmart_users.db'
SQLALCHEMY_TRACK_MODIFICATIONS = False
```

### Model Loading (app.py, Lines 62-67)
```python
try:
    model = joblib.load('model.pkl')
except Exception as e:
    print(f"Error loading model: {e}")
    model = None
```

### Data Loading (app.py, Lines 69-71)
```python
fet = pd.read_csv('all_features.csv')
train_data = pd.read_csv('data/train.csv', parse_dates=['Date'])
```

---

## 🚨 Common Errors & Solutions

| Error | Cause | Solution |
|-------|-------|----------|
| Model not loaded | model.pkl missing | Run improve_model.py or train new model |
| CSV not found | Wrong file path | Ensure CSV files in correct directories |
| Store ID invalid | Non-existent store | Use stores 1-45 from data |
| Database error | Permission denied | Check file permissions on .db file |
| Feature mismatch | Different scikit-learn version | Retrain model with current sklearn |
| Prediction invalid | Missing feature data | Check all_features.csv for date/store |

---

## 📞 Quick Contact Points

| Issue | File | Functions |
|-------|------|-----------|
| Authentication | app.py | login(), register(), load_user() |
| Database | app.py | User model, db initialization |
| Predictions | app.py | predict(), predict_sales(), predict_future_sales() |
| Analytics | app.py | trend_dashboard(), compare_dashboard() |
| Reports | app.py | generate_trend_pdf(), generate_comparison_excel() |
| Model | improve_model.py | load_and_prepare_data(), train_improved_model() |
| Evaluation | model_evaluation.py | ModelEvaluator class methods |

---

## 🎓 Key Concepts

### 1. Feature Engineering
- Extract temporal features from dates
- Encode categorical variables (Type → 0/1)
- Handle missing values via imputation
- Remove outliers using IQR method

### 2. Model Prediction
- Build feature array in specific order
- Call model.predict([feature_array])
- Returns float (weekly sales prediction)

### 3. Growth Calculation
- Compare avg_predicted with last 4 weeks
- Formula: ((new - old) / old) * 100
- Can be negative (decline) or positive (growth)

### 4. Report Generation
- Use Matplotlib for charts
- ReportLab for PDF structure
- openpyxl for Excel formatting
- Embed images as binary data

---

## 🔗 File Interdependencies

```
app.py
├── Requires: model.pkl
├── Requires: all_features.csv
├── Requires: data/train.csv
├── Requires: Templates (HTML)
├── Requires: Static assets (CSS/JS)
└── Creates: walmart_users.db

improve_model.py
├── Requires: data/train.csv
├── Requires: data/features.csv
├── Requires: data/stores.csv
└── Creates: model.pkl

model_evaluation.py
├── Requires: data/train.csv
├── Requires: data/features.csv
├── Requires: data/stores.csv
└── Reads: model.pkl
```

---

## 📈 Scaling Considerations

### Current Architecture
- Single Flask instance
- SQLite file-based database
- CSV files loaded into memory
- All predictions stateless

### For Production (10x users)
```
1. Use PostgreSQL instead of SQLite
2. Add Redis for caching
3. Use gunicorn with 4-8 workers
4. Load features into database
5. Implement connection pooling
6. Add monitoring & logging
7. Set up CI/CD pipeline
```

---

## 🎯 Next Steps for Development

1. **Add Tests** - Unit tests for core functions
2. **Logging** - Replace print statements with logging module
3. **Config** - Use environment variables for all settings
4. **Documentation** - Add docstrings to all functions
5. **Security** - Security audit, set strong SECRET_KEY
6. **Performance** - Profile code, identify bottlenecks
7. **Monitoring** - Add error tracking (Sentry)
8. **API Docs** - Generate Swagger/OpenAPI docs

---

**Quick Reference Guide - End**

*Last Updated: January 24, 2026*

# Walmart Store Sales Forecasting - Architecture & Flow Diagrams

## 🏗️ System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                        CLIENT LAYER (Browser)                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ HTML Templates (Jinja2)                                      │  │
│  │ ├── index.html / login.html / register.html                 │  │
│  │ ├── profile.html (Dashboard)                                │  │
│  │ ├── predict_sales.html (Predictions)                        │  │
│  │ ├── trend.html (Trend Analysis)                             │  │
│  │ └── compare.html (Store Comparison)                         │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Frontend Assets                                              │  │
│  │ ├── modern-ui.css (719 lines - Design System)              │  │
│  │ ├── modern-ui.js (JavaScript Interactivity)                │  │
│  │ ├── Chart.js (Data Visualization)                          │  │
│  │ └── Bootstrap 5 (Responsive Grid)                          │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  ↕
                            HTTP/JSON Requests
                                  ↕
┌─────────────────────────────────────────────────────────────────────┐
│                      API LAYER (Flask Routes)                       │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Authentication Routes                                        │  │
│  │ ├── GET  / (Homepage)                                       │  │
│  │ ├── POST /login (Authenticate)                             │  │
│  │ ├── POST /register (Create User)                           │  │
│  │ ├── GET  /logout (Clear Session)                           │  │
│  │ └── GET  /profile (User Dashboard)                         │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Analytics Routes                                             │  │
│  │ ├── GET /trend (Dashboard Page)                            │  │
│  │ ├── GET /api/trend/<store>/<year> (Trend Data)            │  │
│  │ ├── GET /compare (Comparison Page)                         │  │
│  │ ├── GET /api/compare/<stores>/<year> (Compare Data)       │  │
│  │ └── GET /api/stores/* (Store Metadata)                     │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Prediction Routes                                            │  │
│  │ ├── GET  /predict-sales (Predictor Page)                   │  │
│  │ ├── POST /predict (Single Prediction)                      │  │
│  │ └── POST /api/predict-future-sales (Forecast)             │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Report Routes                                                │  │
│  │ ├── GET /api/report/trend/<store>/<year>/<format>        │  │
│  │ └── GET /api/report/comparison/<stores>/<year>/<format>  │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  ↕
                        Python Functions & Logic
                                  ↕
┌─────────────────────────────────────────────────────────────────────┐
│                    BUSINESS LOGIC LAYER (app.py)                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Core Functions                                               │  │
│  │ ├── predict_future_sales()                                  │  │
│  │ ├── generate_sales_insight()                                │  │
│  │ ├── get_trend_data()                                        │  │
│  │ ├── get_comparison_data()                                   │  │
│  │ ├── create_trend_chart()                                    │  │
│  │ └── create_comparison_chart()                               │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Report Generation Functions                                  │  │
│  │ ├── generate_trend_pdf()                                    │  │
│  │ ├── generate_trend_excel()                                  │  │
│  │ ├── generate_comparison_pdf()                               │  │
│  │ └── generate_comparison_excel()                             │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  ↕
                   Data Processing & ML Predictions
                                  ↕
┌─────────────────────────────────────────────────────────────────────┐
│                    DATA & ML LAYER (Pandas/sklearn)                 │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ ML Model                                                     │  │
│  │ ├── model.pkl (RandomForestRegressor)                       │  │
│  │ ├── 12 Input Features                                       │  │
│  │ └── Weekly Sales Predictions (Float Output)                 │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Data Processing                                              │  │
│  │ ├── train_data (DataFrame, in-memory)                       │  │
│  │ ├── fet (features, in-memory)                               │  │
│  │ └── Feature matching & normalization                        │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  ↕
                    Data Retrieval & Authentication
                                  ↕
┌─────────────────────────────────────────────────────────────────────┐
│                    PERSISTENCE LAYER (Database & Files)             │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Relational Database                                          │  │
│  │ └── walmart_users.db (SQLite)                               │  │
│  │     └── users table (User authentication & store assignment)│  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ Data Files (CSV)                                             │  │
│  │ ├── data/train.csv (421,572 historical records)            │  │
│  │ ├── data/features.csv (store features)                     │  │
│  │ ├── data/stores.csv (store metadata)                       │  │
│  │ └── all_features.csv (merged features)                     │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 🔄 Request-Response Flow

### User Login Flow
```
┌─────────┐
│ Browser │ POST /login (email, password)
└────┬────┘
     ↓
┌─────────────────────────────────────┐
│ app.py - login() function           │
├─────────────────────────────────────┤
│ 1. Validate input                   │
│ 2. Query User by email              │
│ 3. Check password hash              │
│ 4. Create session (Flask-Login)     │
│ 5. Redirect to /profile             │
└────┬────────────────────────────────┘
     ↓
┌──────────────────────────────────────┐
│ Database Query                       │
│ User.query.filter_by(email=email)   │
└──────────────────────────────────────┘
     ↓
  Response: Redirect to /profile or error message
```

### Sales Prediction Flow
```
┌─────────────────────────────────────┐
│ User selects:                       │
│ - Department                        │
│ - Year                              │
│ - Prediction Period (4/8/12 weeks) │
└────┬────────────────────────────────┘
     ↓ POST /api/predict-future-sales
┌─────────────────────────────────────┐
│ app.py - predict_future_sales()     │
├─────────────────────────────────────┤
│ 1. Validate user store ownership    │
│ 2. Get historical data from train   │
│ 3. Generate future dates            │
│ 4. For each future date:            │
│    a. Lookup store features (fet)   │
│    b. Build 12-feature array        │
│    c. Call model.predict()          │
│    d. Store prediction value        │
│ 5. Calculate metrics                │
│ 6. Generate AI insights             │
│ 7. Return JSON response             │
└────┬────────────────────────────────┘
     ↓
┌─────────────────────────────────────┐
│ ML Model (sklearn)                  │
│ RandomForestRegressor.predict()     │
│ Input: [CPI, Day, Dept, ...]        │
│ Output: Weekly Sales ($)            │
└─────────────────────────────────────┘
     ↓ JSON Response
┌─────────────────────────────────────┐
│ Browser renders:                    │
│ - Line chart (historical + future)  │
│ - Metrics cards                     │
│ - AI insights text                  │
└─────────────────────────────────────┘
```

### Trend Analysis Flow
```
┌──────────────────────────────────┐
│ User selects Store & Year        │
└────┬─────────────────────────────┘
     ↓ GET /api/trend/1/2011
┌──────────────────────────────────────────────┐
│ app.py - get_trend_data()                    │
├──────────────────────────────────────────────┤
│ 1. Validate store access                     │
│ 2. Filter train_data:                        │
│    WHERE Store=1 AND Year=2011               │
│ 3. Extract Month from Date                   │
│ 4. Group by Month                            │
│ 5. Calculate mean(Weekly_Sales) per month    │
│ 6. Return {month: sales, ...}                │
└────┬─────────────────────────────────────────┘
     ↓ JSON {labels: [Jan, Feb, ...], data: [...]}
┌──────────────────────────────────┐
│ Chart.js renders line chart      │
│ Displays 12 months of data       │
└──────────────────────────────────┘
```

### Report Generation Flow
```
┌────────────────────────────────┐
│ User clicks "Download PDF"     │
└────┬───────────────────────────┘
     ↓ GET /api/report/trend/1/2011/pdf
┌────────────────────────────────────────────────┐
│ app.py - generate_trend_report()               │
├────────────────────────────────────────────────┤
│ 1. Get trend data (same as trend flow)         │
│ 2. Call create_trend_chart()                   │
│    └─ Matplotlib → PNG (300 DPI)               │
│ 3. Call generate_trend_pdf()                   │
│    a. Create ReportLab document                │
│    b. Add title & summary stats table          │
│    c. Add monthly data table                   │
│    d. Embed chart image                        │
│    e. Build PDF buffer                         │
│ 4. Return file with download headers           │
└────┬────────────────────────────────────────────┘
     ↓ Binary PDF File
┌────────────────────────────────┐
│ Browser downloads PDF file     │
└────────────────────────────────┘
```

---

## 🗄️ Data Processing Pipeline

### Initial Data Load (On App Startup)
```
    ┌─────────────────────┐
    │ app.py starts       │
    └──────┬──────────────┘
           ↓
    ┌─────────────────────────────────────┐
    │ model = joblib.load('model.pkl')    │
    │ - Loads trained RandomForest model  │
    │ - Ready for predictions             │
    └──────┬──────────────────────────────┘
           ↓
    ┌──────────────────────────────────────┐
    │ fet = pd.read_csv('all_features.csv')│
    │ - Loads 8192 rows into memory        │
    │ - Indexed by Store, Date, IsHoliday  │
    │ - Quick lookup for feature values    │
    └──────┬───────────────────────────────┘
           ↓
    ┌──────────────────────────────────────┐
    │ train_data = pd.read_csv('train.csv')│
    │ - Loads 421,572 historical records   │
    │ - Dates parsed as datetime objects   │
    │ - Used for trend & comparison analysis
    └────────────────────────────────────────┘
    
    [All data now in-memory, ready for API calls]
```

### Feature Array Construction for Prediction
```
Input Parameters:
├── store_num: 1
├── dept_num: 5
├── date: "2011-01-07"
└── is_holiday: False

Lookup in 'fet':
├── CPI: 211.5
├── Fuel_Price: 2.67
├── Temperature: 45.3
├── Size: 120000
├── Unemployment: 7.8
└── Type: "C"

Build Feature Array:
┌───────────────────┐
│ [0]  CPI: 211.5   │
│ [1]  Day: 7       │
│ [2]  Dept: 5      │
│ [3]  Fuel: 2.67   │
│ [4]  Holiday: 0   │
│ [5]  Month: 1     │
│ [6]  Size: 120000 │
│ [7]  Store: 1     │
│ [8]  Temp: 45.3   │
│ [9]  Type: 1      │ (C→1)
│ [10] Unemploy: 7.8│
│ [11] Year: 2011   │
└───────────────────┘
        ↓
┌──────────────────────┐
│ model.predict([arr]) │
│ ↓                    │
│ Output: 45234.56 ($) │
└──────────────────────┘
```

---

## 📊 Feature Mapping

### How Features are Gathered
```
For Prediction: store_id=1, dept_num=5, date="2011-01-07", is_holiday=False

Step 1: Extract Date Components (Python datetime)
   2011-01-07 → Year=2011, Month=1, Day=7

Step 2: Lookup Store Features from 'fet' (all_features.csv)
   fet[(fet['Store']==1) & (fet['Date']=="2011-01-07") & (fet['IsHoliday']==False)]
   → CPI=211.5, Fuel_Price=2.67, Temperature=45.3, Unemployment=7.8

Step 3: Lookup Store Metadata (from train.csv or stores.csv)
   Store Type: "C" → Encoded as 1
   Store Size: 120000

Step 4: Construct 12-element feature array
   [CPI, Day, Dept, Fuel_Price, IsHoliday, Month, Size, Store, Temp, Type, Unemployment, Year]

Step 5: Pass to ML Model
   model.predict([feature_array]) → Float (predicted sales)
```

---

## 🔐 Authentication & Authorization Flow

```
┌──────────────────┐
│ User visits /    │
└────┬─────────────┘
     ↓
  Is logged in?
   /    \
  YES    NO
 /        \
↓          ↓
/profile   /login (HTML form)
            ↓
         Enter email, password
            ↓
         POST /login
            ↓
    ┌─────────────────────────┐
    │ Check credentials       │
    │ 1. Query User by email  │
    │ 2. Hash password        │
    │ 3. Compare hashes       │
    └────────┬────────────────┘
             ↓
          Valid?
          /    \
        YES     NO
        /       \
       ↓        ↓
    Create   Flash error
    session   Redirect to
    ↓         /login
    Redirect
    to /profile
    
Protected Routes:
- /profile (requires login_required)
- /trend (requires login_required)
- /compare (requires login_required)
- /predict-sales (requires login_required)
- /api/* (requires login_required)

Store Access Control:
- Users can only access store_id = current_user.store_id
- Validation on every API call
- 403 Forbidden if user tries other store
```

---

## 💾 Database Relationships

```
┌─────────────────────────────────────────────┐
│ CSV Files (Read-Only)                       │
├─────────────────────────────────────────────┤
│                                             │
│ train.csv                                   │
│ ├── Store → [1..45]                         │
│ ├── Dept → [1..100+]                        │
│ ├── Date → [2010-02-05 .. 2012-10-26]      │
│ └── Weekly_Sales → [$ amounts]              │
│                                             │
│ features.csv                                │
│ ├── Store → [1..45]                         │
│ ├── Date → [2010-02-05 .. 2012-10-26]      │
│ ├── Temperature, Fuel_Price, CPI, etc.     │
│ └── IsHoliday                               │
│                                             │
│ stores.csv                                  │
│ ├── Store → [1..45] (PK)                   │
│ └── Type, Size                              │
│                                             │
└─────────────────────────────────────────────┘
                    ↓ (Loaded into memory)
        ┌──────────────────────────────┐
        │ In-Memory DataFrames         │
        │ ├── train_data (421,572 rows)│
        │ └── fet (8,192 rows)         │
        └──────────────────────────────┘

┌──────────────────────────────────────┐
│ SQLite Database (walmart_users.db)   │
├──────────────────────────────────────┤
│                                      │
│ users table                          │
│ ├── id (int, PK, auto-increment)   │
│ ├── email (str, unique)              │
│ ├── password_hash (str)              │
│ ├── store_id (int, FK to Store)      │
│ ├── name (str)                       │
│ └── created_at (datetime)            │
│                                      │
│ Relationships:                       │
│ - User.store_id → train.csv Store    │
│                                      │
└──────────────────────────────────────┘
```

---

## 🎯 Prediction Pipeline (Detailed)

```
User Input
│
├─ store_id
├─ department
├─ year
└─ prediction_weeks (4, 8, or 12)
    ↓
┌─────────────────────────────────────────┐
│ Validate User Access                    │
│ Assert: store_id == current_user.store  │
└──────┬──────────────────────────────────┘
       ↓ (Validation passed)
┌─────────────────────────────────────────┐
│ Retrieve Historical Data                │
│ train_data[                             │
│   (Store == store_id) &                 │
│   (Dept == department) &                │
│   (Year == year)                        │
│ ]                                       │
└──────┬──────────────────────────────────┘
       ↓ (Data retrieved)
┌─────────────────────────────────────────┐
│ Determine Last Date                     │
│ last_date = historical_data.max()       │
└──────┬──────────────────────────────────┘
       ↓
┌─────────────────────────────────────────┐
│ Generate Future Dates                   │
│ For i in range(1, prediction_weeks+1):  │
│   future_date = last_date + timedelta(  │
│       weeks=i)                          │
└──────┬──────────────────────────────────┘
       ↓
┌─────────────────────────────────────────┐
│ For Each Future Date:                   │
│                                         │
│ 1. Determine if Holiday                 │
│    (hardcoded logic for major holidays) │
│                                         │
│ 2. Lookup Features:                     │
│    fet[Store==store_id].iloc[0]         │
│    → CPI, Fuel_Price, Temperature,      │
│      Size, Type, Unemployment           │
│                                         │
│ 3. Build Feature Array [12 values]      │
│    (specific order matters!)            │
│                                         │
│ 4. Predict:                             │
│    pred = model.predict([array])        │
│                                         │
│ 5. Store prediction value               │
└──────┬──────────────────────────────────┘
       ↓ (All weeks predicted)
┌─────────────────────────────────────────┐
│ Calculate Metrics                       │
│ ├─ total_predicted_sales = sum(preds)  │
│ ├─ avg_weekly = total / pred_weeks      │
│ ├─ last_4_weeks_avg = avg(last 4)      │
│ └─ growth% = (avg_weekly - last_4) /    │
│              last_4 * 100               │
└──────┬──────────────────────────────────┘
       ↓
┌─────────────────────────────────────────┐
│ Generate Insights                       │
│ ├─ If growth > 10%:                     │
│ │  "Strong growth expected"              │
│ ├─ If growth 0-10%:                     │
│ │  "Moderate growth expected"            │
│ └─ Seasonal insights based on month:    │
│    Holiday season, post-holiday, etc.   │
└──────┬──────────────────────────────────┘
       ↓
┌─────────────────────────────────────────┐
│ Format Response                         │
│ {                                       │
│   'predictions': {                      │
│     'historical': {...},                │
│     'future': {...}                     │
│   },                                    │
│   'metrics': {...},                     │
│   'insight': '...'                      │
│ }                                       │
└──────┬──────────────────────────────────┘
       ↓
  Return JSON to Frontend
       ↓
  Browser renders Chart + Metrics
```

---

## 🎨 Frontend Component Hierarchy

```
┌────────────────────────────────────────┐
│ predict_sales.html                     │
├────────────────────────────────────────┤
│                                        │
│ ┌────────────────────────────────────┐ │
│ │ Navbar (Modern Glass Effect)       │ │
│ └────────────────────────────────────┘ │
│                                        │
│ ┌────────────────────────────────────┐ │
│ │ Page Header                        │ │
│ │ "Future Sales Prediction"          │ │
│ └────────────────────────────────────┘ │
│                                        │
│ ┌────────────────────────────────────┐ │
│ │ Prediction Form                    │ │
│ │ ├─ Store (readonly)                │ │
│ │ ├─ Department (dropdown)           │ │
│ │ ├─ Year (dropdown)                 │ │
│ │ ├─ Prediction Period (dropdown)    │ │
│ │ └─ [Predict Sales] Button          │ │
│ └────────────────────────────────────┘ │
│                                        │
│ ┌────────────────────────────────────┐ │
│ │ Loading State (if predicting)      │ │
│ │ ├─ Spinner animation               │ │
│ │ └─ "Predicting Sales..."           │ │
│ └────────────────────────────────────┘ │
│                                        │
│ ┌────────────────────────────────────┐ │
│ │ Results Section (if complete)      │ │
│ │ ├─ Metrics Cards (4 cols)          │ │
│ │ │  ├─ Total Sales                  │ │
│ │ │  ├─ Avg Weekly Sales             │ │
│ │ │  ├─ Growth %                     │ │
│ │ │  └─ Prediction Period            │ │
│ │ ├─ Chart (Chart.js)                │ │
│ │ │  └─ Historical + Future line     │ │
│ │ └─ AI Insights Text Card           │ │
│ └────────────────────────────────────┘ │
│                                        │
└────────────────────────────────────────┘
```

---

## 🔄 Report Generation Pipeline

```
User clicks "Download PDF"
    ↓
GET /api/report/trend/1/2011/pdf
    ↓
┌──────────────────────────────────┐
│ generate_trend_report()          │
│ ├─ Get trend data                │
│ ├─ Call create_trend_chart()     │
│ └─ Call generate_trend_pdf()     │
└──────┬───────────────────────────┘
       ↓
┌──────────────────────────────────┐
│ create_trend_chart()             │
│ (Matplotlib)                     │
│                                  │
│ 1. Create figure (10x6 inches)   │
│ 2. Plot line with markers        │
│ 3. Add title, labels, grid       │
│ 4. Save to BytesIO buffer        │
│ 5. Return 300 DPI PNG            │
└──────┬───────────────────────────┘
       ↓
┌──────────────────────────────────┐
│ generate_trend_pdf()             │
│ (ReportLab)                      │
│                                  │
│ 1. Create PDF document (A4 size) │
│ 2. Add styled title              │
│ 3. Add summary stats table       │
│ 4. Add monthly data table        │
│ 5. Embed chart image             │
│ 6. Build PDF to buffer           │
└──────┬───────────────────────────┘
       ↓
┌──────────────────────────────────┐
│ send_file() - Return Binary PDF  │
│ ├─ Content-Type: application/pdf │
│ ├─ filename: ...trend_...pdf     │
│ └─ as_attachment: True           │
└──────┬───────────────────────────┘
       ↓
Browser Downloads File
```

---

## 🎯 Error Handling Flow

```
API Request
    ↓
try:
    ├─ Validate input
    ├─ Query database/files
    ├─ Process data
    ├─ Generate predictions
    └─ Format response
    
except FileNotFoundError:
    → return error: "Data file not found"
    
except ValueError:
    → return error: "Invalid input format"
    
except Exception as e:
    → return error: str(e)
    
finally:
    → log exception
    
Response:
├─ Success (200): JSON data
├─ Client Error (400): Invalid input
├─ Forbidden (403): Access denied
├─ Not Found (404): Data not found
└─ Server Error (500): Internal error
```

---

## 📈 Model Training Flowchart

```
1. LOAD DATA
   ├─ train.csv (421,572 rows)
   ├─ features.csv (8,192 rows)
   └─ stores.csv (45 rows)
        ↓
2. MERGE DATASETS
   └─ Combine on Store, Date, IsHoliday
        ↓
3. FEATURE ENGINEERING
   ├─ Extract date components (Year, Month, Day)
   ├─ Encode categorical (Type → 0/1)
   ├─ Handle missing values (median imputation)
   ├─ Remove outliers (IQR method)
   └─ Create dummy variables
        ↓
4. SPLIT DATA
   ├─ Training: 80% (336,456 rows)
   └─ Testing: 20% (84,114 rows)
        ↓
5. TRAIN MODEL
   ├─ Algorithm: RandomForestRegressor
   ├─ Parameters: default or tuned
   ├─ Fit on training data
   └─ Generate predictions on test set
        ↓
6. EVALUATE
   ├─ Calculate MSE, RMSE, MAE, R²
   ├─ Cross-validation (k-fold)
   └─ Feature importance analysis
        ↓
7. SAVE MODEL
   └─ joblib.dump() → model.pkl
        ↓
8. SAVE FEATURES
   └─ all_features.csv (for quick lookup)
```

---

## 🔐 Security & Validation Layers

```
┌────────────────────────────────────┐
│ 1. INPUT VALIDATION LAYER          │
├────────────────────────────────────┤
│                                    │
│ Form Inputs:                       │
│ ├─ Email: Check format            │
│ ├─ Password: Check length         │
│ ├─ Store ID: Check numeric        │
│ ├─ Department: Check numeric      │
│ ├─ Date: Check YYYY-MM-DD format  │
│ └─ Holiday: Check boolean         │
│                                    │
│ API Parameters:                    │
│ ├─ Type checking                  │
│ ├─ Range validation               │
│ └─ Enum validation                │
│                                    │
└────────────────────────────────────┘
              ↓
┌────────────────────────────────────┐
│ 2. AUTHENTICATION LAYER            │
├────────────────────────────────────┤
│                                    │
│ ├─ Check if user logged in        │
│ ├─ Verify session token           │
│ ├─ Load current_user from session │
│ └─ Apply @login_required decorator│
│                                    │
└────────────────────────────────────┘
              ↓
┌────────────────────────────────────┐
│ 3. AUTHORIZATION LAYER             │
├────────────────────────────────────┤
│                                    │
│ ├─ Check store ownership          │
│ │  (store_id == current_user.store)│
│ ├─ Validate resource access       │
│ └─ Return 403 if unauthorized     │
│                                    │
└────────────────────────────────────┘
              ↓
┌────────────────────────────────────┐
│ 4. DATA VALIDATION LAYER           │
├────────────────────────────────────┤
│                                    │
│ ├─ Check data exists in CSV       │
│ ├─ Verify feature completeness    │
│ ├─ Validate date ranges           │
│ └─ Handle missing values          │
│                                    │
└────────────────────────────────────┘
              ↓
┌────────────────────────────────────┐
│ 5. BUSINESS LOGIC LAYER            │
├────────────────────────────────────┤
│                                    │
│ ├─ Process request                │
│ ├─ Perform calculations           │
│ ├─ Call ML model                  │
│ └─ Generate response              │
│                                    │
└────────────────────────────────────┘
```

---

## 📊 Data Flow Summary

```
CSV Files (Static)
    ↓
App Startup
    ↓
Load to Memory (DataFrames)
    ├─ train_data: 421,572 rows
    └─ fet: 8,192 rows
    ↓
User Request (API)
    ↓
Validate Request
    ├─ Authentication
    ├─ Authorization
    └─ Input validation
    ↓
Process Request
    ├─ Query in-memory DataFrames
    ├─ Feature engineering
    ├─ ML prediction (if needed)
    └─ Metrics calculation
    ↓
Format Response
    ├─ JSON (API responses)
    ├─ HTML (Templates)
    ├─ PDF/Excel (Reports)
    └─ Images (Charts)
    ↓
Send to Client
    ↓
Render in Browser
```

---

*Architecture & Flow Documentation - End*

*Created: January 24, 2026*

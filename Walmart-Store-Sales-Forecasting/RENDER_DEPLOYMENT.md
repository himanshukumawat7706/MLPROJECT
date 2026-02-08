# Deploying Walmart Store Sales Forecasting on Render

## 📋 Pre-Deployment Checklist

- ✅ Python 3.9+ installed locally
- ✅ All dependencies in requirements.txt
- ✅ model.pkl file present
- ✅ Git repository initialized
- ✅ GitHub account connected to Render
- ✅ CSV data files ready (train.csv, features.csv, stores.csv)

---

## 🚀 Step-by-Step Deployment Guide

### Step 1: Prepare Your Repository

```bash
# 1. Initialize Git (if not already done)
cd Walmart-Store-Sales-Forecasting
git init
git add .
git commit -m "Initial commit - ready for Render deployment"

# 2. Create .gitignore to exclude unnecessary files
```

Create `.gitignore` file:
```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

# Virtual Environments
walmart_env/
venv/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo

# Database
*.db
walmart_users.db

# Logs
*.log

# OS
.DS_Store
Thumbs.db

# Cache
.cache/
.pytest_cache/

# Environment variables (keep this!)
# .env is NOT in gitignore - we'll set vars in Render dashboard
```

### Step 2: Update requirements.txt

Ensure your `requirements.txt` is complete and up-to-date:

```txt
Flask==2.3.2
gunicorn==21.2.0
scikit-learn==0.22.1
joblib==1.4.2
DateTime==5.5
pandas==2.3.3
numpy==1.26.4
reportlab==4.0.4
openpyxl==3.1.2
matplotlib==3.10.7
seaborn==0.13.2
Pillow==12.0.0
Flask-Bcrypt==1.0.1
Flask-SQLAlchemy==3.0.5
Flask-Login==0.6.3
python-dateutil==2.9.0
```

### Step 3: Update app.py for Production

Update configuration in `app.py` to use environment variables:

**Lines 25-31 (Update configuration section):**

```python
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'your-secret-key-change-this-in-production')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///walmart_users.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
```

### Step 4: Create Render Configuration File

Create `render.yaml` in project root:

```yaml
services:
  - type: web
    name: walmart-sales-forecasting
    env: python
    plan: free
    buildCommand: "pip install -r requirements.txt"
    startCommand: "gunicorn app:app --bind 0.0.0.0:$PORT"
    envVars:
      - key: PYTHON_VERSION
        value: 3.11.0
      - key: FLASK_ENV
        value: production
      - key: SECRET_KEY
        generateValue: true
```

### Step 5: Update Procfile

Render uses Procfile, ensure it's correct:

```
web: gunicorn app:app
```

### Step 6: Push to GitHub

```bash
# Add remote origin if not already done
git remote add origin https://github.com/YOUR_USERNAME/Walmart-Store-Sales-Forecasting.git

# Push to main branch
git branch -M main
git push -u origin main
```

---

## 🌐 Deployment on Render

### Method 1: Using Render Dashboard (Recommended)

#### Step 1: Connect GitHub to Render

1. Go to [render.com](https://render.com)
2. Sign up / Log in with GitHub
3. Click "New +" → "Web Service"
4. Connect your GitHub account
5. Select repository: `Walmart-Store-Sales-Forecasting`
6. Click "Connect"

#### Step 2: Configure Service

**Service Details:**
- **Name:** `walmart-sales-forecasting` (or your choice)
- **Environment:** `Python 3`
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`
- **Instance Type:** `Free` (or `Starter` for better performance)

#### Step 3: Set Environment Variables

In the Render dashboard, go to **Environment**:

```
SECRET_KEY          = [Generate a strong random key]
FLASK_ENV           = production
DATABASE_URL        = sqlite:////tmp/walmart_users.db
PYTHONUNBUFFERED    = 1
```

#### Step 4: Add GitHub Auto-Deploy

- **Auto-Deploy:** Enable
- **Branch:** main

#### Step 5: Deploy

Click "Create Web Service" - Render will:
1. Pull your code from GitHub
2. Install dependencies
3. Start the application

---

## 📦 Handling the Model File (model.pkl)

### Problem
The `model.pkl` file is large (can be 50MB+). GitHub has a 100MB file limit.

### Solution 1: Git LFS (Large File Storage) - Recommended

```bash
# Install Git LFS
# On Windows: choco install git-lfs
# On Mac: brew install git-lfs
# On Linux: sudo apt-get install git-lfs

# Track model.pkl with LFS
git lfs install
git lfs track "*.pkl"
git add .gitattributes
git add model.pkl
git commit -m "Add model.pkl with Git LFS"
git push
```

Then in Render dashboard, add buildpack:
```
https://github.com/githubnext/git-lfs-node
```

### Solution 2: Store Model in Render Disk (Recommended for Free Tier)

Create `build_model.sh`:
```bash
#!/bin/bash
# This script runs after dependencies are installed
# It can regenerate the model or download it

# Option A: Regenerate model (if time allows)
# python improve_model.py

# Option B: Download from cloud storage
# wget https://your-storage-url/model.pkl -O model.pkl
```

### Solution 3: Use Cloud Storage (S3, GCS, etc.)

```python
# In app.py, download model on startup:

import os
import boto3

if not os.path.exists('model.pkl'):
    s3 = boto3.client('s3',
        aws_access_key_id=os.environ.get('AWS_ACCESS_KEY'),
        aws_secret_access_key=os.environ.get('AWS_SECRET_KEY')
    )
    s3.download_file(
        os.environ.get('S3_BUCKET'),
        'model.pkl',
        'model.pkl'
    )

model = joblib.load('model.pkl')
```

Add S3 credentials to Render environment variables:
```
AWS_ACCESS_KEY = [Your AWS Access Key]
AWS_SECRET_KEY = [Your AWS Secret Key]
S3_BUCKET      = [Your S3 Bucket Name]
```

---

## 📁 Updated Project Structure for Render

```
Walmart-Store-Sales-Forecasting/
├── app.py                          # Updated with env variables
├── improve_model.py                # For regenerating if needed
├── model_evaluation.py
├── test_prediction.py
├── test_specific_entry.py
│
├── templates/                      # HTML files
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── profile.html
│   ├── predict_sales.html
│   ├── trend.html
│   └── compare.html
│
├── static/                         # CSS, JS
│   ├── modern-ui.css
│   ├── modern-ui.js
│   └── style.css
│
├── data/                           # CSV files
│   ├── train.csv
│   ├── features.csv
│   ├── stores.csv
│   └── test.csv
│
├── requirements.txt                # Python dependencies
├── Procfile                        # Deployment config
├── render.yaml                     # Render config
├── .gitignore                      # Git ignore rules
├── model.pkl                       # ML model (use Git LFS)
├── all_features.csv               # Processed features
│
└── README.md
```

---

## 🔧 Configuration for Production

### 1. Update app.py Database Configuration

Replace the database section to use PostgreSQL on Render:

```python
import os
from urllib.parse import urlparse

# For development
if os.environ.get('RENDER') is None:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///walmart_users.db'
# For production on Render
else:
    database_url = os.environ.get('DATABASE_URL')
    if database_url and database_url.startswith('postgres://'):
        database_url = database_url.replace('postgres://', 'postgresql://', 1)
    app.config['SQLALCHEMY_DATABASE_URI'] = database_url
```

### 2. Add Render PostgreSQL Database

In Render Dashboard:
1. Go to Dashboard → Databases
2. Click "New +" → "PostgreSQL"
3. Name: `walmart-db`
4. Region: Same as your web service
5. Copy the **Internal Database URL**
6. Add to web service environment variables as `DATABASE_URL`

### 3. Update Secret Key

In Render Dashboard Environment Variables:
```
SECRET_KEY = [Use Render's "Generate" button for secure random key]
```

---

## 🗄️ Data Files Handling

### CSV Files (train.csv, features.csv, stores.csv)

These files **must** be in the repository. They're essential for the app to run:

```bash
# Check file sizes
ls -lh data/

# Ensure they're in git
git add data/
git commit -m "Add training data files"
git push
```

If files are too large (>100MB each), consider:
1. **Compress them** in git, decompress on startup
2. **Store in cloud** (S3) and download on app startup
3. **Use a separate data repository**

---

## 🚀 Deployment Steps Summary

```
1. ✅ Prepare repository
   └─ Add .gitignore
   └─ Update requirements.txt
   └─ Update app.py for env vars
   
2. ✅ Configure for deployment
   └─ Create render.yaml
   └─ Ensure Procfile exists
   
3. ✅ Handle large files
   └─ Use Git LFS for model.pkl
   └─ Compress or cloud-store CSV if needed
   
4. ✅ Push to GitHub
   └─ git push to main branch
   
5. ✅ Deploy on Render
   └─ Connect GitHub account
   └─ Create Web Service
   └─ Set environment variables
   └─ Click Deploy
   
6. ✅ Configure Database (Optional)
   └─ Create PostgreSQL database
   └─ Add DATABASE_URL to env vars
   
7. ✅ Test Application
   └─ Visit your Render URL
   └─ Test login and predictions
```

---

## 🔒 Security Best Practices

### 1. Environment Variables (Required)

Never commit these to GitHub:
```
SECRET_KEY              # Random secret for sessions
DATABASE_URL            # Database connection string
AWS_ACCESS_KEY          # If using S3
AWS_SECRET_KEY          # If using S3
```

Use Render Dashboard to set these securely.

### 2. HTTPS (Automatic)

Render automatically provides HTTPS certificates.

### 3. Database Security

- Use strong passwords
- Restrict database access
- Enable SSL for database connections

### 4. Code Security

```python
# In app.py, add these security headers
from flask_talisman import Talisman

Talisman(app, 
    force_https=True,
    strict_transport_security=True,
    strict_transport_security_max_age=31536000
)
```

Add to requirements.txt:
```
Flask-Talisman==1.1.0
```

---

## 📊 Monitoring & Logs

### View Logs on Render

1. Go to your service in Render dashboard
2. Click "Logs" tab
3. View real-time logs and errors

### Common Issues & Solutions

**Issue:** Model not found
```
Solution: Ensure model.pkl is in repo root or use S3 download logic
```

**Issue:** Database locked
```
Solution: Use PostgreSQL instead of SQLite
```

**Issue:** Out of memory
```
Solution: Use Render Starter plan instead of Free tier
```

**Issue:** CSV files not found
```
Solution: Ensure data/ directory is in git and committed
```

**Issue:** Dependencies not installing
```
Solution: Check requirements.txt syntax, ensure all versions are compatible
```

---

## 📈 Performance Optimization

### 1. Use Gunicorn Workers

Update start command in render.yaml:
```yaml
startCommand: "gunicorn app:app --workers 4 --worker-class sync --bind 0.0.0.0:$PORT"
```

### 2. Enable Caching

Add to app.py:
```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/trend/<int:store_id>/<int:year>')
@cache.cached(timeout=3600)
def get_trend_data(store_id, year):
    # ... your code
```

### 3. Compress Responses

```python
from flask_compress import Compress

Compress(app)
```

Add to requirements.txt:
```
Flask-Compress==1.13
```

---

## 🎯 Testing Before Deployment

### Local Testing

```bash
# 1. Set environment variables locally
set FLASK_ENV=production
set SECRET_KEY=your-test-key
# or on Linux/Mac:
export FLASK_ENV=production
export SECRET_KEY=your-test-key

# 2. Run with gunicorn
gunicorn app:app

# 3. Visit http://localhost:8000
```

### Test Checklist

- ✅ Application starts without errors
- ✅ Database connects successfully
- ✅ Model loads and makes predictions
- ✅ CSV files are readable
- ✅ Login/register works
- ✅ Predictions generate correctly
- ✅ Reports generate (PDF/Excel)
- ✅ Static files (CSS/JS) load

---

## 🔄 Continuous Deployment

Render automatically redeploys when you push to GitHub:

```bash
# Make changes locally
git add .
git commit -m "Update feature"

# Push to GitHub
git push origin main

# Render automatically detects changes and redeploys
# Check status in Render dashboard
```

To manually trigger deployment:
1. Go to Render dashboard
2. Click service name
3. Scroll to "Manual Deploy" section
4. Click "Deploy latest commit"

---

## 💰 Cost Estimation

| Tier | Monthly Cost | Includes |
|------|--------------|----------|
| **Free** | $0 | 750 compute hours (enough for continuous uptime) |
| **Starter** | $7 | 2GB RAM, auto-scaling, custom domains |
| **Standard** | $29+ | More resources, priority support |
| **PostgreSQL** | $15-99 | Managed database |

**Recommendation:** Start with Free tier for testing, upgrade to Starter for production.

---

## 📞 Render Support Resources

- **Documentation:** https://render.com/docs
- **Status Page:** https://status.render.com
- **Community:** https://render.com/community
- **Support:** https://render.com/support

---

## ✅ Final Deployment Checklist

- ✅ All files committed to GitHub
- ✅ requirements.txt updated
- ✅ app.py uses environment variables
- ✅ Procfile configured correctly
- ✅ model.pkl handled (Git LFS or S3)
- ✅ CSV data files included
- ✅ .gitignore created
- ✅ SECRET_KEY generated
- ✅ Database URL set (if using PostgreSQL)
- ✅ All environment variables configured
- ✅ Application tested locally
- ✅ Render web service created
- ✅ GitHub integration active
- ✅ Auto-deploy enabled
- ✅ Deployment successful
- ✅ Application accessible at Render URL
- ✅ Login tested
- ✅ Predictions tested
- ✅ Reports generated successfully

---

## 🎉 You're Live!

Your application is now live on Render at:
```
https://walmart-sales-forecasting.onrender.com
```

*Actual URL depends on your chosen service name*

---

**Deployment Guide Complete**

For additional help, refer to:
- [Render Documentation](https://render.com/docs)
- [Flask Deployment Guide](https://flask.palletsprojects.com/en/3.0.x/deploying/)
- [Python on Render](https://render.com/docs/deploy-python)

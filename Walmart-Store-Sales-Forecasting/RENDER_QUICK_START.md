# 🚀 Quick Render Deployment Checklist

## Prerequisites
- [ ] GitHub account
- [ ] Render account (render.com)
- [ ] Git installed locally
- [ ] All files committed to GitHub

---

## Step 1: Prepare Your Repository (5 minutes)

### 1.1 Initialize Git (if not done)
```bash
cd Walmart-Store-Sales-Forecasting
git init
git add .
git commit -m "Initial commit - ready for Render deployment"
```

### 1.2 Create GitHub Repository
- Go to https://github.com/new
- Repository name: `Walmart-Store-Sales-Forecasting`
- Make it **Public** (Render free tier works better with public repos)
- Click "Create repository"

### 1.3 Push to GitHub
```bash
git remote add origin https://github.com/YOUR_USERNAME/Walmart-Store-Sales-Forecasting.git
git branch -M main
git push -u origin main
```

**Verify:** Check that your files appear on GitHub

---

## Step 2: Deploy on Render (10 minutes)

### 2.1 Create Render Account
1. Go to https://render.com
2. Sign up with GitHub (easier integration)
3. Authorize Render to access your GitHub account

### 2.2 Create Web Service
1. Click "New +" → "Web Service"
2. Search for `Walmart-Store-Sales-Forecasting`
3. Click "Connect" next to your repository

### 2.3 Configure Service
```
Name:              walmart-sales-forecasting
Environment:       Python 3
Build Command:     pip install -r requirements.txt
Start Command:     gunicorn app:app --bind 0.0.0.0:$PORT
Instance Type:     Free (or Starter for better performance)
Region:            Choose closest to you
Auto-Deploy:       ON (from main branch)
```

### 2.4 Set Environment Variables
Click "Environment" tab and add:

```
SECRET_KEY          [Click Generate]
FLASK_ENV           production
PYTHONUNBUFFERED    1
```

### 2.5 Create Service
Click "Create Web Service"

**Wait:** Deployment takes 2-5 minutes. Watch logs in "Logs" tab.

---

## Step 3: Test Your Application (5 minutes)

### 3.1 Get Your URL
Once deployed, your URL will be:
```
https://walmart-sales-forecasting.onrender.com
```

(Actual URL shown in Render dashboard)

### 3.2 Test Features
- [ ] Visit your URL in browser
- [ ] Try login (admin@walmart.com / admin123)
- [ ] Check Profile page
- [ ] Try making a prediction
- [ ] Download a report

### 3.3 Check Logs
If errors occur:
1. Go to Render dashboard
2. Click your service
3. Click "Logs" tab
4. Check for error messages

---

## Common Issues & Fixes

### Issue: "Model not found" Error
**Solution:**
```python
# In app.py, model loading section, check:
# 1. model.pkl exists in your repo
# 2. Path is correct: 'model.pkl'
# 3. Scikit-learn version matches
```

### Issue: "ModuleNotFoundError" for pandas/numpy
**Solution:**
```bash
# Update requirements.txt
pip freeze > requirements.txt
git add requirements.txt
git commit -m "Update dependencies"
git push
```

### Issue: Database locked / SQLite errors
**Solution (Free tier):** Use Render PostgreSQL database
1. Go to Render Dashboard
2. Click "Databases" → "New +"
3. Select PostgreSQL
4. Create database
5. Copy connection string
6. Add to environment variables as `DATABASE_URL`

### Issue: Memory error or timeout
**Solution:** Upgrade to Starter plan
- In service settings, click "Plan" 
- Select "Starter" ($7/month)

### Issue: "Static files not loading" (CSS/JS broken)
**Solution:**
```bash
# Ensure static files are committed
git add static/
git commit -m "Add static files"
git push
```

---

## Advanced: Use PostgreSQL Database

### Step 1: Create Database
1. Render Dashboard → Databases
2. "New +" → PostgreSQL
3. Name: `walmart-db`
4. Copy **Internal Database URL**

### Step 2: Add to Environment
In web service Environment variables:
```
DATABASE_URL    [Paste the Internal URL]
```

### Step 3: Restart Service
Click "Manual Deploy" in your service

---

## Advanced: Handle Large Model File

If model.pkl is larger than 100MB:

### Option A: Use Git LFS (Recommended)
```bash
# Install Git LFS
git lfs install

# Track model.pkl
git lfs track "model.pkl"
git add .gitattributes model.pkl
git commit -m "Track model with Git LFS"
git push
```

### Option B: Regenerate Model on Deploy
Create `build_model.sh`:
```bash
#!/bin/bash
python improve_model.py
```

Update build command in Render:
```
pip install -r requirements.txt && bash build_model.sh
```

### Option C: Download from Cloud Storage (S3)
Add Python code in app.py:
```python
import os
import boto3

if os.environ.get('RENDER') and not os.path.exists('model.pkl'):
    s3 = boto3.client('s3',
        aws_access_key_id=os.environ.get('AWS_KEY'),
        aws_secret_access_key=os.environ.get('AWS_SECRET')
    )
    s3.download_file(
        os.environ.get('S3_BUCKET'),
        'model.pkl',
        'model.pkl'
    )
```

Add environment variables:
```
AWS_KEY          [Your AWS access key]
AWS_SECRET       [Your AWS secret key]
S3_BUCKET        [Your S3 bucket name]
```

---

## Performance Optimization

### Enable Auto-scaling (Starter+ plans)
Render → Service Settings → Scaling → Enable auto-scaling

### Improve Response Time
Update start command:
```
gunicorn app:app --workers 4 --worker-class sync --bind 0.0.0.0:$PORT --timeout 120
```

### Cache Results (Optional)
Add to requirements.txt:
```
Flask-Caching==1.13
```

Update app.py:
```python
from flask_caching import Cache
cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@app.route('/api/trend/<int:store_id>/<int:year>')
@cache.cached(timeout=3600)
def get_trend_data(store_id, year):
    # ... your code
```

---

## Continuous Deployment

### Auto-Deploy is Enabled!

Now whenever you push to GitHub:
```bash
git add .
git commit -m "Your changes"
git push origin main
```

Render automatically:
1. Detects the push
2. Builds your app
3. Deploys new version
4. Restarts service

**Watch logs to confirm deployment succeeded**

---

## Monitoring & Logs

### View Logs
1. Render Dashboard → Your Service
2. Click "Logs" tab
3. Real-time logs appear

### Common Log Messages
```
✅ "Build successful"
✅ "Service is running"
⚠️  "Build failed" → Check error message
⚠️  "Service crashed" → Check logs above
```

### Set Up Alerts (Optional)
Render Dashboard → Service Settings → Notifications

---

## Cost Summary

| Feature | Free Tier | Starter ($7/mo) |
|---------|-----------|-----------------|
| **Computing** | 750 hours/month | Unlimited |
| **Memory** | Shared | 512MB-2GB |
| **Auto-scaling** | ❌ | ✅ |
| **Support** | Community | Priority |
| **Database** | $0 | $15+ if added |

**Recommendation:** Start with Free, upgrade if needed

---

## Verify Deployment Success

- [ ] Service shows "Live" status in Render Dashboard
- [ ] URL is accessible in browser
- [ ] Login page loads
- [ ] Can log in with admin@walmart.com / admin123
- [ ] Profile page shows data
- [ ] Prediction page works
- [ ] Can make predictions
- [ ] Can download reports
- [ ] No errors in Logs tab

---

## Troubleshooting Commands

### Check Build Logs
Render Dashboard → Service → "Build Logs" tab

### Manual Redeploy
Render Dashboard → Service → "Manual Deploy" button → "Deploy latest commit"

### Force Rebuild
```bash
# In terminal:
git add .
git commit --allow-empty -m "Trigger rebuild"
git push
```

### View Environment Variables
Render Dashboard → Service → "Environment" tab

### Test Locally First
```bash
export FLASK_ENV=production
export SECRET_KEY=test
python app.py
# Visit http://localhost:5000
```

---

## Getting Help

1. **Check Render Logs** - Most errors are there
2. **Review RENDER_DEPLOYMENT.md** - Full guide
3. **Render Support** - https://render.com/support
4. **Check GitHub Issues** - If deployment error

---

## Files Modified for Deployment

✅ `app.py` - Updated with environment variable support  
✅ `render.yaml` - Render configuration  
✅ `.gitignore` - Proper git ignore rules  
✅ `requirements.txt` - All dependencies listed  
✅ `Procfile` - Gunicorn startup command  

All other files remain unchanged!

---

## Next Steps

1. ✅ **Now:** Push to GitHub (`git push`)
2. ✅ **Then:** Go to Render and create Web Service
3. ✅ **Then:** Set environment variables
4. ✅ **Then:** Deploy
5. ✅ **Finally:** Test your live application!

---

## 🎉 Success!

Your app is now deployed at:
```
https://walmart-sales-forecasting.onrender.com
```

Every `git push` automatically redeploys!

---

**For detailed deployment guide, see:** `RENDER_DEPLOYMENT.md`

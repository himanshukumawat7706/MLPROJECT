# Windows Deployment Guide for Render

## Quick Start (5 Minutes)

### Step 1: Test Locally (Windows)

```bash
# Run the test script
test_render_setup.bat

# This will:
# ✓ Check Python version
# ✓ Create/activate virtual environment
# ✓ Install dependencies
# ✓ Verify all required files
# ✓ Test model loading
# ✓ Test data files
# ✓ Optionally start local server
```

**If tests pass:** Ready to deploy to Render ✅

**If tests fail:** Common issues and solutions below

---

## Step 2: Push to GitHub (Windows)

### Option A: Using Git Bash (Recommended)

```bash
# Initialize git repo (if not already done)
git init
git config user.name "Your Name"
git config user.email "your.email@example.com"

# Add all files
git add .

# Commit
git commit -m "Initial commit: Walmart Sales Forecasting with ML model"

# Add GitHub remote
git remote add origin https://github.com/YOUR_USERNAME/Walmart-Store-Sales-Forecasting.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Option B: Using GitHub Desktop

1. **Create GitHub Repository:**
   - Go to [github.com/new](https://github.com/new)
   - Name: `Walmart-Store-Sales-Forecasting`
   - Description: "Store sales forecasting with ML model"
   - Make it Public
   - Click "Create repository"

2. **Clone & Commit with GitHub Desktop:**
   - Download [GitHub Desktop](https://desktop.github.com/)
   - Clone repository to your local machine
   - Copy project files into the cloned folder
   - Commit with message "Initial commit: Add ML forecasting model"
   - Publish/sync to GitHub

### Verify on GitHub

After push, verify:
- [ ] All Python files visible
- [ ] model.pkl present (or using Git LFS)
- [ ] data/ folder with all CSV files
- [ ] templates/ and static/ folders
- [ ] render.yaml file visible

---

## Step 3: Handle model.pkl File

### Issue: File Size

- model.pkl is ~100+ MB (may exceed GitHub limits)
- GitHub free tier has file size restrictions

### Solution A: Git LFS (Recommended)

**What is Git LFS?**
- Large File Storage - handles large files properly
- Free tier on GitHub
- Render supports it automatically

**Setup (in Git Bash or Command Prompt):**

```bash
# Install Git LFS
# Windows: Download from https://git-lfs.github.com/

# In your project directory:
git lfs install

# Track model.pkl with LFS
git lfs track "*.pkl"

# This creates/updates .gitattributes
# Commit the change:
git add .gitattributes
git commit -m "Add Git LFS tracking for model files"

# Now add and commit model.pkl normally
git add model.pkl
git commit -m "Add trained ML model"

# Push to GitHub
git push origin main
```

**Verify on GitHub:**
- Go to your repo
- model.pkl should show "Stored with Git LFS"
- File size shown as reduced

---

### Solution B: Regenerate Model on Deploy

If Git LFS doesn't work or model.pkl won't commit:

**Create `build_model.sh` file:**

```bash
#!/bin/bash
echo "Generating model..."
python improve_model.py
echo "Model generated successfully"
```

**Update `render.yaml`:**

Change the build command to:

```yaml
buildCommand: |
  pip install -r requirements.txt
  python -c "import os; os.makedirs('instance', exist_ok=True)"
  bash build_model.sh
```

**Steps:**
1. Remove model.pkl from git: `git rm --cached model.pkl`
2. Don't commit model.pkl to GitHub
3. Add build_model.sh to git
4. Push to GitHub
5. Render will regenerate the model during deployment

**Note:** First deployment takes 5-10 minutes longer

---

### Solution C: Upload to Cloud Storage (AWS S3)

**For large or frequently updated models:**

1. **Create AWS S3 bucket:**
   - Go to [AWS S3 Console](https://s3.console.aws.amazon.com/)
   - Create bucket: `walmart-sales-models`
   - Upload model.pkl
   - Get the file URL

2. **Add to render.yaml environment:**

```yaml
envVars:
  - key: AWS_S3_BUCKET
    value: walmart-sales-models
  - key: AWS_MODEL_KEY
    value: model.pkl
  - key: AWS_REGION
    value: us-east-1
```

3. **Update app.py** (section already provided):

```python
# In app.py, model loading section uses: download_model_from_s3() if needed
```

---

## Step 4: Deploy to Render

### Create Render Account

1. Go to [render.com](https://render.com)
2. Click "Sign Up"
3. **Important:** Sign up with GitHub (easier authentication)
4. Authorize GitHub access

### Create Web Service

1. **Go to Dashboard** → Click "New +"
2. **Select "Web Service"**
3. **Connect Repository:**
   - Choose "Walmart-Store-Sales-Forecasting"
   - Select "main" branch
   - Auto-deploy enabled ✓

4. **Configure Service:**
   - Name: `walmart-sales-forecasting`
   - Environment: `Python 3`
   - Region: `Oregon` (Free tier available)
   - Plan: `Free` (for testing)
   - **Important:** Do NOT change build/start commands if using render.yaml

5. **Set Environment Variables:**
   Click "Add Environment Variable" for each:

   | Key | Value |
   |-----|-------|
   | `SECRET_KEY` | Generate: `python -c "import secrets; print(secrets.token_hex(32))"`|
   | `FLASK_ENV` | `production` |
   | `PYTHONUNBUFFERED` | `1` |

   **Optional (for PostgreSQL):**
   | `DATABASE_URL` | `postgresql://user:pass@host/dbname` |

6. **Click "Create Web Service"**

### Wait for Deployment

- Render builds your app (2-5 minutes)
- Watch logs for any errors
- Look for "Build succeeded"

### Get Your URL

- Once deployed, Render provides URL: `https://walmart-sales-forecasting.onrender.com`
- Click the URL to visit your live app

---

## Step 5: Test Your Deployment

### Test Login

1. Visit your Render URL
2. **Test Account:**
   - Email: `admin@walmart.com`
   - Password: `admin123`
3. You should see the dashboard

### Test Core Features

- [ ] **Login:** Admin account works
- [ ] **Profile:** User information loads
- [ ] **Predictions:** Make a prediction (should work)
- [ ] **Trends:** View sales trends
- [ ] **Reports:** Download PDF reports
- [ ] **Logout:** Session ends properly

### Check Render Logs

If anything fails:

1. Go to your Render service dashboard
2. Click "Logs" tab
3. Check for error messages
4. Common issues:
   - Model.pkl not found → Use Git LFS or regenerate
   - Database error → Add DATABASE_URL env var
   - Import errors → Check requirements.txt

---

## Step 6 (Optional): Use Production Database

### Add PostgreSQL

1. **In Render Dashboard:**
   - Click "New +"
   - Select "PostgreSQL"
   - Name: `walmart-sales-db`
   - Region: Same as web service
   - Plan: Free tier

2. **Get Database URL:**
   - Open PostgreSQL instance
   - Copy "Internal Database URL"

3. **Add to Web Service:**
   - Go back to Web Service
   - Settings → Environment
   - Add: `DATABASE_URL` = [paste the URL]
   - Redeploy service

4. **Verify:**
   - Database should connect automatically
   - Check logs for any connection errors

---

## Troubleshooting

### Issue: "model.pkl not found"

**Solution:**
- Use Git LFS to track the file
- Or regenerate with build_model.sh
- Check Render logs for actual error

### Issue: "Module not found" error

**Solution:**
```bash
# Verify requirements.txt includes all dependencies
pip freeze > requirements_check.txt

# Compare with requirements.txt
# Add missing packages:
git add requirements.txt
git commit -m "Update dependencies"
git push

# Redeploy on Render (or it auto-redeployed)
```

### Issue: Database errors

**Solution:**
- SQLite default works for small apps
- For production, use PostgreSQL (Step 6)
- Ensure DATABASE_URL is set correctly

### Issue: Static files not loading (CSS/JS)

**Solution:**
Already handled in app.py, but verify:
```python
# app.py should have:
app = Flask(__name__, static_folder='static', template_folder='templates')
```

### Issue: "Port already in use" locally

**Solution (Windows):**
```bash
# Find process using port 8000
netstat -ano | findstr :8000

# Kill process (replace PID with actual number)
taskkill /PID <PID> /F

# Then run test script again
test_render_setup.bat
```

---

## Cost & Performance

### Free Tier Limits (Render)

- **Storage:** 100 GB combined
- **Bandwidth:** Unmetered
- **Compute:** Shared CPU, limited RAM
- **Auto-sleep:** Inactive services sleep (15+ minutes)
  - Takes 30 seconds to wake up
  - Not ideal for production

### Upgrade Path

When ready for production:

| Plan | Price | CPU | RAM | Auto-sleep |
|------|-------|-----|-----|-----------|
| Free | $0 | Shared | Shared | Yes |
| Starter | $7/mo | Shared | 512MB | No |
| Standard | $12/mo | 1x vCPU | 2GB | No |

### Optimize Costs

1. **Start with Free tier** for testing
2. **Use PostgreSQL free tier** (works alongside web service)
3. **Switch to Starter tier** when ready (only $7/month)
4. **Monitor usage** in Render dashboard

---

## Summary Checklist

### Before Deployment

- [ ] Run `test_render_setup.bat` - all tests pass
- [ ] model.pkl handled (Git LFS or regeneration)
- [ ] Project pushed to GitHub (public repository)
- [ ] GitHub repo includes: code, model, data, templates, static files

### Deployment

- [ ] Created Render account
- [ ] Connected GitHub repository
- [ ] Set environment variables (SECRET_KEY, FLASK_ENV)
- [ ] Deployed web service
- [ ] Service shows "Deploy succeeded"

### Post-Deployment

- [ ] Visit your URL and test login
- [ ] Test predictions and reports
- [ ] Check Render logs for errors
- [ ] Optional: Add PostgreSQL for production

### Done! 🎉

Your Walmart Sales Forecasting app is live!

Share your URL: `https://walmart-sales-forecasting.onrender.com`

---

## Need Help?

### Common Commands (Windows)

```bash
# Check git status
git status

# Push changes
git push origin main

# View Render logs locally
# (Open Render dashboard → Logs tab)

# Redeploy manually
# (In Render dashboard → Click "Manual Deploy")
```

### Resources

- **Render Docs:** https://render.com/docs
- **Flask Deployment:** https://flask.palletsprojects.com/en/2.3.x/deploying/
- **Git LFS:** https://git-lfs.github.com/
- **Troubleshooting:** Check Render logs for detailed errors

---

## Next Steps

1. **Right now:** Run `test_render_setup.bat` to test locally
2. **Then:** Push to GitHub
3. **Finally:** Deploy on Render using the steps above

**Estimated time:** 30-45 minutes total

Good luck! 🚀

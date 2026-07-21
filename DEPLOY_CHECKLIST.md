# Deployment Checklist - CodePath

Follow these steps in order to deploy both frontend and backend to Vercel with Neon PostgreSQL.

---

## Phase 1: Preparation (Local)

### Backend Preparation
- [ ] Open `backend/.env` and verify all variables are set
- [ ] Verify `DATABASE_URL` connects to Neon (test locally: `psql "your-connection-string"`)
- [ ] Generate secure `SECRET_KEY` if needed
- [ ] Verify `GEMINI_API_KEY` is valid
- [ ] Run `pip install -r requirements.txt` successfully
- [ ] Run `python -c "from app.core.config import settings; print(settings.DATABASE_URL[:50])"` to verify config loads
- [ ] Ensure `api/index.py` exists (Vercel serverless entry point)
- [ ] Verify `app/main.py` is configured with CORS (set FRONTEND_URL in future)

### Frontend Preparation
- [ ] Run `npm install` successfully
- [ ] Verify `package.json` has all dependencies
- [ ] Run `npm run build` successfully locally
- [ ] Create `.env.local` with `VITE_API_URL=http://localhost:8000/api/v1`
- [ ] Verify dev server runs: `npm run dev`
- [ ] Check `src/api/client.js` exists for API integration
- [ ] Verify no hardcoded backend URLs in components

### Git Preparation
- [ ] Push all changes to GitHub: `git add . && git commit -m "Setup for Vercel deployment"`
- [ ] Add `backend/.env` to `.gitignore` (don't commit secrets)
- [ ] Add `frontend/.env.local` to `.gitignore`
- [ ] Verify `.gitignore` includes: `*.env`, `.env.local`, `node_modules/`, `__pycache__/`, `.venv/`
- [ ] Push to main/master branch

---

## Phase 2: Neon Database Setup

### Create/Verify Database on Neon
- [ ] Go to https://console.neon.tech
- [ ] Log in or create account
- [ ] Create a new project (or use existing)
- [ ] Note the database name (default: `neondb`)
- [ ] Go to "Connection strings" section
- [ ] Find the **pooler endpoint** (contains `-pooler` in hostname)
- [ ] Copy full connection string with SSL parameters
- [ ] Format: `postgresql://[user]:[password]@[host]-pooler.c-3.[region].aws.neon.tech/[db]?sslmode=require&channel_binding=require`

### Test Neon Connection
- [ ] Paste connection string in terminal: `psql "your-connection-string"`
- [ ] If successful, you see: `postgres=#`
- [ ] Type `\dt` to see tables (should be empty)
- [ ] Type `\q` to exit

---

## Phase 3: Backend Deployment to Vercel

### Create Vercel Backend Project
- [ ] Go to https://vercel.com
- [ ] Log in or create account
- [ ] Click "New Project"
- [ ] Import GitHub repository
- [ ] Select repository

### Configure Build Settings
- [ ] **Framework**: Select "Other"
- [ ] **Root Directory**: `backend`
- [ ] **Build Command**: `pip install -r requirements.txt`
- [ ] **Output Directory**: `.` (current directory)
- [ ] **Install Command**: `pip install -r requirements.txt`

### Set Environment Variables (Critical!)
In Vercel Project Settings → Environment Variables, add:

```
PROJECT_NAME = CodePath
DATABASE_URL = [your-neon-connection-string-with-pooler]
SECRET_KEY = [generate-new-secure-32-char-hex]
ALGORITHM = HS256
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_MINUTES = 10080
GEMINI_API_KEY = [your-google-gemini-key]
CHAT_RATE_LIMIT = 15
NUDGE_PROBLEM_INTERVAL = 10
INACTIVITY_DAYS_LIMIT = 5
FRONTEND_URL = [will-set-after-frontend-deploy]
```

**Verify each:**
- [ ] `DATABASE_URL` - uses pooler endpoint, includes `?sslmode=require`
- [ ] `SECRET_KEY` - 64 character hex string
- [ ] `GEMINI_API_KEY` - starts with `AQ.`
- [ ] All variables are set (no blanks)

### Deploy Backend
- [ ] Click "Deploy" button
- [ ] Wait for deployment to complete (3-5 minutes)
- [ ] Note the deployment URL: `https://[project-name].vercel.app`

### Verify Backend Deployment
- [ ] Open `https://[backend-project].vercel.app/health`
- [ ] Should see: `{"status":"ok","app":"CodePath"}`
- [ ] Open `https://[backend-project].vercel.app/api/v1/docs`
- [ ] Should see Swagger UI with all endpoints
- [ ] Try `/api/v1/` endpoint to see root message

### Record Backend URL
- [ ] Backend URL: `https://[YOUR-BACKEND-PROJECT].vercel.app`
- [ ] Save this for frontend configuration

---

## Phase 4: Frontend Deployment to Vercel

### Create Vercel Frontend Project
- [ ] Go to https://vercel.com
- [ ] Click "New Project"
- [ ] Import **same** GitHub repository
- [ ] Select repository

### Configure Build Settings
- [ ] **Framework**: Select "Other" or "React" if available
- [ ] **Root Directory**: `frontend`
- [ ] **Build Command**: `npm run build`
- [ ] **Output Directory**: `dist`
- [ ] **Install Command**: `npm install`

### Set Environment Variables (Critical!)
In Vercel Project Settings → Environment Variables, add:

```
VITE_API_URL = https://[YOUR-BACKEND-PROJECT].vercel.app/api/v1
```

Replace `[YOUR-BACKEND-PROJECT]` with actual Vercel backend project name.

- [ ] Verify backend URL is correct
- [ ] Includes `/api/v1` path
- [ ] Uses `https://` protocol

### Deploy Frontend
- [ ] Click "Deploy" button
- [ ] Wait for deployment to complete (2-3 minutes)
- [ ] Note the deployment URL: `https://[project-name].vercel.app`

### Verify Frontend Deployment
- [ ] Open `https://[frontend-project].vercel.app`
- [ ] Page should load without errors
- [ ] Check browser console (F12) for any errors
- [ ] Verify no CORS errors

### Record Frontend URL
- [ ] Frontend URL: `https://[YOUR-FRONTEND-PROJECT].vercel.app`
- [ ] Save this for backend CORS update

---

## Phase 5: Update Backend CORS

### Update Backend Environment Variables
- [ ] Go to Vercel Backend Project Settings
- [ ] Find Environment Variables section
- [ ] Update `FRONTEND_URL`:
  - From: `[will-set-after-frontend-deploy]`
  - To: `https://[YOUR-FRONTEND-PROJECT].vercel.app`

### Redeploy Backend
- [ ] Go to "Deployments" tab
- [ ] Find latest deployment
- [ ] Click "Redeploy" button
- [ ] Wait for redeployment to complete

### Verify CORS Update
- [ ] Open frontend: `https://[frontend-project].vercel.app`
- [ ] Try to log in or make any API call
- [ ] Should not see CORS errors in browser console

---

## Phase 6: End-to-End Testing

### Test Authentication
- [ ] Open frontend URL
- [ ] Try to register a new account
- [ ] Check if account created (no errors)
- [ ] Try to log in with credentials
- [ ] Should receive JWT tokens
- [ ] Check browser localStorage for `access_token` and `refresh_token`

### Test API Endpoints
- [ ] Check if courses list loads
- [ ] Try to enroll in a course
- [ ] Check if roadmap displays
- [ ] Update a problem status
- [ ] View recommendations

### Test Chat (if implemented)
- [ ] Open chat panel
- [ ] Send a message
- [ ] Verify response comes from Gemini API
- [ ] Check for streaming response

### Monitor Logs
- [ ] Open Vercel Backend Project → Logs
- [ ] Look for any error messages
- [ ] Verify database connections are successful

---

## Phase 7: Post-Deployment

### Set Up Custom Domain (Optional)
- [ ] In Vercel Project Settings → Domains
- [ ] Add custom domain (if you have one)
- [ ] Point DNS records to Vercel
- [ ] Wait for SSL certificate (24 hours max)

### Enable Auto-Deploy
- [ ] In Vercel Project Settings → Git
- [ ] Ensure "Deploy on every push" is enabled
- [ ] Check branch protection if using

### Set Up Monitoring (Optional)
- [ ] Set up Sentry for error tracking
- [ ] Configure Vercel analytics
- [ ] Set up alerts for deployment failures

### Backup & Security
- [ ] Enable Neon automated backups
- [ ] Verify database backup schedule
- [ ] Document all credentials securely (1Password, LastPass, etc.)
- [ ] Never share `.env` files or connection strings

---

## Troubleshooting During Deployment

### Backend Deployment Fails
**Error: "Build failed"**
- [ ] Check build logs in Vercel
- [ ] Verify `requirements.txt` has all dependencies
- [ ] Ensure Python 3.11 compatible syntax
- [ ] Try running `pip install -r requirements.txt` locally

**Error: "Database connection refused"**
- [ ] Verify `DATABASE_URL` format is correct
- [ ] Ensure Neon database is active
- [ ] Check pooler endpoint is used (not standard endpoint)
- [ ] Verify SSL parameters: `?sslmode=require`
- [ ] Test connection string locally first

**Error: "Module not found"**
- [ ] Add missing package to `requirements.txt`
- [ ] Run `pip freeze > requirements.txt` locally
- [ ] Verify all imports are available

### Frontend Deployment Fails
**Error: "Build failed"**
- [ ] Check build logs
- [ ] Run `npm install` and `npm run build` locally
- [ ] Fix any TypeScript/linting errors
- [ ] Verify `package.json` syntax

**Error: "Cannot find module"**
- [ ] Run `npm install` locally
- [ ] Check `node_modules` is in `.gitignore`
- [ ] Verify all imports use correct paths

### API Connection Issues
**Error: "CORS error"**
- [ ] Verify `FRONTEND_URL` is set correctly in backend
- [ ] Check frontend is using correct `VITE_API_URL`
- [ ] Redeploy backend after changing `FRONTEND_URL`
- [ ] Clear browser cache and localStorage

**Error: "404 Not Found"**
- [ ] Verify backend deployment URL is correct
- [ ] Check API endpoint paths match
- [ ] Ensure `/api/v1` path is included in `VITE_API_URL`

**Error: "401 Unauthorized"**
- [ ] Verify `SECRET_KEY` is same in backend
- [ ] Check token is being sent in Authorization header
- [ ] Verify tokens have not expired
- [ ] Check browser localStorage for valid tokens

---

## Final Verification Checklist

Before declaring deployment complete:

- [ ] Backend health check: `https://[backend].vercel.app/health` returns OK
- [ ] Frontend loads: `https://[frontend].vercel.app` displays without errors
- [ ] Swagger docs accessible: `https://[backend].vercel.app/api/v1/docs`
- [ ] Can register new user without errors
- [ ] Can log in and receive JWT tokens
- [ ] Can view courses and roadmap
- [ ] Can update problem status
- [ ] Can view recommendations
- [ ] Can see dashboard stats
- [ ] Chat sends and receives messages
- [ ] No CORS errors in browser console
- [ ] No 500 errors in backend logs
- [ ] Database connection is stable
- [ ] Response times are acceptable (<2s)

---

## Quick Reference: URLs After Deployment

```
Backend API: https://[backend-project].vercel.app
Backend Docs: https://[backend-project].vercel.app/api/v1/docs
Frontend: https://[frontend-project].vercel.app

Database: Neon Console (https://console.neon.tech)
Vercel Dashboard: https://vercel.com/dashboard
```

---

## Rollback Procedure (If Needed)

### Rollback Backend
1. Go to Vercel Backend Project → Deployments
2. Find the last working deployment
3. Click "Rollback" (if available)
4. Or manually redeploy previous commit from git

### Rollback Frontend
1. Go to Vercel Frontend Project → Deployments
2. Find the last working deployment
3. Click "Rollback"

### Database Rollback (Last Resort)
1. Go to Neon Console
2. Look for database backups
3. Contact Neon support for point-in-time recovery

---

## Success Indicators

✅ You've successfully deployed when:
- Both frontend and backend are live on Vercel
- Users can register and log in
- API calls complete successfully
- No CORS errors appear
- Database reads/writes work
- All features are functional
- Performance is acceptable

🎉 **Deployment Complete!**

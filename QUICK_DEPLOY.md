# ⚡ CodePath - Quick Deployment Guide

One-page reference for deploying CodePath to Vercel + Neon PostgreSQL v17.

---

## 📋 What You Need

1. **Neon Account** - https://neon.tech (PostgreSQL v17 database)
2. **Vercel Account** - https://vercel.com (deploy frontend & backend)
3. **GitHub Account** - Your code repository
4. **Google Gemini API Key** - https://aistudio.google.com/apikey

---

## 🗄️ Step 1: Get Neon Connection String (5 min)

```
1. Go to https://console.neon.tech
2. Create new project (or use existing)
3. Click "Connection strings"
4. Find the POOLER endpoint (contains "-pooler")
5. Copy full URL with parameters:

   postgresql://[user]:[password]@[host]-pooler.c-3.[region].aws.neon.tech/[db]?sslmode=require&channel_binding=require

6. SAVE THIS - you'll need it for backend deployment
```

**Test it locally:**
```bash
psql "postgresql://..."  # Paste your connection string
```
If it works, you'll see: `postgres=#` prompt

---

## 🔑 Step 2: Generate SECRET_KEY (1 min)

Run one of these:

**Mac/Linux:**
```bash
openssl rand -hex 32
```

**Windows (PowerShell):**
```powershell
[Convert]::ToHexString((1..32 | ForEach-Object { [byte](Get-Random -Maximum 256) }))
```

**Python (any OS):**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**SAVE THIS 64-character hex string**

---

## 🤖 Step 3: Get Gemini API Key (2 min)

```
1. Go to https://aistudio.google.com/apikey
2. Click "Create API Key"
3. Select your project
4. Copy the key (starts with "AQ.")
5. SAVE THIS
```

---

## ☁️ Step 4: Deploy Backend to Vercel (5 min)

### Create Backend Project
```
1. Go to https://vercel.com/new
2. Click "Import Git Repository"
3. Select your GitHub repo
4. Wait for it to load
```

### Configure Build
```
Root Directory:     backend
Build Command:      pip install -r requirements.txt
Output Directory:   .
Install Command:    pip install -r requirements.txt
```

### Set Environment Variables
In Vercel → Settings → Environment Variables, add these:

```
KEY                              VALUE
─────────────────────────────────────────────────────────────────────
PROJECT_NAME                     CodePath
DATABASE_URL                     [Your Neon connection string]
SECRET_KEY                       [Your generated secret key]
ALGORITHM                        HS256
ACCESS_TOKEN_EXPIRE_MINUTES      60
REFRESH_TOKEN_EXPIRE_MINUTES     10080
GEMINI_API_KEY                   [Your Gemini API key]
CHAT_RATE_LIMIT                  15
NUDGE_PROBLEM_INTERVAL           10
INACTIVITY_DAYS_LIMIT            5
FRONTEND_URL                     [Will update after frontend deploys]
```

### Deploy
```
Click "Deploy" button
Wait 3-5 minutes
✓ Your backend URL: https://[YOUR-BACKEND].vercel.app
```

### Verify Backend
```
Open: https://[YOUR-BACKEND].vercel.app/health
Should see: {"status":"ok","app":"CodePath"}
```

---

## 🎨 Step 5: Deploy Frontend to Vercel (4 min)

### Create Frontend Project
```
1. Go to https://vercel.com/new
2. Click "Import Git Repository"
3. Select SAME GitHub repo
4. Wait for it to load
```

### Configure Build
```
Root Directory:     frontend
Build Command:      npm run build
Output Directory:   dist
Install Command:    npm install
```

### Set Environment Variables
In Vercel → Settings → Environment Variables, add:

```
KEY                  VALUE
─────────────────────────────────────────────────────────────────
VITE_API_URL         https://[YOUR-BACKEND].vercel.app/api/v1
```

Replace `[YOUR-BACKEND]` with your actual backend Vercel project name.

### Deploy
```
Click "Deploy" button
Wait 2-3 minutes
✓ Your frontend URL: https://[YOUR-FRONTEND].vercel.app
```

### Verify Frontend
```
Open: https://[YOUR-FRONTEND].vercel.app
Should load without errors
Check browser console (F12) - no CORS errors
```

---

## 🔄 Step 6: Update Backend CORS (2 min)

Now update backend with frontend URL for CORS.

### Update Backend Environment
```
1. Go to Vercel → Backend Project → Settings
2. Find "Environment Variables"
3. Update FRONTEND_URL:
   FROM: [will-set-after-frontend-deploy]
   TO:   https://[YOUR-FRONTEND].vercel.app
4. Click "Save"
```

### Redeploy Backend
```
1. Click "Deployments" tab
2. Find latest deployment
3. Click "Redeploy"
4. Wait 2 minutes
```

---

## ✅ Step 7: Test Everything (5 min)

### Test Registration & Login
```
1. Open frontend: https://[YOUR-FRONTEND].vercel.app
2. Click "Register"
3. Create account with email/password
4. Click "Login" with same credentials
5. Should see dashboard
```

### Test Courses
```
1. Courses should load
2. Click to enroll in a course
3. Click "Roadmap" - should see topics and problems
```

### Test Problem Status Update
```
1. Click on any problem
2. Update status (In Progress → Completed)
3. Status should update
```

### Check for Errors
```
1. Open browser console (F12)
2. Should see NO red errors
3. Check Network tab - API calls should be 200 OK
```

---

## 🐛 Quick Troubleshooting

| Problem | Solution |
|---------|----------|
| Backend returns 502 error | Check DATABASE_URL uses pooler endpoint, redeploy |
| CORS error in browser | Update FRONTEND_URL, redeploy backend, clear cache |
| Cannot login | Check SECRET_KEY is consistent, verify tokens in localStorage |
| API returns 404 | Check VITE_API_URL includes `/api/v1`, verify backend URL |
| Database connection fails | Test locally: `psql "connection-string"` |
| Frontend shows "Cannot reach API" | Check backend is deployed, VITE_API_URL is correct |

---

## 📊 Check Deployment Status

### Verify Everything Works
```bash
# Test backend health
curl https://[YOUR-BACKEND].vercel.app/health

# Test frontend loads
open https://[YOUR-FRONTEND].vercel.app

# View backend logs
# Go to Vercel → Backend Project → Logs
```

---

## 🎯 Success Checklist

- [ ] Backend responds to health check
- [ ] Frontend loads without errors
- [ ] Can register new user
- [ ] Can log in
- [ ] Can view courses
- [ ] Can update problem status
- [ ] No CORS errors
- [ ] No 500 errors in backend logs

**If all checked ✓ → You're done! 🎉**

---

## 📚 More Details

- **Full Deployment Guide**: See `DEPLOYMENT.md`
- **Environment Variables**: See `ENV_SETUP.md`
- **Step-by-Step Checklist**: See `DEPLOY_CHECKLIST.md`
- **Architecture Overview**: See `DEPLOYMENT_SUMMARY.txt`

---

## 🆘 Still Having Issues?

### Check Logs
```
Vercel Dashboard → Your Project → Logs
Look for errors starting 5 minutes after your request
```

### Test Database Connection
```bash
psql "your-connection-string"
```

### Test API Directly
```bash
curl https://[YOUR-BACKEND].vercel.app/api/v1/docs
# Should see Swagger UI
```

### Check Environment Variables
```
Vercel → Project Settings → Environment Variables
Verify all 11 backend variables are set (no blanks)
Verify VITE_API_URL is correct on frontend
```

---

## ⏱️ Timeline

| Step | Time | Total |
|------|------|-------|
| Get Neon Connection | 5 min | 5 min |
| Generate Keys | 3 min | 8 min |
| Deploy Backend | 5 min | 13 min |
| Deploy Frontend | 4 min | 17 min |
| Update CORS | 2 min | 19 min |
| Test Everything | 5 min | 24 min |

**Total: ~25 minutes from start to fully deployed! ⚡**

---

## 🔐 Security Notes

- Never commit `.env` files to Git
- Never share `SECRET_KEY` or `GEMINI_API_KEY`
- DATABASE_URL contains password - only in environment variables
- CORS is restrictive to your frontend URL only
- All API keys are server-side only (never sent to browser)

---

**Questions? Check the full guides or Vercel/Neon documentation.**

Good luck! 🚀

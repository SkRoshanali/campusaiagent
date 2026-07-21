# Environment Variables Setup Guide

## Backend Environment Variables

### For Local Development

Create `backend/.env`:

```env
PROJECT_NAME=CodePath
DATABASE_URL=postgresql://[neon_user]:[neon_password]@[neon_host]/neondb?sslmode=require&channel_binding=require
SECRET_KEY=[generate-new-secure-key]
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_MINUTES=10080
GEMINI_API_KEY=[your-gemini-api-key]
CHAT_RATE_LIMIT=15
NUDGE_PROBLEM_INTERVAL=10
INACTIVITY_DAYS_LIMIT=5
FRONTEND_URL=http://localhost:5173
```

### For Vercel Production

Set these in Vercel Dashboard → Project Settings → Environment Variables:

```
PROJECT_NAME = CodePath
DATABASE_URL = postgresql://[neon_user]:[neon_password]@[neon_host]/neondb?sslmode=require&channel_binding=require
SECRET_KEY = [generate new secure key]
ALGORITHM = HS256
ACCESS_TOKEN_EXPIRE_MINUTES = 60
REFRESH_TOKEN_EXPIRE_MINUTES = 10080
GEMINI_API_KEY = [your Google Gemini API key]
CHAT_RATE_LIMIT = 15
NUDGE_PROBLEM_INTERVAL = 10
INACTIVITY_DAYS_LIMIT = 5
FRONTEND_URL = https://[your-frontend].vercel.app
```

---

## Frontend Environment Variables

### For Local Development

Create `frontend/.env.local`:

```env
VITE_API_URL=http://localhost:8000/api/v1
```

### For Vercel Production

Set these in Vercel Dashboard → Project Settings → Environment Variables:

```
VITE_API_URL = https://[your-backend].vercel.app/api/v1
```

---

## Getting Your Neon PostgreSQL Connection String

### Step 1: Access Neon Console
Go to https://console.neon.tech and log in

### Step 2: Find Connection String
1. Select your project
2. Click on "Connection strings" or your database
3. Look for "Connection string" section

### Step 3: Copy Your Connection String

The format will be:
```
postgresql://[user]:[password]@[host]/[database]?sslmode=require&channel_binding=require
```

**Example:**
```
postgresql://neondb_owner:[password]@ep-project-name-pooler.c-3.ap-southeast-1.aws.neon.tech/neondb?sslmode=require&channel_binding=require
```

### Important: Use Pooler Endpoint
For Vercel (serverless), always use the **pooler endpoint**:
- Look for URL containing: `*-pooler.c-3.*`
- Example: `ep-sweet-salad-azo70t3r-pooler.c-3.ap-southeast-1.aws.neon.tech`

---

## Getting Your Google Gemini API Key

### Step 1: Go to Google AI Studio
https://aistudio.google.com/apikey

### Step 2: Create API Key
- Click "Create API Key"
- Select "Create API key in new project" or use existing project
- Copy the generated key

### Step 3: Keep It Secret
- Never commit to git
- Only add in Vercel environment variables
- Or in `.env` file (add to .gitignore)

**Your key format:** `AQ.Ab8RN6JhedhmfH3y3-kAhyuz-...`

---

## Generating a Secure SECRET_KEY

Run this in terminal:

**On Mac/Linux:**
```bash
openssl rand -hex 32
```

**On Windows (PowerShell):**
```powershell
[Convert]::ToHexString((1..32 | ForEach-Object { [byte](Get-Random -Maximum 256) }))
```

**Using Python (any OS):**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

Copy the output and use as `SECRET_KEY`

---

## Testing Your Configuration

### Test Backend Locally
```bash
cd backend
python -c "from app.core.config import settings; print(f'DB: {settings.DATABASE_URL[:50]}...'); print(f'API URL: {settings.FRONTEND_URL}')"
```

### Test Database Connection
```bash
psql "your-database-url-here"
```

If successful, you'll see the PostgreSQL prompt: `postgres=#`

### Test Frontend API Connection
```bash
curl http://localhost:8000/health
```

Should return:
```json
{"status": "ok", "app": "CodePath"}
```

---

## Vercel Dashboard Setup

### Backend Project
1. Go to https://vercel.com/dashboard
2. Create new project (import from GitHub)
3. Root Directory: `backend`
4. Go to Settings → Environment Variables
5. Add all backend variables

### Frontend Project
1. Go to https://vercel.com/dashboard
2. Create new project (import from GitHub)
3. Root Directory: `frontend`
4. Go to Settings → Environment Variables
5. Add all frontend variables

---

## Troubleshooting

### Connection String Not Working?
- Check you're using **pooler** endpoint (for Vercel)
- Verify `sslmode=require` is included
- Ensure username and password are URL-encoded if they contain special characters

### API Returns 401 Unauthorized?
- Check `SECRET_KEY` is same in backend and matches JWT tokens
- Verify tokens in browser localStorage
- Check Access/Refresh token expiration times

### CORS Errors?
- Verify `FRONTEND_URL` is set correctly in backend
- Re-deploy backend after changing environment variables
- Frontend URL must include protocol: `https://...` not just domain

### Database Still Empty After Deploy?
- Backend creates tables automatically on first API call
- Try making a request to `/health` or `/api/v1/docs`
- Check Vercel logs for errors

---

## Quick Verification Checklist

After setting all variables, verify:

- [ ] Backend URL loads: `https://[backend].vercel.app/health`
- [ ] Frontend loads: `https://[frontend].vercel.app`
- [ ] API docs work: `https://[backend].vercel.app/api/v1/docs`
- [ ] Login endpoint accessible: POST to `/api/v1/auth/login`
- [ ] No CORS errors in browser console
- [ ] Database connection shows in backend logs

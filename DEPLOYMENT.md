# CodePath - Deployment Guide

This guide covers deploying CodePath to Vercel with Neon PostgreSQL v17.

## Prerequisites

- Neon account (PostgreSQL database set up)
- Vercel account
- GitHub repository with the project
- Google Gemini API key
- Node.js 18+ and Python 3.11+ locally

---

## Part 1: Backend Deployment (FastAPI on Vercel)

### Step 1: Prepare Backend

1. Ensure `requirements.txt` is updated with PostgreSQL support:
   ```
   asyncpg>=0.30.0
   psycopg2-binary>=2.9.9
   ```

2. Backend structure is already set up with `/api/index.py` as the Vercel serverless entry point.

### Step 2: Deploy Backend to Vercel

1. **Connect GitHub repository to Vercel**
   - Go to https://vercel.com/new
   - Import your GitHub repository
   - Select the root folder (or configure if monorepo)

2. **Configure Backend Deployment**
   - **Framework**: Other (Python)
   - **Root Directory**: `backend`
   - **Build Command**: `pip install -r requirements.txt`
   - **Output Directory**: `.`
   - **Install Command**: `pip install -r requirements.txt`

3. **Set Environment Variables**
   Click "Environment Variables" and add:

   ```
   PROJECT_NAME=CodePath
   DATABASE_URL=postgresql://[user]:[password]@[host]/[database]?sslmode=require&channel_binding=require
   SECRET_KEY=[generate a secure key]
   ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=60
   REFRESH_TOKEN_EXPIRE_MINUTES=10080
   GEMINI_API_KEY=[your Google Gemini API key]
   CHAT_RATE_LIMIT=15
   NUDGE_PROBLEM_INTERVAL=10
   INACTIVITY_DAYS_LIMIT=5
   FRONTEND_URL=[your frontend Vercel URL]
   ```

   **How to get DATABASE_URL from Neon:**
   - Log in to https://console.neon.tech
   - Select your project
   - Go to "Connection String"
   - Copy the full connection string (it includes SSL configuration)
   - Format: `postgresql://[user]:[password]@[host]/[database]?sslmode=require`

4. **Deploy**
   - Click "Deploy"
   - Wait for deployment to complete
   - Your backend will be at: `https://[project-name].vercel.app/api/v1`

### Step 3: Verify Backend Deployment

- Visit: `https://[project-name].vercel.app/health`
- Should return: `{"status": "ok", "app": "CodePath"}`
- Visit: `https://[project-name].vercel.app/api/v1/docs` for Swagger docs

---

## Part 2: Frontend Deployment (React on Vercel)

### Step 1: Prepare Frontend

1. Update `.env.production` with backend URL:
   ```
   VITE_API_URL=https://[backend-project].vercel.app/api/v1
   ```

2. Ensure `frontend/vercel.json` is configured (already done)

### Step 2: Deploy Frontend to Vercel

1. **Create New Vercel Project for Frontend**
   - Go to https://vercel.com/new
   - Import the same GitHub repository
   - **Root Directory**: `frontend`

2. **Configure Frontend Deployment**
   - **Framework**: Vite
   - **Build Command**: `npm run build`
   - **Output Directory**: `dist`
   - **Install Command**: `npm install`

3. **Set Environment Variables**
   ```
   VITE_API_URL=https://[backend-project].vercel.app/api/v1
   ```

4. **Deploy**
   - Click "Deploy"
   - Wait for deployment to complete
   - Your frontend will be at: `https://[frontend-project].vercel.app`

### Step 3: Update Backend CORS

After frontend is deployed, go back to backend project:

1. **Update Backend Environment Variable**
   - **Setting**: `FRONTEND_URL`
   - **Value**: `https://[frontend-project].vercel.app`
   - Re-deploy backend

---

## Part 3: Neon PostgreSQL Configuration

### Step 1: Create Database on Neon

1. Go to https://console.neon.tech
2. Create a new project
3. Database is automatically created as "neondb"
4. Create roles/users if needed (optional)

### Step 2: Connection String

Neon provides connection string in this format:
```
postgresql://[user]:[password]@[host]/[database]?sslmode=require&channel_binding=require
```

**Important Points:**
- SSL is required (`sslmode=require`)
- Channel binding is supported (`channel_binding=require`)
- Use the pooler endpoint for better connection management: `*-pooler.c-3.aws.neon.tech`

### Step 3: Database Initialization

The backend automatically creates tables on first run via SQLAlchemy ORM. No manual migration needed for initial setup.

To manually run migrations (if using Alembic):
```bash
cd backend
alembic upgrade head
```

---

## Part 4: Local Development Setup

### Backend

1. **Create `.env` file** in `backend/`:
   ```
   PROJECT_NAME=CodePath
   DATABASE_URL=postgresql://[user]:[password]@localhost:5432/codepath
   SECRET_KEY=your-secret-key
   GEMINI_API_KEY=your-gemini-api-key
   FRONTEND_URL=http://localhost:5173
   ```

2. **Install dependencies**:
   ```bash
   cd backend
   pip install -r requirements.txt
   ```

3. **Run server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend

1. **Create `.env.local`** in `frontend/`:
   ```
   VITE_API_URL=http://localhost:8000/api/v1
   ```

2. **Install dependencies**:
   ```bash
   cd frontend
   npm install
   ```

3. **Run dev server**:
   ```bash
   npm run dev
   ```
   - Access at: http://localhost:5173

---

## Environment Variables Reference

### Backend Variables

| Variable | Description | Example |
|---|---|---|
| `PROJECT_NAME` | App name | `CodePath` |
| `DATABASE_URL` | PostgreSQL connection | `postgresql://user:pwd@host/db` |
| `SECRET_KEY` | JWT signing key | 64-char hex string |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Access token TTL | `60` |
| `REFRESH_TOKEN_EXPIRE_MINUTES` | Refresh token TTL | `10080` |
| `GEMINI_API_KEY` | Google Gemini API | Get from Google AI Studio |
| `CHAT_RATE_LIMIT` | Chat requests/min | `15` |
| `NUDGE_PROBLEM_INTERVAL` | Problems before nudge | `10` |
| `INACTIVITY_DAYS_LIMIT` | Days before inactivity nudge | `5` |
| `FRONTEND_URL` | Frontend domain for CORS | `https://frontend.vercel.app` |

### Frontend Variables

| Variable | Description | Example |
|---|---|---|
| `VITE_API_URL` | Backend API URL | `https://backend.vercel.app/api/v1` |

---

## Troubleshooting

### Backend Issues

**"Database connection refused"**
- Verify DATABASE_URL is correct
- Ensure Neon database is active
- Check SSL configuration: should be `sslmode=require`

**"CORS error"**
- Update `FRONTEND_URL` environment variable
- Redeploy backend
- Frontend must be in CORS allowed origins list

**"Gemini API error"**
- Verify `GEMINI_API_KEY` is correct
- Check API key has Generative AI enabled
- Check quota/rate limits on Google Cloud Console

### Frontend Issues

**"Cannot connect to API"**
- Verify `VITE_API_URL` points to correct backend
- Check backend is deployed and responding
- Check browser console for CORS errors

**"Build fails"**
- Run `npm install` locally to check for dependency errors
- Check `package.json` for syntax errors
- Verify Node.js version: 18+

### Deployment Issues

**Vercel deployment fails**
- Check build logs in Vercel dashboard
- Verify environment variables are set
- Ensure correct root directory configured
- Try manual redeploy from Vercel dashboard

---

## Production Checklist

- [ ] Generate strong `SECRET_KEY` (use `openssl rand -hex 32`)
- [ ] Verify `FRONTEND_URL` matches deployed frontend
- [ ] Set appropriate rate limits
- [ ] Enable database backups on Neon
- [ ] Monitor Vercel usage (bandwidth, function invocations)
- [ ] Set up error tracking (Sentry recommended)
- [ ] Configure custom domain if needed
- [ ] Test authentication flow end-to-end
- [ ] Verify all API endpoints work
- [ ] Load test with realistic data

---

## Quick Deploy Command Reference

**Generate SECRET_KEY:**
```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

**Test database connection:**
```bash
psql "postgresql://user:password@host/database?sslmode=require"
```

**View Vercel logs:**
```bash
vercel logs [project-name]
```

---

## Support Resources

- Neon Docs: https://neon.tech/docs
- Vercel Docs: https://vercel.com/docs
- FastAPI Docs: https://fastapi.tiangolo.com
- React Docs: https://react.dev

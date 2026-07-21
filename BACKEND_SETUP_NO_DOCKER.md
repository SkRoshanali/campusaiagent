# CodePath Backend Setup Without Docker

## Prerequisites

You need to install these on your Windows machine:

1. **PostgreSQL** - Database server
2. **Python 3.8+** - Programming language
3. **pip** - Python package manager (comes with Python)

---

## Step 1: Install PostgreSQL on Windows

### Option A: Install PostgreSQL from Installer (Recommended)

1. Download PostgreSQL installer from: https://www.postgresql.org/download/windows/
2. Run the installer (choose PostgreSQL 15 or newer)
3. During installation:
   - **Port**: 5432 (default)
   - **Username**: postgres (default)
   - **Password**: Enter a password you'll remember (e.g., `postgres`)
   - **Locale**: Choose your locale
4. Complete the installation
5. PostgreSQL will start automatically as a Windows service

### Option B: Quick Check if PostgreSQL is Already Installed

Open Command Prompt and run:
```cmd
psql --version
```

If you see a version number, PostgreSQL is already installed!

---

## Step 2: Create Database and User

1. Open Command Prompt (cmd)
2. Connect to PostgreSQL:
```cmd
psql -U postgres
```

3. When prompted, enter your PostgreSQL password

4. Run these SQL commands one by one (copy-paste each line):

```sql
-- Create the user
CREATE USER codepath_user WITH PASSWORD 'codepath_password';

-- Create the database
CREATE DATABASE codepath_db OWNER codepath_user;

-- Grant all privileges
GRANT ALL PRIVILEGES ON DATABASE codepath_db TO codepath_user;

-- Quit psql
\q
```

### Verify Database Creation:
```cmd
psql -U codepath_user -d codepath_db -h localhost
```

If you can connect, you're good! Type `\q` to quit.

---

## Step 3: Set Up Backend Environment

1. Open Command Prompt and navigate to backend folder:
```cmd
cd "c:\struct prjects\saif\Coding-Agent-main\Coding-Agent-main\backend"
```

2. Create a Python virtual environment:
```cmd
python -m venv venv
```

3. Activate the virtual environment:
```cmd
venv\Scripts\activate
```

You should see `(venv)` at the beginning of your terminal line.

4. Install Python dependencies:
```cmd
pip install -r requirements.txt
```

This will take a few minutes to download and install all packages.

---

## Step 4: Configure Environment Variables

1. Open the `.env` file in your backend folder with a text editor
2. Make sure it has these values:

```env
PROJECT_NAME=CodePath
API_V1_STR=/api/v1

# Database Configuration for Local PostgreSQL
DATABASE_URL=postgresql://codepath_user:codepath_password@localhost:5432/codepath_db

# JWT Security
SECRET_KEY=0ae9524329f4154fd0a2bd389e936bcab2f94b346bad52c3b5edf45e165a4568
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
REFRESH_TOKEN_EXPIRE_MINUTES=10080

# Google Gemini API - Get from https://aistudio.google.com/apikey
GEMINI_API_KEY=your_actual_gemini_api_key_here

# Rate Limiting
CHAT_RATE_LIMIT=15

# Smart Nudges Configuration
NUDGE_PROBLEM_INTERVAL=10
INACTIVITY_DAYS_LIMIT=5

# Frontend URL for CORS
FRONTEND_URL=http://localhost:5173
```

3. Save the file

---

## Step 5: Run the Backend Server

Still in the backend folder with virtual environment activated:

```cmd
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

You should see output like:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### ✅ Backend is running! 

- **API URL**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

---

## Troubleshooting

### Error: `psycopg2: connection failed`
- Make sure PostgreSQL is running as a Windows service
- Check if the DATABASE_URL in .env is correct
- Verify the database and user exist

### Error: `ModuleNotFoundError`
- Make sure you activated the virtual environment: `venv\Scripts\activate`
- Make sure you ran: `pip install -r requirements.txt`

### Error: `port 5432 already in use`
- PostgreSQL might already be running
- Or another service is using port 5432
- Check Windows Task Manager → Services for "postgresql" process

### Error: Cannot connect to database
- Check if PostgreSQL service is running
- Open Windows Services (services.msc)
- Look for "postgresql-x64-XX" and make sure it's running
- If not, right-click it and click "Start"

---

## Quick Command Summary

After first-time setup, to run the backend every time:

```cmd
# Navigate to backend
cd "c:\struct prjects\saif\Coding-Agent-main\Coding-Agent-main\backend"

# Activate virtual environment
venv\Scripts\activate

# Run server
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

---

## Testing the Backend

Once running, test the API:

1. Open http://localhost:8000/docs in your browser
2. Try the endpoints:
   - **GET /health** - Should return `{"status": "ok"}`
   - **POST /api/v1/auth/register** - Try registering a user
   - **POST /api/v1/auth/login** - Try logging in

---

## Common Commands to Remember

```cmd
# Activate virtual environment (do this every time)
venv\Scripts\activate

# Deactivate virtual environment (when done)
deactivate

# Install new packages
pip install package_name

# View all installed packages
pip list

# Run backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Connect to database from command line
psql -U codepath_user -d codepath_db -h localhost
```

---

## Done! 🎉

Your CodePath backend is now running without Docker!

Next: Set up and run the frontend in a separate terminal.

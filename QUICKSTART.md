# CodePath - Quick Start Guide

Get CodePath running in 5 minutes.

## Prerequisites

- Python 3.9+
- Node.js 16+
- npm or yarn
- Redis (optional, for rate limiting)

## Backend Setup

### 1. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

### 2. Create .env file
```bash
cat > .env << EOF
DATABASE_URL=sqlite+aiosqlite:///./codepath.db
SECRET_KEY=your-super-secret-key-change-in-production
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_MINUTES=10080
GEMINI_API_KEY=your-gemini-api-key-here
CHAT_RATE_LIMIT=15
NUDGE_PROBLEM_INTERVAL=10
INACTIVITY_DAYS_LIMIT=5
ADMIN_EMAILS=admin@example.com
EOF
```

### 3. Start Backend Server
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The backend will be available at: `http://localhost:8000`

API Documentation: `http://localhost:8000/docs`

## Frontend Setup

### 1. Install Dependencies
```bash
cd frontend
npm install
```

### 2. Create .env file (optional)
```bash
cat > .env << EOF
VITE_API_URL=http://localhost:8000/api/v1
EOF
```

### 3. Start Development Server
```bash
npm run dev
```

The frontend will be available at: `http://localhost:5173`

## Seed Sample Data

### 1. Seed DSA Course
```bash
cd backend
python app/seed/seed_from_yaml.py app/seed/dsa.yaml
```

### 2. Create Test Account
Use the frontend registration page or API:
```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Test User",
    "email": "test@example.com",
    "password": "password123"
  }'
```

### 3. Login
```bash
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v
```

### Frontend Tests
```bash
cd frontend
npm run lint
```

## Docker (Optional)

### Build Backend Image
```bash
cd backend
docker build -t codepath-backend .
docker run -p 8000:8000 codepath-backend
```

### Build Frontend Image
```bash
cd frontend
docker build -t codepath-frontend .
docker run -p 3000:3000 codepath-frontend
```

## Common Issues

### Port Already in Use
```bash
# Change port for backend
uvicorn app.main:app --port 8001

# Change port for frontend (in .env or vite.config.js)
```

### Database Connection Error
```bash
# Remove old database
rm backend/codepath.db

# Restart backend (will recreate)
uvicorn app.main:app --reload
```

### Redis Connection Error
```bash
# If using rate limiting, start Redis:
redis-server

# If no Redis, rate limiting will be disabled (logged as warning)
```

### Gemini API Key Error
```bash
# Generate key at: https://ai.google.dev/
# Add to .env:
GEMINI_API_KEY=your-key-here

# Chat will work without key but will show error
```

## Project Structure

```
Algo_Vision/
├── backend/
│   ├── app/
│   │   ├── api/v1/           # REST API routes
│   │   ├── core/             # Configuration & security
│   │   ├── models/           # Database models
│   │   ├── schemas/          # Request/response schemas
│   │   ├── services/         # Business logic
│   │   ├── seed/             # Data seeding
│   │   └── main.py
│   ├── requirements.txt
│   └── .env
│
└── frontend/
    ├── src/
    │   ├── pages/            # Full-page components
    │   ├── components/       # Reusable UI components
    │   ├── store/            # Zustand state management
    │   ├── api/              # API client
    │   ├── App.jsx
    │   └── main.jsx
    ├── package.json
    └── vite.config.js
```

## Key Features

### User Authentication
- Email/password registration
- JWT-based authentication
- Persistent sessions

### Course Roadmap
- Browse available courses
- Track progress per topic
- Mark problems as completed

### AI Chatbot
- Get learning recommendations
- Ask conceptual questions
- Get hints (not full solutions)
- Switch courses

### Smart Nudges
- Celebration nudges after milestones
- Encouragement after inactivity
- Course switching suggestions

### Dashboard
- Streak counter
- Problem statistics
- Difficulty breakdown
- Activity heatmap

## API Quick Reference

### Auth
```bash
# Register
POST /auth/register
{ "name": "...", "email": "...", "password": "..." }

# Login
POST /auth/login
{ "email": "...", "password": "..." }

# Get Current User
GET /auth/me
```

### Courses
```bash
# List Courses
GET /courses

# Get Roadmap
GET /courses/{courseId}/roadmap

# Enroll
POST /courses/{courseId}/enroll
```

### Problems
```bash
# Update Status
PATCH /problems/{problemId}/status
{ "status": "completed", "notes": "..." }
```

### Recommendations
```bash
# Get Next Problem
GET /recommendations/next?course_id={courseId}
```

### Chat
```bash
# Send Message (Streaming)
POST /chat/message
{ "content": "What should I solve next?" }

# Get History
GET /chat/history
```

### Stats
```bash
# Dashboard Statistics
GET /users/me/stats
```

## Next Steps

1. **Explore the Code** - Browse `app/models`, `app/services`, `app/api` to understand architecture
2. **Add a Course** - Create YAML file in `app/seed/` following `dsa.yaml` format
3. **Customize Styling** - Modify Tailwind config and CSS files
4. **Add Tests** - Create test files in `tests/` directory
5. **Deploy** - Use Docker or deploy to cloud platform

## Support

For issues or questions:
1. Check existing GitHub issues
2. Review API documentation at http://localhost:8000/docs
3. Check browser console for frontend errors
4. Check backend logs in terminal

## Performance Tips

- Enable Redis for production rate limiting
- Use PostgreSQL instead of SQLite for production
- Implement caching for course/roadmap data
- Monitor Gemini API usage
- Set up CDN for static assets

---

Happy learning! 🚀

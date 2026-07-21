# Campus AI Agent

An AI-powered programming learning platform with personalized recommendations, adaptive nudges, and intelligent chat assistance.

## Features

- 🤖 **AI Chat Assistant** - Get help with programming concepts using Gemini AI
- 📚 **Course Management** - Structured learning paths with multiple courses
- 🎯 **Smart Recommendations** - Personalized problem recommendations based on progress
- 📊 **Progress Tracking** - Track your learning journey and streak counts
- 🔔 **Adaptive Nudges** - Smart notifications to keep you on track
- 🔐 **Authentication** - Secure JWT-based user authentication

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **PostgreSQL** - Database (via Neon)
- **SQLAlchemy 2.0** - Async ORM
- **Google Gemini AI** - AI-powered chat responses
- **JWT** - Secure authentication

### Frontend
- **React 18** - UI library
- **Vite** - Build tool
- **TailwindCSS** - Styling
- **Zustand** - State management
- **React Query** - Server state management
- **React Router** - Navigation

## Deployment

### Frontend (Vercel)
- Root Directory: `frontend`
- Build Command: `npm run build`
- Output Directory: `dist`
- Environment Variables:
  - `VITE_API_URL` - Backend API URL

### Backend (Vercel)
- Root Directory: `backend`
- Entry Point: `api/index.py`
- Environment Variables:
  - `DATABASE_URL` - PostgreSQL connection string
  - `SECRET_KEY` - JWT secret key
  - `GEMINI_API_KEY` - Google Gemini API key
  - `FRONTEND_URL` - Frontend URL for CORS

## Local Development

### Prerequisites
- Docker and Docker Compose
- Node.js 20+
- Python 3.11+

### Quick Start

1. Clone the repository
2. Set up environment variables (copy `.env.example` files)
3. Run with Docker:
```bash
docker-compose up -d
```

Frontend: http://localhost:5173
Backend: http://localhost:8000
API Docs: http://localhost:8000/docs

## Project Structure

```
.
├── backend/              # FastAPI backend
│   ├── app/
│   │   ├── api/         # API routes
│   │   ├── core/        # Core configs
│   │   ├── models/      # Database models
│   │   ├── schemas/     # Pydantic schemas
│   │   └── services/    # Business logic
│   └── requirements.txt
├── frontend/            # React frontend
│   ├── src/
│   │   ├── api/        # API client
│   │   ├── components/ # React components
│   │   ├── pages/      # Page components
│   │   └── store/      # Zustand stores
│   └── package.json
└── docker-compose.yml   # Docker configuration
```

## License

MIT License

import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.v1 import auth, courses, problems, recommendations, chat, nudges, stats, admin

app = FastAPI(
    title=settings.PROJECT_NAME,
    openapi_url=f"{settings.API_V1_STR}/openapi.json"
)

# Set up CORS middleware for the React frontend
# Get allowed origins from environment variable
allowed_origins = [settings.FRONTEND_URL]
if settings.FRONTEND_URL != "http://localhost:5173":
    allowed_origins.append("http://localhost:5173")  # Allow local dev

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

@app.on_event("startup")
async def startup_event():
    """Initialize database tables on startup"""
    try:
        from app.core.database import init_models
        await init_models()
        print("✓ Database tables initialized")
    except Exception as e:
        print(f"⚠ Database initialization: {e}")

# Include Routers
app.include_router(auth.router, prefix=f"{settings.API_V1_STR}/auth", tags=["auth"])
app.include_router(courses.router, prefix=f"{settings.API_V1_STR}/courses", tags=["courses"])
app.include_router(problems.router, prefix=f"{settings.API_V1_STR}/problems", tags=["problems"])
app.include_router(recommendations.router, prefix=f"{settings.API_V1_STR}/recommendations", tags=["recommendations"])
app.include_router(chat.router, prefix=f"{settings.API_V1_STR}/chat", tags=["chat"])
app.include_router(nudges.router, prefix=f"{settings.API_V1_STR}/nudges", tags=["nudges"])
app.include_router(stats.router, prefix=f"{settings.API_V1_STR}/users/me/stats", tags=["stats"])
app.include_router(admin.router, prefix=f"{settings.API_V1_STR}/admin", tags=["admin"])

@app.get("/health")
async def health_check():
    return {"status": "ok", "app": settings.PROJECT_NAME}

@app.get("/")
async def root():
    return {
        "message": "CodePath Backend API",
        "version": "1.0.0",
        "docs": f"{settings.API_V1_STR}/docs",
        "health": "/health"
    }

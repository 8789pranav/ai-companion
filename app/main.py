from fastapi import FastAPI, Request, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.exceptions import RequestValidationError
from contextlib import asynccontextmanager
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration
import os

from app.config import get_settings
from app.routers import auth, chat, voice, user, memory, proactive
from app.services.proactive_service import proactive_service
from app.middleware import (
    RequestLoggingMiddleware,
    SecurityHeadersMiddleware,
    limiter,
    rate_limit_exceeded_handler
)
from app.exceptions import (
    AppException,
    app_exception_handler,
    http_exception_handler,
    validation_exception_handler,
    generic_exception_handler
)

settings = get_settings()

# Initialize Sentry for error monitoring (if DSN provided)
if os.getenv("SENTRY_DSN"):
    sentry_sdk.init(
        dsn=os.getenv("SENTRY_DSN"),
        integrations=[FastApiIntegration()],
        traces_sample_rate=0.1,
        environment=settings.environment
    )


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Start the proactive message scheduler
    proactive_service.start_scheduler()
    print("🚀 AI Companion API started!")
    print("💕 Proactive message scheduler running...")
    print(f"📍 Environment: {settings.environment}")
    
    yield
    
    # Shutdown
    proactive_service.stop_scheduler()
    print("👋 AI Companion API shutting down...")


app = FastAPI(
    title="AI Companion API — Indian GF Edition 💕",
    description="""
    ## Hyper-personalized AI Girlfriend Companion
    
    Features:
    - 💬 **Emotionally warm chat** with Hinglish support
    - 🔔 **Proactive messaging** - morning greetings, mood check-ins
    - 🧠 **Memory system** - remembers your preferences & conversations
    - 🎤 **Voice support** - Speech-to-text and text-to-speech
    - 📊 **Mood tracking** - tracks and responds to your emotions
    
    Built with FastAPI, OpenAI, Supabase, and Firebase.
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.environment != "production" else None,
    redoc_url="/redoc" if settings.environment != "production" else None,
)

# === State ===
app.state.limiter = limiter

# === Exception Handlers ===
app.add_exception_handler(AppException, app_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# === Middleware (order matters - last added = first executed) ===

# Security headers
app.add_middleware(SecurityHeadersMiddleware)

# Request logging
app.add_middleware(RequestLoggingMiddleware)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# === Routers ===
app.include_router(auth.router, prefix="/api/v1", tags=["Authentication"])
app.include_router(chat.router, prefix="/api/v1", tags=["Chat"])
app.include_router(voice.router, prefix="/api/v1", tags=["Voice"])
app.include_router(user.router, prefix="/api/v1", tags=["User"])
app.include_router(memory.router, prefix="/api/v1", tags=["Memory"])
app.include_router(proactive.router, prefix="/api/v1", tags=["Proactive"])


# === Health & Status Endpoints ===

@app.get("/", tags=["Status"])
async def root():
    return {
        "message": "AI Companion API 💕",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health", tags=["Status"])
async def health():
    """Basic health check"""
    return {
        "status": "healthy",
        "service": "ai-companion-api",
        "environment": settings.environment
    }


@app.get("/health/detailed", tags=["Status"])
async def detailed_health():
    """Detailed health check with dependency status"""
    health_status = {
        "status": "healthy",
        "service": "ai-companion-api",
        "environment": settings.environment,
        "checks": {}
    }
    
    # Check OpenAI
    try:
        from app.services.openai_service import openai_service
        health_status["checks"]["openai"] = "connected"
    except Exception as e:
        health_status["checks"]["openai"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check Supabase
    try:
        from app.services.supabase_service import supabase_service
        health_status["checks"]["supabase"] = "connected"
    except Exception as e:
        health_status["checks"]["supabase"] = f"error: {str(e)}"
        health_status["status"] = "degraded"
    
    # Check Firebase
    try:
        from app.services.firebase_service import firebase_service
        health_status["checks"]["firebase"] = "configured"
    except Exception as e:
        health_status["checks"]["firebase"] = f"warning: {str(e)}"
    
    return health_status

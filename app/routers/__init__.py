# Routers package
from app.routers.auth import router as auth_router
from app.routers.chat import router as chat_router
from app.routers.voice import router as voice_router
from app.routers.user import router as user_router
from app.routers.memory import router as memory_router
from app.routers.proactive import router as proactive_router

__all__ = [
    "auth_router",
    "chat_router",
    "voice_router",
    "user_router",
    "memory_router",
    "proactive_router"
]

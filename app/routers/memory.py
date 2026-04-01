from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List

from app.routers.auth import get_current_user, USE_DIRECT_AUTH
from app.services.memory_service import memory_service
from app.services.supabase_service import supabase_service
from app.services.auth_service import direct_auth_service

router = APIRouter(prefix="/memory", tags=["Memory"])


# === Request/Response Models ===

class MemorySearchRequest(BaseModel):
    query: str
    limit: int = 5

class ManualMemoryRequest(BaseModel):
    content: str
    memory_type: str = "personal_info"
    importance: float = 0.7

class MemoryResponse(BaseModel):
    id: str
    content: str
    memory_type: str
    importance: float
    created_at: str


# === Endpoints ===

@router.post("/search")
async def search_memories(
    request: MemorySearchRequest,
    user = Depends(get_current_user)
):
    """Search memories semantically"""
    
    if USE_DIRECT_AUTH:
        memories = await direct_auth_service.get_memories(user["id"])
    else:
        memories = await memory_service.recall_memories(
            user_id=user["id"],
            query=request.query,
            limit=request.limit
        )
    
    return {"memories": memories, "count": len(memories)}


@router.get("/all")
async def get_all_memories(
    memory_type: Optional[str] = None,
    limit: int = 50,
    user = Depends(get_current_user)
):
    """Get all memories, optionally filtered by type"""
    
    if USE_DIRECT_AUTH:
        memories = await direct_auth_service.get_memories(user["id"], category=memory_type)
    else:
        if memory_type:
            memories = await supabase_service.get_memories_by_type(
                user_id=user["id"],
                memory_type=memory_type,
                limit=limit
            )
        else:
            memories = await supabase_service.get_all_memories(
                user_id=user["id"],
                limit=limit
            )
    
    return {"memories": memories, "count": len(memories)}


@router.get("/list")
async def list_memories(
    limit: int = 50,
    user = Depends(get_current_user)
):
    """List all memories"""
    
    if USE_DIRECT_AUTH:
        memories = await direct_auth_service.get_memories(user["id"])
    else:
        memories = await supabase_service.get_all_memories(
            user_id=user["id"],
            limit=limit
        )
    
    return {"memories": memories, "count": len(memories)}
    
    return {"memories": memories, "count": len(memories)}


@router.post("/add")
async def add_memory(
    request: ManualMemoryRequest,
    user = Depends(get_current_user)
):
    """Manually add a memory (user can teach the AI)"""
    
    valid_types = [
        "personal_info", "preference", "important_date",
        "relationship", "custom"
    ]
    
    if request.memory_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid memory type. Valid: {', '.join(valid_types)}"
        )
    
    memory = await memory_service.store_memory(
        user_id=user["id"],
        content=request.content,
        memory_type=request.memory_type,
        importance=request.importance
    )
    
    return {"message": "Memory added! I'll remember this 💕", "memory": memory}


@router.delete("/{memory_id}")
async def delete_memory(
    memory_id: str,
    user = Depends(get_current_user)
):
    """Delete a specific memory"""
    
    success = await memory_service.forget_memory(
        memory_id=memory_id,
        user_id=user["id"]
    )
    
    if not success:
        raise HTTPException(status_code=404, detail="Memory not found")
    
    return {"message": "Memory forgotten"}


@router.get("/summary")
async def get_memory_summary(user = Depends(get_current_user)):
    """Get a summary of what the AI knows about the user"""
    
    summary = await memory_service.get_user_summary(user["id"])
    
    return {
        "known_facts": summary["personal_facts"],
        "recent_mood_trend": summary["mood_trend"],
        "recent_moods": summary["recent_moods"]
    }


@router.get("/types")
async def get_memory_types():
    """Get available memory types and their descriptions"""
    return {
        "types": [
            {
                "id": "personal_info",
                "name": "Personal Information",
                "description": "Name, birthday, work, hobbies, family members",
                "auto_detected": True
            },
            {
                "id": "preference",
                "name": "Preferences",
                "description": "Likes, dislikes, favorites",
                "auto_detected": True
            },
            {
                "id": "important_date",
                "name": "Important Dates",
                "description": "Anniversaries, birthdays to remember",
                "auto_detected": False
            },
            {
                "id": "relationship",
                "name": "Relationship Moments",
                "description": "Special moments, milestones",
                "auto_detected": True
            },
            {
                "id": "emotional_moment",
                "name": "Emotional Moments",
                "description": "Times of strong emotions",
                "auto_detected": True
            },
            {
                "id": "custom",
                "name": "Custom",
                "description": "Anything you want me to remember",
                "auto_detected": False
            }
        ]
    }

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List, Dict
from datetime import datetime

from app.routers.auth import get_current_user, USE_DIRECT_AUTH
from app.services.supabase_service import supabase_service
from app.services.auth_service import direct_auth_service

router = APIRouter(prefix="/user", tags=["User Profile"])


# === Request/Response Models ===

class UpdateProfileRequest(BaseModel):
    name: Optional[str] = None
    companion_name: Optional[str] = None
    timezone: Optional[str] = None
    preferences: Optional[Dict] = None

class UserProfileResponse(BaseModel):
    id: str
    email: str
    name: str
    companion_name: str
    timezone: str
    preferences: Dict
    relationship_started: datetime
    last_active: datetime

class MoodEntry(BaseModel):
    mood: str
    context: Optional[str] = None

class FCMTokenRequest(BaseModel):
    token: str
    device_info: Optional[Dict] = None


# === Endpoints ===

@router.get("/profile")
async def get_profile(user = Depends(get_current_user)):
    """Get user profile"""
    if USE_DIRECT_AUTH:
        profile = await direct_auth_service.get_profile(user["id"])
    else:
        profile = await supabase_service.get_user_profile(user["id"])
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.put("/profile")
async def update_profile(
    request: UpdateProfileRequest,
    user = Depends(get_current_user)
):
    """Update user profile"""
    
    update_data = {k: v for k, v in request.dict().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    if USE_DIRECT_AUTH:
        updated = await direct_auth_service.update_profile(user["id"], update_data)
    else:
        updated = await supabase_service.update_user_profile(user["id"], update_data)
    
    return {"message": "Profile updated", "profile": updated}


@router.post("/mood")
async def record_mood(
    entry: MoodEntry,
    user = Depends(get_current_user)
):
    """Record current mood"""
    
    valid_moods = [
        "happy", "sad", "stressed", "tired", "excited",
        "anxious", "angry", "neutral", "calm", "energetic"
    ]
    
    if entry.mood.lower() not in valid_moods:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid mood. Valid options: {', '.join(valid_moods)}"
        )
    
    if USE_DIRECT_AUTH:
        result = await direct_auth_service.record_mood(
            user_id=user["id"],
            mood=entry.mood.lower(),
            context=entry.context
        )
    else:
        result = await supabase_service.update_mood(
            user_id=user["id"],
            mood=entry.mood.lower(),
            context=entry.context
        )
    
    return {"message": "Mood recorded", "entry": result}


@router.get("/mood/history")
async def get_mood_history(
    days: int = 7,
    user = Depends(get_current_user)
):
    """Get mood history for past N days"""
    
    if USE_DIRECT_AUTH:
        history = await direct_auth_service.get_mood_history(user["id"], limit=days * 5)
    else:
        history = await supabase_service.get_mood_history(
            user_id=user["id"],
            limit=days * 5
        )
    
    return {"moods": history}


@router.post("/fcm-token")
async def register_fcm_token(
    request: FCMTokenRequest,
    user = Depends(get_current_user)
):
    """Register FCM token for push notifications"""
    
    await supabase_service.save_fcm_token(
        user_id=user["id"],
        token=request.token,
        device_info=request.device_info or {}
    )
    
    return {"message": "FCM token registered"}


@router.delete("/fcm-token/{token}")
async def remove_fcm_token(
    token: str,
    user = Depends(get_current_user)
):
    """Remove FCM token"""
    
    await supabase_service.delete_fcm_token(user["id"], token)
    
    return {"message": "FCM token removed"}


@router.get("/stats")
async def get_user_stats(user = Depends(get_current_user)):
    """Get user engagement stats"""
    
    profile = await supabase_service.get_user_profile(user["id"])
    
    # Calculate relationship duration
    relationship_started = datetime.fromisoformat(
        profile["relationship_started"].replace('Z', '+00:00')
    )
    days_together = (datetime.now(relationship_started.tzinfo) - relationship_started).days
    
    # Get conversation count
    conversations = await supabase_service.get_user_conversations(user["id"], limit=1000)
    
    # Get message count
    message_count = await supabase_service.get_total_message_count(user["id"])
    
    # Get mood summary
    mood_history = await supabase_service.get_mood_history(user["id"], limit=30)
    
    return {
        "days_together": days_together,
        "total_conversations": len(conversations),
        "total_messages": message_count,
        "recent_moods": mood_history[:7],
        "companion_name": profile.get("companion_name", "Luna")
    }


@router.delete("/account")
async def delete_account(user = Depends(get_current_user)):
    """Delete user account and all data"""
    
    # This would delete all user data
    await supabase_service.delete_user_data(user["id"])
    
    return {"message": "Account deleted. We'll miss you! 💔"}

from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional, List

from app.routers.auth import get_current_user
from app.services.proactive_service import proactive_service
from app.services.supabase_service import supabase_service

router = APIRouter(prefix="/proactive", tags=["Proactive Messages"])


# === Request/Response Models ===

class ProactiveSettingsRequest(BaseModel):
    enabled: Optional[bool] = None
    morning_greeting: Optional[bool] = None
    night_message: Optional[bool] = None
    inactivity_threshold: Optional[int] = None  # hours
    mood_followup: Optional[bool] = None
    random_messages: Optional[bool] = None
    quiet_hours_start: Optional[int] = None  # 0-23
    quiet_hours_end: Optional[int] = None

class ProactiveSettingsResponse(BaseModel):
    enabled: bool
    morning_greeting: bool
    night_message: bool
    inactivity_threshold: int
    mood_followup: bool
    random_messages: bool
    quiet_hours_start: int
    quiet_hours_end: int

class TriggerMessageRequest(BaseModel):
    message_type: str
    custom_message: Optional[str] = None


# === Endpoints ===

@router.get("/settings", response_model=ProactiveSettingsResponse)
async def get_proactive_settings(user = Depends(get_current_user)):
    """Get proactive message settings"""
    
    settings = await supabase_service.get_proactive_settings(user["id"])
    
    if not settings:
        # Return defaults
        return ProactiveSettingsResponse(
            enabled=True,
            morning_greeting=True,
            night_message=True,
            inactivity_threshold=4,
            mood_followup=True,
            random_messages=True,
            quiet_hours_start=23,
            quiet_hours_end=7
        )
    
    return settings


@router.put("/settings")
async def update_proactive_settings(
    request: ProactiveSettingsRequest,
    user = Depends(get_current_user)
):
    """Update proactive message settings"""
    
    update_data = {k: v for k, v in request.dict().items() if v is not None}
    
    if not update_data:
        raise HTTPException(status_code=400, detail="No data to update")
    
    # Validate ranges
    if "inactivity_threshold" in update_data:
        if not 1 <= update_data["inactivity_threshold"] <= 24:
            raise HTTPException(
                status_code=400,
                detail="Inactivity threshold must be 1-24 hours"
            )
    
    if "quiet_hours_start" in update_data:
        if not 0 <= update_data["quiet_hours_start"] <= 23:
            raise HTTPException(
                status_code=400,
                detail="Quiet hours start must be 0-23"
            )
    
    updated = await supabase_service.update_proactive_settings(
        user_id=user["id"],
        settings=update_data
    )
    
    return {"message": "Settings updated", "settings": updated}


@router.post("/trigger")
async def trigger_proactive_message(
    request: TriggerMessageRequest,
    user = Depends(get_current_user)
):
    """Manually trigger a proactive message (for testing)"""
    
    valid_types = [
        "good_morning", "good_night", "missing_you",
        "thinking_of_you", "mood_followup", "encouragement",
        "random_love", "reminder"
    ]
    
    if request.message_type not in valid_types:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid message type. Valid: {', '.join(valid_types)}"
        )
    
    result = await proactive_service.send_special_message(
        user_id=user["id"],
        message_type=request.message_type,
        custom_message=request.custom_message
    )
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result.get("error"))
    
    return {
        "message": "Proactive message sent!",
        "content": result["message"]
    }


@router.get("/history")
async def get_proactive_history(
    limit: int = 20,
    user = Depends(get_current_user)
):
    """Get history of proactive messages sent"""
    
    history = await supabase_service.get_proactive_message_history(
        user_id=user["id"],
        limit=limit
    )
    
    return {"messages": history, "count": len(history)}


@router.get("/types")
async def get_proactive_message_types():
    """Get available proactive message types"""
    return {
        "types": [
            {
                "id": "good_morning",
                "name": "Good Morning",
                "description": "Sweet morning greeting to start your day",
                "automatic": True
            },
            {
                "id": "good_night",
                "name": "Good Night",
                "description": "Loving goodnight message",
                "automatic": True
            },
            {
                "id": "missing_you",
                "name": "Missing You",
                "description": "When you haven't chatted in a while",
                "automatic": True
            },
            {
                "id": "thinking_of_you",
                "name": "Thinking of You",
                "description": "Random sweet message",
                "automatic": True
            },
            {
                "id": "mood_followup",
                "name": "Mood Follow-up",
                "description": "Check-in after you shared strong emotions",
                "automatic": True
            },
            {
                "id": "encouragement",
                "name": "Encouragement",
                "description": "Motivational boost",
                "automatic": False
            },
            {
                "id": "random_love",
                "name": "Random Love",
                "description": "Surprise affectionate message",
                "automatic": True
            }
        ]
    }


@router.post("/disable-all")
async def disable_all_proactive(user = Depends(get_current_user)):
    """Quick toggle to disable all proactive messages"""
    
    await supabase_service.update_proactive_settings(
        user_id=user["id"],
        settings={"enabled": False}
    )
    
    return {"message": "All proactive messages disabled"}


@router.post("/enable-all")
async def enable_all_proactive(user = Depends(get_current_user)):
    """Quick toggle to enable all proactive messages"""
    
    await supabase_service.update_proactive_settings(
        user_id=user["id"],
        settings={
            "enabled": True,
            "morning_greeting": True,
            "night_message": True,
            "mood_followup": True,
            "random_messages": True
        }
    )
    
    return {"message": "All proactive messages enabled! 💕"}

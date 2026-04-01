from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks, Request
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from slowapi import Limiter
from slowapi.util import get_remote_address

from app.routers.auth import get_current_user, USE_DIRECT_AUTH
from app.services.openai_service import openai_service
from app.services.supabase_service import supabase_service
from app.services.memory_service import memory_service
from app.services.auth_service import direct_auth_service

router = APIRouter(prefix="/chat", tags=["Chat"])
limiter = Limiter(key_func=get_remote_address)


# === Request/Response Models ===

class ChatRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=4000, description="Message to send")
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    emotion: str
    conversation_id: str
    message_id: str
    timestamp: datetime
    proactive_enabled: bool = True

class MessageHistory(BaseModel):
    messages: List[dict]
    conversation_id: str
    has_more: bool


# === Endpoints ===

@router.post("/send", response_model=ChatResponse)
async def send_message(
    request: ChatRequest,
    req: Request,
    background_tasks: BackgroundTasks,
    user = Depends(get_current_user)
):
    """Send a message to your AI girlfriend"""
    user_id = user["id"]
    
    try:
        # Get or create conversation
        if request.conversation_id:
            conversation_id = request.conversation_id
        else:
            if USE_DIRECT_AUTH:
                conversation = await direct_auth_service.create_conversation(user_id)
            else:
                conversation = await supabase_service.create_conversation(user_id)
            conversation_id = conversation["id"]
        
        # Get user profile for personalization
        if USE_DIRECT_AUTH:
            user_profile = await direct_auth_service.get_profile(user_id)
            if not user_profile:
                # Create default profile if missing
                user_profile = {
                    "id": user_id,
                    "email": user.get("email", ""),
                    "name": user.get("email", "").split("@")[0],
                    "companion_name": "Luna",
                    "preferences": {"pet_names": ["jaan", "baby"], "language": "hinglish"},
                    "last_mood": "neutral",
                    "relationship_days": 1
                }
            # Get conversation history
            history = await direct_auth_service.get_messages(conversation_id, limit=10)
            # Recall relevant memories (simplified for direct auth)
            memories = await direct_auth_service.get_memories(user_id)
            memory_contents = [m.get("content", "") for m in memories] if memories else []
        else:
            user_profile = await supabase_service.get_user_profile(user_id)
            if not user_profile:
                user_profile = {
                    "name": "User",
                    "companion_name": "Luna",
                    "preferences": {"pet_names": ["jaan", "baby"], "language": "hinglish"},
                    "last_mood": "neutral",
                    "relationship_days": 1
                }
            history = await supabase_service.get_conversation_messages(
                conversation_id=conversation_id,
                limit=10
            )
            raw_memories = await memory_service.recall_memories(
                user_id=user_id,
                query=request.message,
                limit=5
            )
            memory_contents = raw_memories if raw_memories else []
        
        # Detect user's emotion
        user_emotion = await openai_service.detect_emotion(request.message)
        
        # Generate AI response
        result = await openai_service.generate_response(
            user_message=request.message,
            user_data=user_profile,
            conversation_history=history,
            memories=memory_contents
        )
        
        # Save messages
        if USE_DIRECT_AUTH:
            await direct_auth_service.add_message(
                conversation_id=conversation_id,
                role="user",
                content=request.message,
                emotion=user_emotion
            )
            ai_msg = await direct_auth_service.add_message(
                conversation_id=conversation_id,
                role="assistant",
                content=result["response"],
                emotion=result["emotion"]
            )
        else:
            await supabase_service.save_message(
                conversation_id=conversation_id,
                role="user",
                content=request.message,
                emotion=user_emotion
            )
            ai_msg = await supabase_service.save_message(
                conversation_id=conversation_id,
                role="assistant",
                content=result["response"],
                emotion=result["emotion"]
            )
            
            # Background tasks (only for Supabase mode)
            background_tasks.add_task(
                memory_service.extract_and_store_from_conversation,
                user_id=user_id,
                user_message=request.message,
                ai_response=result["response"],
                detected_emotion=user_emotion
            )
            
            if user_emotion != "neutral":
                background_tasks.add_task(
                    supabase_service.update_mood,
                    user_id=user_id,
                    mood=user_emotion,
                    context=request.message[:200]
                )
            
            background_tasks.add_task(
                supabase_service.update_last_active,
                user_id=user_id
            )
        
        return ChatResponse(
            response=result["response"],
            emotion=result["emotion"],
            conversation_id=conversation_id,
            message_id=ai_msg["id"],
            timestamp=datetime.now(),
            proactive_enabled=True
        )
        
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Chat error: {str(e)}")


@router.get("/history/{conversation_id}", response_model=MessageHistory)
async def get_history(
    conversation_id: str,
    limit: int = 50,
    before: Optional[str] = None,
    user = Depends(get_current_user)
):
    """Get conversation history"""
    
    if USE_DIRECT_AUTH:
        # Verify conversation belongs to user
        conversation = await direct_auth_service.get_conversation(conversation_id)
        if not conversation or conversation["user_id"] != user["id"]:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = await direct_auth_service.get_messages(conversation_id, limit=limit)
        has_more = False  # Simplified for in-memory storage
    else:
        # Verify conversation belongs to user
        conversation = await supabase_service.get_conversation(conversation_id)
        if not conversation or conversation["user_id"] != user["id"]:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = await supabase_service.get_conversation_messages(
            conversation_id=conversation_id,
            limit=limit + 1,
            before=before
        )
        
        has_more = len(messages) > limit
        if has_more:
            messages = messages[:limit]
    
    return MessageHistory(
        messages=messages,
        conversation_id=conversation_id,
        has_more=has_more
    )


@router.get("/conversations")
async def get_conversations(
    limit: int = 20,
    user = Depends(get_current_user)
):
    """Get list of user's conversations"""
    
    conversations = await supabase_service.get_user_conversations(
        user_id=user["id"],
        limit=limit
    )
    
    return {"conversations": conversations}


@router.post("/conversations/new")
async def new_conversation(user = Depends(get_current_user)):
    """Start a new conversation"""
    
    conversation = await supabase_service.create_conversation(user["id"])
    
    return {
        "conversation_id": conversation["id"],
        "created_at": conversation["created_at"]
    }


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: str,
    user = Depends(get_current_user)
):
    """Delete a conversation"""
    
    # Verify ownership
    conversation = await supabase_service.get_conversation(conversation_id)
    if not conversation or conversation["user_id"] != user["id"]:
        raise HTTPException(status_code=404, detail="Conversation not found")
    
    await supabase_service.delete_conversation(conversation_id)
    
    return {"message": "Conversation deleted"}


@router.post("/typing")
async def set_typing(user = Depends(get_current_user)):
    """Indicate user is typing (for real-time features)"""
    # This could trigger real-time events via Supabase Realtime
    await supabase_service.broadcast_typing(user["id"])
    return {"status": "typing"}

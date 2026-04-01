from fastapi import APIRouter, HTTPException, Depends, UploadFile, File, Query
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional
from io import BytesIO

from app.routers.auth import get_current_user, USE_DIRECT_AUTH
from app.services.openai_service import openai_service
from app.services.supabase_service import supabase_service
from app.services.memory_service import memory_service
from app.services.voice_pipeline import voice_pipeline
from app.services.auth_service import direct_auth_service
from app.services.edge_tts_service import edge_tts_service
from app.services.elevenlabs_service import elevenlabs_service

router = APIRouter(prefix="/voice", tags=["Voice"])


# === Request/Response Models ===

class VoiceSettings(BaseModel):
    voice: str = "swara"  # Hindi voice
    speed: float = 1.0
    emotion: str = "auto"  # auto, cheerful, sad, excited, etc.

class TranscriptionResponse(BaseModel):
    text: str
    language: str


# === Endpoints ===

@router.post("/transcribe", response_model=TranscriptionResponse)
async def transcribe_audio(
    audio: UploadFile = File(...),
    user = Depends(get_current_user)
):
    """Convert speech to text using OpenAI Whisper"""
    
    # Validate file type
    allowed_types = ["audio/mpeg", "audio/mp3", "audio/wav", "audio/webm", "audio/m4a", "audio/ogg"]
    if audio.content_type not in allowed_types:
        raise HTTPException(
            status_code=400, 
            detail=f"Unsupported audio format. Allowed: {', '.join(allowed_types)}"
        )
    
    try:
        # Read audio file
        audio_content = await audio.read()
        audio_file = BytesIO(audio_content)
        audio_file.name = audio.filename or "audio.mp3"
        
        # Transcribe
        result = await openai_service.transcribe_audio(audio_file)
        
        return TranscriptionResponse(
            text=result["transcription"],
            language=result["language"]
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/synthesize")
async def synthesize_speech(
    text: str,
    voice: str = "nova",
    emotion: str = "loving",
    tts_engine: str = Query("openai", description="TTS engine: openai (best for Hinglish), edge (free), elevenlabs (premium)"),
    user = Depends(get_current_user)
):
    """
    Convert text to natural, human-like romantic speech
    
    TTS Engines:
    1. **OpenAI TTS (RECOMMENDED)** - Best for Hinglish, natural voice
       - Voices: nova (warm female), shimmer (soft), alloy (clear)
       - Uses your existing OpenAI API key
       - Handles Hindi-English mix perfectly!
    
    2. **Edge TTS (FREE)** - Good but less natural Hindi
       - Voices: swara, pallavi, anusha
    
    3. **ElevenLabs (PREMIUM)** - Ultra-realistic (requires separate API key)
       - Voices: rachel, bella, elli
    
    Parameters:
    - text: Text to convert
    - voice: Voice name (nova, shimmer for OpenAI; swara for Edge)
    - emotion: loving, romantic, flirty, caring, whispering, etc.
    - tts_engine: openai, edge, or elevenlabs
    """
    
    if not text or len(text) > 4096:
        raise HTTPException(
            status_code=400, 
            detail="Text must be between 1 and 4096 characters"
        )
    
    try:
        # USE PASSED EMOTION DIRECTLY - no re-detection!
        # One sentence = One emotion = One consistent tone
        used_emotion = emotion  # Lock the emotion
        
        audio_content = None
        used_engine = tts_engine
        
        # Use selected TTS engine
        if tts_engine == "openai":
            # OpenAI TTS - BEST for Hinglish
            audio_content = await openai_service.synthesize_romantic(
                text=text,
                emotion=used_emotion,
                voice=voice if voice in ["nova", "shimmer", "alloy", "echo", "fable", "onyx"] else "nova"
            )
            used_engine = "openai"
            
        elif tts_engine == "elevenlabs" and elevenlabs_service.is_available:
            # ElevenLabs - Premium ultra-realistic
            audio_content = await elevenlabs_service.synthesize_speech(
                text=text,
                voice=voice,
                emotion=used_emotion
            )
            used_engine = "elevenlabs"
        
        # Fallback to Edge TTS
        if audio_content is None:
            audio_content = await edge_tts_service.synthesize_speech(
                text=text,
                voice=voice if voice in ["swara", "pallavi", "anusha", "neerja"] else "swara",
                emotion=used_emotion,
                natural_mode=True
            )
            used_engine = "edge"
        
        # Return as streaming response
        return StreamingResponse(
            BytesIO(audio_content),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=response.mp3",
                "X-Emotion": used_emotion,
                "X-TTS-Engine": used_engine
            }
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/voices")
async def get_available_voices(user = Depends(get_current_user)):
    """Get list of available TTS engines and voices"""
    
    return {
        "openai_tts": {
            "name": "OpenAI TTS (RECOMMENDED)",
            "description": "Best for Hinglish! Natural, expressive voice",
            "voices": [
                {"id": "nova", "name": "Nova", "description": "Warm, expressive female - BEST for romantic GF"},
                {"id": "shimmer", "name": "Shimmer", "description": "Soft, gentle female - good for intimate"},
                {"id": "alloy", "name": "Alloy", "description": "Neutral, clear female"},
            ],
            "uses_existing_api_key": True,
            "recommended_for": "Hindi-English mixed conversations (Hinglish)"
        },
        "edge_tts": {
            "name": "Edge TTS (FREE)",
            "description": "Free but less natural Hindi accent",
            "voices": [
                {"id": "swara", "name": "Swara", "description": "Hindi female"},
                {"id": "pallavi", "name": "Pallavi", "description": "Marathi female"},
            ],
            "free": True,
            "recommended_for": "Pure Hindi text only"
        },
        "elevenlabs": {
            "name": "ElevenLabs (PREMIUM)",
            "description": "Ultra-realistic human voice (requires separate API key)",
            "available": elevenlabs_service.is_available,
            "setup": "Add ELEVENLABS_API_KEY to .env"
        },
        "romantic_emotions": [
            "loving", "romantic", "flirty", "caring", "whispering", 
            "shy", "playful", "excited", "happy", "sad"
        ],
        "default_settings": {
            "engine": "openai",
            "voice": "nova",
            "emotion": "loving"
        },
        "tips": [
            "Use OpenAI TTS (nova voice) for best Hinglish experience",
            "Use 'loving' or 'romantic' emotion for warm speech",
            "Use 'whispering' for very soft intimate moments"
        ]
    }


@router.post("/chat")
async def voice_chat(
    audio: UploadFile = File(...),
    conversation_id: Optional[str] = None,
    user = Depends(get_current_user)
):
    """
    Complete Voice Pipeline:
    Mic → Whisper (STT) → LLM → Emotion Detection → TTS → Speaker
    
    Send audio, get audio response back with full emotion expression
    """
    user_id = user["id"]
    
    try:
        # 1. Transcribe user audio (Whisper STT)
        audio_content = await audio.read()
        audio_file = BytesIO(audio_content)
        audio_file.name = audio.filename or "audio.mp3"
        
        transcription = await openai_service.transcribe_audio(audio_file)
        user_text = transcription["transcription"]
        
        if not user_text:
            raise HTTPException(status_code=400, detail="Could not transcribe audio")
        
        # 2. Get or create conversation
        if USE_DIRECT_AUTH:
            if conversation_id:
                conv_id = conversation_id
            else:
                conversation = await direct_auth_service.create_conversation(user_id)
                conv_id = conversation["id"]
            
            # 3. Get user profile and memories
            user_profile = await direct_auth_service.get_profile(user_id)
            history = await direct_auth_service.get_messages(conv_id, limit=10)
            memories = await direct_auth_service.get_memories(user_id)
            memory_contents = [m.get("content", "") for m in memories] if memories else []
        else:
            if conversation_id:
                conv_id = conversation_id
            else:
                conversation = await supabase_service.create_conversation(user_id)
                conv_id = conversation["id"]
            
            user_profile = await supabase_service.get_user_profile(user_id)
            history = await supabase_service.get_conversation_messages(conv_id, limit=10)
            memories = await memory_service.recall_memories(user_id, user_text, limit=5)
            memory_contents = [m.get("content", "") for m in memories] if memories else []
        
        # Default profile if none
        if not user_profile:
            user_profile = {
                "name": user.get("email", "").split("@")[0],
                "companion_name": "Priya",
                "preferences": {}
            }
        
        # 4. Generate AI response (LLM)
        result = await openai_service.generate_response(
            user_message=user_text,
            user_data=user_profile,
            conversation_history=history,
            memories=memory_contents
        )
        
        # 5. Save messages
        if USE_DIRECT_AUTH:
            await direct_auth_service.save_message(conv_id, "user", user_text)
            await direct_auth_service.save_message(conv_id, "assistant", result["response"])
        else:
            await supabase_service.save_message(conv_id, "user", user_text)
            await supabase_service.save_message(conv_id, "assistant", result["response"])
        
        # 6. Emotion Detection Layer
        emotion = result.get("emotion", "neutral")
        
        # 7. TTS with Emotion (Voice Pipeline)
        audio_response = await voice_pipeline.synthesize_with_emotion(
            text=result["response"],
            emotion=emotion,
            use_piper=False  # Use Edge TTS for Hindi
        )
        
        # Return audio with metadata in headers
        return StreamingResponse(
            BytesIO(audio_response),
            media_type="audio/mpeg",
            headers={
                "Content-Disposition": "attachment; filename=response.mp3",
                "X-User-Text": user_text[:500],
                "X-AI-Response": result["response"][:500],
                "X-Emotion": emotion,
                "X-Conversation-Id": conv_id
            }
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

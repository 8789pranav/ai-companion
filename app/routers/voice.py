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
from app.services.sarvam_service import sarvam_service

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
    voice: str = "ishita",
    emotion: str = "loving",
    tts_engine: str = Query("sarvam", description="TTS engine: sarvam (BEST Hindi!), edge (free), openai (English)"),
    user = Depends(get_current_user)
):
    """
    Convert text to natural, human-like romantic speech with emotions
    
    TTS Engines:
    1. **Sarvam AI Bulbul V3 (BEST FOR HINDI!)** - India's best TTS
       - 35+ natural voices with emotions
       - Perfect Hindi/Hinglish pronunciation
       - Voices: ishita (dynamic), priya (soft), kavya (sweet)
       - ₹1,000 free credits to start!
    
    2. **Edge TTS (FREE)** - Native Hindi voice
       - Voice: swara (hi-IN-SwaraNeural)
       - Good Hindi, but less emotional
    
    3. **OpenAI TTS** - Good for English only
       - Voices: nova, shimmer
    
    Parameters:
    - text: Text to convert (Hindi/Hinglish)
    - voice: ishita, priya, kavya for Sarvam; swara for Edge
    - emotion: loving, romantic, flirty, caring, playful, shy, etc.
    - tts_engine: sarvam (recommended), edge, or openai
    """
    
    if not text or len(text) > 4096:
        raise HTTPException(
            status_code=400, 
            detail="Text must be between 1 and 4096 characters"
        )
    
    try:
        used_emotion = emotion
        audio_content = None
        used_engine = tts_engine
        media_type = "audio/wav"
        
        # Use selected TTS engine
        if tts_engine == "sarvam" and sarvam_service.is_available:
            # Sarvam AI - BEST Hindi TTS with emotions!
            audio_content = await sarvam_service.synthesize_hindi(
                text=text,
                emotion=used_emotion,
                voice=voice if voice in ["ishita", "priya", "kavya", "neha", "ritu", "shreya"] else None
            )
            used_engine = "sarvam"
            media_type = "audio/wav"
            
        elif tts_engine == "edge" or (tts_engine == "sarvam" and not sarvam_service.is_available):
            # Edge TTS - FREE native Hindi voice (fallback)
            audio_content = await edge_tts_service.synthesize_speech(
                text=text,
                voice=voice if voice in ["swara", "anusha", "pallavi", "neerja"] else "swara",
                emotion=used_emotion,
                natural_mode=True
            )
            used_engine = "edge"
            media_type = "audio/mpeg"
            
        elif tts_engine == "openai":
            # OpenAI TTS - Good for English
            audio_content = await openai_service.synthesize_romantic(
                text=text,
                emotion=used_emotion,
                voice=voice if voice in ["nova", "shimmer", "alloy"] else "nova"
            )
            used_engine = "openai"
            media_type = "audio/mpeg"
        
        # Fallback to Edge TTS
        if audio_content is None:
            audio_content = await edge_tts_service.synthesize_speech(
                text=text,
                voice="swara",
                emotion=used_emotion,
                natural_mode=True
            )
            used_engine = "edge"
            media_type = "audio/mpeg"
        
        # Return as streaming response
        filename = "response.wav" if media_type == "audio/wav" else "response.mp3"
        return StreamingResponse(
            BytesIO(audio_content),
            media_type=media_type,
            headers={
                "Content-Disposition": f"attachment; filename={filename}",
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
        "aws_polly": {
            "name": "AWS Polly (BEST FOR HINDI)",
            "description": "Native Hindi support with Kajal Neural voice - Perfect pronunciation!",
            "voices": [
                {"id": "kajal", "name": "Kajal", "description": "Female, warm, neural - BEST for romantic Hindi GF"},
                {"id": "aditi", "name": "Aditi", "description": "Female, standard Hindi"},
            ],
            "recommended_for": "Hindi and Hinglish conversations",
            "native_hindi": True
        },
        "openai_tts": {
            "name": "OpenAI TTS",
            "description": "Good for English with Hindi words",
            "voices": [
                {"id": "nova", "name": "Nova", "description": "Warm, expressive female"},
                {"id": "shimmer", "name": "Shimmer", "description": "Soft, gentle female"},
                {"id": "alloy", "name": "Alloy", "description": "Neutral, clear female"},
            ],
            "uses_existing_api_key": True,
            "recommended_for": "Primarily English conversations"
        },
        "romantic_emotions": [
            "loving", "romantic", "flirty", "caring", "shy", 
            "playful", "excited", "happy", "sad", "neutral"
        ],
        "default_settings": {
            "engine": "polly",
            "voice": "kajal",
            "emotion": "romantic"
        },
        "tips": [
            "Use AWS Polly (kajal voice) for perfect Hindi pronunciation",
            "Use 'romantic' or 'loving' emotion for warm speech",
            "Use 'shy' for soft intimate moments",
            "Kajal is a Neural voice - very natural sounding!"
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

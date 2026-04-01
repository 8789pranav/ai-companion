"""
ElevenLabs TTS Service - Premium Ultra-Realistic Human Voice
The most realistic TTS available - sounds like a real human

ElevenLabs is known for:
- Ultra-realistic voice quality
- Natural emotions and expressions
- Voice cloning capability
- Stability and similarity controls

NOTE: Requires ELEVENLABS_API_KEY in .env
Free tier: 10,000 characters/month
"""

import httpx
import asyncio
from io import BytesIO
from typing import Optional, Dict
import os

from app.config import get_settings

settings = get_settings()


class ElevenLabsService:
    """
    Premium TTS with ultra-realistic human voices
    
    Voice Settings explained:
    - stability (0-1): Lower = more expressive/variable, Higher = more consistent
    - similarity_boost (0-1): How closely to match the original voice
    - style (0-1): Style exaggeration for more emotion
    - use_speaker_boost: Enhances speaker similarity
    """
    
    BASE_URL = "https://api.elevenlabs.io/v1"
    
    # Pre-selected romantic/warm female voices
    VOICES = {
        # These are ElevenLabs voice IDs - you may need to get your own
        "rachel": "21m00Tcm4TlvDq8ikWAM",  # Rachel - warm, gentle
        "domi": "AZnzlk1XvdvUeBnXmlld",     # Domi - confident, expressive
        "bella": "EXAVITQu4vr4xnSDxMaL",    # Bella - soft, sweet
        "elli": "MF3mGyEYCl7XYWbV9V6O",     # Elli - young, sweet
        "charlotte": "XB0fDUnXU5powFXDhCwa", # Charlotte - warm, natural
        "default": "21m00Tcm4TlvDq8ikWAM",   # Rachel as default
    }
    
    # Romantic voice settings presets
    EMOTION_PRESETS = {
        "loving": {
            "stability": 0.35,        # More expressive
            "similarity_boost": 0.85,
            "style": 0.6,             # Moderate style for warmth
            "use_speaker_boost": True
        },
        "romantic": {
            "stability": 0.30,        # Very expressive
            "similarity_boost": 0.80,
            "style": 0.7,             # Higher style for emotion
            "use_speaker_boost": True
        },
        "flirty": {
            "stability": 0.40,
            "similarity_boost": 0.85,
            "style": 0.65,
            "use_speaker_boost": True
        },
        "caring": {
            "stability": 0.45,        # Slightly more stable
            "similarity_boost": 0.85,
            "style": 0.5,
            "use_speaker_boost": True
        },
        "whispering": {
            "stability": 0.25,        # Very variable for intimacy
            "similarity_boost": 0.75,
            "style": 0.8,             # High style for intimate
            "use_speaker_boost": False
        },
        "excited": {
            "stability": 0.30,
            "similarity_boost": 0.85,
            "style": 0.75,
            "use_speaker_boost": True
        },
        "sad": {
            "stability": 0.50,
            "similarity_boost": 0.80,
            "style": 0.55,
            "use_speaker_boost": True
        },
        "neutral": {
            "stability": 0.50,
            "similarity_boost": 0.75,
            "style": 0.45,
            "use_speaker_boost": True
        },
    }
    
    def __init__(self):
        self.api_key = os.getenv("ELEVENLABS_API_KEY", "")
        self.model_id = "eleven_multilingual_v2"  # Best for multi-language
        self.is_available = bool(self.api_key)
        
        if self.is_available:
            print("✅ ElevenLabs TTS available (premium realistic voices)")
        else:
            print("⚠️ ElevenLabs not configured - using Edge TTS instead")
    
    async def synthesize_speech(
        self,
        text: str,
        voice: str = "rachel",
        emotion: str = "loving"
    ) -> Optional[bytes]:
        """
        Convert text to ultra-realistic human speech
        
        Args:
            text: Text to convert
            voice: Voice name (rachel, bella, elli, charlotte, domi)
            emotion: Emotional preset (loving, romantic, flirty, etc.)
        
        Returns:
            Audio bytes (MP3) or None if not available
        """
        
        if not self.is_available:
            return None
        
        voice_id = self.VOICES.get(voice.lower(), self.VOICES["default"])
        preset = self.EMOTION_PRESETS.get(emotion.lower(), self.EMOTION_PRESETS["loving"])
        
        # Clean text (remove emojis)
        clean_text = self._clean_text(text)
        
        if not clean_text.strip():
            clean_text = "Hmm..."
        
        # Prepare request
        url = f"{self.BASE_URL}/text-to-speech/{voice_id}"
        
        headers = {
            "xi-api-key": self.api_key,
            "Content-Type": "application/json",
            "Accept": "audio/mpeg"
        }
        
        payload = {
            "text": clean_text,
            "model_id": self.model_id,
            "voice_settings": {
                "stability": preset["stability"],
                "similarity_boost": preset["similarity_boost"],
                "style": preset.get("style", 0.5),
                "use_speaker_boost": preset.get("use_speaker_boost", True)
            }
        }
        
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(url, headers=headers, json=payload)
                
                if response.status_code == 200:
                    return response.content
                else:
                    print(f"ElevenLabs error: {response.status_code} - {response.text}")
                    return None
                    
        except Exception as e:
            print(f"ElevenLabs request failed: {e}")
            return None
    
    def _clean_text(self, text: str) -> str:
        """Remove emojis from text"""
        import re
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"
            u"\U0001F300-\U0001F5FF"
            u"\U0001F680-\U0001F6FF"
            u"\U0001F1E0-\U0001F1FF"
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            u"\U0001f926-\U0001f937"
            u"\U00010000-\U0010ffff"
            u"\u2640-\u2642"
            u"\u2600-\u2B55"
            u"\u200d"
            u"\u23cf"
            u"\u23e9"
            u"\u231a"
            u"\ufe0f"
            u"\u3030"
            "]+",
            flags=re.UNICODE
        )
        return emoji_pattern.sub('', text).strip()
    
    def get_available_voices(self) -> dict:
        """Return available voice options"""
        return {
            "available": self.is_available,
            "voices": [
                {"id": "rachel", "name": "Rachel", "description": "Warm, gentle - Best for romantic"},
                {"id": "bella", "name": "Bella", "description": "Soft, sweet"},
                {"id": "elli", "name": "Elli", "description": "Young, sweet"},
                {"id": "charlotte", "name": "Charlotte", "description": "Warm, natural"},
                {"id": "domi", "name": "Domi", "description": "Confident, expressive"},
            ],
            "emotions": list(self.EMOTION_PRESETS.keys()),
            "note": "ElevenLabs provides ultra-realistic human voices",
            "setup": "Add ELEVENLABS_API_KEY to .env file"
        }


# Global instance
elevenlabs_service = ElevenLabsService()

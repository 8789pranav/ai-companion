"""
Sarvam AI TTS Service - BEST Hindi TTS with Emotions
Uses Bulbul V3 - India's most accurate Hindi voice synthesis

Features:
- 35+ natural Indian voices
- Emotion-rich and human-like
- Hindi/Hinglish seamless switching
- Correct Indian name pronunciation
- <250ms latency streaming

Pricing: ₹30 per 10K characters (₹1,000 free to start!)
"""
import os
import re
from io import BytesIO
from typing import Optional
from sarvamai import SarvamAI
from app.config import get_settings

settings = get_settings()


class SarvamService:
    """
    Sarvam AI Bulbul V3 - Best Hindi TTS with emotions
    
    Voice options (female for romantic GF):
    - Ishita: Entertainment, Dynamic - BEST for romantic
    - Shreya: News, Authoritative
    - Ritu: Conversational
    - Priya: Soft, gentle
    - Neha: Warm
    
    Voice options (male):
    - Shubh: Conversational, Friendly
    - Manan: Conversational, Consistent
    """
    
    # Best voices for romantic Indian GF
    VOICES = {
        # Female - Romantic/Caring
        "ishita": "ishita",      # Dynamic, expressive - BEST for emotions
        "shreya": "shreya",      # Authoritative
        "ritu": "ritu",          # Conversational
        "priya": "priya",        # Soft
        "neha": "neha",          # Warm
        "roopa": "roopa",        # Gentle
        "kavya": "kavya",        # Sweet
        "simran": "simran",      # Friendly
        "pooja": "pooja",        # Caring
        
        # Male (if needed)
        "shubh": "shubh",
        "manan": "manan",
        "rahul": "rahul",
        
        # Default
        "default": "ishita"
    }
    
    # Emotion to voice mapping and pace adjustment
    # IMPORTANT: pace 1.0 = normal, 1.1+ = faster, 0.9- = slower
    # Too slow makes words sound stretched like "kaisee" instead of "kaisi"
    EMOTION_CONFIG = {
        "romantic": {
            "voice": "ishita",
            "pace": 1.0,        # Normal pace - sounds more natural
            "temperature": 0.7   # More expressive
        },
        "loving": {
            "voice": "ishita",
            "pace": 1.0,        # Normal pace
            "temperature": 0.7
        },
        "caring": {
            "voice": "priya",
            "pace": 1.0,
            "temperature": 0.6
        },
        "flirty": {
            "voice": "ishita",
            "pace": 1.05,       # Slightly faster for energy
            "temperature": 0.8
        },
        "playful": {
            "voice": "kavya",
            "pace": 1.1,
            "temperature": 0.8
        },
        "shy": {
            "voice": "priya",
            "pace": 0.95,       # Just slightly slower
            "temperature": 0.5
        },
        "sad": {
            "voice": "neha",
            "pace": 0.95,       # Just slightly slower, not too stretched
            "temperature": 0.4
        },
        "excited": {
            "voice": "ishita",
            "pace": 1.15,
            "temperature": 0.9
        },
        "neutral": {
            "voice": "ritu",
            "pace": 1.0,
            "temperature": 0.5
        }
    }
    
    def __init__(self):
        api_key = getattr(settings, 'sarvam_api_key', None) or os.getenv('SARVAM_API_KEY', '')
        if api_key:
            self.client = SarvamAI(api_subscription_key=api_key)
            self.is_available = True
            print("[Sarvam] Initialized with API key")
        else:
            self.client = None
            self.is_available = False
            print("[Sarvam] No API key - service unavailable")
    
    def _remove_emojis(self, text: str) -> str:
        """Remove emojis from text"""
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"
            "\U0001F300-\U0001F5FF"
            "\U0001F680-\U0001F6FF"
            "\U0001F1E0-\U0001F1FF"
            "\U00002702-\U000027B0"
            "\U000024C2-\U0001F251"
            "\U0001F900-\U0001F9FF"
            "\U0001FA00-\U0001FAFF"
            "\U00002600-\U000026FF"
            "\U00002700-\U000027BF"
            "\U0000200D"
            "\U00002764"
            "\U00002728"
            "]+",
            flags=re.UNICODE
        )
        text = emoji_pattern.sub('', text)
        return re.sub(r'\s+', ' ', text).strip()
    
    def _add_emotional_cues(self, text: str, emotion: str) -> str:
        """
        Add natural emotional cues to text for more expressive speech
        This makes TTS sound more human by adding:
        - Natural pauses (...)
        - Breathing sounds (hmm, ahh)
        - Emotional interjections
        """
        
        # Add slight pauses for natural speech rhythm
        # Replace commas with longer pauses
        text = text.replace(', ', '... ')
        
        # Add emotional interjections based on emotion
        if emotion in ["romantic", "loving", "caring"]:
            # Add soft sounds for romantic
            if text.endswith('?'):
                text = text[:-1] + '... ?'
            # Add "hmm" or "mmm" occasionally
            if 'tum' in text.lower() or 'tumhe' in text.lower():
                text = text.replace('tum', 'tum...')
            if 'pyaar' in text.lower():
                text = text.replace('pyaar', 'pyaar...')
            if 'dil' in text.lower():
                text = text.replace('dil', 'dil...')
                
        elif emotion == "flirty":
            # Add playful pauses
            if '!' in text:
                text = text.replace('!', '... !')
                
        elif emotion == "shy":
            # Add hesitation
            text = "Umm... " + text
            text = text.replace('main', 'main...')
            
        elif emotion == "excited":
            # Keep energy, just add emphasis
            text = text.replace('!', '!! ')
            
        elif emotion == "sad":
            # Add sighs
            text = text + "..."
            
        return text
    
    async def synthesize_hindi(
        self,
        text: str,
        emotion: str = "romantic",
        voice: Optional[str] = None
    ) -> bytes:
        """
        Synthesize Hindi/Hinglish text with emotion
        
        Args:
            text: Hindi/Hinglish text to speak
            emotion: Emotion for voice style
            voice: Optional voice override
        
        Returns:
            Audio bytes (WAV format)
        """
        if not self.is_available:
            raise Exception("Sarvam AI not configured. Add SARVAM_API_KEY to .env")
        
        # Clean text
        text = self._remove_emojis(text)
        if not text:
            text = "Hmm..."
        
        # Add emotional cues for more expressive speech
        text = self._add_emotional_cues(text, emotion)
        
        # Get emotion config
        config = self.EMOTION_CONFIG.get(emotion, self.EMOTION_CONFIG["neutral"])
        
        # Use specified voice or emotion-based voice
        selected_voice = voice if voice in self.VOICES else config["voice"]
        
        print(f"[Sarvam] Text: {text[:80]}...")
        print(f"[Sarvam] Voice: {selected_voice}, Emotion: {emotion}")
        print(f"[Sarvam] Pace: {config['pace']}, Temperature: {config['temperature']}")
        
        try:
            # Call Sarvam TTS API
            response = self.client.text_to_speech.convert(
                text=text,
                target_language_code="hi-IN",
                speaker=selected_voice,
                pace=config["pace"],
                model="bulbul:v3"
            )
            
            # Get audio data
            if hasattr(response, 'audios') and response.audios:
                # Decode base64 audio
                import base64
                audio_base64 = response.audios[0]
                audio_bytes = base64.b64decode(audio_base64)
                print(f"[Sarvam] Generated {len(audio_bytes)} bytes of audio")
                return audio_bytes
            else:
                raise Exception("No audio in response")
                
        except Exception as e:
            print(f"[Sarvam] Error: {e}")
            raise e
    
    async def synthesize_romantic(self, text: str, emotion: str = "romantic") -> bytes:
        """Convenience method for romantic speech"""
        return await self.synthesize_hindi(text, emotion=emotion)


# Singleton
sarvam_service = SarvamService()

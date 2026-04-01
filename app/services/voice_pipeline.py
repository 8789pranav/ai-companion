"""
Voice Pipeline Service
Mic → Whisper (STT) → LLM → Emotion Tagging → TTS → Speaker

Uses:
- OpenAI Whisper for speech-to-text
- GPT for conversation
- Emotion detection
- Edge TTS for romantic, human-like voice output
"""

import os
import wave
import asyncio
import re
from io import BytesIO
from typing import Optional, Dict, Any, Tuple
from pathlib import Path

# Try to import piper, fallback to edge-tts
try:
    from piper import PiperVoice
    PIPER_AVAILABLE = True
except ImportError:
    PIPER_AVAILABLE = False

import edge_tts

from app.services.openai_service import openai_service


class VoicePipelineService:
    """
    Complete voice pipeline with romantic, human-like voice:
    Audio Input → STT → LLM → Emotion → TTS → Audio Output
    """
    
    # Romantic emotion to voice style mapping for human-like speech
    EMOTION_STYLES = {
        # Romantic & Loving (slower, softer, higher pitch)
        "loving": {"rate": "-8%", "pitch": "+8Hz"},
        "romantic": {"rate": "-10%", "pitch": "+10Hz"},
        "affectionate": {"rate": "-8%", "pitch": "+8Hz"},
        "caring": {"rate": "-5%", "pitch": "+6Hz"},
        "flirty": {"rate": "+5%", "pitch": "+12Hz"},
        "sweet": {"rate": "-5%", "pitch": "+10Hz"},
        "missing": {"rate": "-12%", "pitch": "+5Hz"},
        
        # Positive emotions
        "happy": {"rate": "+8%", "pitch": "+12Hz"},
        "excited": {"rate": "+15%", "pitch": "+18Hz"},
        "playful": {"rate": "+8%", "pitch": "+10Hz"},
        "cheerful": {"rate": "+10%", "pitch": "+15Hz"},
        
        # Softer emotions
        "sad": {"rate": "-12%", "pitch": "-5Hz"},
        "worried": {"rate": "-5%", "pitch": "+3Hz"},
        "tired": {"rate": "-18%", "pitch": "-5Hz"},
        "sleepy": {"rate": "-20%", "pitch": "-8Hz"},
        "anxious": {"rate": "+3%", "pitch": "+5Hz"},
        "stressed": {"rate": "-3%", "pitch": "-3Hz"},
        
        # Intimate
        "whispering": {"rate": "-15%", "pitch": "+5Hz"},
        "shy": {"rate": "-10%", "pitch": "+8Hz"},
        "teasing": {"rate": "+5%", "pitch": "+8Hz"},
        
        # Other
        "angry": {"rate": "+5%", "pitch": "-10Hz"},
        "neutral": {"rate": "-3%", "pitch": "+5Hz"},  # Slightly romantic even when neutral
    }
    
    # Hindi voice for Edge TTS - romantic female voice
    EDGE_VOICE = "hi-IN-SwaraNeural"  # Indian Hindi female voice - sweet & romantic
    
    def __init__(self):
        self.piper_voice = None
        self.voice_model_path = Path(__file__).parent.parent.parent / "voice_models"
        
        # Initialize Piper if available
        if PIPER_AVAILABLE and self.voice_model_path.exists():
            model_file = self.voice_model_path / "en_US-amy-low.onnx"
            if model_file.exists():
                try:
                    self.piper_voice = PiperVoice.load(str(model_file))
                    print("✅ Piper TTS loaded successfully")
                except Exception as e:
                    print(f"⚠️ Piper TTS failed to load: {e}")
    
    async def transcribe_audio(self, audio_bytes: bytes, filename: str = "audio.webm") -> Dict[str, Any]:
        """
        Step 1: Convert speech to text using Whisper
        """
        audio_file = BytesIO(audio_bytes)
        audio_file.name = filename
        
        result = await openai_service.transcribe_audio(audio_file)
        return result
    
    async def detect_emotion(self, text: str) -> str:
        """
        Step 2: Detect emotion from text
        """
        emotion = await openai_service.detect_emotion(text)
        return emotion
    
    def get_voice_params(self, emotion: str) -> Dict[str, str]:
        """
        Step 3: Get voice parameters based on emotion
        Default to romantic/loving style
        """
        return self.EMOTION_STYLES.get(emotion, self.EMOTION_STYLES["loving"])
    
    async def synthesize_with_emotion(
        self,
        text: str,
        emotion: str = "loving",
        use_piper: bool = False
    ) -> bytes:
        """
        Step 4: Convert text to speech with romantic emotional expression
        
        Uses OpenAI TTS by default - handles Hinglish naturally!
        """
        
        # Use OpenAI TTS - much better for Hinglish
        return await openai_service.synthesize_romantic(
            text=text,
            emotion=emotion,
            voice="nova"  # Best female voice for romantic
        )
    
    async def _edge_tts_synthesize(self, text: str, params: Dict[str, str]) -> bytes:
        """Fallback: Synthesize using Edge TTS directly"""
        
        communicate = edge_tts.Communicate(
            text,
            self.EDGE_VOICE,
            rate=params.get("rate", "-5%"),
            pitch=params.get("pitch", "+8Hz")
        )
        
        audio_buffer = BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        
        audio_buffer.seek(0)
        return audio_buffer.read()
    
    def _process_romantic_text(self, text: str, emotion: str) -> str:
        """Process text for more natural, romantic, human-like speech"""
        
        processed = text
        
        # Remove emojis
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
        processed = emoji_pattern.sub('', processed)
        
        # Add natural pauses for romantic/loving emotions
        if emotion in ["loving", "romantic", "affectionate", "caring", "whispering", "sweet"]:
            # Soft pauses after pet names for intimate feel
            processed = re.sub(r'\b(jaan|baby|jaanu|sweetheart|love|dear)\b', r'\1... ', processed, flags=re.IGNORECASE)
            # Soften exclamations
            processed = processed.replace("!", ".")
        
        # Natural breathing pauses
        processed = processed.replace("...", " ... ")
        processed = processed.replace("—", " ... ")
        
        # Clean up
        processed = re.sub(r'\s+', ' ', processed).strip()
        
        return processed
    
    async def _piper_synthesize(self, text: str) -> bytes:
        """Synthesize using Piper TTS (offline)"""
        
        if not self.piper_voice:
            raise ValueError("Piper voice not loaded")
        
        audio_buffer = BytesIO()
        
        with wave.open(audio_buffer, 'wb') as wav_file:
            wav_file.setnchannels(1)
            wav_file.setsampwidth(2)
            wav_file.setframerate(22050)
            
            for audio_bytes in self.piper_voice.synthesize_stream_raw(text):
                wav_file.writeframes(audio_bytes)
        
        audio_buffer.seek(0)
        return audio_buffer.read()
    
    async def full_voice_pipeline(
        self,
        audio_input: bytes,
        user_id: str,
        conversation_id: Optional[str] = None,
        chat_function = None
    ) -> Tuple[str, str, bytes, str]:
        """
        Complete voice pipeline:
        
        1. Mic Input → Whisper (STT)
        2. Text → LLM (chat)
        3. Response → Emotion Detection
        4. Emotion + Text → TTS
        5. Audio Output → Speaker
        
        Returns: (transcribed_text, response_text, audio_bytes, emotion)
        """
        
        # Step 1: Speech to Text
        transcription = await self.transcribe_audio(audio_input)
        user_text = transcription.get("transcription", "")
        
        if not user_text:
            return ("", "Sorry, I couldn't hear you clearly", b"", "neutral")
        
        # Step 2: Get LLM response (chat function provided by caller)
        if chat_function:
            response_text = await chat_function(user_text, user_id, conversation_id)
        else:
            response_text = "I heard you say: " + user_text
        
        # Step 3: Detect emotion in response
        emotion = await self.detect_emotion(response_text)
        
        # Step 4: Text to Speech with emotion
        audio_output = await self.synthesize_with_emotion(response_text, emotion)
        
        return (user_text, response_text, audio_output, emotion)
    
    def _remove_emojis(self, text: str) -> str:
        """Remove emojis from text for cleaner TTS"""
        import re
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"  # emoticons
            u"\U0001F300-\U0001F5FF"  # symbols & pictographs
            u"\U0001F680-\U0001F6FF"  # transport & map symbols
            u"\U0001F1E0-\U0001F1FF"  # flags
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
    
    def get_available_voices(self) -> Dict[str, Any]:
        """Get available voice options"""
        return {
            "edge_tts": {
                "voice": "hi-IN-SwaraNeural",
                "name": "Swara",
                "language": "Hindi",
                "type": "Neural",
                "available": True
            },
            "piper": {
                "voice": "en_US-amy-low",
                "name": "Amy",
                "language": "English",
                "type": "Offline",
                "available": self.piper_voice is not None
            },
            "emotions_supported": list(self.EMOTION_STYLES.keys())
        }


# Global instance
voice_pipeline = VoicePipelineService()

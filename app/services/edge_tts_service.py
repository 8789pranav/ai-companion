"""
Edge TTS Service - Enhanced for Natural Human-like Romantic Speech
Uses Microsoft Edge's TTS with advanced techniques for realistic, emotional voices

Key techniques for human-like speech:
1. Natural pauses and breath marks
2. Pitch contour variations (not flat pitch)
3. Word-level emphasis on affectionate words
4. Speaking rate variations within sentences
5. Filler sounds and hesitations for intimate moments
6. Trailing off for romantic effect
"""

import edge_tts
import asyncio
import re
import random
from io import BytesIO
from typing import Optional, Dict, List


class EdgeTTSService:
    """
    Enhanced TTS with human-like natural speech patterns
    Uses advanced techniques to avoid robotic/reading sound
    
    The key to natural speech:
    - Humans don't speak at constant rate/pitch
    - We pause, breathe, hesitate
    - We emphasize emotional words
    - We trail off when being intimate
    """
    
    # Indian Hindi Female Voices
    VOICES = {
        "swara": "hi-IN-SwaraNeural",      # Sweet Hindi female - BEST
        "anusha": "te-IN-AnushaNeural",    # Telugu - melodic
        "pallavi": "mr-IN-PallaviNeural",  # Marathi - warm
        "neerja": "gu-IN-NeerjaNeural",    # Gujarati - gentle
        "default": "hi-IN-SwaraNeural",
    }
    
    # Romantic/emotional voice presets with natural variations
    EMOTION_PRESETS = {
        # Romantic emotions - slower, softer, breathy
        "loving": {
            "base_rate": "-12%", 
            "base_pitch": "+8Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "gentle"
        },
        "romantic": {
            "base_rate": "-15%", 
            "base_pitch": "+10Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "intimate"
        },
        "flirty": {
            "base_rate": "+5%", 
            "base_pitch": "+15Hz",
            "add_pauses": True,
            "breathy": False,
            "trailing": False,
            "style": "playful"
        },
        "caring": {
            "base_rate": "-8%", 
            "base_pitch": "+5Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "warm"
        },
        "affectionate": {
            "base_rate": "-10%", 
            "base_pitch": "+8Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "tender"
        },
        "sweet": {
            "base_rate": "-5%", 
            "base_pitch": "+12Hz",
            "add_pauses": True,
            "breathy": False,
            "trailing": False,
            "style": "cute"
        },
        "whispering": {
            "base_rate": "-20%", 
            "base_pitch": "+5Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "intimate"
        },
        "shy": {
            "base_rate": "-15%", 
            "base_pitch": "+10Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "hesitant"
        },
        "teasing": {
            "base_rate": "+8%", 
            "base_pitch": "+12Hz",
            "add_pauses": True,
            "breathy": False,
            "trailing": False,
            "style": "mischievous"
        },
        "missing_you": {
            "base_rate": "-18%", 
            "base_pitch": "+3Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "longing"
        },
        # General emotions
        "happy": {
            "base_rate": "+10%", 
            "base_pitch": "+15Hz",
            "add_pauses": False,
            "breathy": False,
            "trailing": False,
            "style": "cheerful"
        },
        "excited": {
            "base_rate": "+18%", 
            "base_pitch": "+20Hz",
            "add_pauses": False,
            "breathy": False,
            "trailing": False,
            "style": "energetic"
        },
        "sad": {
            "base_rate": "-20%", 
            "base_pitch": "-8Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "melancholic"
        },
        "sleepy": {
            "base_rate": "-25%", 
            "base_pitch": "-5Hz",
            "add_pauses": True,
            "breathy": True,
            "trailing": True,
            "style": "drowsy"
        },
        "neutral": {
            "base_rate": "-5%", 
            "base_pitch": "+5Hz",
            "add_pauses": True,
            "breathy": False,
            "trailing": False,
            "style": "natural"
        },
    }
    
    # Hindi/Hinglish pet names and affectionate words to emphasize
    AFFECTIONATE_WORDS = [
        "jaan", "jaanu", "baby", "babu", "sweetheart", "love", 
        "dear", "honey", "darling", "cutie", "pagal", "meri jaan",
        "suno", "dekho", "arre", "yaar", "dil", "pyaar"
    ]
    
    # Natural filler sounds/words for hesitation
    FILLERS = ["hmm", "umm", "acha"]
    
    def __init__(self):
        self.default_voice = self.VOICES["swara"]
    
    async def synthesize_speech(
        self,
        text: str,
        voice: str = "swara",
        emotion: str = "loving",
        natural_mode: bool = True
    ) -> bytes:
        """
        Convert text to natural, human-like speech
        
        Args:
            text: Text to convert
            voice: Voice name
            emotion: Emotional style
            natural_mode: If True, applies human-like speech patterns
        
        Returns:
            Audio bytes (MP3)
        """
        
        voice_id = self.VOICES.get(voice.lower(), self.default_voice)
        preset = self.EMOTION_PRESETS.get(emotion.lower(), self.EMOTION_PRESETS["loving"])
        
        # Process text for natural speech if enabled
        if natural_mode:
            processed_text = self._make_human_like(text, preset)
        else:
            processed_text = self._clean_text(text)
        
        # Generate audio with prosody settings
        communicate = edge_tts.Communicate(
            processed_text,
            voice_id,
            rate=preset["base_rate"],
            pitch=preset["base_pitch"]
        )
        
        audio_buffer = BytesIO()
        async for chunk in communicate.stream():
            if chunk["type"] == "audio":
                audio_buffer.write(chunk["data"])
        
        audio_buffer.seek(0)
        return audio_buffer.read()
    
    def _make_human_like(self, text: str, preset: Dict) -> str:
        """
        Transform text to sound more natural and human-like
        
        Techniques applied:
        1. Add natural pauses (breath marks) after phrases
        2. Add soft pauses after affectionate words for emphasis
        3. Add hesitations for shy/intimate emotions
        4. Add trailing off for romantic endings
        5. Soften exclamations for intimate speech
        6. Add micro-pauses at punctuation
        """
        
        processed = self._clean_text(text)
        
        if not processed:
            return "hmm..."
        
        # 1. Add breath pauses after affectionate words for emphasis
        if preset.get("breathy") or preset.get("add_pauses"):
            for word in self.AFFECTIONATE_WORDS:
                # Add a soft pause after pet names - makes it sound more intimate
                pattern = rf'\b({word})\b'
                processed = re.sub(pattern, r'\1, ', processed, flags=re.IGNORECASE)
        
        # 2. Add natural pauses at punctuation
        # These pauses make speech sound less like reading
        processed = re.sub(r'([.!?])\s+', r'\1  ', processed)  # Longer pause after sentences
        processed = re.sub(r',\s*', ', ', processed)  # Medium pause after commas
        
        # 3. Add hesitations for shy/intimate emotions (randomly)
        if preset.get("style") in ["hesitant", "shy", "intimate"]:
            words = processed.split()
            if len(words) > 3 and random.random() > 0.6:
                # Add a hesitation at random point
                idx = random.randint(1, min(3, len(words) - 1))
                words.insert(idx, "...")
                processed = ' '.join(words)
        
        # 4. Soften exclamations for intimate/romantic speech
        if preset.get("style") in ["gentle", "intimate", "tender", "warm", "loving"]:
            processed = processed.replace("!", ".")
            processed = processed.replace("?!", "?")
        
        # 5. Add trailing off for romantic endings
        if preset.get("trailing"):
            # If doesn't already end with trailing, add soft ending
            if not processed.rstrip().endswith("..."):
                if processed.rstrip().endswith("."):
                    processed = processed.rstrip()[:-1] + "..."
                elif not processed.rstrip().endswith("?"):
                    processed = processed.rstrip() + "..."
        
        # 6. Handle existing ellipsis - add pauses
        processed = processed.replace("...", " ... ")
        processed = processed.replace("—", " ... ")
        
        # 7. Clean up multiple spaces/dots
        processed = re.sub(r'\s+', ' ', processed).strip()
        processed = re.sub(r'\.{4,}', '...', processed)
        processed = re.sub(r'\.\s+\.', '...', processed)
        
        return processed
    
    def _clean_text(self, text: str) -> str:
        """Remove emojis and clean text for TTS"""
        
        if not text:
            return ""
        
        # Remove emojis - TTS can't speak them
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
        text = emoji_pattern.sub('', text)
        
        # Clean up whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    async def synthesize_romantic(
        self,
        text: str,
        intensity: str = "medium",
        voice: str = "swara"
    ) -> bytes:
        """
        Synthesize with romantic intensity levels
        
        Intensity:
        - whisper: Very soft, intimate whisper-like
        - soft: Gentle, caring, warm tone
        - medium: Sweet, loving normal (default)
        - passionate: Intense, deeply emotional
        - playful: Flirty, teasing, fun
        """
        
        intensity_to_emotion = {
            "whisper": "whispering",
            "soft": "caring",
            "medium": "loving",
            "passionate": "romantic",
            "playful": "flirty",
        }
        
        emotion = intensity_to_emotion.get(intensity, "loving")
        
        return await self.synthesize_speech(
            text=text,
            voice=voice,
            emotion=emotion,
            natural_mode=True
        )
    
    async def synthesize_with_emotion_detection(
        self,
        text: str,
        detected_emotion: str = "neutral",
        voice: str = "swara"
    ) -> bytes:
        """
        Synthesize with auto-mapped emotions
        Maps AI detected emotions to romantic voice styles
        """
        
        emotion_map = {
            "happy": "happy",
            "sad": "caring",      # Even sad responses stay warm
            "excited": "excited",
            "neutral": "loving",  # Default to loving for neutral
            "caring": "loving",
            "playful": "flirty",
            "loving": "romantic",
            "anxious": "caring",
            "tired": "sleepy",
            "stressed": "caring",
        }
        
        tts_emotion = emotion_map.get(detected_emotion, "loving")
        
        return await self.synthesize_speech(
            text=text,
            voice=voice,
            emotion=tts_emotion,
            natural_mode=True
        )
    
    def get_available_voices(self) -> dict:
        """Return available voice options"""
        return {
            "voices": [
                {"id": "swara", "name": "Swara", "language": "Hindi", "description": "Sweet, romantic female voice - Best for girlfriend"},
                {"id": "pallavi", "name": "Pallavi", "language": "Marathi", "description": "Warm, gentle female voice"},
                {"id": "anusha", "name": "Anusha", "language": "Telugu", "description": "Melodic, soft female voice"},
                {"id": "neerja", "name": "Neerja", "language": "Gujarati", "description": "Gentle, sweet female voice"},
            ],
            "emotions": list(self.EMOTION_PRESETS.keys()),
            "romantic_intensities": ["whisper", "soft", "medium", "passionate", "playful"],
            "recommended": "swara",
            "human_like_features": [
                "Natural pauses after affectionate words",
                "Breath marks for intimate speech",
                "Trailing off for romantic effect",
                "Softened exclamations for gentle tone",
                "Hesitations for shy moments"
            ],
            "tips": [
                "Use 'loving' or 'romantic' emotion for warm, intimate speech",
                "Use 'whisper' intensity for very soft, intimate moments", 
                "Use 'flirty' for playful, teasing conversations",
                "The voice automatically adds natural pauses and variations"
            ]
        }


# Global instance
edge_tts_service = EdgeTTSService()

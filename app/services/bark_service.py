"""
Bark TTS Service - FREE Expressive Voice with Emotions
By Suno AI - Generates highly realistic speech with emotions, laughter, sighs, etc.

Features:
- Emotional expressions: [laughter], [sighs], [gasps]
- Multiple speaker presets with different tones
- Supports Hindi and many languages
- Can express love, caring, flirty emotions naturally
"""
import os
import numpy as np
import re
from io import BytesIO
import scipy.io.wavfile as wavfile

# Disable GPU if not available to avoid errors
os.environ["SUNO_OFFLOAD_CPU"] = "True"
os.environ["SUNO_USE_SMALL_MODELS"] = "True"  # Use smaller models for speed


class BarkService:
    """
    Bark TTS - Ultra expressive voice synthesis
    
    Special tags for emotions:
    - [laughter] - laughing
    - [laughs] - short laugh
    - [sighs] - sighing
    - [gasps] - gasping
    - [clears throat] - throat clear
    - ♪ text ♪ - singing
    - ... - hesitation/pause
    - CAPS - emphasis
    """
    
    # Speaker presets - different voice tones
    SPEAKERS = {
        # Female voices - romantic/caring
        "romantic_female": "v2/hi_speaker_1",    # Hindi female warm
        "caring_female": "v2/hi_speaker_3",      # Hindi female soft
        "flirty_female": "v2/hi_speaker_5",      # Hindi female playful
        "shy_female": "v2/hi_speaker_7",         # Hindi female gentle
        
        # English with emotion
        "loving_en": "v2/en_speaker_9",          # English warm female
        "playful_en": "v2/en_speaker_1",         # English energetic
        
        # Default
        "default": "v2/hi_speaker_1"
    }
    
    # Emotion to speaker and text modifications
    EMOTION_CONFIG = {
        "romantic": {
            "speaker": "romantic_female",
            "add_prefix": "",
            "add_suffix": "...",
            "text_mods": {"you": "youu", "love": "looove", "miss": "miiss"}
        },
        "loving": {
            "speaker": "caring_female",
            "add_prefix": "[sighs] ",
            "add_suffix": "...",
            "text_mods": {"you": "youu", "so": "sooo"}
        },
        "caring": {
            "speaker": "caring_female",
            "add_prefix": "",
            "add_suffix": "",
            "text_mods": {}
        },
        "flirty": {
            "speaker": "flirty_female",
            "add_prefix": "[laughs] ",
            "add_suffix": "...",
            "text_mods": {"no": "nooo", "yes": "yesss"}
        },
        "playful": {
            "speaker": "flirty_female",
            "add_prefix": "[laughs] ",
            "add_suffix": "!",
            "text_mods": {}
        },
        "shy": {
            "speaker": "shy_female",
            "add_prefix": "Um... ",
            "add_suffix": "...",
            "text_mods": {}
        },
        "sad": {
            "speaker": "caring_female",
            "add_prefix": "[sighs] ",
            "add_suffix": "...",
            "text_mods": {}
        },
        "excited": {
            "speaker": "playful_en",
            "add_prefix": "",
            "add_suffix": "!",
            "text_mods": {}
        },
        "neutral": {
            "speaker": "default",
            "add_prefix": "",
            "add_suffix": "",
            "text_mods": {}
        }
    }
    
    def __init__(self):
        self.model_loaded = False
        self.generate_audio = None
        self.preload_models = None
        self.SAMPLE_RATE = None
    
    def _load_model(self):
        """Lazy load Bark models"""
        if not self.model_loaded:
            print("[Bark] Loading models... (first time takes a while)")
            from bark import generate_audio, preload_models, SAMPLE_RATE
            
            # Preload for faster generation
            preload_models()
            
            self.generate_audio = generate_audio
            self.preload_models = preload_models
            self.SAMPLE_RATE = SAMPLE_RATE
            self.model_loaded = True
            print("[Bark] Models loaded!")
    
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
        return emoji_pattern.sub('', text).strip()
    
    def _prepare_text(self, text: str, emotion: str = "romantic") -> str:
        """Prepare text with emotional expressions"""
        
        # Remove emojis
        text = self._remove_emojis(text)
        
        if not text:
            return "Hmm..."
        
        # Get emotion config
        config = self.EMOTION_CONFIG.get(emotion, self.EMOTION_CONFIG["neutral"])
        
        # Apply text modifications
        for word, replacement in config["text_mods"].items():
            text = re.sub(rf'\b{word}\b', replacement, text, flags=re.IGNORECASE)
        
        # Add prefix/suffix
        text = config["add_prefix"] + text
        if not text.endswith(('.', '!', '?', '...')):
            text = text + config["add_suffix"]
        
        # Limit length (Bark works best with shorter text)
        if len(text) > 200:
            text = text[:200] + "..."
        
        return text
    
    async def synthesize_expressive(
        self,
        text: str,
        emotion: str = "romantic"
    ) -> bytes:
        """
        Generate expressive speech with Bark
        
        Args:
            text: Text to speak
            emotion: Emotion for expression
        
        Returns:
            Audio bytes in WAV format
        """
        
        # Load model if needed
        self._load_model()
        
        # Prepare text with emotions
        prepared_text = self._prepare_text(text, emotion)
        
        # Get speaker preset
        config = self.EMOTION_CONFIG.get(emotion, self.EMOTION_CONFIG["neutral"])
        speaker_key = config["speaker"]
        speaker = self.SPEAKERS.get(speaker_key, self.SPEAKERS["default"])
        
        print(f"[Bark] Generating: {prepared_text[:50]}...")
        print(f"[Bark] Speaker: {speaker}, Emotion: {emotion}")
        
        # Generate audio
        audio_array = self.generate_audio(
            prepared_text,
            history_prompt=speaker
        )
        
        # Convert to WAV bytes
        audio_buffer = BytesIO()
        wavfile.write(audio_buffer, self.SAMPLE_RATE, audio_array)
        audio_buffer.seek(0)
        
        return audio_buffer.read()
    
    async def synthesize_romantic(self, text: str, emotion: str = "romantic") -> bytes:
        """Convenience method"""
        return await self.synthesize_expressive(text, emotion)


# Singleton
bark_service = BarkService()

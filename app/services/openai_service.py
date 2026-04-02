import openai
from typing import Optional, List, Dict, Any
from datetime import datetime

from app.config import get_settings
from app.prompts.personas import (
    INDIAN_GF_SYSTEM_PROMPT,
    PROACTIVE_MESSAGE_PROMPT,
    EMOTION_DETECTION_PROMPT
)

settings = get_settings()

# Initialize OpenAI client
client = openai.OpenAI(api_key=settings.openai_api_key)


class OpenAIService:
    def __init__(self):
        self.client = client
        self.model = "gpt-4o"  # or "gpt-4-turbo-preview"
        self.embedding_model = "text-embedding-3-small"
        self.tts_model = "tts-1"
        self.stt_model = "whisper-1"
    
    def _get_time_of_day(self) -> str:
        """Get current time of day in words"""
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return "morning"
        elif 12 <= hour < 17:
            return "afternoon"
        elif 17 <= hour < 21:
            return "evening"
        else:
            return "night"
    
    def _build_system_prompt(self, user_data: dict, memories: List[str] = None) -> str:
        """Build the system prompt with user context"""
        # Format memories nicely
        memory_text = "Nothing specific yet — getting to know each other"
        if memories and len(memories) > 0:
            memory_text = "\n".join([f"- {m}" for m in memories[:5]])
        
        return INDIAN_GF_SYSTEM_PROMPT.format(
            companion_name=user_data.get("companion_name", "Luna"),
            user_name=user_data.get("name", "jaan"),
            time_of_day=self._get_time_of_day(),
            last_mood=user_data.get("last_mood", "neutral"),
            relationship_days=user_data.get("relationship_days", 1),
            memories=memory_text
        )
    
    async def generate_response(
        self,
        user_message: str,
        user_data: dict,
        conversation_history: List[Dict[str, str]] = None,
        memories: List[str] = None
    ) -> Dict[str, Any]:
        """Generate AI girlfriend response"""
        
        system_prompt = self._build_system_prompt(user_data, memories)
        
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add conversation history for context
        if conversation_history:
            for msg in conversation_history[-10:]:  # Last 10 messages
                messages.append({
                    "role": "user" if msg["role"] == "user" else "assistant",
                    "content": msg["content"]
                })
        
        # Add current message
        messages.append({"role": "user", "content": user_message})
        
        # Generate response
        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.85,  # Balanced creativity
            max_tokens=300,    # Keep responses concise like real texting
            presence_penalty=0.7,   # Avoid repetition
            frequency_penalty=0.5   # Strongly avoid repeating phrases
        )
        
        ai_response = response.choices[0].message.content
        
        # Detect emotion in AI response
        emotion = await self.detect_emotion(ai_response)
        
        return {
            "response": ai_response,
            "emotion": emotion,
            "tokens_used": response.usage.total_tokens
        }
    
    async def detect_emotion(self, text: str) -> str:
        """Detect emotion in text"""
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",  # Faster for simple task
            messages=[{
                "role": "user",
                "content": EMOTION_DETECTION_PROMPT.format(message=text)
            }],
            temperature=0,
            max_tokens=10
        )
        
        emotion = response.choices[0].message.content.strip().lower()
        
        valid_emotions = ["happy", "sad", "stressed", "tired", "excited", 
                         "anxious", "angry", "neutral", "caring", "playful"]
        
        return emotion if emotion in valid_emotions else "neutral"
    
    async def generate_proactive_message(
        self,
        trigger_type: str,
        user_data: dict,
        context: dict = None
    ) -> Dict[str, Any]:
        """Generate a proactive message based on trigger"""
        
        prompt = PROACTIVE_MESSAGE_PROMPT.format(
            companion_name=user_data.get("companion_name", "Luna"),
            trigger_type=trigger_type,
            current_time=datetime.now().strftime("%H:%M"),
            last_mood=context.get("last_mood", "neutral") if context else "neutral",
            hours_inactive=context.get("hours_inactive", 0) if context else 0,
            last_topic=context.get("last_topic", "nothing specific") if context else "nothing specific",
            special_context=context.get("special", "none") if context else "none"
        )
        
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.9,
            max_tokens=150
        )
        
        message = response.choices[0].message.content.strip()
        emotion = await self.detect_emotion(message)
        
        return {
            "message": message,
            "emotion": emotion,
            "trigger": trigger_type
        }
    
    async def create_embedding(self, text: str) -> List[float]:
        """Create embedding for text (for memory search)"""
        response = self.client.embeddings.create(
            model=self.embedding_model,
            input=text
        )
        return response.data[0].embedding
    
    async def transcribe_audio(self, audio_file) -> Dict[str, Any]:
        """Transcribe audio using Whisper"""
        response = self.client.audio.transcriptions.create(
            model=self.stt_model,
            file=audio_file,
            language="en"  # Can also detect Hindi
        )
        
        return {
            "transcription": response.text,
            "language": "en"
        }
    
    async def synthesize_speech(
        self,
        text: str,
        voice: str = "nova",  # nova is best for romantic female
        speed: float = 0.95,  # Slightly slower for romantic feel
        model: str = "tts-1-hd"  # HD quality for better voice
    ) -> bytes:
        """
        Convert text to natural speech using OpenAI TTS
        
        Best voices for romantic Indian GF:
        - nova: Warm, expressive female - BEST for romantic
        - shimmer: Soft, gentle female - good for intimate
        - alloy: Neutral, clear - good for mixed content
        
        OpenAI TTS handles Hinglish naturally!
        """
        # Clean text - remove emojis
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
            u"\u2640-\u2642"
            u"\u2600-\u2B55"
            u"\u200d"
            u"\ufe0f"
            "]+",
            flags=re.UNICODE
        )
        clean_text = emoji_pattern.sub('', text).strip()
        
        if not clean_text:
            clean_text = "Hmm..."
        
        response = self.client.audio.speech.create(
            model=model,  # tts-1-hd for better quality
            voice=voice,  # nova, shimmer, alloy, echo, fable, onyx
            input=clean_text,
            speed=speed  # 0.25 to 4.0, lower = slower/romantic
        )
        
        return response.content
    
    def _make_speech_natural(self, text: str, emotion: str = "neutral") -> str:
        """
        Advanced text preprocessing for ultra-realistic TTS.
        Uses voice_config.py for comprehensive word/phrase mappings.
        Includes Hindi/Hinglish pronunciation fixes.
        """
        import re
        from app.services.voice_config import (
            STRETCH_WORDS, PET_NAMES, GREETINGS, 
            PAUSE_CONNECTORS, HINDI_PRONUNCIATION,
            get_text_modifications
        )
        
        processed = text
        
        # 0. Remove emojis first
        emoji_pattern = re.compile(
            "["
            u"\U0001F600-\U0001F64F"
            u"\U0001F300-\U0001F5FF"
            u"\U0001F680-\U0001F6FF"
            u"\U0001F1E0-\U0001F1FF"
            u"\U00002702-\U000027B0"
            u"\U000024C2-\U0001F251"
            u"\U0001f926-\U0001f937"
            u"\u2640-\u2642"
            u"\u2600-\u2B55"
            u"\u200d"
            u"\ufe0f"
            "]+",
            flags=re.UNICODE
        )
        processed = emoji_pattern.sub('', processed).strip()
        
        if not processed:
            return "Hmm..."
        
        # 1. FIX HINDI/HINGLISH PRONUNCIATION FIRST (most important!)
        # Convert Hindi words to phonetic English that TTS pronounces correctly
        for pattern, phonetic in HINDI_PRONUNCIATION.items():
            processed = re.sub(pattern, phonetic, processed, flags=re.IGNORECASE)
        
        # 2. Stretch emotional words using config
        for pattern, replacement in STRETCH_WORDS.items():
            processed = re.sub(pattern, replacement, processed)
        
        # 3. Add natural pauses after pet names
        for name in PET_NAMES:
            processed = re.sub(
                rf'\b({name})\b(?![,.\?!])',
                r'\1,',
                processed,
                flags=re.IGNORECASE
            )
        
        # 4. Add thoughtful pauses at natural breakpoints using config
        if len(processed) > 50:
            for pattern, replacement in PAUSE_CONNECTORS.items():
                processed = re.sub(pattern, replacement, processed, count=1)
        
        # 5. Add gentle pause before questions
        processed = re.sub(r'(\w)\?', r'\1 ?', processed)
        
        # 6. Soften exclamations (too many ! sounds robotic)
        processed = re.sub(r'!{2,}', '!', processed)
        
        # 7. Add breathing pause after greetings using config
        for greeting in GREETINGS:
            processed = re.sub(
                rf'^({greeting})(?![,.])\s*',
                r'\1, ',
                processed
            )
        
        # 8. Emotion-specific natural enhancements using config
        mods = get_text_modifications(emotion)
        
        if mods.get('add_trailing') or emotion in ['loving', 'romantic', 'caring']:
            # Softer endings with trailing voice
            processed = re.sub(r'\.(\s|$)', r'...\1', processed)
        
        if mods.get('stretch_you') or emotion in ['loving', 'romantic']:
            # Add warmth to "you"
            processed = re.sub(r'\byou\b', 'youu', processed, count=2)
            
        if emotion in ['excited', 'happy']:
            # Energetic but not robotic - speed handles this
            pass
            
        if emotion in ['sad', 'missing']:
            # More pauses, trailing thoughts
            if not mods.get('add_trailing'):
                processed = re.sub(r'\.(\s|$)', r'...\1', processed)
            
        if mods.get('stretch_teasing') or emotion == 'playful':
            # Teasing tone - slight stretches
            processed = re.sub(r'\b([Nn]o)\b', r'Nooo', processed, count=1)
            processed = re.sub(r'\b([Yy]es)\b', r'Yesss', processed, count=1)
            
        if mods.get('add_hesitation') or emotion == 'shy':
            # Hesitant start
            if not processed.startswith(('Um', 'Uh', 'Well', 'Hmm')):
                processed = 'Um, ' + processed
        
        # 9. Clean up multiple punctuation
        processed = re.sub(r'\.{4,}', '...', processed)
        processed = re.sub(r',{2,}', ',', processed)
        processed = re.sub(r'\s{2,}', ' ', processed)
        processed = re.sub(r'\s+([,.\?!])', r'\1', processed)
        
        return processed.strip()
    
    async def synthesize_romantic(
        self,
        text: str,
        emotion: str = "loving",
        voice: str = "nova"
    ) -> bytes:
        """
        Ultra-realistic romantic voice synthesis using voice_config.py
        
        Features:
        - Hindi phonetic correction for native pronunciation
        - Emotion-locked: Same tone throughout the sentence
        - Research-based word stretching and pauses
        - Optimized speed per emotion
        - Smart voice selection (nova vs shimmer)
        """
        from app.services.voice_config import (
            EMOTION_SETTINGS, get_voice_settings, 
            should_use_shimmer, get_speed_adjustment
        )
        from app.services.hindi_phonetic import hindi_corrector
        
        # FIRST: Fix Hindi pronunciation for OpenAI TTS
        # This converts Hindi words to phonetic English that OpenAI pronounces correctly
        text = hindi_corrector.convert_to_phonetic(text)
        text = hindi_corrector.add_emotion_markers(text, emotion)
        
        print(f"[OpenAI TTS] Phonetic text: {text[:100]}...")
        
        # Get settings from config
        settings = get_voice_settings(emotion)
        base_speed = settings["speed"]
        
        # Adjust speed based on text length
        speed = get_speed_adjustment(len(text), base_speed)
        
        # Smart voice selection
        if should_use_shimmer(emotion, text):
            selected_voice = "shimmer"
        else:
            selected_voice = settings["voice"]
        
        # Process text for natural speech patterns
        natural_text = self._make_speech_natural(text, emotion)
        
        return await self.synthesize_speech(
            text=natural_text,
            voice=selected_voice,
            speed=speed,
            model="tts-1-hd"
        )
    
    async def summarize_conversation(self, messages: List[Dict[str, str]]) -> str:
        """Summarize a conversation for memory storage"""
        conversation_text = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in messages
        ])
        
        response = self.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{
                "role": "user",
                "content": f"Summarize this conversation in 2-3 sentences, focusing on key topics, emotions, and any important information shared:\n\n{conversation_text}"
            }],
            temperature=0.3,
            max_tokens=150
        )
        
        return response.choices[0].message.content


# Singleton instance
openai_service = OpenAIService()

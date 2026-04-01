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
        Preprocess text to make TTS sound more human-like:
        - Add natural pauses with commas and ellipsis
        - Stretch emotional words (like "Oyeee" → "Oyeeee")
        - Add breathing pauses after pet names
        - Make exclamations more expressive
        """
        import re
        
        processed = text
        
        # 1. Stretch excited/emotional words (repeat vowels)
        # Words like "Oye", "Hey", "Aww", "Ohh", etc.
        stretch_words = {
            r'\b[Oo]ye\b': 'Oyeee',
            r'\b[Hh]ey\b': 'Heyyy',
            r'\b[Aa]ww\b': 'Awww',
            r'\b[Oo]hh?\b': 'Ohhh',
            r'\b[Aa]hh?\b': 'Ahhh',
            r'\b[Hh]mm\b': 'Hmmm',
            r'\b[Yy]aaa?r\b': 'Yaaaar',
            r'\b[Nn]aa?\b': 'Naaa',
            r'\b[Hh]aan?\b': 'Haaan',
            r'\b[Ss]uno\b': 'Sunoo',
            r'\b[Aa]ccha\b': 'Acchaa',
            r'\b[Kk]ya\b': 'Kyaaa',
            r'\b[Ww]ow\b': 'Wowww',
            r'\b[Ss]o\s': 'Sooo ',
        }
        
        for pattern, replacement in stretch_words.items():
            processed = re.sub(pattern, replacement, processed)
        
        # 2. Add pauses after pet names (comma + space makes TTS pause)
        pet_names = ['jaan', 'baby', 'babu', 'jaanu', 'sweetheart', 'love', 
                     'darling', 'honey', 'shona', 'raja', 'meri jaan']
        for name in pet_names:
            # Add pause after pet name if not already followed by punctuation
            processed = re.sub(
                rf'\b({name})\b(?![,.\?!])',
                r'\1,',
                processed,
                flags=re.IGNORECASE
            )
        
        # 3. Add breathing pauses (ellipsis) for longer sentences
        # Break at natural points: after "and", "but", "so", before "because"
        connectors = {
            r'\s+and\s+': '... and ',
            r'\s+but\s+': '... but ',
            r'\s+because\s+': '... because ',
            r'\s+though\s+': '... though ',
            r'\s+lekin\s+': '... lekin ',
            r'\s+aur\s+': '... aur ',
            r'\s+kyunki\s+': '... kyunki ',
        }
        
        # Only add breaks if sentence is long enough
        if len(processed) > 60:
            for pattern, replacement in connectors.items():
                processed = re.sub(pattern, replacement, processed, count=1)
        
        # 4. Make questions more expressive (add slight pause before ?)
        processed = re.sub(r'(\w)\?', r'\1...?', processed)
        
        # 5. Add pause after greetings
        greetings = ['Hi', 'Hello', 'Hey', 'Hii', 'Heyyy']
        for greeting in greetings:
            processed = re.sub(
                rf'^({greeting})(?![,.])\s',
                r'\1... ',
                processed
            )
        
        # 6. Emotion-specific enhancements
        if emotion in ['loving', 'romantic', 'caring']:
            # Softer, more drawn out endings
            processed = re.sub(r'(\w)\.(\s|$)', r'\1...\2', processed)
        
        elif emotion in ['excited', 'happy', 'playful']:
            # More energetic - multiple exclamations
            processed = re.sub(r'!+', '!!', processed)
        
        elif emotion == 'shy':
            # More hesitation
            processed = re.sub(r'^(\w)', r'Umm... \1', processed, count=1)
        
        # 7. Clean up excessive punctuation
        processed = re.sub(r'\.{4,}', '...', processed)
        processed = re.sub(r',{2,}', ',', processed)
        processed = re.sub(r'\s{2,}', ' ', processed)
        
        return processed.strip()
    
    async def synthesize_romantic(
        self,
        text: str,
        emotion: str = "loving",
        voice: str = "nova"
    ) -> bytes:
        """
        Synthesize with romantic presets and natural speech patterns
        
        Emotions affect speed and natural pauses:
        - loving/romantic: slower with soft endings
        - flirty/playful: normal with energy
        - excited: faster with emphasis
        - sad/caring: slower with pauses
        - whispering: very slow, intimate
        """
        emotion_speeds = {
            "loving": 0.88,      # Slower, more intimate
            "romantic": 0.85,   # Even slower for romantic
            "flirty": 0.95,
            "caring": 0.88,
            "whispering": 0.80,  # Very slow, soft
            "excited": 1.05,
            "happy": 1.0,
            "sad": 0.82,
            "playful": 0.95,
            "shy": 0.85,
            "neutral": 0.92,
        }
        
        # Voice selection based on emotion
        emotion_voices = {
            "loving": "nova",      # Warm, expressive
            "romantic": "nova",
            "whispering": "shimmer",  # Softer, gentler
            "caring": "nova",
            "shy": "shimmer",
            "sad": "shimmer",
            "default": "nova"
        }
        
        speed = emotion_speeds.get(emotion, 0.92)
        selected_voice = emotion_voices.get(emotion, voice)
        
        # Make the text sound more natural with pauses and stretching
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

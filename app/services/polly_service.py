"""
AWS Polly TTS Service - Native Hindi Support
Uses Kajal (Neural) voice for natural Hindi speech
"""
import boto3
import re
from app.config import get_settings

settings = get_settings()


class PollyService:
    """AWS Polly TTS with native Hindi support - Warm & Emotional"""
    
    # Hindi Neural voices
    VOICES = {
        "kajal": {
            "voice_id": "Kajal",
            "engine": "neural",
            "language": "hi-IN"
        },
        "aditi": {
            "voice_id": "Aditi",
            "engine": "standard",
            "language": "hi-IN"
        }
    }
    
    # Emotion settings - adjusted for warmth and expression
    EMOTION_SETTINGS = {
        "romantic": {"rate": "90%", "pitch": "+10%"},
        "flirty": {"rate": "95%", "pitch": "+15%"},
        "caring": {"rate": "85%", "pitch": "+8%"},
        "playful": {"rate": "100%", "pitch": "+12%"},
        "sad": {"rate": "80%", "pitch": "-5%"},
        "excited": {"rate": "105%", "pitch": "+18%"},
        "shy": {"rate": "82%", "pitch": "+12%"},
        "loving": {"rate": "88%", "pitch": "+10%"},
        "whispering": {"rate": "80%", "pitch": "+5%"},
        "neutral": {"rate": "95%", "pitch": "+5%"}
    }
    
    # Pet names for pauses
    PET_NAMES = [
        "baby", "jaan", "jaanu", "sweetheart", "darling", "love", 
        "babu", "shona", "honey", "dear", "janeman", "cutie", "sweetie"
    ]
    
    def __init__(self):
        self.client = boto3.client(
            'polly',
            aws_access_key_id=settings.aws_access_key_id,
            aws_secret_access_key=settings.aws_secret_access_key,
            region_name=settings.aws_region
        )
    
    def _clean_text(self, text: str) -> str:
        """Remove emojis and clean text for TTS"""
        
        # Remove ALL emojis using comprehensive pattern
        emoji_pattern = re.compile(
            "["
            "\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map
            "\U0001F700-\U0001F77F"  # alchemical
            "\U0001F780-\U0001F7FF"  # geometric
            "\U0001F800-\U0001F8FF"  # arrows
            "\U0001F900-\U0001F9FF"  # supplemental
            "\U0001FA00-\U0001FA6F"  # chess
            "\U0001FA70-\U0001FAFF"  # extended-A
            "\U00002702-\U000027B0"  # dingbats
            "\U000024C2-\U0001F251"  # enclosed
            "\U0001F1E0-\U0001F1FF"  # flags
            "\U00002300-\U000023FF"  # technical
            "\U00002600-\U000026FF"  # misc symbols
            "\U00002700-\U000027BF"  # dingbats
            "\U0000FE00-\U0000FE0F"  # variation
            "\U0001F000-\U0001F02F"  # mahjong
            "\U0001F0A0-\U0001F0FF"  # cards
            "\U0000200D"            # zero width joiner
            "\U00002640-\U00002642" # gender symbols
            "\U0000231A-\U0000231B" # watch/hourglass
            "\U000023E9-\U000023F3" # media controls
            "\U000023F8-\U000023FA" # more media
            "\U000025AA-\U000025AB" # squares
            "\U000025B6"            # play
            "\U000025C0"            # reverse
            "\U000025FB-\U000025FE" # squares
            "\U00002614-\U00002615" # umbrella/coffee
            "\U00002648-\U00002653" # zodiac
            "\U0000267F"            # wheelchair
            "\U00002693"            # anchor
            "\U000026A1"            # lightning
            "\U000026AA-\U000026AB" # circles
            "\U000026BD-\U000026BE" # sports
            "\U000026C4-\U000026C5" # snowman/sun
            "\U000026CE"            # ophiuchus
            "\U000026D4"            # no entry
            "\U000026EA"            # church
            "\U000026F2-\U000026F3" # fountain/golf
            "\U000026F5"            # sailboat
            "\U000026FA"            # tent
            "\U000026FD"            # fuel
            "\U00002702"            # scissors
            "\U00002705"            # check
            "\U00002708-\U0000270D" # airplane etc
            "\U0000270F"            # pencil
            "\U00002712"            # black nib
            "\U00002714"            # check mark
            "\U00002716"            # x mark
            "\U0000271D"            # cross
            "\U00002721"            # star of david
            "\U00002728"            # sparkles
            "\U00002733-\U00002734" # eight spoked
            "\U00002744"            # snowflake
            "\U00002747"            # sparkle
            "\U0000274C"            # cross mark
            "\U0000274E"            # cross mark
            "\U00002753-\U00002755" # question marks
            "\U00002757"            # exclamation
            "\U00002763-\U00002764" # heart exclamation
            "\U00002795-\U00002797" # plus minus divide
            "\U000027A1"            # arrow right
            "\U000027B0"            # curly loop
            "\U000027BF"            # double curly
            "\U00002934-\U00002935" # arrows
            "\U00002B05-\U00002B07" # arrows
            "\U00002B1B-\U00002B1C" # squares
            "\U00002B50"            # star
            "\U00002B55"            # circle
            "\U00003030"            # wavy dash
            "\U0000303D"            # part alternation
            "\U00003297"            # circled ideograph
            "\U00003299"            # circled ideograph
            "]+",
            flags=re.UNICODE
        )
        
        text = emoji_pattern.sub('', text)
        
        # Also remove common emoji text representations
        text = re.sub(r':\)|:\(|:D|:P|;\)|<3|:heart:|:smile:|:laughing:|:wink:', '', text)
        
        # Clean up multiple spaces
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def _build_ssml(self, text: str, emotion: str = "romantic") -> str:
        """Build SSML with emotion - using only supported tags for Kajal Neural"""
        
        # Clean text first (remove emojis)
        text = self._clean_text(text)
        
        if not text:
            text = "hmm"
        
        # Get emotion settings
        emo = self.EMOTION_SETTINGS.get(emotion, self.EMOTION_SETTINGS["romantic"])
        
        # Add natural pauses
        text = self._add_pauses(text)
        
        # Simple SSML - only use prosody which is supported
        ssml = f'<speak><prosody rate="{emo["rate"]}" pitch="{emo["pitch"]}">{text}</prosody></speak>'
        
        return ssml
    
    def _add_pauses(self, text: str) -> str:
        """Add natural pauses for emotional speech"""
        
        # Pause after greetings
        greetings = ["heyy", "hey", "hi", "hello", "haan", "hmm", "aww", "ohh", "arey", "arre"]
        for greet in greetings:
            text = re.sub(
                rf'(?i)^({greet})([!\s,])',
                rf'\1<break time="400ms"/>\2',
                text
            )
        
        # Pause after pet names
        for name in self.PET_NAMES:
            text = re.sub(
                rf'(?i)\b({name})([,!\s])',
                rf'\1<break time="300ms"/>\2',
                text
            )
        
        # Pause after Hindi connectors
        connectors = ["aur", "lekin", "par", "toh", "phir", "matlab", "yani", "waise", "suno", "dekho", "accha"]
        for word in connectors:
            text = re.sub(
                rf'(?i)\s({word})([,\s])',
                rf' <break time="250ms"/>\1\2',
                text
            )
        
        # Punctuation pauses
        text = re.sub(r'\.\s+', '. <break time="500ms"/> ', text)
        text = re.sub(r'\?\s+', '? <break time="450ms"/> ', text)
        text = re.sub(r'!\s+', '! <break time="400ms"/> ', text)
        text = re.sub(r',\s+', ', <break time="200ms"/> ', text)
        text = text.replace('...', '<break time="600ms"/>')
        
        return text
    
    async def synthesize_hindi(
        self,
        text: str,
        emotion: str = "romantic",
        voice: str = "kajal"
    ) -> bytes:
        """Synthesize Hindi text to speech"""
        
        voice_config = self.VOICES.get(voice, self.VOICES["kajal"])
        
        # Build SSML
        ssml_text = self._build_ssml(text, emotion)
        
        print(f"[Polly] Original: {text[:100]}...")
        print(f"[Polly] Emotion: {emotion}, Voice: {voice}")
        print(f"[Polly] SSML: {ssml_text[:200]}...")
        
        try:
            response = self.client.synthesize_speech(
                Engine=voice_config["engine"],
                LanguageCode=voice_config["language"],
                OutputFormat="mp3",
                SampleRate="24000",
                Text=ssml_text,
                TextType="ssml",
                VoiceId=voice_config["voice_id"]
            )
            
            if "AudioStream" in response:
                print("[Polly] Success with SSML")
                return response["AudioStream"].read()
            else:
                raise Exception("No audio stream")
                
        except Exception as e:
            print(f"[Polly] SSML Error: {e}")
            # Fallback: clean text without SSML
            clean = self._clean_text(text)
            print(f"[Polly] Fallback with clean text: {clean}")
            try:
                response = self.client.synthesize_speech(
                    Engine=voice_config["engine"],
                    LanguageCode=voice_config["language"],
                    OutputFormat="mp3",
                    SampleRate="24000",
                    Text=clean,
                    TextType="text",
                    VoiceId=voice_config["voice_id"]
                )
                if "AudioStream" in response:
                    print("[Polly] Fallback Success")
                    return response["AudioStream"].read()
            except Exception as e2:
                print(f"[Polly] Fallback Error: {e2}")
                raise e2
    
    async def synthesize_romantic(self, text: str, emotion: str = "romantic") -> bytes:
        """Convenience method for romantic speech"""
        return await self.synthesize_hindi(text, emotion=emotion, voice="kajal")


# Singleton
polly_service = PollyService()

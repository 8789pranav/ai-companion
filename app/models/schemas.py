from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
from enum import Enum


# === Enums ===

class PersonaMode(str, Enum):
    GIRLFRIEND = "girlfriend"
    BOYFRIEND = "boyfriend"
    BEST_FRIEND = "best_friend"


class EmotionType(str, Enum):
    HAPPY = "happy"
    SAD = "sad"
    STRESSED = "stressed"
    TIRED = "tired"
    EXCITED = "excited"
    ANXIOUS = "anxious"
    ANGRY = "angry"
    NEUTRAL = "neutral"
    CARING = "caring"
    PLAYFUL = "playful"


class ProactiveTrigger(str, Enum):
    MORNING_GREETING = "morning_greeting"
    AFTERNOON_CHECKIN = "afternoon_checkin"
    EVENING_WINDOWN = "evening_winddown"
    GOODNIGHT = "goodnight"
    INACTIVITY = "inactivity"
    MOOD_FOLLOWUP = "mood_followup"
    FOOD_REMINDER = "food_reminder"
    RANDOM_LOVE = "random_love"
    FESTIVAL = "festival"
    CELEBRATION = "celebration"


# === Auth Schemas ===

class UserRegister(BaseModel):
    email: EmailStr
    password: str
    name: str
    companion_name: str = "Luna"
    persona_mode: PersonaMode = PersonaMode.GIRLFRIEND


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    expires_in: int


# === User Schemas ===

class UserPreferences(BaseModel):
    pet_names: List[str] = ["jaan", "baby"]
    likes: List[str] = []
    dislikes: List[str] = []
    interests: List[str] = []
    boundaries: List[str] = []


class ImportantDate(BaseModel):
    label: str
    date: str  # YYYY-MM-DD
    description: Optional[str] = None


class UserProfile(BaseModel):
    id: str
    email: str
    name: str
    companion_name: str
    persona_mode: PersonaMode
    voice_id: str = "alloy"
    preferences: UserPreferences
    important_dates: List[ImportantDate] = []
    timezone: str = "Asia/Kolkata"
    created_at: datetime
    updated_at: datetime


class UserProfileUpdate(BaseModel):
    name: Optional[str] = None
    companion_name: Optional[str] = None
    persona_mode: Optional[PersonaMode] = None
    voice_id: Optional[str] = None
    timezone: Optional[str] = None


class PreferencesUpdate(BaseModel):
    pet_names: Optional[List[str]] = None
    likes: Optional[List[str]] = None
    dislikes: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    boundaries: Optional[List[str]] = None


# === Chat Schemas ===

class ChatMessage(BaseModel):
    message: str
    context: Optional[Dict[str, Any]] = None


class ChatResponse(BaseModel):
    message_id: str
    response: str
    emotion: EmotionType
    persona: PersonaMode
    timestamp: datetime
    metadata: Optional[Dict[str, Any]] = None


class ConversationMessage(BaseModel):
    id: str
    role: str  # "user" or "ai"
    content: str
    emotion: Optional[EmotionType] = None
    timestamp: datetime


class ChatHistory(BaseModel):
    messages: List[ConversationMessage]
    total: int
    has_more: bool


# === Voice Schemas ===

class VoiceSynthesizeRequest(BaseModel):
    text: str
    emotion: EmotionType = EmotionType.NEUTRAL
    voice_id: str = "alloy"  # OpenAI voices: alloy, echo, fable, onyx, nova, shimmer
    speed: float = 1.0


class TranscriptionResponse(BaseModel):
    transcription: str
    confidence: float
    language: str


# === Memory Schemas ===

class MemoryEntry(BaseModel):
    id: str
    content: str
    memory_type: str  # episodic, preference, fact
    emotion: Optional[EmotionType] = None
    relevance_score: Optional[float] = None
    timestamp: datetime


class MemorySearchRequest(BaseModel):
    query: str
    limit: int = 5


class MemorySearchResponse(BaseModel):
    memories: List[MemoryEntry]


# === Proactive Schemas ===

class ProactiveSettings(BaseModel):
    enabled: bool = True
    frequency: str = "medium"  # low, medium, high
    morning_greeting: bool = True
    food_reminders: bool = True
    evening_checkin: bool = True
    goodnight_messages: bool = True
    random_messages_per_day: int = 3
    inactivity_threshold_hours: int = 4
    quiet_hours_start: str = "23:00"
    quiet_hours_end: str = "07:00"


class ProactiveMessage(BaseModel):
    id: str
    message: str
    emotion: EmotionType
    trigger: ProactiveTrigger
    scheduled_at: datetime
    sent: bool = False


class GenerateProactiveRequest(BaseModel):
    trigger_type: ProactiveTrigger
    context: Optional[Dict[str, Any]] = None


# === Notification Schemas ===

class NotificationPayload(BaseModel):
    title: str
    body: str
    data: Dict[str, Any]


class FCMTokenRegister(BaseModel):
    fcm_token: str
    device_type: str = "android"  # android, ios, web

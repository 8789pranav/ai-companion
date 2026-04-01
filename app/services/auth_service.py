"""
Direct Authentication Service - Bypasses Supabase Auth
Uses JWT tokens with direct database storage for testing
"""

import hashlib
import secrets
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
from jose import jwt, JWTError

from app.config import get_settings

settings = get_settings()

# In-memory storage for testing (replace with DB in production)
_users_db: Dict[str, Dict[str, Any]] = {}
_sessions_db: Dict[str, Dict[str, Any]] = {}
_profiles_db: Dict[str, Dict[str, Any]] = {}
_conversations_db: Dict[str, Dict[str, Any]] = {}
_messages_db: Dict[str, List[Dict[str, Any]]] = {}
_memories_db: Dict[str, List[Dict[str, Any]]] = {}
_moods_db: Dict[str, List[Dict[str, Any]]] = {}

# Pre-seed a test user so you can always login
_TEST_USER_ID = "test-user-123"
_users_db[_TEST_USER_ID] = {
    "id": _TEST_USER_ID,
    "email": "test@test.com",
    "password_hash": hashlib.sha256(f"test123ai_companion_salt_2024".encode()).hexdigest(),
    "created_at": "2024-01-01T00:00:00"
}
_profiles_db[_TEST_USER_ID] = {
    "id": _TEST_USER_ID,
    "email": "test@test.com",
    "name": "Test User",
    "companion_name": "Luna",
    "preferences": {"pet_names": ["jaan", "baby"], "language": "hinglish"},
    "last_mood": "neutral",
    "relationship_days": 1,
    "timezone": "Asia/Kolkata"
}


def hash_password(password: str) -> str:
    """Hash password using SHA256 with salt"""
    salt = "ai_companion_salt_2024"  # In production, use unique salt per user
    return hashlib.sha256(f"{password}{salt}".encode()).hexdigest()


def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return hash_password(password) == hashed


def create_access_token(user_id: str, email: str, expires_delta: timedelta = None) -> str:
    """Create JWT access token"""
    if expires_delta is None:
        expires_delta = timedelta(hours=settings.jwt_expiration_hours)
    
    expire = datetime.utcnow() + expires_delta
    
    payload = {
        "sub": user_id,
        "email": email,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "access"
    }
    
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def create_refresh_token(user_id: str) -> str:
    """Create refresh token"""
    expire = datetime.utcnow() + timedelta(days=30)
    
    payload = {
        "sub": user_id,
        "exp": expire,
        "iat": datetime.utcnow(),
        "type": "refresh",
        "jti": secrets.token_hex(16)
    }
    
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def decode_token(token: str) -> Optional[Dict]:
    """Decode and verify JWT token"""
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        return payload
    except JWTError:
        return None


class DirectAuthService:
    """Direct authentication without Supabase Auth"""
    
    async def register_user(self, email: str, password: str) -> Dict:
        """Register a new user directly"""
        # Check if email already exists
        for user in _users_db.values():
            if user["email"].lower() == email.lower():
                raise Exception("Email already registered")
        
        # Create new user
        user_id = str(uuid.uuid4())
        hashed_password = hash_password(password)
        
        user_data = {
            "id": user_id,
            "email": email.lower(),
            "password_hash": hashed_password,
            "created_at": datetime.utcnow().isoformat()
        }
        
        _users_db[user_id] = user_data
        
        # Create tokens
        access_token = create_access_token(user_id, email)
        refresh_token = create_refresh_token(user_id)
        expires_at = datetime.utcnow() + timedelta(hours=settings.jwt_expiration_hours)
        
        # Store session
        _sessions_db[user_id] = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at.timestamp()
        }
        
        return {
            "user": {"id": user_id, "email": email},
            "session": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "expires_at": expires_at.timestamp()
            }
        }
    
    async def login_user(self, email: str, password: str) -> Dict:
        """Login user with email and password"""
        # Find user by email
        user = None
        for u in _users_db.values():
            if u["email"].lower() == email.lower():
                user = u
                break
        
        if not user:
            raise Exception("Invalid email or password")
        
        # Verify password
        if not verify_password(password, user["password_hash"]):
            raise Exception("Invalid email or password")
        
        # Create new tokens
        access_token = create_access_token(user["id"], user["email"])
        refresh_token = create_refresh_token(user["id"])
        expires_at = datetime.utcnow() + timedelta(hours=settings.jwt_expiration_hours)
        
        # Update session
        _sessions_db[user["id"]] = {
            "access_token": access_token,
            "refresh_token": refresh_token,
            "expires_at": expires_at.timestamp()
        }
        
        return {
            "user": {"id": user["id"], "email": user["email"]},
            "session": {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "expires_at": expires_at.timestamp()
            }
        }
    
    async def verify_token(self, token: str) -> Optional[Dict]:
        """Verify JWT token and return user"""
        payload = decode_token(token)
        
        if not payload:
            return None
        
        if payload.get("type") != "access":
            return None
        
        user_id = payload.get("sub")
        
        if user_id not in _users_db:
            return None
        
        return {
            "id": user_id,
            "email": payload.get("email")
        }
    
    async def refresh_session(self, refresh_token: str) -> Dict:
        """Refresh access token using refresh token"""
        payload = decode_token(refresh_token)
        
        if not payload:
            raise Exception("Invalid refresh token")
        
        if payload.get("type") != "refresh":
            raise Exception("Invalid token type")
        
        user_id = payload.get("sub")
        
        if user_id not in _users_db:
            raise Exception("User not found")
        
        user = _users_db[user_id]
        
        # Create new tokens
        new_access_token = create_access_token(user["id"], user["email"])
        new_refresh_token = create_refresh_token(user["id"])
        expires_at = datetime.utcnow() + timedelta(hours=settings.jwt_expiration_hours)
        
        return {
            "user": {"id": user["id"], "email": user["email"]},
            "session": {
                "access_token": new_access_token,
                "refresh_token": new_refresh_token,
                "expires_at": expires_at.timestamp()
            }
        }
    
    async def logout_user(self) -> None:
        """Logout current user (invalidate session)"""
        pass  # For in-memory, just let token expire
    
    def get_all_users(self) -> list:
        """Get all registered users (for debugging)"""
        return [{"id": u["id"], "email": u["email"]} for u in _users_db.values()]
    
    # =========================================
    # PROFILE OPERATIONS (In-Memory)
    # =========================================
    
    async def create_profile(
        self,
        user_id: str,
        email: str,
        name: str,
        companion_name: str = "Luna"
    ) -> Dict:
        """Create user profile"""
        profile = {
            "id": user_id,
            "email": email,
            "name": name,
            "companion_name": companion_name,
            "timezone": "Asia/Kolkata",
            "preferences": {
                "pet_names": ["jaan", "baby"],
                "language": "hinglish",
                "personality_style": "caring_romantic"
            },
            "relationship_started": datetime.utcnow().isoformat(),
            "last_active": datetime.utcnow().isoformat(),
            "created_at": datetime.utcnow().isoformat()
        }
        _profiles_db[user_id] = profile
        return profile
    
    async def get_profile(self, user_id: str) -> Optional[Dict]:
        """Get user profile"""
        return _profiles_db.get(user_id)
    
    async def update_profile(self, user_id: str, updates: Dict) -> Optional[Dict]:
        """Update user profile"""
        if user_id not in _profiles_db:
            return None
        _profiles_db[user_id].update(updates)
        _profiles_db[user_id]["last_active"] = datetime.utcnow().isoformat()
        return _profiles_db[user_id]
    
    # =========================================
    # CONVERSATION OPERATIONS (In-Memory)
    # =========================================
    
    async def create_conversation(self, user_id: str, title: str = None) -> Dict:
        """Create a new conversation"""
        conv_id = str(uuid.uuid4())
        conversation = {
            "id": conv_id,
            "user_id": user_id,
            "title": title or "New Conversation",
            "summary": None,
            "message_count": 0,
            "last_message_at": datetime.utcnow().isoformat(),
            "created_at": datetime.utcnow().isoformat()
        }
        _conversations_db[conv_id] = conversation
        _messages_db[conv_id] = []
        return conversation
    
    async def get_conversation(self, conv_id: str) -> Optional[Dict]:
        """Get conversation by ID"""
        return _conversations_db.get(conv_id)
    
    async def get_user_conversations(self, user_id: str) -> List[Dict]:
        """Get all conversations for a user"""
        return [c for c in _conversations_db.values() if c["user_id"] == user_id]
    
    # =========================================
    # MESSAGE OPERATIONS (In-Memory)
    # =========================================
    
    async def add_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        emotion: str = None
    ) -> Dict:
        """Add message to conversation"""
        msg_id = str(uuid.uuid4())
        message = {
            "id": msg_id,
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
            "emotion": emotion,
            "created_at": datetime.utcnow().isoformat()
        }
        
        if conversation_id not in _messages_db:
            _messages_db[conversation_id] = []
        _messages_db[conversation_id].append(message)
        
        # Update conversation
        if conversation_id in _conversations_db:
            _conversations_db[conversation_id]["message_count"] += 1
            _conversations_db[conversation_id]["last_message_at"] = datetime.utcnow().isoformat()
        
        return message
    
    async def get_messages(self, conversation_id: str, limit: int = 50) -> List[Dict]:
        """Get messages for a conversation"""
        messages = _messages_db.get(conversation_id, [])
        return messages[-limit:] if len(messages) > limit else messages
    
    # =========================================
    # MEMORY OPERATIONS (In-Memory)
    # =========================================
    
    async def add_memory(
        self,
        user_id: str,
        category: str,
        content: str,
        importance: float = 0.5
    ) -> Dict:
        """Add a memory for a user"""
        mem_id = str(uuid.uuid4())
        memory = {
            "id": mem_id,
            "user_id": user_id,
            "category": category,
            "content": content,
            "importance": importance,
            "created_at": datetime.utcnow().isoformat()
        }
        
        if user_id not in _memories_db:
            _memories_db[user_id] = []
        _memories_db[user_id].append(memory)
        return memory
    
    async def get_memories(self, user_id: str, category: str = None) -> List[Dict]:
        """Get memories for a user"""
        memories = _memories_db.get(user_id, [])
        if category:
            memories = [m for m in memories if m["category"] == category]
        return memories
    
    # =========================================
    # MOOD OPERATIONS (In-Memory)
    # =========================================
    
    async def record_mood(self, user_id: str, mood: str, context: str = None) -> Dict:
        """Record user's mood"""
        mood_entry = {
            "id": str(uuid.uuid4()),
            "user_id": user_id,
            "mood": mood,
            "context": context,
            "created_at": datetime.utcnow().isoformat()
        }
        
        if user_id not in _moods_db:
            _moods_db[user_id] = []
        _moods_db[user_id].append(mood_entry)
        return mood_entry
    
    async def get_mood_history(self, user_id: str, limit: int = 10) -> List[Dict]:
        """Get mood history for a user"""
        moods = _moods_db.get(user_id, [])
        return moods[-limit:] if len(moods) > limit else moods


# Singleton instance
direct_auth_service = DirectAuthService()

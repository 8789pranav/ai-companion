"""
Supabase Service - Complete Database Operations
Handles all Supabase interactions for the AI Companion API
"""

from supabase import create_client, Client
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
import json

from app.config import get_settings

settings = get_settings()

# Initialize Supabase client
supabase: Client = create_client(
    settings.supabase_url,
    settings.supabase_service_key
)


class SupabaseService:
    def __init__(self):
        self.client = supabase
    
    # =========================================
    # AUTHENTICATION OPERATIONS
    # =========================================
    
    async def register_user(self, email: str, password: str) -> dict:
        """Register a new user with Supabase Auth"""
        try:
            response = self.client.auth.sign_up({
                "email": email,
                "password": password,
                "options": {
                    "email_redirect_to": None  # Skip email confirmation for now
                }
            })
            
            if response.user:
                # If session is None (email confirmation enabled), auto-login
                if not response.session:
                    # Try to sign in immediately (works if email confirm is disabled)
                    try:
                        login_response = self.client.auth.sign_in_with_password({
                            "email": email,
                            "password": password
                        })
                        if login_response.session:
                            return {
                                "user": {"id": response.user.id, "email": response.user.email},
                                "session": {
                                    "access_token": login_response.session.access_token,
                                    "refresh_token": login_response.session.refresh_token,
                                    "expires_at": login_response.session.expires_at
                                }
                            }
                    except Exception:
                        pass
                    
                    raise Exception("Registration successful but email confirmation required. Please check your email.")
                
                return {
                    "user": {"id": response.user.id, "email": response.user.email},
                    "session": {
                        "access_token": response.session.access_token,
                        "refresh_token": response.session.refresh_token,
                        "expires_at": response.session.expires_at
                    }
                }
            raise Exception("Registration failed")
        except Exception as e:
            error_msg = str(e)
            if "rate limit" in error_msg.lower():
                raise Exception("Too many signup attempts. Please wait a few minutes and try again.")
            elif "already registered" in error_msg.lower() or "already exists" in error_msg.lower():
                raise Exception("This email is already registered. Please login instead.")
            raise
    
    async def login_user(self, email: str, password: str) -> dict:
        """Login user with Supabase Auth"""
        response = self.client.auth.sign_in_with_password({
            "email": email,
            "password": password
        })
        
        if response.user and response.session:
            return {
                "user": {"id": response.user.id, "email": response.user.email},
                "session": {
                    "access_token": response.session.access_token,
                    "refresh_token": response.session.refresh_token,
                    "expires_at": response.session.expires_at
                }
            }
        raise Exception("Invalid credentials")
    
    async def verify_token(self, token: str) -> Optional[dict]:
        """Verify JWT token and return user"""
        try:
            response = self.client.auth.get_user(token)
            if response.user:
                return {"id": response.user.id, "email": response.user.email}
            return None
        except Exception:
            return None
    
    async def refresh_session(self, refresh_token: str) -> dict:
        """Refresh access token using refresh token"""
        response = self.client.auth.refresh_session(refresh_token)
        
        if response.user and response.session:
            return {
                "user": {"id": response.user.id, "email": response.user.email},
                "session": {
                    "access_token": response.session.access_token,
                    "refresh_token": response.session.refresh_token,
                    "expires_at": response.session.expires_at
                }
            }
        raise Exception("Failed to refresh session")
    
    async def logout_user(self) -> None:
        """Logout current user"""
        self.client.auth.sign_out()
    
    # =========================================
    # USER PROFILE OPERATIONS
    # =========================================
    
    async def create_user_profile(
        self,
        user_id: str,
        email: str,
        name: str,
        companion_name: str = "Luna"
    ) -> dict:
        """Create user profile in database"""
        data = {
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
            "relationship_started": datetime.now().isoformat(),
            "last_active": datetime.now().isoformat()
        }
        
        response = self.client.table("user_profiles").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def get_user_profile(self, user_id: str) -> Optional[dict]:
        """Get user profile by ID"""
        try:
            response = self.client.table("user_profiles")\
                .select("*")\
                .eq("id", user_id)\
                .single()\
                .execute()
            return response.data
        except Exception:
            return None
    
    async def get_user(self, user_id: str) -> Optional[dict]:
        """Alias for get_user_profile"""
        return await self.get_user_profile(user_id)
    
    async def update_user_profile(self, user_id: str, data: dict) -> dict:
        """Update user profile"""
        data["updated_at"] = datetime.now().isoformat()
        response = self.client.table("user_profiles")\
            .update(data)\
            .eq("id", user_id)\
            .execute()
        return response.data[0] if response.data else None
    
    async def update_last_active(self, user_id: str) -> None:
        """Update user's last active timestamp"""
        self.client.table("user_profiles")\
            .update({"last_active": datetime.now().isoformat()})\
            .eq("id", user_id)\
            .execute()
    
    async def delete_user_data(self, user_id: str) -> bool:
        """Delete all user data (GDPR compliance)"""
        try:
            # Delete in order due to foreign keys
            self.client.table("messages").delete().eq("conversation_id", 
                self.client.table("conversations").select("id").eq("user_id", user_id)
            ).execute()
            self.client.table("conversations").delete().eq("user_id", user_id).execute()
            self.client.table("memories").delete().eq("user_id", user_id).execute()
            self.client.table("mood_history").delete().eq("user_id", user_id).execute()
            self.client.table("proactive_messages").delete().eq("user_id", user_id).execute()
            self.client.table("proactive_settings").delete().eq("user_id", user_id).execute()
            self.client.table("fcm_tokens").delete().eq("user_id", user_id).execute()
            self.client.table("user_profiles").delete().eq("id", user_id).execute()
            return True
        except Exception:
            return False
    
    # =========================================
    # CONVERSATION OPERATIONS
    # =========================================
    
    async def create_conversation(self, user_id: str, title: str = None) -> dict:
        """Create a new conversation"""
        data = {
            "user_id": user_id,
            "title": title or f"Conversation {datetime.now().strftime('%Y-%m-%d %H:%M')}",
            "message_count": 0,
            "created_at": datetime.now().isoformat()
        }
        response = self.client.table("conversations").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def get_conversation(self, conversation_id: str) -> Optional[dict]:
        """Get conversation by ID"""
        try:
            response = self.client.table("conversations")\
                .select("*")\
                .eq("id", conversation_id)\
                .single()\
                .execute()
            return response.data
        except Exception:
            return None
    
    async def get_user_conversations(self, user_id: str, limit: int = 20) -> List[dict]:
        """Get user's conversations"""
        response = self.client.table("conversations")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("updated_at", desc=True)\
            .limit(limit)\
            .execute()
        return response.data or []
    
    async def delete_conversation(self, conversation_id: str) -> bool:
        """Delete a conversation and its messages"""
        try:
            self.client.table("messages").delete().eq("conversation_id", conversation_id).execute()
            self.client.table("conversations").delete().eq("id", conversation_id).execute()
            return True
        except Exception:
            return False
    
    # =========================================
    # MESSAGE OPERATIONS
    # =========================================
    
    async def save_message(
        self,
        conversation_id: str,
        role: str,
        content: str,
        emotion: str = None,
        metadata: dict = None
    ) -> dict:
        """Save a message to a conversation"""
        data = {
            "conversation_id": conversation_id,
            "role": role,
            "content": content,
            "emotion": emotion,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat()
        }
        response = self.client.table("messages").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def get_conversation_messages(
        self,
        conversation_id: str,
        limit: int = 50,
        before: str = None
    ) -> List[dict]:
        """Get messages for a conversation"""
        query = self.client.table("messages")\
            .select("*")\
            .eq("conversation_id", conversation_id)\
            .order("created_at", desc=True)\
            .limit(limit)
        
        if before:
            query = query.lt("created_at", before)
        
        response = query.execute()
        # Return in chronological order
        return list(reversed(response.data)) if response.data else []
    
    async def get_recent_messages(self, user_id: str, limit: int = 10) -> List[dict]:
        """Get recent messages for a user across all conversations"""
        # Get user's latest conversation
        conversations = await self.get_user_conversations(user_id, limit=1)
        if not conversations:
            return []
        
        return await self.get_conversation_messages(conversations[0]["id"], limit)
    
    async def get_last_user_message(self, user_id: str) -> Optional[dict]:
        """Get the last message sent by the user"""
        conversations = await self.get_user_conversations(user_id, limit=1)
        if not conversations:
            return None
        
        response = self.client.table("messages")\
            .select("*")\
            .eq("conversation_id", conversations[0]["id"])\
            .eq("role", "user")\
            .order("created_at", desc=True)\
            .limit(1)\
            .execute()
        
        return response.data[0] if response.data else None
    
    async def get_total_message_count(self, user_id: str) -> int:
        """Get total message count for a user"""
        conversations = await self.get_user_conversations(user_id, limit=1000)
        total = 0
        for conv in conversations:
            total += conv.get("message_count", 0)
        return total
    
    # =========================================
    # MEMORY OPERATIONS
    # =========================================
    
    async def create_memory(
        self,
        user_id: str,
        memory_type: str,
        content: str,
        embedding: List[float] = None,
        importance: float = 0.5,
        metadata: dict = None
    ) -> dict:
        """Create a new memory"""
        data = {
            "user_id": user_id,
            "memory_type": memory_type,
            "content": content,
            "embedding": embedding,
            "importance": importance,
            "metadata": metadata or {},
            "created_at": datetime.now().isoformat()
        }
        response = self.client.table("memories").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def search_memories(
        self,
        user_id: str,
        query_embedding: List[float],
        limit: int = 5,
        min_importance: float = 0.3
    ) -> List[dict]:
        """Search memories using vector similarity"""
        try:
            response = self.client.rpc(
                "search_memories",
                {
                    "p_user_id": user_id,
                    "p_embedding": query_embedding,
                    "p_limit": limit,
                    "p_min_importance": min_importance
                }
            ).execute()
            return response.data or []
        except Exception:
            # Fallback to simple query if RPC not available
            return await self.get_memories_by_type(user_id, limit=limit)
    
    async def get_memories_by_type(
        self,
        user_id: str,
        memory_type: str = None,
        limit: int = 20
    ) -> List[dict]:
        """Get memories by type"""
        query = self.client.table("memories")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("importance", desc=True)\
            .limit(limit)
        
        if memory_type:
            query = query.eq("memory_type", memory_type)
        
        response = query.execute()
        return response.data or []
    
    async def get_all_memories(self, user_id: str, limit: int = 50) -> List[dict]:
        """Get all memories for a user"""
        response = self.client.table("memories")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("created_at", desc=True)\
            .limit(limit)\
            .execute()
        return response.data or []
    
    async def delete_memory(self, memory_id: str, user_id: str) -> bool:
        """Delete a specific memory"""
        try:
            self.client.table("memories")\
                .delete()\
                .eq("id", memory_id)\
                .eq("user_id", user_id)\
                .execute()
            return True
        except Exception:
            return False
    
    # =========================================
    # MOOD TRACKING OPERATIONS
    # =========================================
    
    async def update_mood(
        self,
        user_id: str,
        mood: str,
        context: str = None
    ) -> dict:
        """Record a mood entry"""
        data = {
            "user_id": user_id,
            "mood": mood,
            "context": context,
            "recorded_at": datetime.now().isoformat()
        }
        response = self.client.table("mood_history").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def get_mood_history(self, user_id: str, limit: int = 10) -> List[dict]:
        """Get mood history for a user"""
        response = self.client.table("mood_history")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("recorded_at", desc=True)\
            .limit(limit)\
            .execute()
        return response.data or []
    
    async def get_last_mood(self, user_id: str) -> Optional[dict]:
        """Get the user's last recorded mood"""
        response = self.client.table("mood_history")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("recorded_at", desc=True)\
            .limit(1)\
            .execute()
        return response.data[0] if response.data else None
    
    # =========================================
    # PROACTIVE SETTINGS OPERATIONS
    # =========================================
    
    async def create_proactive_settings(self, user_id: str) -> dict:
        """Create default proactive settings for a user"""
        data = {
            "user_id": user_id,
            "enabled": True,
            "morning_greeting": True,
            "night_message": True,
            "inactivity_threshold": 4,
            "mood_followup": True,
            "random_messages": True,
            "quiet_hours_start": 23,
            "quiet_hours_end": 7,
            "created_at": datetime.now().isoformat()
        }
        response = self.client.table("proactive_settings").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def get_proactive_settings(self, user_id: str) -> Optional[dict]:
        """Get proactive settings for a user"""
        try:
            response = self.client.table("proactive_settings")\
                .select("*")\
                .eq("user_id", user_id)\
                .single()\
                .execute()
            return response.data
        except Exception:
            return None
    
    async def update_proactive_settings(self, user_id: str, settings: dict) -> dict:
        """Update proactive settings"""
        settings["updated_at"] = datetime.now().isoformat()
        response = self.client.table("proactive_settings")\
            .update(settings)\
            .eq("user_id", user_id)\
            .execute()
        return response.data[0] if response.data else None
    
    async def get_users_with_proactive_enabled(self) -> List[dict]:
        """Get all users with proactive messaging enabled"""
        response = self.client.table("proactive_settings")\
            .select("user_id")\
            .eq("enabled", True)\
            .execute()
        
        if not response.data:
            return []
        
        # Get full user profiles
        user_ids = [s["user_id"] for s in response.data]
        users = []
        for user_id in user_ids:
            profile = await self.get_user_profile(user_id)
            if profile:
                settings = await self.get_proactive_settings(user_id)
                profile["proactive_settings"] = settings
                users.append(profile)
        
        return users
    
    # =========================================
    # PROACTIVE MESSAGES LOG OPERATIONS
    # =========================================
    
    async def log_proactive_message(
        self,
        user_id: str,
        trigger_type: str,
        message: str,
        emotion: str = None
    ) -> dict:
        """Log a proactive message that was sent"""
        data = {
            "user_id": user_id,
            "trigger_type": trigger_type,
            "message": message,
            "emotion": emotion,
            "sent_at": datetime.now().isoformat(),
            "delivered": True
        }
        response = self.client.table("proactive_messages").insert(data).execute()
        return response.data[0] if response.data else None
    
    async def get_last_proactive_message(self, user_id: str) -> Optional[dict]:
        """Get the last proactive message sent to a user"""
        response = self.client.table("proactive_messages")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("sent_at", desc=True)\
            .limit(1)\
            .execute()
        return response.data[0] if response.data else None
    
    async def get_proactive_message_history(
        self,
        user_id: str,
        limit: int = 20
    ) -> List[dict]:
        """Get history of proactive messages sent to a user"""
        response = self.client.table("proactive_messages")\
            .select("*")\
            .eq("user_id", user_id)\
            .order("sent_at", desc=True)\
            .limit(limit)\
            .execute()
        return response.data or []
    
    # =========================================
    # FCM TOKEN OPERATIONS
    # =========================================
    
    async def save_fcm_token(
        self,
        user_id: str,
        token: str,
        device_info: dict = None
    ) -> dict:
        """Save or update FCM token for push notifications"""
        data = {
            "user_id": user_id,
            "token": token,
            "device_info": device_info or {},
            "updated_at": datetime.now().isoformat()
        }
        # Upsert - update if exists, insert if not
        response = self.client.table("fcm_tokens")\
            .upsert(data, on_conflict="user_id,token")\
            .execute()
        return response.data[0] if response.data else None
    
    async def get_fcm_token(self, user_id: str) -> Optional[str]:
        """Get the primary FCM token for a user"""
        response = self.client.table("fcm_tokens")\
            .select("token")\
            .eq("user_id", user_id)\
            .order("updated_at", desc=True)\
            .limit(1)\
            .execute()
        return response.data[0]["token"] if response.data else None
    
    async def get_all_fcm_tokens(self, user_id: str) -> List[str]:
        """Get all FCM tokens for a user"""
        response = self.client.table("fcm_tokens")\
            .select("token")\
            .eq("user_id", user_id)\
            .execute()
        return [t["token"] for t in response.data] if response.data else []
    
    async def delete_fcm_token(self, user_id: str, token: str) -> bool:
        """Delete a specific FCM token"""
        try:
            self.client.table("fcm_tokens")\
                .delete()\
                .eq("user_id", user_id)\
                .eq("token", token)\
                .execute()
            return True
        except Exception:
            return False
    
    # =========================================
    # REALTIME OPERATIONS
    # =========================================
    
    async def broadcast_typing(self, user_id: str) -> None:
        """Broadcast typing indicator (placeholder for Supabase Realtime)"""
        # This would use Supabase Realtime in production
        pass


# Singleton instance
supabase_service = SupabaseService()

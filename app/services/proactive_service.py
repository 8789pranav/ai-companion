from datetime import datetime, timedelta
from typing import List, Dict, Optional
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.services.openai_service import openai_service
from app.services.firebase_service import firebase_service
from app.services.supabase_service import supabase_service
from app.prompts.personas import PROACTIVE_TEMPLATES


class ProactiveService:
    """Service for managing proactive AI girlfriend messages"""
    
    def __init__(self):
        self.scheduler: Optional[AsyncIOScheduler] = None
        self.openai = openai_service
        self.firebase = firebase_service
        self.db = supabase_service
    
    def start_scheduler(self):
        """Start the background scheduler"""
        self.scheduler = AsyncIOScheduler()
        
        # Check for proactive messages every 5 minutes
        self.scheduler.add_job(
            self._check_all_users,
            'interval',
            minutes=5,
            id='proactive_check',
            replace_existing=True
        )
        
        # Morning greetings (6-9 AM based on user timezone)
        self.scheduler.add_job(
            self._send_morning_greetings,
            'cron',
            hour='6-9',
            minute=0,
            id='morning_greetings'
        )
        
        # Night messages (10 PM)
        self.scheduler.add_job(
            self._send_goodnight_messages,
            'cron',
            hour=22,
            minute=0,
            id='goodnight_messages'
        )
        
        self.scheduler.start()
        print("✅ Proactive scheduler started")
    
    def stop_scheduler(self):
        """Stop the scheduler"""
        if self.scheduler:
            self.scheduler.shutdown()
            print("🛑 Proactive scheduler stopped")
    
    async def _check_all_users(self):
        """Check all users for proactive message triggers"""
        try:
            # Get users with proactive enabled
            users = await self.db.get_users_with_proactive_enabled()
            
            for user in users:
                await self._check_user_triggers(user)
                
        except Exception as e:
            print(f"Error in proactive check: {e}")
    
    async def _check_user_triggers(self, user: Dict):
        """Check triggers for a specific user"""
        user_id = user["id"]
        settings = user.get("proactive_settings", {})
        
        # Skip if user disabled proactive messages
        if not settings.get("enabled", True):
            return
        
        # Get user's FCM token
        fcm_token = await self.db.get_fcm_token(user_id)
        if not fcm_token:
            return
        
        # Check various triggers
        triggers_to_check = []
        
        # 1. Inactivity check
        hours_inactive = await self._get_hours_since_last_message(user_id)
        if hours_inactive >= settings.get("inactivity_threshold", 4):
            triggers_to_check.append({
                "type": "missing_you",
                "context": {"hours_inactive": hours_inactive}
            })
        
        # 2. Mood follow-up
        last_mood = await self.db.get_last_mood(user_id)
        if last_mood and last_mood["mood"] in ["sad", "stressed", "anxious"]:
            hours_since_mood = self._hours_since(last_mood["recorded_at"])
            if 2 <= hours_since_mood <= 6:
                triggers_to_check.append({
                    "type": "mood_followup",
                    "context": {"last_mood": last_mood["mood"]}
                })
        
        # 3. Random "thinking of you" (controlled randomness)
        import random
        if random.random() < 0.1:  # 10% chance per check
            triggers_to_check.append({
                "type": "thinking_of_you",
                "context": {}
            })
        
        # Send one proactive message (don't spam)
        if triggers_to_check:
            trigger = triggers_to_check[0]  # Pick first/most important
            await self._send_proactive_message(user, fcm_token, trigger)
    
    async def _send_proactive_message(
        self,
        user: Dict,
        fcm_token: str,
        trigger: Dict
    ):
        """Generate and send a proactive message"""
        
        # Check cooldown (don't send if we sent one recently)
        last_proactive = await self.db.get_last_proactive_message(user["id"])
        if last_proactive:
            hours_since = self._hours_since(last_proactive["sent_at"])
            if hours_since < 2:  # Minimum 2 hours between proactive messages
                return
        
        # Generate message using AI
        context = trigger.get("context", {})
        context["last_topic"] = await self._get_last_conversation_topic(user["id"])
        
        result = await self.openai.generate_proactive_message(
            trigger_type=trigger["type"],
            user_data=user,
            context=context
        )
        
        # Send push notification
        companion_name = user.get("companion_name", "Luna")
        await self.firebase.send_proactive_notification(
            fcm_token=fcm_token,
            companion_name=companion_name,
            message=result["message"],
            emotion=result["emotion"],
            notification_type=trigger["type"]
        )
        
        # Log the proactive message
        await self.db.log_proactive_message(
            user_id=user["id"],
            trigger_type=trigger["type"],
            message=result["message"],
            emotion=result["emotion"]
        )
    
    async def _send_morning_greetings(self):
        """Send morning greetings to users"""
        users = await self.db.get_users_with_proactive_enabled()
        
        for user in users:
            settings = user.get("proactive_settings", {})
            if not settings.get("morning_greeting", True):
                continue
            
            fcm_token = await self.db.get_fcm_token(user["id"])
            if not fcm_token:
                continue
            
            await self._send_proactive_message(
                user=user,
                fcm_token=fcm_token,
                trigger={"type": "good_morning", "context": {}}
            )
    
    async def _send_goodnight_messages(self):
        """Send goodnight messages to users"""
        users = await self.db.get_users_with_proactive_enabled()
        
        for user in users:
            settings = user.get("proactive_settings", {})
            if not settings.get("night_message", True):
                continue
            
            fcm_token = await self.db.get_fcm_token(user["id"])
            if not fcm_token:
                continue
            
            await self._send_proactive_message(
                user=user,
                fcm_token=fcm_token,
                trigger={"type": "good_night", "context": {}}
            )
    
    async def _get_hours_since_last_message(self, user_id: str) -> float:
        """Get hours since user's last message"""
        last_msg = await self.db.get_last_user_message(user_id)
        if not last_msg:
            return 0
        return self._hours_since(last_msg["created_at"])
    
    async def _get_last_conversation_topic(self, user_id: str) -> str:
        """Get the topic of last conversation"""
        # Get last few messages
        messages = await self.db.get_recent_messages(user_id, limit=5)
        if not messages:
            return "nothing specific"
        
        # Simple topic extraction (could be enhanced with AI)
        combined = " ".join([m["content"] for m in messages])
        if len(combined) > 100:
            combined = combined[:100]
        return combined
    
    def _hours_since(self, timestamp) -> float:
        """Calculate hours since a timestamp"""
        if isinstance(timestamp, str):
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        now = datetime.now(timestamp.tzinfo) if timestamp.tzinfo else datetime.now()
        delta = now - timestamp
        return delta.total_seconds() / 3600
    
    # === Manual Proactive Triggers (for testing/special occasions) ===
    
    async def send_special_message(
        self,
        user_id: str,
        message_type: str,
        custom_message: Optional[str] = None
    ) -> Dict:
        """Manually trigger a special proactive message"""
        
        user = await self.db.get_user(user_id)
        if not user:
            return {"success": False, "error": "User not found"}
        
        fcm_token = await self.db.get_fcm_token(user_id)
        if not fcm_token:
            return {"success": False, "error": "No FCM token"}
        
        if custom_message:
            message = custom_message
            emotion = await self.openai.detect_emotion(message)
        else:
            result = await self.openai.generate_proactive_message(
                trigger_type=message_type,
                user_data=user,
                context={}
            )
            message = result["message"]
            emotion = result["emotion"]
        
        await self.firebase.send_proactive_notification(
            fcm_token=fcm_token,
            companion_name=user.get("companion_name", "Luna"),
            message=message,
            emotion=emotion,
            notification_type=message_type
        )
        
        return {"success": True, "message": message}


# Singleton instance
proactive_service = ProactiveService()

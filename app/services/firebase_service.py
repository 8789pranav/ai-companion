import firebase_admin
from firebase_admin import credentials, messaging
from typing import Optional, List, Dict
import json
import os

from app.config import get_settings

settings = get_settings()


class FirebaseService:
    _initialized = False
    
    def __init__(self):
        if not FirebaseService._initialized:
            self._initialize_firebase()
            FirebaseService._initialized = True
    
    def _initialize_firebase(self):
        """Initialize Firebase Admin SDK"""
        try:
            # Check if credentials file path is provided
            cred_path = settings.firebase_credentials_path
            
            if cred_path and os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
            elif settings.firebase_credentials_json:
                # Load from JSON string (for deployment)
                cred_dict = json.loads(settings.firebase_credentials_json)
                cred = credentials.Certificate(cred_dict)
            else:
                raise ValueError("Firebase credentials not configured")
            
            firebase_admin.initialize_app(cred)
            print("✅ Firebase initialized successfully")
            
        except Exception as e:
            print(f"⚠️ Firebase initialization error: {e}")
            # App can still run without push notifications
    
    async def send_push_notification(
        self,
        fcm_token: str,
        title: str,
        body: str,
        data: Optional[Dict] = None,
        image_url: Optional[str] = None
    ) -> Dict:
        """Send push notification to a single device"""
        try:
            # Build notification
            notification = messaging.Notification(
                title=title,
                body=body,
                image=image_url
            )
            
            # Build message
            message = messaging.Message(
                notification=notification,
                token=fcm_token,
                data=data or {},
                android=messaging.AndroidConfig(
                    priority="high",
                    notification=messaging.AndroidNotification(
                        icon="notification_icon",
                        color="#FF69B4",  # Pink color for GF theme
                        sound="default",
                        click_action="OPEN_CHAT"
                    )
                ),
                apns=messaging.APNSConfig(
                    payload=messaging.APNSPayload(
                        aps=messaging.Aps(
                            sound="default",
                            badge=1,
                            mutable_content=True
                        )
                    )
                )
            )
            
            # Send
            response = messaging.send(message)
            
            return {
                "success": True,
                "message_id": response
            }
            
        except messaging.UnregisteredError:
            return {
                "success": False,
                "error": "Token unregistered",
                "should_remove_token": True
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    async def send_proactive_notification(
        self,
        fcm_token: str,
        companion_name: str,
        message: str,
        emotion: str = "caring",
        notification_type: str = "proactive"
    ) -> Dict:
        """Send a proactive message notification"""
        
        # Customize title based on emotion
        titles = {
            "caring": f"💕 {companion_name} is thinking of you",
            "playful": f"😊 {companion_name} wants to chat!",
            "worried": f"🥺 {companion_name} misses you",
            "excited": f"✨ {companion_name} has something to share!",
            "romantic": f"💖 {companion_name} sent you love",
            "default": f"💝 Message from {companion_name}"
        }
        
        title = titles.get(emotion, titles["default"])
        
        # Truncate message for notification
        body = message[:150] + "..." if len(message) > 150 else message
        
        return await self.send_push_notification(
            fcm_token=fcm_token,
            title=title,
            body=body,
            data={
                "type": notification_type,
                "emotion": emotion,
                "companion_name": companion_name,
                "full_message": message
            }
        )
    
    async def send_batch_notifications(
        self,
        tokens_and_messages: List[Dict]
    ) -> Dict:
        """Send notifications to multiple devices"""
        results = {
            "success_count": 0,
            "failure_count": 0,
            "invalid_tokens": []
        }
        
        for item in tokens_and_messages:
            result = await self.send_push_notification(
                fcm_token=item["token"],
                title=item["title"],
                body=item["body"],
                data=item.get("data")
            )
            
            if result["success"]:
                results["success_count"] += 1
            else:
                results["failure_count"] += 1
                if result.get("should_remove_token"):
                    results["invalid_tokens"].append(item["token"])
        
        return results
    
    async def send_reminder_notification(
        self,
        fcm_token: str,
        companion_name: str,
        reminder_type: str,
        message: str
    ) -> Dict:
        """Send reminder notifications (hydration, breaks, etc.)"""
        
        icons = {
            "hydration": "💧",
            "break": "🧘",
            "medication": "💊",
            "meal": "🍽️",
            "sleep": "😴",
            "exercise": "🏃"
        }
        
        icon = icons.get(reminder_type, "⏰")
        title = f"{icon} {companion_name} reminds you..."
        
        return await self.send_push_notification(
            fcm_token=fcm_token,
            title=title,
            body=message,
            data={
                "type": "reminder",
                "reminder_type": reminder_type
            }
        )


# Singleton instance
firebase_service = FirebaseService()

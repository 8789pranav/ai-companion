from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta

from app.services.openai_service import openai_service
from app.services.supabase_service import supabase_service


class MemoryService:
    """Service for managing AI companion's memory system"""
    
    def __init__(self):
        self.openai = openai_service
        self.db = supabase_service
        
        # Memory importance thresholds
        self.importance_weights = {
            "personal_info": 0.9,      # Name, birthday, preferences
            "emotional_moment": 0.85,   # Strong emotions shared
            "relationship": 0.8,        # Relationship milestones
            "daily_routine": 0.6,       # Regular activities
            "casual_chat": 0.3          # General conversation
        }
    
    async def store_memory(
        self,
        user_id: str,
        content: str,
        memory_type: str = "conversation",
        importance: float = 0.5,
        metadata: Dict = None
    ) -> Dict:
        """Store a new memory with embedding"""
        
        # Create embedding for semantic search
        embedding = await self.openai.create_embedding(content)
        
        # Store in database
        memory = await self.db.create_memory(
            user_id=user_id,
            memory_type=memory_type,
            content=content,
            embedding=embedding,
            importance=importance,
            metadata=metadata or {}
        )
        
        return memory
    
    async def recall_memories(
        self,
        user_id: str,
        query: str,
        limit: int = 5,
        min_importance: float = 0.3
    ) -> List[str]:
        """Recall relevant memories based on current context"""
        
        # Create embedding for query
        query_embedding = await self.openai.create_embedding(query)
        
        # Search similar memories using vector similarity
        memories = await self.db.search_memories(
            user_id=user_id,
            query_embedding=query_embedding,
            limit=limit,
            min_importance=min_importance
        )
        
        # Format memories for context
        formatted = []
        for memory in memories:
            formatted.append(f"[{memory['memory_type']}] {memory['content']}")
        
        return formatted
    
    async def extract_and_store_from_conversation(
        self,
        user_id: str,
        user_message: str,
        ai_response: str,
        detected_emotion: str
    ) -> List[Dict]:
        """Extract important information from conversation and store as memories"""
        
        stored_memories = []
        
        # Check for personal information patterns
        personal_info = await self._extract_personal_info(user_message)
        if personal_info:
            memory = await self.store_memory(
                user_id=user_id,
                content=personal_info["content"],
                memory_type="personal_info",
                importance=self.importance_weights["personal_info"],
                metadata=personal_info.get("metadata", {})
            )
            stored_memories.append(memory)
        
        # Check for emotional moments
        if detected_emotion in ["sad", "stressed", "anxious", "angry"]:
            memory = await self.store_memory(
                user_id=user_id,
                content=f"User felt {detected_emotion}: {user_message[:200]}",
                memory_type="emotional_moment",
                importance=self.importance_weights["emotional_moment"],
                metadata={"emotion": detected_emotion}
            )
            stored_memories.append(memory)
        
        # Store conversation summary periodically
        # (This would be triggered by conversation end or after N messages)
        
        return stored_memories
    
    async def _extract_personal_info(self, message: str) -> Optional[Dict]:
        """Extract personal information from message"""
        
        # Use LLM to extract structured info
        prompt = f"""Extract any personal information from this message. If found, respond with JSON format:
{{"type": "name/birthday/work/hobby/family/pet/preference", "content": "what you learned", "key": "identifier"}}
If no personal info, respond with: null

Message: {message}"""
        
        try:
            response = openai_service.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "user", "content": prompt}],
                temperature=0,
                max_tokens=100
            )
            
            result = response.choices[0].message.content.strip()
            
            if result.lower() == "null" or not result:
                return None
            
            import json
            extracted = json.loads(result)
            return {
                "content": extracted.get("content"),
                "metadata": {
                    "info_type": extracted.get("type"),
                    "key": extracted.get("key")
                }
            }
        except:
            return None
    
    async def get_user_summary(self, user_id: str) -> Dict:
        """Get a summary of what we know about the user"""
        
        # Get important memories
        memories = await self.db.get_memories_by_type(
            user_id=user_id,
            memory_type="personal_info",
            limit=20
        )
        
        # Get recent emotional states
        moods = await self.db.get_mood_history(user_id=user_id, limit=7)
        
        # Build summary
        summary = {
            "personal_facts": [m["content"] for m in memories],
            "recent_moods": [{"mood": m["mood"], "date": m["recorded_at"]} for m in moods],
            "mood_trend": self._analyze_mood_trend(moods)
        }
        
        return summary
    
    def _analyze_mood_trend(self, moods: List[Dict]) -> str:
        """Analyze mood trend from recent history"""
        if not moods:
            return "unknown"
        
        mood_scores = {
            "happy": 2, "excited": 2,
            "neutral": 0,
            "tired": -1, "stressed": -1, "anxious": -1,
            "sad": -2, "angry": -2
        }
        
        scores = [mood_scores.get(m["mood"], 0) for m in moods]
        avg = sum(scores) / len(scores)
        
        if avg > 1:
            return "very positive"
        elif avg > 0:
            return "generally positive"
        elif avg == 0:
            return "stable"
        elif avg > -1:
            return "slightly down"
        else:
            return "needs extra care"
    
    async def forget_memory(self, memory_id: str, user_id: str) -> bool:
        """Allow user to delete a specific memory"""
        return await self.db.delete_memory(memory_id, user_id)
    
    async def get_relationship_milestones(self, user_id: str) -> List[Dict]:
        """Get relationship milestones for anniversary messages"""
        return await self.db.get_memories_by_type(
            user_id=user_id,
            memory_type="relationship",
            limit=50
        )


# Singleton instance
memory_service = MemoryService()

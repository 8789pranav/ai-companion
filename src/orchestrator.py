"""
Conversation Orchestrator

This is the BRAIN that coordinates:
- Persona injection
- Memory management  
- Context window
- Anti-repetition
- Response planning
- Hindi/Hinglish style enforcement

This keeps LLM, STT, TTS as pure services.
"""

import time
import random
import logging
from typing import Optional, List, Dict
from collections import deque
from dataclasses import dataclass, field

try:
    from .persona import get_system_prompt, PERSONA_CONFIG
except ImportError:
    from persona import get_system_prompt, PERSONA_CONFIG

logger = logging.getLogger("orchestrator")


@dataclass
class Message:
    """A single message in conversation"""
    role: str  # "user" or "assistant"
    content: str
    timestamp: float = field(default_factory=time.time)


@dataclass 
class Session:
    """Conversation session state"""
    session_id: str
    user_id: Optional[str] = None
    started_at: float = field(default_factory=time.time)
    messages: List[Message] = field(default_factory=list)
    recent_responses: deque = field(default_factory=lambda: deque(maxlen=5))
    turn_count: int = 0
    mood: str = "neutral"


class ConversationOrchestrator:
    """
    Orchestrates the conversation flow.
    
    Responsibilities:
    - Maintain session state
    - Inject persona context
    - Manage chat history
    - Prevent repetition
    - Add emotional context
    """
    
    def __init__(self):
        self.sessions: Dict[str, Session] = {}
        self.base_system_prompt = get_system_prompt()
        
        # Hinglish fillers for variety
        self.fillers = [
            "Achha sun",
            "Dekho na",
            "Yaar",
            "Jaan",
            "Hmm",
            "Arey",
            "Haan toh",
            "Basically",
        ]
        
        logger.info("Orchestrator initialized")
    
    def get_or_create_session(self, session_id: str, user_id: str = None) -> Session:
        """Get existing session or create new one"""
        if session_id not in self.sessions:
            self.sessions[session_id] = Session(
                session_id=session_id,
                user_id=user_id
            )
            logger.info(f"New session created: {session_id}")
        return self.sessions[session_id]
    
    def add_user_message(self, session: Session, text: str) -> None:
        """Record user message"""
        session.messages.append(Message(role="user", content=text))
        session.turn_count += 1
        logger.info(f"User [{session.session_id}]: {text}")
    
    def add_assistant_message(self, session: Session, text: str) -> None:
        """Record assistant response"""
        session.messages.append(Message(role="assistant", content=text))
        session.recent_responses.append(text.lower())
        logger.info(f"Priya [{session.session_id}]: {text}")
    
    def get_context_messages(self, session: Session, max_turns: int = 3) -> List[Dict]:
        """Get recent conversation history for context"""
        # Get last N turns (each turn = user + assistant)
        recent = session.messages[-(max_turns * 2):]
        
        return [
            {"role": msg.role, "content": msg.content}
            for msg in recent
        ]
    
    def build_system_prompt(self, session: Session) -> str:
        """
        Build dynamic system prompt with:
        - Base persona
        - Current mood/state
        - Anti-repetition hints
        - Context-specific instructions
        """
        prompt_parts = [self.base_system_prompt]
        
        # Add turn-based context
        if session.turn_count == 0:
            prompt_parts.append(
                "\n\n[Context: Yeh pehli baat ho rahi hai. Greeting friendly rakho!]"
            )
        elif session.turn_count > 5:
            prompt_parts.append(
                "\n\n[Context: Conversation chal rahi hai. Thoda casual aur close feel karo.]"
            )
        
        # Anti-repetition - tell LLM what NOT to say
        if session.recent_responses:
            recent = list(session.recent_responses)[-3:]
            avoid_text = ", ".join([f'"{r[:30]}..."' for r in recent])
            prompt_parts.append(
                f"\n\n[AVOID: In responses se different bolo: {avoid_text}]"
            )
        
        # Add random filler suggestion
        filler = random.choice(self.fillers)
        prompt_parts.append(
            f"\n\n[Style hint: Kabhi kabhi '{filler}' jaisa natural filler use karo]"
        )
        
        return "\n".join(prompt_parts)
    
    def should_add_filler(self) -> bool:
        """Randomly decide if response should start with a filler"""
        return random.random() < 0.3  # 30% chance
    
    def get_random_filler(self) -> str:
        """Get a random Hinglish filler"""
        return random.choice(self.fillers)
    
    def update_mood(self, session: Session, user_text: str) -> None:
        """Update session mood based on user input"""
        text_lower = user_text.lower()
        
        # Simple keyword-based mood detection
        if any(word in text_lower for word in ["sad", "upset", "crying", "hurt", "dukhi", "rona"]):
            session.mood = "caring"
        elif any(word in text_lower for word in ["happy", "excited", "khush", "maza"]):
            session.mood = "excited"
        elif any(word in text_lower for word in ["love", "miss", "pyaar", "yaad"]):
            session.mood = "romantic"
        elif any(word in text_lower for word in ["angry", "gussa", "annoyed"]):
            session.mood = "soothing"
        else:
            session.mood = "neutral"
    
    def process_user_input(
        self,
        session_id: str,
        user_text: str,
        user_id: str = None
    ) -> tuple[str, List[Dict]]:
        """
        Process user input and return:
        - Dynamic system prompt
        - Context messages for LLM
        """
        session = self.get_or_create_session(session_id, user_id)
        
        # Update mood
        self.update_mood(session, user_text)
        
        # Record message
        self.add_user_message(session, user_text)
        
        # Build dynamic prompt
        system_prompt = self.build_system_prompt(session)
        
        # Get context
        context = self.get_context_messages(session)
        
        return system_prompt, context
    
    def record_response(self, session_id: str, response_text: str) -> None:
        """Record the assistant's response"""
        if session_id in self.sessions:
            self.add_assistant_message(self.sessions[session_id], response_text)
    
    def get_session_summary(self, session_id: str) -> Optional[Dict]:
        """Get summary of a session"""
        if session_id not in self.sessions:
            return None
        
        session = self.sessions[session_id]
        return {
            "session_id": session.session_id,
            "user_id": session.user_id,
            "turn_count": session.turn_count,
            "mood": session.mood,
            "duration": time.time() - session.started_at,
            "message_count": len(session.messages)
        }
    
    def clear_session(self, session_id: str) -> None:
        """Clear a session"""
        if session_id in self.sessions:
            del self.sessions[session_id]
            logger.info(f"Session cleared: {session_id}")


# Global orchestrator instance
_orchestrator: Optional[ConversationOrchestrator] = None


def get_orchestrator() -> ConversationOrchestrator:
    """Get or create global orchestrator"""
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = ConversationOrchestrator()
    return _orchestrator


# Test
if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    orch = get_orchestrator()
    
    # Simulate conversation
    session_id = "test-123"
    
    test_inputs = [
        "Hi Priya!",
        "I missed you today",
        "What are you doing?",
        "I love you",
    ]
    
    for user_input in test_inputs:
        print(f"\n{'='*50}")
        print(f"User: {user_input}")
        
        system_prompt, context = orch.process_user_input(session_id, user_input)
        
        print(f"\nMood: {orch.sessions[session_id].mood}")
        print(f"Context messages: {len(context)}")
        print(f"System prompt length: {len(system_prompt)}")
        
        # Simulate response
        fake_response = f"Haan jaan, [response to: {user_input}]"
        orch.record_response(session_id, fake_response)
        print(f"Priya: {fake_response}")
    
    # Summary
    print(f"\n{'='*50}")
    print("Session Summary:")
    print(orch.get_session_summary(session_id))

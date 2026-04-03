"""
Priya Voice Agent - Main Entry Point

Uses AgentSession for proper voice handling.
"""

import os
import sys
import asyncio
import logging
from dotenv import load_dotenv

# Load environment FIRST
load_dotenv()

from livekit.agents import (
    Agent,
    AgentSession,
    AutoSubscribe,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
)
from livekit.plugins import deepgram, openai, cartesia, silero

try:
    from orchestrator import get_orchestrator
    from persona import get_system_prompt
except ImportError:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from orchestrator import get_orchestrator
    from persona import get_system_prompt

# Configure logging
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)

logging.getLogger("livekit").setLevel(logging.INFO)
logging.getLogger("livekit.agents").setLevel(logging.DEBUG)
logging.getLogger("httpx").setLevel(logging.WARNING)
logging.getLogger("httpcore").setLevel(logging.WARNING)

logger = logging.getLogger("priya")


class PriyaAgent(Agent):
    """Priya - Hindi GF Voice Companion"""
    
    def __init__(self):
        super().__init__(
            instructions=get_system_prompt(),
        )
        self.orchestrator = get_orchestrator()
        self.session_id = None
        logger.info("PriyaAgent initialized")
    
    async def on_enter(self):
        """Called when agent starts"""
        logger.info(">>> PRIYA ENTERED - Saying greeting...")
        greeting = "हाय जान! मैं प्रिया हूँ। कैसे हो तुम आज? बोलो ना कुछ!"
        self.session.say(greeting)
        logger.info(f"<<< Greeting sent: {greeting}")
    
    async def on_user_turn_completed(self, turn_ctx, new_message):
        """Called when user finishes speaking"""
        user_text = new_message.text_content if hasattr(new_message, 'text_content') else str(new_message)
        logger.info(f"USER SAID: {user_text}")
        
        # Track in orchestrator
        if self.session_id:
            self.orchestrator.process_user_input(self.session_id, user_text)


def prewarm(proc: JobProcess):
    """Prewarm - load models"""
    logger.info("Prewarming - loading Silero VAD...")
    proc.userdata["vad"] = silero.VAD.load()
    logger.info("VAD loaded!")


async def entrypoint(ctx: JobContext):
    """Main entry point"""
    logger.info("=" * 60)
    logger.info("PRIYA AGENT STARTING")
    logger.info(f"Job ID: {ctx.job.id}")
    logger.info("=" * 60)
    
    # Connect to room
    logger.info("Connecting to room...")
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)
    logger.info(f"Connected to room: {ctx.room.name}")
    logger.info(f"Local participant: {ctx.room.local_participant.identity}")
    
    # List participants
    logger.info(f"Remote participants: {len(ctx.room.remote_participants)}")
    for sid, p in ctx.room.remote_participants.items():
        logger.info(f"  - {p.identity}")
    
    # Get prewarmed VAD
    vad = ctx.proc.userdata.get("vad")
    if not vad:
        logger.info("Loading VAD (not prewarmed)...")
        vad = silero.VAD.load()
    
    # Configure STT - Deepgram
    logger.info("Configuring Deepgram STT...")
    stt = deepgram.STT(
        model="nova-2",
        language="hi",
        interim_results=True,
        punctuate=True,
        smart_format=True,
    )
    
    # Configure LLM - OpenAI  
    logger.info("Configuring OpenAI LLM...")
    llm = openai.LLM(
        model="gpt-4o-mini",
        temperature=0.8,
    )
    
    # Configure TTS - Cartesia Sonic-3 with Riya voice (playful, friendly)
    logger.info("Configuring Cartesia TTS...")
    tts = cartesia.TTS(
        model="sonic-3",  # Latest model - most natural sounding
        # Riya - College Roommate: Friendly woman for playful conversations
        voice="faf0731e-dfb9-4cfc-8119-259a79b27e12",  # "Riya" - playful Hindi female
        language="hi",  # Hindi for Devanagari text
        speed=0.85,  # Slightly slower for warm, natural feel
    )
    
    # Create agent session
    logger.info("Creating AgentSession...")
    session = AgentSession(
        stt=stt,
        llm=llm,
        tts=tts,
        vad=vad,
    )
    
    # Create agent
    agent = PriyaAgent()
    agent.session_id = f"room-{ctx.room.name}"
    
    # Room event handlers for debugging
    @ctx.room.on("track_subscribed")
    def on_track_subscribed(track, publication, participant):
        logger.info(f"TRACK SUBSCRIBED: {track.kind} from {participant.identity}")
    
    @ctx.room.on("track_published")
    def on_track_published(publication, participant):
        logger.info(f"TRACK PUBLISHED: {publication.kind} from {participant.identity}")
    
    @ctx.room.on("participant_connected")
    def on_participant_connected(participant):
        logger.info(f"PARTICIPANT CONNECTED: {participant.identity}")
    
    # Start session
    logger.info("Starting AgentSession...")
    await session.start(
        room=ctx.room,
        agent=agent,
    )
    
    logger.info("-" * 60)
    logger.info("PRIYA IS NOW LISTENING!")
    logger.info("Speak into your microphone...")
    logger.info("-" * 60)
    
    # Wait for the session to end (when room disconnects)
    # The session runs in the background - we just need to wait
    # for the room to disconnect or ctx to signal shutdown
    
    # Create an event to wait on
    shutdown_event = asyncio.Event()
    
    @ctx.room.on("disconnected")
    def on_room_disconnected():
        logger.info("Room disconnected")
        shutdown_event.set()
    
    # Wait until room disconnects
    await shutdown_event.wait()
    logger.info("Session ended")


def main():
    """Run the agent"""
    print("\n" + "=" * 60)
    print("PRIYA VOICE AGENT")
    print("=" * 60)
    
    required_vars = [
        "LIVEKIT_URL",
        "LIVEKIT_API_KEY", 
        "LIVEKIT_API_SECRET",
        "OPENAI_API_KEY",
        "DEEPGRAM_API_KEY",
        "CARTESIA_API_KEY",
    ]
    
    print("\nEnvironment check:")
    for var in required_vars:
        val = os.getenv(var)
        if val:
            print(f"  [OK] {var}: {val[:10]}...")
        else:
            print(f"  [MISSING] {var}")
            return
    
    print(f"\nLiveKit: {os.getenv('LIVEKIT_URL')}")
    print("\nStarting worker...\n")
    
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
            agent_name="priya-agent",
        )
    )


if __name__ == "__main__":
    main()
